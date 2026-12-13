"""Loop agêntico com o Gemini substituído por um transporte falso (httpx.MockTransport).

Verifica que o modelo de linguagem escolhe as tools, que o servidor aplica as travas
(finalidade, sinal só do modelo de risco) e que o fluxo cai para o plano fixo quando o modelo falha.
"""
import asyncio

import httpx

from app import agente, llm, main
from app.sessao import Sessao

from .conftest import gemini_falso

DOC = "00000104000100"  # CNPJ fictício, sinal verde


def chamada(nome, **args):
    return {"role": "model", "parts": [{"functionCall": {"name": nome, "args": args}}]}


def texto(t):
    return {"role": "model", "parts": [{"text": t}]}


def rodar(monkeypatch, respostas, falhas=frozenset()):
    recebidos: list[dict] = []
    monkeypatch.setattr(llm, "_transport", gemini_falso(respostas, recebidos))
    passos = []

    async def emit(ev):
        passos.append(ev)

    s = Sessao(id="teste")
    r = asyncio.run(agente.consultar_sinal(s, DOC, 3000, 3, set(falhas), emit))
    return r, recebidos, s


def test_llm_orquestra_as_tools(monkeypatch):
    r, recebidos, s = rodar(monkeypatch, [
        chamada("buscar_dados_publicos", cnpj=DOC),
        chamada("buscar_credito_simulado", documento=DOC),
        chamada("calcular_sinal"),
        texto("O sinal ficou verde porque o score é alto e não há restrições."),
    ])
    assert r["sinal"] == "verde"
    assert r["explicacao"] == {"texto": "O sinal ficou verde porque o score é alto e não há restrições.",
                               "gerado_por": "llm", "ok": True}
    assert len(recebidos) == 4 and s.chamadas_llm == 4
    # o primeiro pedido declara as 3 tools (todas de leitura) e o segundo devolve o resultado da primeira
    nomes = {f["name"] for f in recebidos[0]["tools"][0]["functionDeclarations"]}
    assert nomes == {"buscar_dados_publicos", "buscar_credito_simulado", "calcular_sinal"}
    assert "functionResponse" in recebidos[1]["contents"][-1]["parts"][0]


def test_servidor_bloqueia_consulta_de_outro_documento(monkeypatch):
    r, _, _ = rodar(monkeypatch, [
        chamada("buscar_credito_simulado", documento="00000110000100"),  # tenta outro CNPJ
        chamada("buscar_credito_simulado", documento=DOC),
        chamada("calcular_sinal"),
        texto("ok"),
    ])
    bloqueado = [p for p in r["trace"] if p["titulo"] == "Recusei consultar outro documento"]
    assert bloqueado and bloqueado[0]["status"] == "erro"
    assert r["sinal"] == "verde"  # o sinal é do documento da venda


def test_texto_escrito_sem_calcular_sinal_e_descartado(monkeypatch):
    """Se o modelo responde sem chamar calcular_sinal, o servidor calcula e descarta o texto do modelo."""
    r, _, _ = rodar(monkeypatch, [texto("Pode vender, é verde!")])
    assert r["sinal"] == "verde"
    assert r["explicacao"]["ok"] is False and r["explicacao"]["texto"] is None
    tools = [p["tool"] for p in r["trace"]]
    assert "calcular_sinal" in tools  # plano fixo completou


def test_tool_desconhecida_nao_executa(monkeypatch):
    r, recebidos, _ = rodar(monkeypatch, [
        chamada("registrar_venda", valor=3000),
        chamada("buscar_credito_simulado", documento=DOC),
        chamada("calcular_sinal"),
        texto("ok"),
    ])
    resp = recebidos[1]["contents"][-1]["parts"][0]["functionResponse"]["response"]["resultado"]
    assert "desconhecida" in resp["erro"]
    assert r["sinal"] == "verde"


def test_limite_de_iteracoes(monkeypatch):
    monkeypatch.setattr(main.config, "max_iteracoes_agente", 3)
    respostas = [chamada("buscar_dados_publicos", cnpj=DOC)] * 10
    r, recebidos, _ = rodar(monkeypatch, respostas)
    assert len(recebidos) == 3
    assert r["sinal"] == "verde"  # plano fixo completou
    assert r["explicacao"]["ok"] is False


def test_modelo_fora_do_ar_cai_no_plano_fixo(monkeypatch):
    monkeypatch.setattr(llm, "_transport", httpx.MockTransport(lambda req: httpx.Response(503)))
    s = Sessao(id="t")
    r = asyncio.run(agente.consultar_sinal(s, DOC, 3000, 3, set(), None))
    assert r["sinal"] == "verde"
    assert r["explicacao"]["ok"] is False and "503" in r["explicacao"]["erro"]


def test_limite_de_chamadas_por_sessao(monkeypatch):
    monkeypatch.setattr(main.config, "max_chamadas_llm_sessao", 1)
    r, recebidos, s = rodar(monkeypatch, [chamada("buscar_dados_publicos", cnpj=DOC)] * 5)
    assert len(recebidos) == 1 and s.chamadas_llm == 1
    assert r["sinal"] == "verde"
