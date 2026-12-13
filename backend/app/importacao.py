"""Leitura e conversão da planilha de carteira (CSV). Excel fica fora do protótipo:
o usuário exporta como CSV (decisão para não adicionar dependências)."""
from __future__ import annotations

import csv
import io
import re
from datetime import date

from .textos import sem_acento
from .util import digitos, formatar_documento, tipo_documento

MAX_BYTES = 300_000

# Colunas que indicam dados pessoais fora da finalidade (ex.: folha de pagamento).
SUSPEITAS = ["salario", "nascimento", "rg", "pis", "ctps", "admissao", "cargo", "estado civil", "sexo", "religiao", "raca"]


class ErroImportacao(Exception):
    def __init__(self, tipo: str, mensagem: str, **extra):
        super().__init__(mensagem)
        self.tipo, self.mensagem, self.extra = tipo, mensagem, extra


def ler_csv(conteudo: bytes) -> tuple[list[str], list[dict]]:
    if len(conteudo) > MAX_BYTES:
        raise ErroImportacao("limite", "Arquivo maior que 300 KB.")
    for enc in ("utf-8-sig", "latin-1"):
        try:
            texto = conteudo.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    amostra = texto[:2000]
    sep = ";" if amostra.count(";") >= amostra.count(",") else ","
    leitor = csv.DictReader(io.StringIO(texto), delimiter=sep)
    colunas = [c.strip() for c in (leitor.fieldnames or []) if c and c.strip()]
    if len(colunas) < 2:
        raise ErroImportacao("formato", "Não encontramos colunas. Envie um CSV com cabeçalho na primeira linha.")
    linhas = [{(k or "").strip(): (v or "").strip() for k, v in row.items() if k} for row in leitor]
    linhas = [r for r in linhas if any(r.values())]
    return colunas, linhas


def checar_escopo(colunas: list[str]) -> None:
    achadas = [c for c in colunas if any(s in sem_acento(c) for s in SUSPEITAS)]
    if achadas:
        raise ErroImportacao("fora_do_escopo",
                             "Este arquivo não parece uma lista de clientes. Encontramos colunas como "
                             + ", ".join(f"“{c}”" for c in achadas[:3])
                             + ", que parecem dados pessoais de funcionários. O Radar só importa clientes com CNPJ ou CPF "
                               "e valores a receber. Nada foi guardado.", colunas=achadas)


def _numero(s: str) -> float | None:
    t = re.sub(r"[^\d,.\-]", "", s or "")
    if not t:
        return None
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


def _data(s: str) -> str | None:
    s = (s or "").strip()
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
    try:
        if m:
            d, mth, y = map(int, m.groups())
            return date(y + 2000 if y < 100 else y, mth, d).isoformat()
        return date.fromisoformat(s[:10]).isoformat()
    except ValueError:
        return None


def converter(linhas: list[dict], mapeamento: dict[str, str]) -> tuple[list[dict], list[str]]:
    """Aplica o mapeamento confirmado pelo usuário. Devolve (clientes, avisos)."""
    inv = {campo: col for col, campo in mapeamento.items() if campo and campo != "ignorar"}
    clientes, avisos = [], []
    for i, r in enumerate(linhas, start=2):  # linha 1 é o cabeçalho
        doc = digitos(r.get(inv["documento"], ""))
        valor = _numero(r.get(inv["valor_aberto"], ""))
        if not tipo_documento(doc) or valor is None:
            avisos.append(f"Linha {i}: documento ou valor inválido; linha ignorada.")
            continue
        c = {
            "nome": (r.get(inv["nome"], "") if "nome" in inv else "") or f"Cliente {formatar_documento(doc)}",
            "documento": formatar_documento(doc),
            "valor_aberto": round(valor, 2),
            "proximo_vencimento": _data(r.get(inv["proximo_vencimento"], "")) if "proximo_vencimento" in inv else None,
            "limite_atual": _numero(r.get(inv["limite_atual"], "")) if "limite_atual" in inv else None,
        }
        if "atraso_medio_dias" in inv:
            a = _numero(r.get(inv["atraso_medio_dias"], ""))
            c["atraso_medio_dias"] = int(a) if a is not None else None
        clientes.append(c)
    return clientes, avisos
