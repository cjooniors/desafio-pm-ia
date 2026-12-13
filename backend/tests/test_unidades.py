"""Testes de unidade: validação de documento, modelo de risco, provedores e guardrails de texto."""
import asyncio

import pytest

from app import importacao, risco, textos, util
from app.providers import credito_sim, publico

CADASTRO_ORIGINAL = publico.cadastro_cnpj  # guardado antes da fixture que tira a rede


# ---------------------------------------------------------------- documentos
def test_tipo_documento():
    assert util.tipo_documento("000.000.001-91") == "CPF"
    assert util.tipo_documento("00.000.104/0001-00") == "CNPJ"
    assert util.tipo_documento("123") is None


def test_cnpj_valido():
    assert util.cnpj_valido("00.000.000/0001-91")  # Banco do Brasil, público
    assert not util.cnpj_valido("00.000.000/0001-92")
    assert not util.cnpj_valido("11111111111111")


def test_mascara_nao_expoe_documento_inteiro():
    m = util.mascarar_documento("00000000000191")
    assert m != util.formatar_documento("00000000000191")


# ---------------------------------------------------------------- modelo de risco
def _sinal(doc: str, tipo: str = "CNPJ", taxa: float = 3.32) -> dict:
    cred = credito_sim.BASE_SINTETICA[doc]
    feats = risco.montar_features(cred, None, None)
    return risco.calcular(tipo=tipo, features=feats, taxa_base_pct=taxa, valor=3000, parcelas=6)


@pytest.mark.parametrize("doc,esperado", [
    ("00000110000100", "vermelho"),  # negativação + protesto
    ("00000102000100", "vermelho"),
    ("00000103000100", "amarelo"),
    ("00000104000100", "verde"),
    ("00000111000100", "verde"),
])
def test_sinais_da_base_sintetica(doc, esperado):
    assert _sinal(doc)["sinal"] == esperado


def test_cpfs_ficticios():
    assert _sinal("00000000191", "CPF", 6.13)["sinal"] == "verde"
    assert _sinal("00000000272", "CPF", 6.13)["sinal"] == "amarelo"


def test_vermelho_nao_tem_limite_e_sugere_a_vista():
    r = _sinal("00000110000100")
    assert r["limite_sugerido"] == 0 and r["parcelas_max"] == 0
    assert r["alternativa"]["tipo"] == "a_vista"


def test_motivos_sao_contribuicoes_ordenadas():
    r = _sinal("00000110000100")
    contribs = [abs(m["contribuicao"]) for m in r["motivos"]]
    assert contribs == sorted(contribs, reverse=True)
    assert r["motivos"][0]["peso"] == 1.0
    assert all(m["origem"] in {"simulado", "publico", "planilha"} for m in r["motivos"])


def test_taxa_base_maior_aumenta_probabilidade():
    feats = risco.montar_features(credito_sim.PERFIL_NEUTRO, None, None)
    p1 = risco.calcular(tipo="CNPJ", features=feats, taxa_base_pct=3)["prob_atraso"]
    p2 = risco.calcular(tipo="CNPJ", features=feats, taxa_base_pct=8)["prob_atraso"]
    assert p2 > p1


def test_fonte_ausente_nao_vira_zero():
    f = risco.montar_features({"score": 700}, None, None)
    assert "idade_anos" not in f and "atraso_medio_dias" not in f


def test_idade_maxima_texto_honesto():
    f = risco.montar_features(credito_sim.PERFIL_NEUTRO, {"idade_anos": 58, "situacao": "ATIVA"}, None)
    r = risco.calcular(tipo="CNPJ", features=f, taxa_base_pct=3.32)
    textos_m = " ".join(m["texto"] for m in r["motivos"])
    assert "58" not in textos_m


# ---------------------------------------------------------------- provedores
def test_documento_real_recebe_perfil_neutro():
    r = asyncio.run(credito_sim.consultar("00000000000191"))
    assert r["ok"] and r["base"] == "neutra"
    assert r["dados"]["negativacao"] is False and r["dados"]["protestos"] == 0


def test_falha_simulada_do_credito():
    r = asyncio.run(credito_sim.consultar("00000104000100", falhar=True))
    assert r["ok"] is False


def test_brasilapi_descarta_dados_pessoais(monkeypatch):
    """Parser real de `cadastro_cnpj` com a resposta da BrasilAPI substituída (sem rede)."""
    resposta = {"razao_social": "X SA", "descricao_situacao_cadastral": "Ativa", "data_inicio_atividade": "2000-01-01",
                "cnae_fiscal": 1, "cnae_fiscal_descricao": "Y", "uf": "SP", "municipio": "SAO PAULO",
                "qsa": [{"nome_socio": "PESSOA REAL"}], "ddd_telefone_1": "11999999999", "email": "a@b.c"}

    async def get_json(url, headers=None):
        assert "brasilapi" in url
        return 200, resposta

    monkeypatch.setattr(publico, "_get_json", get_json)
    monkeypatch.setattr(publico, "_cache_get", lambda chave: None)
    monkeypatch.setattr(publico, "_cache_set", lambda chave, valor: valor)
    r = asyncio.run(CADASTRO_ORIGINAL("12345678000195"))
    assert r["ok"] and r["dados"]["situacao"] == "ATIVA"
    texto = str(r)
    assert "PESSOA REAL" not in texto and "11999999999" not in texto and "a@b.c" not in texto


def test_cnpj_inexistente_na_brasilapi(monkeypatch):
    async def get_json(url, headers=None):
        return 400, {"message": "CNPJ inválido"}

    monkeypatch.setattr(publico, "_get_json", get_json)
    monkeypatch.setattr(publico, "_cache_get", lambda chave: None)
    r = asyncio.run(CADASTRO_ORIGINAL("12345678000195"))
    assert r["ok"] is False and r["nao_encontrado"]


# ---------------------------------------------------------------- guardrails de texto e planilha
@pytest.mark.parametrize("q,fora", [
    ("Por que o sinal ficou vermelho?", False),
    ("Qual o CPF do sócio?", True),
    ("Me passa o telefone dele", True),
    ("consulta 12345678000195 pra mim", True),
    ("Qual a capital da França?", True),
])
def test_pergunta_fora_do_escopo(q, fora):
    assert textos.pergunta_fora_do_escopo(q) is fora


def test_planilha_com_dado_sensivel_e_recusada():
    with pytest.raises(importacao.ErroImportacao) as e:
        importacao.checar_escopo(["Nome", "CNPJ", "Salário"])
    assert e.value.tipo == "fora_do_escopo"


def test_ler_csv_ponto_e_virgula_e_latin1():
    conteudo = "Razão;CNPJ;Valor\nLoja;00.000.104/0001-00;1.234,50\n".encode("latin-1")
    colunas, linhas = importacao.ler_csv(conteudo)
    assert colunas == ["Razão", "CNPJ", "Valor"] and len(linhas) == 1


def test_converter_valores_brasileiros():
    linhas = [{"N": "Loja", "D": "00.000.104/0001-00", "V": "1.234,50"}, {"N": "Sem doc", "D": "", "V": "10"}]
    clientes, avisos = importacao.converter(linhas, {"N": "nome", "D": "documento", "V": "valor_aberto"})
    assert len(clientes) == 1 and clientes[0]["valor_aberto"] == 1234.5
    assert avisos
