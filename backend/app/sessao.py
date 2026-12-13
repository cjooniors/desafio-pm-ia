"""Estado em memória, isolado por sessão (cookie). Protótipo: não há banco de dados.

Cada visitante recebe uma cópia da carteira de demonstração. O estado some quando o
servidor reinicia; isso é uma limitação conhecida e documentada no README.
"""
from __future__ import annotations

import copy
import secrets
import threading
from collections import OrderedDict
from dataclasses import dataclass, field

from .config import config
from .seed import CLIENTES_DEMO
from .util import agora


@dataclass
class Sessao:
    id: str
    clientes: dict[str, dict] = field(default_factory=dict)
    ultima_varredura: dict | None = None
    consultas: "OrderedDict[str, dict]" = field(default_factory=OrderedDict)
    rascunhos: dict[str, dict] = field(default_factory=dict)
    importacoes: dict[str, dict] = field(default_factory=dict)
    vendas: dict[str, dict] = field(default_factory=dict)
    historico: list[dict] = field(default_factory=list)
    cota_usadas: int = 12  # a demo começa com 12 de 50 consultas usadas no mês
    atualizacoes_hoje: int = 0
    chamadas_llm: int = 0
    explicacoes: dict[str, dict] = field(default_factory=dict)
    seq: int = 0

    def novo_id(self, prefixo: str) -> str:
        self.seq += 1
        return f"{prefixo}_{self.seq:04d}"

    def registrar(self, texto: str, tipo: str, **extra) -> dict:
        """tipo: 'registro' (gravado na base do protótipo) ou 'simulado' (nada saiu do protótipo)."""
        item = {"id": self.novo_id("h"), "quando": agora().strftime("%d/%m/%Y %H:%M"), "texto": texto, "tipo": tipo, **extra}
        self.historico.insert(0, item)
        return item

    def guardar_consulta(self, c: dict) -> None:
        self.consultas[c["consulta_id"]] = c
        while len(self.consultas) > 20:
            self.consultas.popitem(last=False)

    def pode_usar_llm(self) -> bool:
        return self.chamadas_llm < config.max_chamadas_llm_sessao


def _nova(sid: str) -> Sessao:
    s = Sessao(id=sid, clientes={c["id"]: copy.deepcopy(c) for c in CLIENTES_DEMO})
    s.historico = [
        {"id": "h_seed2", "quando": "10/12/2026 18:20", "texto": "Resumo semanal enviado por e-mail para você", "tipo": "simulado"},
        {"id": "h_seed1", "quando": "09/12/2026 14:05", "texto": "Importação de 12 clientes confirmada por você", "tipo": "registro"},
    ]
    return s


_SESSOES: "OrderedDict[str, Sessao]" = OrderedDict()
_LOCK = threading.Lock()


def obter(sid: str | None) -> tuple[Sessao, bool]:
    """Devolve (sessão, criada_agora). Mantém no máximo `max_sessoes` (descarta a mais antiga)."""
    with _LOCK:
        if sid and sid in _SESSOES:
            _SESSOES.move_to_end(sid)
            return _SESSOES[sid], False
        novo = secrets.token_urlsafe(18)
        s = _nova(novo)
        _SESSOES[novo] = s
        while len(_SESSOES) > config.max_sessoes:
            _SESSOES.popitem(last=False)
        return s, True


def reiniciar(sid: str) -> Sessao:
    with _LOCK:
        s = _nova(sid)
        _SESSOES[sid] = s
        return s
