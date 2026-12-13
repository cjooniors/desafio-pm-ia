"""Saídas de texto do modelo de linguagem (não são tools: não buscam dados nem agem).

- responder_pergunta: perguntas sobre UM resultado, com guardrail no servidor antes da IA.
- mapear_colunas: propõe o campo de cada coluna da planilha (o usuário confirma depois).
- redigir_email: rascunho de lembrete ou resumo; o envio é sempre SIMULADO.
Cada função tem um caminho sem IA, usado quando a chave não está configurada ou a IA falha.
"""
from __future__ import annotations

import json
import re
import unicodedata

from . import llm
from .agente import SYSTEM_PERGUNTA, explicacao_automatica
from .sessao import Sessao
from .util import brl, data_br

CAMPOS = [
    {"id": "nome", "rotulo": "Nome do cliente"},
    {"id": "documento", "rotulo": "CNPJ ou CPF"},
    {"id": "valor_aberto", "rotulo": "Valor em aberto (R$)"},
    {"id": "proximo_vencimento", "rotulo": "Próximo vencimento"},
    {"id": "limite_atual", "rotulo": "Limite atual (R$)"},
    {"id": "atraso_medio_dias", "rotulo": "Atraso médio com você (dias)"},
    {"id": "ignorar", "rotulo": "Não importar esta coluna"},
]
IDS_CAMPOS = {c["id"] for c in CAMPOS}


def sem_acento(s: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn").lower()


# ------------------------------------------------------------------ perguntas
PROIBIDO = re.compile(r"\b(cpf|telefone|celular|endereco|socio|socios|e-?mail|rg|senha|processo|advogad|juridic|outra pessoa|outro cliente)\b")
NO_ESCOPO = re.compile(r"(por ?que|motivo|sinal|risco|limite|parcela|fazer|melhor|reduz|aument|explica|score|negativ|protesto|atraso|confian|dado|simulad|fonte)")


def pergunta_fora_do_escopo(q: str) -> bool:
    t = sem_acento(q)
    if len(re.sub(r"\D", "", q)) >= 11:  # parece um documento: não consultamos terceiros por aqui
        return True
    return bool(PROIBIDO.search(t)) or not NO_ESCOPO.search(t)


async def responder_pergunta(sessao: Sessao, pergunta: str, contexto: dict) -> dict:
    if pergunta_fora_do_escopo(pergunta):
        return {"fora_do_escopo": True, "resposta": None, "gerado_por": "regra"}
    if llm.disponivel() and sessao.pode_usar_llm():
        sessao.chamadas_llm += 1
        prompt = "Contexto: " + json.dumps(contexto, ensure_ascii=False) + "\nPergunta: " + pergunta
        try:
            txt = await llm.gerar_texto(prompt, system=SYSTEM_PERGUNTA)
            if "FORA_DO_ESCOPO" in txt:
                return {"fora_do_escopo": True, "resposta": None, "gerado_por": "llm"}
            return {"fora_do_escopo": False, "resposta": txt, "gerado_por": "llm"}
        except llm.ErroLLM as e:
            return {"fora_do_escopo": False, "resposta": None, "gerado_por": "llm", "erro": str(e)}
    base = explicacao_automatica(contexto["sinal"], contexto["motivos"])
    if re.search(r"melhor|reduz|ajuda", sem_acento(pergunta)):
        base += " O que mais ajuda: pagar em dia e resolver as pendências citadas nos motivos."
    return {"fora_do_escopo": False, "resposta": base, "gerado_por": "automatico"}


# ------------------------------------------------------------------ mapeamento de colunas
SYSTEM_MAPEAR = """Você mapeia colunas de uma planilha de contas a receber de uma pequena empresa para campos de um sistema.
Campos possíveis: nome, documento (CNPJ ou CPF), valor_aberto, proximo_vencimento, limite_atual, atraso_medio_dias, ignorar.
Use cada campo no máximo uma vez (exceto ignorar). Responda SOMENTE JSON no formato:
{"mapeamento":[{"coluna":"<nome exato>","campo":"<campo>","confianca":"alta|media|baixa"}]}"""

PISTAS = {
    "nome": ["razao", "nome", "cliente", "empresa", "fantasia"],
    "documento": ["cnpj", "cpf", "documento", "doc"],
    "valor_aberto": ["aberto", "saldo", "valor", "vlr", "receber", "devido"],
    "proximo_vencimento": ["venc", "vencimento", "data"],
    "limite_atual": ["limite", "lim", "credito"],
    "atraso_medio_dias": ["atraso", "dias"],
}


def mapear_heuristico(colunas: list[str]) -> list[dict]:
    usados, out = set(), []
    for col in colunas:
        t = sem_acento(col)
        campo, conf = "ignorar", "baixa"
        for cid, pistas in PISTAS.items():
            if cid in usados:
                continue
            hits = [p for p in pistas if p in t]
            if hits:
                campo, conf = cid, "media" if len(hits) == 1 else "alta"
                break
        if campo != "ignorar":
            usados.add(campo)
        out.append({"coluna": col, "campo": campo, "confianca": conf})
    return out


async def mapear_colunas(sessao: Sessao, colunas: list[str], exemplos: dict[str, str]) -> dict:
    if llm.disponivel() and sessao.pode_usar_llm():
        sessao.chamadas_llm += 1
        prompt = json.dumps({"colunas": [{"coluna": c, "exemplo": exemplos.get(c, "")} for c in colunas]}, ensure_ascii=False)
        try:
            j = await llm.gerar_json(prompt, system=SYSTEM_MAPEAR)
            m = {x["coluna"]: x for x in j.get("mapeamento", []) if isinstance(x, dict) and x.get("coluna") in colunas}
            res, usados = [], set()
            for col in colunas:  # valida a saída: campo conhecido, sem repetição
                x = m.get(col, {})
                campo = x.get("campo") if x.get("campo") in IDS_CAMPOS else "ignorar"
                if campo != "ignorar" and campo in usados:
                    campo = "ignorar"
                usados.add(campo)
                conf = x.get("confianca") if x.get("confianca") in {"alta", "media", "baixa"} else "baixa"
                res.append({"coluna": col, "campo": campo, "confianca": conf})
            return {"mapeamento": res, "gerado_por": "llm", "ok": True}
        except llm.ErroLLM as e:
            return {"mapeamento": [{"coluna": c, "campo": "", "confianca": None} for c in colunas],
                    "gerado_por": "llm", "ok": False, "erro": str(e)}
    return {"mapeamento": mapear_heuristico(colunas), "gerado_por": "automatico", "ok": True}


# ------------------------------------------------------------------ e-mails (sempre simulados)
SYSTEM_EMAIL = """Você escreve e-mails curtos de uma pequena empresa, em português do Brasil.
Lembrete de cobrança: tom gentil e respeitoso, sem ameaça, sem urgência falsa, sem expor a dívida a terceiros, e diga que,
se já pagou, pode desconsiderar. Resumo semanal: direto, liste os clientes em risco e o motivo principal.
Responda SOMENTE JSON: {"assunto":"...","corpo":"..."}"""


def _slug(nome: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", sem_acento(nome)).strip("-")


async def redigir_email(sessao: Sessao, empresa: str, cliente: dict | None) -> dict:
    if cliente:
        para = f"financeiro@{_slug(cliente['nome'])}.exemplo"
        dados = {"tipo": "lembrete", "empresa_remetente": empresa, "cliente": cliente["nome"],
                 "valor": brl(cliente["valor_aberto"]), "vencimento": data_br(cliente["proximo_vencimento"])}
        padrao = {"assunto": f"Lembrete: boleto de {dados['valor']} vence em {dados['vencimento']}",
                  "corpo": f"Olá, equipe {cliente['nome']}.\n\nPassando para lembrar que o boleto de {dados['valor']} "
                           f"vence em {dados['vencimento']}. Se já pagou, pode desconsiderar.\n\n"
                           f"Qualquer dúvida, é só responder este e-mail.\n\n{empresa}"}
    else:
        riscos = [c for c in sessao.clientes.values() if c.get("faixa") == "risco"]
        para = "ricardo@limpafacil.exemplo"
        dados = {"tipo": "resumo_semanal", "destinatario": "Ricardo",
                 "clientes_em_risco": [{"nome": c["nome"], "valor": brl(c["valor_aberto"]),
                                        "motivo": (c.get("analise", {}).get("motivos") or [{"texto": "-"}])[0]["texto"]}
                                       for c in riscos]}
        total = sum(c["valor_aberto"] for c in riscos)
        linhas = "\n".join(f"- {x['nome']}: {x['motivo']}" for x in dados["clientes_em_risco"])
        padrao = {"assunto": f"Resumo semanal do Radar: {len(riscos)} clientes em risco",
                  "corpo": f"Olá, Ricardo.\n\nEsta semana, {len(riscos)} clientes estão na faixa risco, somando "
                           f"{brl(total)} a receber:\n\n{linhas}\n\nAbra o Radar para ver os detalhes e as ações sugeridas."}
    if llm.disponivel() and sessao.pode_usar_llm():
        sessao.chamadas_llm += 1
        try:
            j = await llm.gerar_json(json.dumps(dados, ensure_ascii=False), system=SYSTEM_EMAIL)
            if isinstance(j.get("assunto"), str) and isinstance(j.get("corpo"), str):
                return {"para": para, "assunto": j["assunto"][:150], "corpo": j["corpo"][:3000], "gerado_por": "llm"}
        except llm.ErroLLM:
            pass
    return {"para": para, **padrao, "gerado_por": "automatico"}
