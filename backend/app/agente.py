"""Agente do Sinal Verde e do Radar.

Contrato de ações (CLAUDE.md, seção 4.1): TODAS as tools do agente são de LEITURA.
Gravar venda, importar carteira e enviar e-mail NÃO são tools: são endpoints chamados
pela interface depois da confirmação humana (ver `main.py`).

| Tool                     | Classificação | Fonte                                              |
|--------------------------|---------------|----------------------------------------------------|
| buscar_dados_publicos    | leitura       | BrasilAPI/CNPJá + Portal da Transparência (reais)  |
| buscar_credito_simulado  | leitura       | Provedor de crédito simulado                       |
| calcular_sinal           | leitura       | Modelo de risco + taxa do Banco Central (real)     |

Loop: o modelo de linguagem recebe o pedido, decide quais tools chamar (function calling),
observa os resultados e escreve a explicação final. Parada: resposta sem chamada de tool,
ou `max_iteracoes_agente`. Guardrails no servidor: só o documento da venda pode ser
consultado; sem dado de crédito não há sinal; o sinal e o limite vêm só de `calcular_sinal`.
"""
from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass, field
from typing import Awaitable, Callable

from . import llm, risco
from .config import config
from .providers import credito_sim, publico
from .seed import NOMES_CPF_DEMO
from .sessao import Sessao
from .util import agora, brl, digitos, formatar_documento, mascarar_documento, tipo_documento

Emit = Callable[[dict], Awaitable[None]]

ORIGEM_NOME = {"publico": "Dado público", "simulado": "Dado simulado", "planilha": "Sua planilha"}

TOOLS = [
    {
        "name": "buscar_dados_publicos",
        "description": "Consulta dados públicos REAIS de um CNPJ: situação cadastral, data de abertura e "
                       "atividade (Receita Federal via BrasilAPI/CNPJá) e sanções do governo (CEIS/CNEP). "
                       "Só funciona para CNPJ. Não use para CPF.",
        "parameters": {"type": "object", "properties": {"cnpj": {"type": "string", "description": "CNPJ da venda, só números"}},
                       "required": ["cnpj"]},
    },
    {
        "name": "buscar_credito_simulado",
        "description": "Consulta score, negativação, protestos e atrasos no mercado. ATENÇÃO: este provedor é "
                       "SIMULADO no protótipo. Necessário para calcular o sinal. Funciona para CPF e CNPJ.",
        "parameters": {"type": "object", "properties": {"documento": {"type": "string", "description": "CPF ou CNPJ da venda, só números"}},
                       "required": ["documento"]},
    },
    {
        "name": "calcular_sinal",
        "description": "Roda o modelo de risco com os dados já consultados e devolve sinal (verde/amarelo/vermelho), "
                       "limite sugerido, parcelas máximas, chance de atraso e motivos. Chame depois de buscar os dados. "
                       "Você não pode alterar o resultado.",
        "parameters": {"type": "object", "properties": {}},
    },
]

SYSTEM_AGENTE = """Você é o agente do Sinal Verde, que ajuda o dono de uma pequena empresa a decidir uma venda a prazo.
Use as ferramentas para reunir os dados e calcular o sinal. Regras:
1. Para CNPJ, chame buscar_dados_publicos e buscar_credito_simulado. Para CPF, NÃO chame buscar_dados_publicos: não há fonte pública gratuita de crédito de pessoa física.
2. Depois chame calcular_sinal. Se o crédito não responder, tente buscar_credito_simulado mais uma vez; se falhar de novo, não calcule e explique que não há sinal agora.
3. Consulte apenas o documento desta venda. Nunca outro.
4. Você NÃO decide o sinal nem o limite: apenas explica o resultado de calcular_sinal, sem alterar números.
5. Resposta final: 2 ou 3 frases curtas em português simples, sem jargão, citando os principais motivos. Diga quando um motivo vem de dado simulado. Não use as palavras "aprovado" ou "negado": a decisão é sempre do lojista. Não invente dados."""

SYSTEM_EXPLICAR = """Você explica, em português do Brasil simples, por que um cliente de uma pequena empresa recebeu um sinal de risco.
Use SOMENTE os motivos fornecidos, do mais forte para o mais fraco. 2 ou 3 frases curtas, tom acolhedor e direto, sem jargão.
Diga quando um motivo vem de dado simulado. Não invente números nem fatos. Não diga "aprovado" ou "negado"."""

SYSTEM_PERGUNTA = """Você responde perguntas do dono de uma pequena empresa sobre UM resultado de risco que já foi calculado.
Use somente o contexto JSON fornecido. Responda em até 3 frases, em português simples.
Você não muda o sinal, não consulta outras pessoas, não dá conselho jurídico e não revela dados pessoais (CPF, telefone, endereço, sócios).
Se a pergunta sair desse escopo, responda exatamente: FORA_DO_ESCOPO"""


# ------------------------------------------------------------------ contexto de execução
@dataclass
class Contexto:
    documento: str
    tipo: str
    valor: float | None = None
    parcelas: int | None = None
    planilha: dict | None = None
    limite_referencia: float | None = None
    falhas: set[str] = field(default_factory=set)  # "publico", "credito", "llm" (demo)
    publico_cad: dict | None = None
    publico_sanc: dict | None = None
    credito: dict | None = None
    bc: dict | None = None
    resultado: dict | None = None
    passos: list[dict] = field(default_factory=list)
    tentativas_credito: int = 0
    sinal_via_llm: bool = False  # o sinal foi calculado por uma chamada de tool do próprio modelo


class Trace:
    """Registra e transmite os passos do agente (eventos SSE `passo`)."""

    def __init__(self, ctx: Contexto, emit: Emit | None):
        self.ctx, self.emit = ctx, emit

    async def passo(self, **p) -> dict:
        p.setdefault("status", "ok")
        p["indice"] = len(self.ctx.passos) + 1
        self.ctx.passos.append(p)
        if self.emit:
            await self.emit({"evento": "passo", **p})
        return p


# ------------------------------------------------------------------ tools (todas leitura)
async def tool_buscar_dados_publicos(ctx: Contexto, tr: Trace, args: dict) -> dict:
    alvo = digitos(str(args.get("cnpj", "")))
    if alvo != digitos(ctx.documento):
        await tr.passo(tool="buscar_dados_publicos", titulo="Recusei consultar outro documento", origem="publico",
                       status="erro", porque="Só consultamos o documento desta venda (finalidade).",
                       nota="Pedido bloqueado pelo servidor.", args_resumo={"cnpj": mascarar_documento(alvo)})
        return {"erro": "Só é permitido consultar o documento desta venda."}
    if ctx.tipo != "CNPJ":
        await tr.passo(tool="buscar_dados_publicos", titulo="Fontes públicas: não se aplica a CPF", origem="publico",
                       status="pulado", porque="Não há fonte pública gratuita de crédito de pessoa física.")
        return {"erro": "Não se aplica a CPF."}
    args_resumo = {"cnpj": mascarar_documento(ctx.documento)}
    if "publico" in ctx.falhas:  # demo de resultado parcial: as fontes públicas não respondem
        ctx.publico_cad = {"ok": False, "fonte": "BrasilAPI/CNPJá", "erro": "Não respondeu (falha simulada para a demonstração)"}
        ctx.publico_sanc = {"ok": False, "fonte": "Portal da Transparência", "erro": "Não respondeu (falha simulada)"}
        for titulo in ("Cadastro da empresa", "Sanções do governo"):
            await tr.passo(tool="buscar_dados_publicos", titulo=titulo, origem="publico", status="erro",
                           porque="Fonte pública.", nota="Não respondeu. Segui sem este dado (falha simulada).",
                           args_resumo=args_resumo)
        return {"erro": "Fontes públicas não responderam."}
    if credito_sim.na_base_sintetica(ctx.documento):
        nota = "CNPJ fictício da base de demonstração: não existe na Receita, então a consulta pública não se aplica."
        await tr.passo(tool="buscar_dados_publicos", titulo="Cadastro da empresa: CNPJ fictício", origem="publico",
                       status="pulado", porque="Para saber se o CNPJ está ativo e há quanto tempo existe.", nota=nota,
                       args_resumo=args_resumo)
        return {"aviso": nota}
    # 1) cadastro (real)
    t0 = time.perf_counter()
    cad = await publico.cadastro_cnpj(ctx.documento)
    ctx.publico_cad = cad
    dur = int((time.perf_counter() - t0) * 1000)
    if cad.get("ok"):
        d = cad["dados"]
        resumo = f"Situação {d['situacao'].lower()}, aberta em {(d.get('abertura') or '?')[:4]}, {d.get('cnae_descricao') or 'atividade não informada'}"
        await tr.passo(tool="buscar_dados_publicos", titulo="Consultei o cadastro da empresa", origem="publico",
                       porque="Para saber se o CNPJ está ativo e há quanto tempo existe.", fonte=cad["fonte"],
                       nota=resumo, duracao_ms=dur, args_resumo=args_resumo)
    else:
        await tr.passo(tool="buscar_dados_publicos", titulo="Cadastro da empresa", origem="publico", status="erro",
                       porque="Para saber se o CNPJ está ativo.", fonte=cad.get("fonte"), nota=cad.get("erro"),
                       duracao_ms=dur, args_resumo=args_resumo)
    # 2) sanções (real, exige chave)
    t0 = time.perf_counter()
    sanc = await publico.sancoes(ctx.documento)
    ctx.publico_sanc = sanc
    dur = int((time.perf_counter() - t0) * 1000)
    if sanc.get("ok"):
        n = sanc.get("ceis", 0) + sanc.get("cnep", 0)
        await tr.passo(tool="buscar_dados_publicos", titulo="Procurei sanções do governo", origem="publico",
                       porque="Empresas punidas costumam ter mais risco.", fonte="Portal da Transparência (CEIS/CNEP)",
                       nota="Nenhuma sanção encontrada" if n == 0 else f"{n} registro(s) de sanção", duracao_ms=dur,
                       args_resumo=args_resumo)
    else:
        await tr.passo(tool="buscar_dados_publicos", titulo="Sanções do governo", origem="publico",
                       status="pulado" if sanc.get("pulado") else "erro", porque="Empresas punidas costumam ter mais risco.",
                       fonte="Portal da Transparência (CEIS/CNEP)", nota=sanc.get("erro"), duracao_ms=dur, args_resumo=args_resumo)
    out: dict = {"cadastro": cad.get("dados") if cad.get("ok") else {"erro": cad.get("erro")}}
    out["sancoes"] = ({"ceis": sanc.get("ceis"), "cnep": sanc.get("cnep")} if sanc.get("ok") else {"erro": sanc.get("erro")})
    return out


async def tool_buscar_credito_simulado(ctx: Contexto, tr: Trace, args: dict) -> dict:
    alvo = digitos(str(args.get("documento", "")))
    if alvo != digitos(ctx.documento):
        await tr.passo(tool="buscar_credito_simulado", titulo="Recusei consultar outro documento", origem="simulado",
                       status="erro", porque="Só consultamos o documento desta venda (finalidade).",
                       nota="Pedido bloqueado pelo servidor.", args_resumo={"documento": mascarar_documento(alvo)})
        return {"erro": "Só é permitido consultar o documento desta venda."}
    ctx.tentativas_credito += 1
    t0 = time.perf_counter()
    r = await credito_sim.consultar(ctx.documento, falhar="credito" in ctx.falhas)
    dur = int((time.perf_counter() - t0) * 1000)
    args_resumo = {"documento": mascarar_documento(ctx.documento)}
    if r.get("ok"):
        ctx.credito = r
        d = r["dados"]
        partes = [f"score {d['score']}"]
        partes.append("negativação ativa" if d["negativacao"] else "sem negativação")
        if d.get("protestos"):
            partes.append(f"{d['protestos']} protesto(s)")
        nota = ", ".join(partes) + (" · perfil neutro (fora da base sintética)" if r.get("base") == "neutra" else "")
        await tr.passo(tool="buscar_credito_simulado", titulo="Consultei score, negativação e protesto", origem="simulado",
                       porque="É o histórico de pagamento no mercado.", fonte="Provedor de crédito simulado", nota=nota,
                       duracao_ms=dur, args_resumo=args_resumo)
        return {"simulado": True, **d}
    await tr.passo(tool="buscar_credito_simulado", titulo="Score, negativação e protesto", origem="simulado", status="erro",
                   porque="É o histórico de pagamento no mercado.", fonte="Provedor de crédito simulado", nota=r.get("erro"),
                   duracao_ms=dur, args_resumo=args_resumo)
    return {"erro": r.get("erro")}


def _publico_para_modelo(ctx: Contexto) -> dict | None:
    p: dict = {}
    if ctx.publico_cad and ctx.publico_cad.get("ok"):
        p.update(ctx.publico_cad["dados"])
    if ctx.publico_sanc and ctx.publico_sanc.get("ok"):
        p["sancionada"] = (ctx.publico_sanc.get("ceis", 0) + ctx.publico_sanc.get("cnep", 0)) > 0
    return p or None


async def tool_calcular_sinal(ctx: Contexto, tr: Trace, args: dict | None = None) -> dict:
    if not (ctx.credito and ctx.credito.get("ok")):
        await tr.passo(tool="calcular_sinal", titulo="Não calculei o sinal", origem="modelo", status="erro",
                       porque="Sem o dado de crédito o sinal ficaria pouco confiável.", nota="Faltou o dado de crédito.")
        return {"erro": "Sem dado de crédito não há sinal."}
    t0 = time.perf_counter()
    ctx.bc = await publico.taxa_inadimplencia(ctx.tipo)
    feats = risco.montar_features(ctx.credito["dados"], _publico_para_modelo(ctx), ctx.planilha)
    res = risco.calcular(tipo=ctx.tipo, features=feats, taxa_base_pct=ctx.bc["taxa"], valor=ctx.valor,
                         parcelas=ctx.parcelas, limite_referencia=ctx.limite_referencia)
    ctx.resultado = res
    dur = int((time.perf_counter() - t0) * 1000)
    taxa = f"{ctx.bc['taxa']:.2f}".replace(".", ",")
    base = f"taxa base do Banco Central: {taxa}% ({ctx.bc['referencia']})" if ctx.bc.get("ok") else \
        f"Banco Central não respondeu; usei taxa de reserva de {taxa}%"
    await tr.passo(tool="calcular_sinal", titulo="Calculei o sinal, o limite e as parcelas", origem="modelo",
                   porque="O modelo de risco decide; a IA só explica.", fonte=risco.VERSAO,
                   nota=f"Sinal {res['sinal']} · {base}", duracao_ms=dur)
    return {k: res[k] for k in ("sinal", "prob_atraso", "limite_sugerido", "parcelas_max", "dentro_do_sugerido", "alternativa")
            if k in res} | {"motivos": [{"texto": m["texto"], "direcao": m["direcao"], "origem": m["origem"]} for m in res["motivos"]]}


EXECUTORES = {
    "buscar_dados_publicos": tool_buscar_dados_publicos,
    "buscar_credito_simulado": tool_buscar_credito_simulado,
    "calcular_sinal": tool_calcular_sinal,
}


# ------------------------------------------------------------------ explicações (texto)
def explicacao_automatica(sinal: str, motivos: list[dict]) -> str:
    """Texto sem IA, montado a partir dos motivos do modelo (usado sem chave de IA)."""
    frase = {"verde": "O sinal é verde.", "amarelo": "O sinal é amarelo: vale vender com cuidado.",
             "vermelho": "O sinal é vermelho: o risco de atraso é alto."}[sinal]
    sobe = [m for m in motivos if m["direcao"] == "aumenta"][:2]
    desce = [m for m in motivos if m["direcao"] == "reduz"][:1]

    def fmt(m):
        return m["texto"].lower() + (" (dado simulado)" if m["origem"] == "simulado" else "")

    partes = [frase]
    if sobe:
        partes.append("Pesaram contra: " + " e ".join(fmt(m) for m in sobe) + ".")
    if desce:
        partes.append("Ajuda: " + fmt(desce[0]) + ".")
    return " ".join(partes)


async def explicar_motivos(sessao: Sessao, sinal: str, motivos: list[dict], extra: str = "") -> dict:
    """Explicação do sinal. gerado_por: 'llm' | 'automatico'. ok=False quando a IA falhou."""
    if not (llm.disponivel() and sessao.pode_usar_llm()):
        return {"texto": explicacao_automatica(sinal, motivos), "gerado_por": "automatico", "ok": True}
    sessao.chamadas_llm += 1
    prompt = json.dumps({"sinal": sinal, "motivos": [{"texto": m["texto"], "direcao": m["direcao"],
                                                       "origem": ORIGEM_NOME.get(m["origem"], m["origem"])} for m in motivos],
                         "contexto": extra}, ensure_ascii=False)
    try:
        return {"texto": await llm.gerar_texto(prompt, system=SYSTEM_EXPLICAR), "gerado_por": "llm", "ok": True}
    except llm.ErroLLM as e:
        return {"texto": None, "gerado_por": "llm", "ok": False, "erro": str(e)}


# ------------------------------------------------------------------ consulta do Sinal Verde
def _fontes(ctx: Contexto) -> list[dict]:
    f = []
    if ctx.tipo == "CNPJ" and not credito_sim.na_base_sintetica(ctx.documento):
        if ctx.publico_cad is not None:
            c = ctx.publico_cad
            resumo = (f"Situação {c['dados']['situacao'].lower()}, aberta em {c['dados'].get('abertura') or '?'}" if c.get("ok")
                      else c.get("erro"))
            f.append({"nome": f"{c.get('fonte')} (cadastro do CNPJ)", "origem": "publico", "ok": bool(c.get("ok")),
                      "consultado_em": c.get("consultado_em"), "resumo": resumo})
        if ctx.publico_sanc is not None:
            s = ctx.publico_sanc
            f.append({"nome": "Portal da Transparência (CEIS/CNEP)", "origem": "publico", "ok": bool(s.get("ok")),
                      "consultado_em": s.get("consultado_em"),
                      "resumo": ("Nenhuma sanção" if s.get("ok") and not (s.get("ceis") or s.get("cnep")) else
                                 f"{(s.get('ceis') or 0) + (s.get('cnep') or 0)} sanção(ões)" if s.get("ok") else s.get("erro"))})
    if ctx.bc:
        f.append({"nome": "Banco Central (inadimplência " + ("PJ" if ctx.tipo == "CNPJ" else "PF") + f", série {ctx.bc['serie']})",
                  "origem": "publico", "ok": bool(ctx.bc.get("ok")), "consultado_em": ctx.bc.get("consultado_em"),
                  "resumo": f"{ctx.bc['taxa']:.2f}% em {ctx.bc['referencia']}".replace(".", ",", 1)})
    if ctx.credito:
        d = ctx.credito.get("dados", {})
        f.append({"nome": "Provedor de crédito simulado (score, negativação, protesto)", "origem": "simulado",
                  "ok": bool(ctx.credito.get("ok")), "consultado_em": ctx.credito.get("consultado_em"),
                  "resumo": (f"Score {d.get('score')}" + (", perfil neutro" if ctx.credito.get("base") == "neutra" else ""))
                  if ctx.credito.get("ok") else ctx.credito.get("erro")})
    if ctx.planilha and ctx.planilha.get("atraso_medio_dias") is not None:
        f.append({"nome": "Sua planilha importada", "origem": "planilha", "ok": True, "consultado_em": None,
                  "resumo": f"Atraso médio com você: {ctx.planilha['atraso_medio_dias']} dias"})
    return f


async def _loop_llm(ctx: Contexto, tr: Trace, sessao: Sessao) -> str | None:
    """Loop agêntico com function calling. Devolve o texto final ou None (então o servidor completa)."""
    pedido = {"documento": digitos(ctx.documento), "tipo": ctx.tipo, "valor_da_venda": ctx.valor, "parcelas": ctx.parcelas}
    contents: list[dict] = [{"role": "user", "parts": [{"text": "Pedido de venda a prazo: " + json.dumps(pedido, ensure_ascii=False)}]}]
    for _ in range(config.max_iteracoes_agente):
        if not sessao.pode_usar_llm():
            raise llm.ErroLLM("limite de chamadas ao modelo nesta sessão")
        sessao.chamadas_llm += 1
        content = await llm.gerar(contents, system=SYSTEM_AGENTE, tools=TOOLS)
        contents.append(content)
        chamadas = llm.chamadas_de(content)
        if not chamadas:
            return llm.texto_de(content) or None
        respostas = []
        for ch in chamadas:
            nome, args = ch.get("name"), ch.get("args") or {}
            if nome not in EXECUTORES:
                resultado = {"erro": f"tool desconhecida: {nome}"}
            elif nome == "buscar_credito_simulado" and ctx.tentativas_credito >= 2:
                resultado = {"erro": "Limite de tentativas atingido."}
            else:
                resultado = await EXECUTORES[nome](ctx, tr, args)
                if nome == "calcular_sinal" and ctx.resultado is not None:
                    ctx.sinal_via_llm = True
            respostas.append({"functionResponse": {"name": nome, "response": {"resultado": resultado}}})
        contents.append({"role": "user", "parts": respostas})
    return None  # atingiu o limite de iterações


async def _plano_deterministico(ctx: Contexto, tr: Trace) -> None:
    """Mesmo plano que o agente segue, sem IA. Completa só o que ainda não foi feito."""
    if ctx.tipo == "CNPJ" and ctx.publico_cad is None and not any(p["tool"] == "buscar_dados_publicos" for p in ctx.passos):
        await tool_buscar_dados_publicos(ctx, tr, {"cnpj": ctx.documento})
    if ctx.tipo == "CPF" and not any(p["tool"] == "buscar_dados_publicos" for p in ctx.passos):
        await tr.passo(tool="buscar_dados_publicos", titulo="Fontes públicas: não se aplica a CPF", origem="publico",
                       status="pulado", porque="Não há fonte pública gratuita de crédito de pessoa física.")
    while not (ctx.credito and ctx.credito.get("ok")) and ctx.tentativas_credito < 2:
        await tool_buscar_credito_simulado(ctx, tr, {"documento": ctx.documento})
    if ctx.resultado is None and ctx.credito and ctx.credito.get("ok"):
        await tool_calcular_sinal(ctx, tr)


def nome_do_documento(sessao: Sessao, ctx: Contexto) -> str:
    d = digitos(ctx.documento)
    for c in sessao.clientes.values():
        if digitos(c["documento"]) == d:
            return c["nome"]
    if d in NOMES_CPF_DEMO:
        return NOMES_CPF_DEMO[d]
    if ctx.publico_cad and ctx.publico_cad.get("ok") and ctx.publico_cad["dados"].get("razao_social"):
        return ctx.publico_cad["dados"]["razao_social"]
    return "Comprador" if ctx.tipo == "CPF" else "Empresa"


async def consultar_sinal(sessao: Sessao, documento: str, valor: float, parcelas: int,
                          falhas: set[str], emit: Emit | None = None) -> dict:
    """Executa o agente para uma venda a prazo e devolve o resultado (ou um erro sem sinal)."""
    tipo = tipo_documento(documento)
    ctx = Contexto(documento=digitos(documento), tipo=tipo, valor=valor, parcelas=parcelas, falhas=falhas)
    for c in sessao.clientes.values():  # cliente já na carteira: usa limite atual e histórico da planilha
        if digitos(c["documento"]) == ctx.documento:
            ctx.limite_referencia = c.get("limite_atual")
            if c.get("atraso_medio_dias") is not None:
                ctx.planilha = {"atraso_medio_dias": c["atraso_medio_dias"]}
    tr = Trace(ctx, emit)

    texto_llm, erro_llm, usou_llm = None, None, False
    if llm.disponivel() and sessao.pode_usar_llm() and "llm" not in falhas:
        usou_llm = True
        try:
            texto_llm = await _loop_llm(ctx, tr, sessao)
        except llm.ErroLLM as e:
            erro_llm = str(e)
    elif "llm" in falhas:
        erro_llm = "Falha simulada do modelo de linguagem para a demonstração"
    await _plano_deterministico(ctx, tr)  # completa o que o modelo não fez (ou tudo, sem IA)

    if ctx.resultado is None:
        return {"erro": {"tipo": "api_indisponivel", "pode_tentar_de_novo": True,
                         "mensagem": "O provedor de dados de crédito não respondeu. Sem esse dado o sinal ficaria pouco "
                                     "confiável, então preferimos não mostrar um. Nada foi registrado."},
                "trace": ctx.passos}

    res = ctx.resultado
    if texto_llm and not ctx.sinal_via_llm:
        texto_llm = None  # o texto foi escrito sem ver o resultado do modelo de risco: descartado
        erro_llm = erro_llm or "o modelo de linguagem respondeu antes de calcular o sinal"
    if texto_llm and usou_llm and not erro_llm:
        explicacao = {"texto": texto_llm, "gerado_por": "llm", "ok": True}
        await tr.passo(tool="(resposta final do modelo de linguagem)", titulo="Escrevi a explicação em português simples",
                       origem="ia", porque="Para você entender os motivos.", fonte=llm.nome_modelo())
    elif erro_llm or usou_llm:
        explicacao = {"texto": None, "gerado_por": "llm", "ok": False, "erro": erro_llm or "sem texto final"}
        await tr.passo(tool="(resposta final do modelo de linguagem)", titulo="Explicação em texto", origem="ia",
                       status="erro", porque="Para você entender os motivos.",
                       nota="O texto não ficou pronto. O sinal não foi afetado.")
    else:
        explicacao = {"texto": explicacao_automatica(res["sinal"], res["motivos"]), "gerado_por": "automatico", "ok": True}
        await tr.passo(tool="(texto automático)", titulo="Resumi os motivos (sem IA)", origem="modelo",
                       porque="Modelo de linguagem não configurado neste ambiente.", nota="Texto montado a partir dos motivos.")

    parcial = any(p["status"] == "erro" and p["origem"] == "publico" for p in ctx.passos)
    consulta = {
        "consulta_id": sessao.novo_id("sv"),
        "consultado_em": agora().isoformat(timespec="seconds"),
        "entrada": {"documento": formatar_documento(ctx.documento), "tipo": tipo, "valor": valor, "parcelas": parcelas},
        "nome": nome_do_documento(sessao, ctx),
        "ficticio": credito_sim.na_base_sintetica(ctx.documento),
        "sinal": res["sinal"], "limite_sugerido": res["limite_sugerido"], "parcelas_max": res["parcelas_max"],
        "prob_atraso": res["prob_atraso"], "dentro_do_sugerido": res["dentro_do_sugerido"], "alternativa": res["alternativa"],
        "proposta": {"descricao": f"{brl(valor)} em {parcelas} {'parcela' if parcelas == 1 else 'parcelas'}"},
        "motivos": res["motivos"], "explicacao": explicacao, "fontes": _fontes(ctx), "parcial": parcial,
        "modelo": {"risco": risco.VERSAO, "linguagem": llm.nome_modelo()},
        "trace": ctx.passos,
    }
    return consulta


# ------------------------------------------------------------------ Radar: análise da carteira (sem IA, em lote)
async def analisar_cliente(cliente: dict, falhas: set[str] | None = None) -> dict:
    falhas = falhas or set()
    tipo = tipo_documento(cliente["documento"]) or "CNPJ"
    ctx = Contexto(documento=digitos(cliente["documento"]), tipo=tipo, falhas=falhas,
                   limite_referencia=cliente.get("limite_atual"),
                   planilha={"atraso_medio_dias": cliente.get("atraso_medio_dias")})
    tr = Trace(ctx, None)
    if tipo == "CNPJ":
        await tool_buscar_dados_publicos(ctx, tr, {"cnpj": ctx.documento})
    await tool_buscar_credito_simulado(ctx, tr, {"documento": ctx.documento})
    if ctx.resultado is None and ctx.credito and ctx.credito.get("ok"):
        await tool_calcular_sinal(ctx, tr)
    if ctx.resultado is None:
        return {"ok": False, "trace": ctx.passos, "fontes": _fontes(ctx)}
    return {"ok": True, **ctx.resultado, "fontes": _fontes(ctx), "trace": ctx.passos,
            "parcial": any(p["status"] == "erro" for p in ctx.passos),
            "ficticio": credito_sim.na_base_sintetica(ctx.documento)}


ACOES = {
    "risco": "Peça pagamento à vista (Pix) nos próximos pedidos até a situação melhorar.",
    "atencao": "Acompanhe o próximo vencimento e não aumente o limite agora.",
    "estavel": "Nenhuma ação necessária.",
}


async def varrer_carteira(sessao: Sessao, falhas: set[str] | None = None) -> dict:
    """Analisa todos os clientes (concorrência limitada) e guarda o retrato + o trace agregado."""
    sem = asyncio.Semaphore(5)
    clientes = list(sessao.clientes.values())

    async def um(c):
        async with sem:
            return c, await analisar_cliente(c, falhas)

    hoje = agora().date().isoformat()
    resultados = await asyncio.gather(*(um(c) for c in clientes))
    reais = fict = pend = mudaram = 0
    for c, a in resultados:
        anterior = c.get("analise", {}).get("faixa") if c.get("analise", {}).get("ok") else None
        if a["ok"]:
            if anterior and anterior != a["faixa"]:
                c["faixa_anterior"], c["mudou_em"] = anterior, hoje
            c["faixa"] = a["faixa"]
            c["limite_sugerido"] = a["limite_sugerido"]
            if c.get("faixa_anterior") and c["faixa_anterior"] != c["faixa"]:
                mudaram += 1
        else:
            pend += 1
        c["analise"] = a
        c["acao_sugerida"] = ACOES.get(c.get("faixa", ""), "Sem dados suficientes para sugerir uma ação.")
        if tipo_documento(c["documento"]) == "CNPJ":
            if a.get("ficticio"):
                fict += 1
            else:
                reais += 1
    t = agora().strftime("%H:%M")
    n = len(clientes)
    passos = [
        {"tool": "buscar_dados_publicos",
         "titulo": f"Consultei o cadastro de {reais} CNPJ(s) na Receita (BrasilAPI/CNPJá)" if reais
         else "Cadastro público: só há CNPJs fictícios nesta carteira", "origem": "publico",
         "status": "ok" if reais else "pulado", "porque": f"{t} · situação cadastral e idade da empresa",
         "nota": (f"{fict} CNPJ(s) fictício(s) da demonstração não existem na Receita." if fict else None)},
        {"tool": "buscar_credito_simulado", "titulo": f"Consultei score, negativação e protesto de {n} clientes",
         "origem": "simulado", "status": "erro" if pend else "ok", "porque": f"{t} · histórico de pagamento no mercado",
         "nota": f"{pend} cliente(s) sem resposta" if pend else None},
        {"tool": "calcular_sinal", "titulo": f"Recalculei o risco: {mudaram} cliente(s) mudaram de faixa", "origem": "modelo",
         "status": "ok", "porque": f"{t} · {risco.VERSAO}"},
    ]
    for i, p in enumerate(passos, 1):
        p["indice"] = i
    sessao.ultima_varredura = {"em": agora().isoformat(timespec="seconds"), "trace": passos, "pendentes": pend}
    return sessao.ultima_varredura
