"""Testes da API (FastAPI TestClient): fluxos ponta a ponta, contrato de ações e limites. Sem rede."""
from app import main

from .conftest import eventos_sse

CNPJ_VERDE = "00.000.104/0001-00"
CNPJ_VERMELHO = "00.000.110/0001-00"


def consultar(client, documento=CNPJ_VERDE, valor=3000, parcelas=3, simular=None):
    r = client.post("/api/sinais", json={"documento": documento, "valor": valor, "parcelas": parcelas, "simular": simular})
    return r, (eventos_sse(r.text) if r.headers.get("content-type", "").startswith("text/event-stream") else [])


def test_saude_e_demo(client):
    assert client.get("/api/saude").json()["ok"] is True
    d = client.get("/api/demo").json()
    assert "empresa" in d


def test_carteira_semente(client):
    c = client.get("/api/carteira").json()
    faixas = {f: sum(1 for x in c["clientes"] if x["faixa"] == f) for f in ("risco", "atencao", "estavel")}
    assert faixas == {"risco": 3, "atencao": 3, "estavel": 6}


def test_sinal_streaming_sem_ia(client):
    r, evs = consultar(client)
    assert r.status_code == 200
    tipos = [e["evento"] for e in evs]
    assert tipos[-1] == "resultado" and "passo" in tipos
    res = evs[-1]
    assert res["sinal"] == "verde"
    assert res["explicacao"]["gerado_por"] == "automatico"
    tools = [p["tool"] for p in res["trace"]]
    assert "buscar_credito_simulado" in tools and "calcular_sinal" in tools


def test_cnpj_real_usa_fonte_publica_e_perfil_neutro(client):
    r, evs = consultar(client, documento="00.000.000/0001-91")
    res = evs[-1]
    assert res["evento"] == "resultado"
    assert res["nome"] == "EMPRESA PUBLICA TESTE SA"  # veio do provedor público (substituído no teste)
    assert res["ficticio"] is False
    assert not any(m["fator"] in ("negativacao", "protestos") and m["direcao"] == "aumenta" for m in res["motivos"])


def test_cpf_real_e_recusado(client):
    r, _ = consultar(client, documento="529.982.247-25")
    assert r.status_code == 422 and r.json()["erro"]["tipo"] == "fora_do_escopo"


def test_documento_invalido(client):
    r, _ = consultar(client, documento="123")
    assert r.status_code == 422
    r, _ = consultar(client, documento="12.345.678/0001-00")
    assert r.status_code == 422 and r.json()["erro"]["tipo"] == "entrada_invalida"


def test_valor_acima_do_limite(client):
    r, _ = consultar(client, valor=main.config.max_valor_venda + 1)
    assert r.status_code == 422 and r.json()["erro"]["tipo"] == "fora_do_escopo"


def test_erro_de_api_nao_mostra_sinal(client):
    r, evs = consultar(client, simular="erro-api")
    final = evs[-1]
    assert final["evento"] == "erro" and final["erro"]["tipo"] == "api_indisponivel"
    assert "sinal" not in final
    tentativas = [p for p in final["trace"] if p["tool"] == "buscar_credito_simulado"]
    assert len(tentativas) == 2  # tentou de novo uma vez e parou


def test_resultado_parcial(client):
    _, evs = consultar(client, simular="parcial")
    assert evs[-1]["evento"] == "resultado" and evs[-1]["parcial"] is True


def test_cota_conta_so_consulta_concluida(client):
    antes = client.get("/api/demo").json()["cota"]["usadas"]
    consultar(client, simular="erro-api")
    consultar(client)
    depois = client.get("/api/demo").json()["cota"]["usadas"]
    assert depois == antes + 1


def test_limite_de_cota(client, monkeypatch):
    monkeypatch.setattr(main.config, "cota_consultas_mes", 12)  # a demo já começa com 12 usadas
    r, _ = consultar(client)
    assert r.status_code == 429 and r.json()["erro"]["tipo"] == "limite"


# ---------------------------------------------------------------- contrato: registrar venda exige confirmação
def test_fluxo_venda_confirmada_e_desfeita(client):
    _, evs = consultar(client, documento=CNPJ_VERMELHO, valor=3000, parcelas=6)
    res = evs[-1]
    assert res["sinal"] == "vermelho" and res["alternativa"]["tipo"] == "a_vista"

    rid = client.post("/api/rascunhos", json={"consulta_id": res["consulta_id"], "condicao": "original"}).json()["rascunho_id"]
    # sem abrir a revisão não há token
    r = client.post("/api/vendas", json={"rascunho_id": rid, "token_confirmacao": "chute"})
    assert r.status_code == 403
    rev = client.get(f"/api/rascunhos/{rid}").json()
    assert rev["acima_do_sugerido"] is True
    token = rev["token_confirmacao"]

    aberto_antes = next(c for c in client.get("/api/carteira").json()["clientes"] if c["documento"] == CNPJ_VERMELHO)["valor_aberto"]
    r = client.post("/api/vendas", json={"rascunho_id": rid, "token_confirmacao": token})
    assert r.status_code == 200
    vid = r.json()["venda_id"]
    aberto = next(c for c in client.get("/api/carteira").json()["clientes"] if c["documento"] == CNPJ_VERMELHO)["valor_aberto"]
    assert aberto == aberto_antes + 3000

    # token de uso único
    assert client.post("/api/vendas", json={"rascunho_id": rid, "token_confirmacao": token}).status_code == 403

    hist = client.get("/api/historico").json()["itens"]
    assert any("registrada" in h["texto"] for h in hist)

    assert client.delete(f"/api/vendas/{vid}").status_code == 200
    aberto = next(c for c in client.get("/api/carteira").json()["clientes"] if c["documento"] == CNPJ_VERMELHO)["valor_aberto"]
    assert aberto == aberto_antes
    assert client.delete(f"/api/vendas/{vid}").status_code == 404


def test_venda_a_vista_nao_entra_no_contas_a_receber(client):
    _, evs = consultar(client, documento=CNPJ_VERMELHO)
    res = evs[-1]
    rid = client.post("/api/rascunhos", json={"consulta_id": res["consulta_id"], "condicao": "alternativa"}).json()["rascunho_id"]
    rev = client.get(f"/api/rascunhos/{rid}").json()
    antes = client.get("/api/carteira").json()["totais"]
    assert client.post("/api/vendas", json={"rascunho_id": rid, "token_confirmacao": rev["token_confirmacao"]}).status_code == 200
    assert client.get("/api/carteira").json()["totais"] == antes


def test_sessoes_isoladas(client):
    from fastapi.testclient import TestClient
    _, evs = consultar(client)
    rid = client.post("/api/rascunhos", json={"consulta_id": evs[-1]["consulta_id"], "condicao": "original"}).json()["rascunho_id"]
    with TestClient(main.app) as outro:
        assert outro.get(f"/api/rascunhos/{rid}").status_code == 404


# ---------------------------------------------------------------- e-mail: sempre simulado
def test_email_e_simulado(client):
    rasc = client.post("/api/emails/rascunho", json={"cliente_id": "c1"}).json()
    assert rasc["para"].endswith(".exemplo")
    r = client.post("/api/emails/simulacoes", json={"para": rasc["para"], "assunto": rasc["assunto"], "corpo": rasc["corpo"]})
    assert r.json() == {"simulado": True, "enviado": False, "registrado_no_historico": True}
    hist = client.get("/api/historico").json()["itens"]
    assert hist[0]["tipo"] == "simulado"


# ---------------------------------------------------------------- importação exige confirmação
def test_importacao_exemplo_e_confirmacao(client):
    p = client.post("/api/importacoes", data={"exemplo": "true"}).json()
    mapa = {m["coluna"]: m["campo"] for m in p["mapeamento"]}
    assert "documento" in mapa.values() and "valor_aberto" in mapa.values()
    iid, token = p["importacao_id"], p["token_confirmacao"]
    assert client.post(f"/api/importacoes/{iid}/confirmar", json={"token_confirmacao": "x", "mapeamento": mapa}).status_code == 403
    r = client.post(f"/api/importacoes/{iid}/confirmar", json={"token_confirmacao": token, "mapeamento": mapa})
    assert r.status_code == 200 and r.json()["importados"] > 0
    assert client.post(f"/api/importacoes/{iid}/confirmar", json={"token_confirmacao": token, "mapeamento": mapa}).status_code == 403


def test_importacao_recusa_dado_sensivel(client):
    csv = "Nome;CNPJ;Valor;Salário\nLoja;00.000.104/0001-00;100;5000\n".encode("utf-8")
    r = client.post("/api/importacoes", files={"arquivo": ("c.csv", csv, "text/csv")})
    assert r.status_code == 422 and r.json()["erro"]["tipo"] == "fora_do_escopo"


def test_importacao_limite_de_linhas(client, monkeypatch):
    monkeypatch.setattr(main.config, "max_linhas_planilha", 2)
    csv = ("Nome;CNPJ;Valor\n" + "L;00.000.104/0001-00;1\n" * 3).encode("utf-8")
    r = client.post("/api/importacoes", files={"arquivo": ("c.csv", csv, "text/csv")})
    assert r.status_code == 422 and r.json()["erro"]["tipo"] == "limite"
    r = client.post("/api/importacoes", files={"arquivo": ("c.csv", csv, "text/csv")}, data={"primeiras": "true"})
    assert r.status_code == 200 and r.json()["linhas"] == 2


def test_importacao_so_csv(client):
    r = client.post("/api/importacoes", files={"arquivo": ("c.xlsx", b"x", "application/octet-stream")})
    assert r.status_code == 422


# ---------------------------------------------------------------- perguntas ao agente
def test_pergunta_fora_do_escopo_api(client):
    r = client.post("/api/agente/perguntas", json={"contexto": "cliente", "id": "c1", "pergunta": "Qual o telefone do sócio?"})
    assert r.json()["fora_do_escopo"] is True


def test_pergunta_no_escopo_sem_ia(client):
    r = client.post("/api/agente/perguntas", json={"contexto": "cliente", "id": "c1", "pergunta": "Por que este cliente está em risco?"})
    j = r.json()
    assert j["fora_do_escopo"] is False and j["resposta"]
