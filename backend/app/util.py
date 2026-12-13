"""Utilitários: documentos (CPF/CNPJ), máscaras, datas e dinheiro."""
from datetime import date, datetime, timedelta, timezone
import re

FUSO = timezone(timedelta(hours=-3))  # horário de Brasília (sem horário de verão)


def agora() -> datetime:
    return datetime.now(FUSO)


def agora_iso() -> str:
    return agora().isoformat(timespec="seconds")


def hoje() -> date:
    return agora().date()


def digitos(s: str | None) -> str:
    return re.sub(r"\D", "", s or "")


def tipo_documento(doc: str) -> str | None:
    n = len(digitos(doc))
    return "CPF" if n == 11 else "CNPJ" if n == 14 else None


def formatar_documento(doc: str) -> str:
    d = digitos(doc)
    if len(d) == 14:
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"
    if len(d) == 11:
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"
    return doc


def mascarar_documento(doc: str) -> str:
    """Usado no trace e em logs: nunca mostra o documento inteiro."""
    d = digitos(doc)
    if len(d) == 14:
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/****-**"
    if len(d) == 11:
        return f"***.{d[3:6]}.***-**"
    return "****"


def cnpj_valido(doc: str) -> bool:
    d = digitos(doc)
    if len(d) != 14 or d == d[0] * 14:
        return False

    def dv(base: str, pesos: list[int]) -> str:
        r = sum(int(a) * b for a, b in zip(base, pesos)) % 11
        return "0" if r < 2 else str(11 - r)

    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    d1 = dv(d[:12], p1)
    d2 = dv(d[:12] + d1, [6] + p1)
    return d[12:] == d1 + d2


def brl(v: float) -> str:
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def data_br(d: date | str | None) -> str:
    if d is None:
        return ""
    if isinstance(d, str):
        d = date.fromisoformat(d[:10])
    return d.strftime("%d/%m/%Y")
