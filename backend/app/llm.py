"""Cliente mínimo do modelo de linguagem (Gemini API via REST, sem SDK).

Usado para: orquestrar as tools do agente (function calling), explicar motivos,
mapear colunas de planilha (JSON), responder perguntas e redigir e-mails.
Nunca decide o sinal nem o limite: isso é do modelo de risco (`risco.py`).

Sem GEMINI_API_KEY, `disponivel()` é falso e o app usa caminhos determinísticos,
rotulados na interface como "texto automático, sem IA".
"""
from __future__ import annotations

import json

import httpx

from .config import config

URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"

# Permite injetar um transporte falso nos testes (httpx.MockTransport).
_transport: httpx.AsyncBaseTransport | None = None


class ErroLLM(Exception):
    """Falha do modelo de linguagem (rede, cota, resposta inválida)."""


def disponivel() -> bool:
    return config.llm_ativo or _transport is not None


def nome_modelo() -> str:
    return config.gemini_model if disponivel() else "nenhum (GEMINI_API_KEY não configurada)"


async def gerar(
    contents: list[dict],
    *,
    system: str,
    tools: list[dict] | None = None,
    json_saida: bool = False,
    temperatura: float = 0.2,
) -> dict:
    """Uma chamada generateContent. Devolve o `content` do primeiro candidato (role=model)."""
    if not disponivel():
        raise ErroLLM("modelo de linguagem não configurado")
    corpo: dict = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {"temperature": temperatura, "maxOutputTokens": 1024},
    }
    if tools:
        corpo["tools"] = [{"functionDeclarations": tools}]
        corpo["toolConfig"] = {"functionCallingConfig": {"mode": "AUTO"}}
    if json_saida:
        corpo["generationConfig"]["responseMimeType"] = "application/json"
    try:
        async with httpx.AsyncClient(timeout=30, transport=_transport) as cli:
            r = await cli.post(
                URL.format(modelo=config.gemini_model),
                headers={"x-goog-api-key": config.gemini_api_key, "Content-Type": "application/json"},
                json=corpo,
            )
    except httpx.HTTPError as e:
        raise ErroLLM(f"rede: {type(e).__name__}") from e
    if r.status_code != 200:
        raise ErroLLM(f"HTTP {r.status_code}")
    try:
        content = r.json()["candidates"][0]["content"]
    except (ValueError, KeyError, IndexError) as e:
        raise ErroLLM("resposta sem candidato") from e
    content.setdefault("role", "model")
    content.setdefault("parts", [])
    return content


def texto_de(content: dict) -> str:
    return "".join(p.get("text", "") for p in content.get("parts", []) if not p.get("thought")).strip()


def chamadas_de(content: dict) -> list[dict]:
    return [p["functionCall"] for p in content.get("parts", []) if "functionCall" in p]


async def gerar_json(prompt: str, *, system: str) -> dict:
    content = await gerar([{"role": "user", "parts": [{"text": prompt}]}], system=system, json_saida=True)
    txt = texto_de(content)
    try:
        return json.loads(txt)
    except ValueError as e:
        raise ErroLLM("JSON inválido do modelo") from e


async def gerar_texto(prompt: str, *, system: str) -> str:
    content = await gerar([{"role": "user", "parts": [{"text": prompt}]}], system=system, temperatura=0.3)
    txt = texto_de(content)
    if not txt:
        raise ErroLLM("resposta vazia")
    return txt
