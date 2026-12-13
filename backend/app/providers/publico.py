"""Provedores de DADOS PÚBLICOS REAIS (APIs gratuitas).

- Cadastro do CNPJ: BrasilAPI (principal) e CNPJá API pública (reserva).
- Sanções: Portal da Transparência, cadastros CEIS e CNEP (exige chave gratuita; sem chave, o passo é pulado).
- Taxa de inadimplência: Banco Central, SGS séries 21083 (PJ) e 21084 (PF).

Minimização de dados (LGPD): guardamos só o necessário para o risco. Nome de sócios,
telefones, e-mails e endereço completo que essas APIs devolvem são descartados aqui.
"""
from __future__ import annotations

import time
from datetime import date

import httpx

from ..config import config
from ..util import agora_iso, digitos, hoje

UA = {"User-Agent": "prototipo-desafio-pme/0.1 (uso educacional)"}
_CACHE: dict[str, tuple[float, dict]] = {}
TTL_S = 24 * 3600


def _cache_get(chave: str) -> dict | None:
    item = _CACHE.get(chave)
    if item and time.time() - item[0] < TTL_S:
        return item[1]
    return None


def _cache_set(chave: str, valor: dict) -> dict:
    _CACHE[chave] = (time.time(), valor)
    return valor


def _idade_anos(abertura: str | None) -> float | None:
    if not abertura:
        return None
    try:
        d = date.fromisoformat(abertura[:10])
    except ValueError:
        return None
    return round((hoje() - d).days / 365.25, 2)


async def _get_json(url: str, headers: dict | None = None) -> tuple[int, object]:
    async with httpx.AsyncClient(timeout=config.http_timeout_s, headers=UA) as cli:
        r = await cli.get(url, headers=headers or {})
        try:
            corpo = r.json()
        except ValueError:
            corpo = None
        return r.status_code, corpo


async def cadastro_cnpj(cnpj: str) -> dict:
    """Situação cadastral, data de abertura e atividade de um CNPJ."""
    d = digitos(cnpj)
    if (c := _cache_get(f"cnpj:{d}")) is not None:
        return {**c, "cache": True}
    erros = []
    # 1) BrasilAPI
    try:
        status, j = await _get_json(f"https://brasilapi.com.br/api/cnpj/v1/{d}")
        if status == 200 and isinstance(j, dict):
            dados = {
                "razao_social": j.get("razao_social"),
                "situacao": (j.get("descricao_situacao_cadastral") or "").upper(),
                "abertura": j.get("data_inicio_atividade"),
                "cnae": j.get("cnae_fiscal"),
                "cnae_descricao": j.get("cnae_fiscal_descricao"),
                "porte": j.get("porte"),
                "uf": j.get("uf"),
                "municipio": j.get("municipio"),
            }
            dados["idade_anos"] = _idade_anos(dados["abertura"])
            return _cache_set(f"cnpj:{d}", {"ok": True, "fonte": "BrasilAPI", "consultado_em": agora_iso(), "dados": dados})
        if status in (400, 404):
            return {"ok": False, "fonte": "BrasilAPI", "consultado_em": agora_iso(), "nao_encontrado": True,
                    "erro": "CNPJ não encontrado na base pública"}
        erros.append(f"BrasilAPI HTTP {status}")
    except httpx.HTTPError as e:
        erros.append(f"BrasilAPI {type(e).__name__}")
    # 2) CNPJá (reserva)
    try:
        status, j = await _get_json(f"https://open.cnpja.com/office/{d}")
        if status == 200 and isinstance(j, dict):
            dados = {
                "razao_social": (j.get("company") or {}).get("name"),
                "situacao": ((j.get("status") or {}).get("text") or "").upper(),
                "abertura": j.get("founded"),
                "cnae": (j.get("mainActivity") or {}).get("id"),
                "cnae_descricao": (j.get("mainActivity") or {}).get("text"),
                "porte": ((j.get("company") or {}).get("size") or {}).get("text"),
                "uf": (j.get("address") or {}).get("state"),
                "municipio": (j.get("address") or {}).get("city"),
            }
            dados["idade_anos"] = _idade_anos(dados["abertura"])
            return _cache_set(f"cnpj:{d}", {"ok": True, "fonte": "CNPJá", "consultado_em": agora_iso(), "dados": dados})
        if status in (400, 404):
            return {"ok": False, "fonte": "CNPJá", "consultado_em": agora_iso(), "nao_encontrado": True,
                    "erro": "CNPJ não encontrado na base pública"}
        erros.append(f"CNPJá HTTP {status}")
    except httpx.HTTPError as e:
        erros.append(f"CNPJá {type(e).__name__}")
    return {"ok": False, "fonte": "BrasilAPI/CNPJá", "consultado_em": agora_iso(), "erro": "; ".join(erros)}


async def sancoes(cnpj: str) -> dict:
    """Procura o CNPJ nos cadastros CEIS e CNEP do Portal da Transparência."""
    if not config.transparencia_api_key:
        return {"ok": False, "pulado": True, "fonte": "Portal da Transparência",
                "erro": "Chave TRANSPARENCIA_API_KEY não configurada; consulta de sanções não feita"}
    d = digitos(cnpj)
    if (c := _cache_get(f"sanc:{d}")) is not None:
        return {**c, "cache": True}
    base = "https://api.portaldatransparencia.gov.br/api-de-dados"
    h = {"chave-api-dados": config.transparencia_api_key}
    try:
        res = {}
        for cad in ("ceis", "cnep"):
            status, j = await _get_json(f"{base}/{cad}?codigoSancionado={d}&pagina=1", h)
            if status != 200 or not isinstance(j, list):
                return {"ok": False, "fonte": "Portal da Transparência", "consultado_em": agora_iso(),
                        "erro": f"{cad.upper()} HTTP {status}"}
            res[cad] = len(j)
        return _cache_set(f"sanc:{d}", {"ok": True, "fonte": "Portal da Transparência", "consultado_em": agora_iso(), **res})
    except httpx.HTTPError as e:
        return {"ok": False, "fonte": "Portal da Transparência", "consultado_em": agora_iso(), "erro": type(e).__name__}


SERIES_BC = {"CNPJ": 21083, "CPF": 21084}
# Usado só se o Banco Central não responder; fica marcado como "valor de reserva" na resposta.
TAXA_RESERVA = {"CNPJ": 3.3, "CPF": 6.1}


async def taxa_inadimplencia(tipo: str) -> dict:
    """Taxa de inadimplência do crédito (% da carteira com atraso > 90 dias), PJ ou PF, último mês."""
    serie = SERIES_BC[tipo]
    if (c := _cache_get(f"bc:{serie}")) is not None:
        return c
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{serie}/dados/ultimos/1?formato=json"
    try:
        status, j = await _get_json(url)
        if status == 200 and isinstance(j, list) and j:
            ref = j[-1]["data"][3:]  # "01/10/2026" -> "10/2026"
            return _cache_set(f"bc:{serie}", {"ok": True, "fonte": "Banco Central (SGS)", "serie": serie,
                                              "taxa": float(j[-1]["valor"]), "referencia": ref, "consultado_em": agora_iso()})
        erro = f"HTTP {status}"
    except (httpx.HTTPError, KeyError, ValueError) as e:
        erro = type(e).__name__
    return {"ok": False, "fonte": "Banco Central (SGS)", "serie": serie, "taxa": TAXA_RESERVA[tipo],
            "referencia": "valor de reserva", "erro": erro, "consultado_em": agora_iso()}
