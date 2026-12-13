"""Fixtures comuns. Nenhum teste usa rede: as fontes públicas e o Gemini são substituídos."""
import json

import pytest
from fastapi.testclient import TestClient

from app import llm, main
from app.providers import publico
from app.util import agora_iso


@pytest.fixture(autouse=True)
def sem_rede(monkeypatch):
    async def cadastro(cnpj):
        return {"ok": True, "fonte": "BrasilAPI", "consultado_em": agora_iso(),
                "dados": {"razao_social": "EMPRESA PUBLICA TESTE SA", "situacao": "ATIVA", "idade_anos": 30.0,
                          "abertura": "1996-01-01", "cnae": "4711302", "cnae_descricao": "Comércio varejista", "uf": "SP"}}

    async def sancoes(cnpj):
        return {"ok": False, "pulado": True, "fonte": "Portal da Transparência", "erro": "sem chave"}

    async def taxa(tipo):
        return {"ok": True, "fonte": "Banco Central (SGS)", "serie": 21083 if tipo == "CNPJ" else 21084,
                "taxa": 3.32 if tipo == "CNPJ" else 6.13, "referencia": "10/2026", "consultado_em": agora_iso()}

    monkeypatch.setattr(publico, "cadastro_cnpj", cadastro)
    monkeypatch.setattr(publico, "sancoes", sancoes)
    monkeypatch.setattr(publico, "taxa_inadimplencia", taxa)
    monkeypatch.setattr(llm, "_transport", None)
    monkeypatch.setattr(main.config, "gemini_api_key", "")


@pytest.fixture
def client():
    with TestClient(main.app) as c:
        yield c


def eventos_sse(texto: str) -> list[dict]:
    """Converte o corpo de um stream SSE em lista de eventos."""
    evs = []
    for bloco in texto.strip().split("\n\n"):
        for linha in bloco.splitlines():
            if linha.startswith("data: "):
                evs.append(json.loads(linha[6:]))
    return evs


def gemini_falso(respostas: list[dict], recebidos: list[dict]):
    """MockTransport que devolve, em ordem, os `content` dados e guarda os pedidos recebidos."""
    import httpx

    fila = list(respostas)

    def handler(request: httpx.Request) -> httpx.Response:
        recebidos.append(json.loads(request.content))
        assert request.headers.get("x-goog-api-key") is not None
        content = fila.pop(0) if fila else {"role": "model", "parts": [{"text": "fim"}]}
        return httpx.Response(200, json={"candidates": [{"content": content}]})

    return httpx.MockTransport(handler)
