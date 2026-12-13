"""Provedor de crédito SIMULADO (substitui score, negativação e protesto da Serasa).

As APIs de crédito da Serasa são pagas e não estão disponíveis ao projeto. Este módulo
tem a mesma interface que um cliente da API real teria: trocar por ela é substituir o módulo.

Regras de honestidade:
- Documentos da base sintética (todos FICTÍCIOS, padrão 00.000.1NN/0001-00 e 000.000.00N-NN)
  têm um perfil de crédito inventado para a demonstração.
- Qualquer outro documento (por exemplo, o CNPJ real de uma empresa) recebe um PERFIL NEUTRO,
  sem negativação nem protesto: nunca atribuímos uma restrição inventada a uma empresa real.
"""
from __future__ import annotations

import asyncio

from ..util import agora_iso, digitos

# score: 0 a 1000 · negativacao: bool · protestos: quantidade · protesto_dias: há quantos dias foi o último
# score_caiu: caiu de faixa no último mês · atrasos_12m: atrasos acima de 30 dias nos últimos 12 meses
BASE_SINTETICA: dict[str, dict] = {
    "00000101000100": {"score": 380, "negativacao": False, "protestos": 1, "protesto_dias": 5, "score_caiu": True, "atrasos_12m": 0},
    "00000102000100": {"score": 310, "negativacao": True, "protestos": 0, "score_caiu": True, "atrasos_12m": 0},
    "00000110000100": {"score": 280, "negativacao": True, "protestos": 1, "protesto_dias": 40, "score_caiu": False, "atrasos_12m": 0},
    "00000103000100": {"score": 540, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 1},
    "00000105000100": {"score": 600, "negativacao": False, "protestos": 0, "score_caiu": True, "atrasos_12m": 0},
    "00000108000100": {"score": 580, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 1},
    "00000106000100": {"score": 860, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0},
    "00000104000100": {"score": 820, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0},
    "00000109000100": {"score": 790, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0},
    "00000112000100": {"score": 770, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0},
    "00000107000100": {"score": 750, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0},
    "00000111000100": {"score": 880, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0},
    # CPFs fictícios
    "00000000191": {"score": 780, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0},
    "00000000272": {"score": 620, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 1},
}

PERFIL_NEUTRO = {"score": 650, "negativacao": False, "protestos": 0, "score_caiu": False, "atrasos_12m": 0}


def na_base_sintetica(doc: str) -> bool:
    return digitos(doc) in BASE_SINTETICA


async def consultar(doc: str, falhar: bool = False) -> dict:
    """Mesmo formato que a API real devolveria (simplificado). `falhar` serve à demo de erro de API."""
    await asyncio.sleep(0.15)  # latência de rede simulada
    if falhar:
        return {"ok": False, "fonte": "Provedor de crédito simulado", "consultado_em": agora_iso(),
                "erro": "Não respondeu depois de 2 tentativas (falha simulada para a demonstração)"}
    d = digitos(doc)
    if d in BASE_SINTETICA:
        return {"ok": True, "fonte": "Provedor de crédito simulado", "consultado_em": agora_iso(),
                "base": "sintetica", "dados": dict(BASE_SINTETICA[d])}
    return {"ok": True, "fonte": "Provedor de crédito simulado", "consultado_em": agora_iso(), "base": "neutra",
            "dados": dict(PERFIL_NEUTRO),
            "nota": "Documento fora da base sintética: perfil neutro, sem restrições inventadas."}
