"""API do protótipo Radar do negócio (Radar de Clientes + Sinal Verde).

Classificação das ações (contrato da seção 4.1 do CLAUDE.md):
- leitura ............ GET /api/*, POST /api/sinais, POST /api/agente/perguntas, POST /api/importacoes (só propõe)
- requer confirmação . POST /api/vendas, POST /api/importacoes/{id}/confirmar, DELETE /api/vendas/{id}
                       (exigem token de uso único emitido ao abrir a tela de revisão; nunca são tools do agente)
- simulada ........... POST /api/emails/simulacoes (nunca envia nada; responde "simulado": true)
"""
from __future__ import annotations

import asyncio
import json
import secrets
from datetime import timedelta
from pathlib import Path

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import agente, importacao, llm, risco, sessao as sessoes, textos
from .config import config
from .providers import credito_sim
from .seed import CSV_EXEMPLO_NOME, DOCUMENTOS_DEMO, EMPRESA, USUARIO, csv_exemplo
from .util import agora, brl, cnpj_valido, data_br, digitos, formatar_documento, tipo_documento

COOKIE = "pc_sessao"
FRONTEND = Path(__file__).resolve().parents[2] / "frontend"
SIMULACOES = {"parcial": {"publico"}, "erro-api": {"credito"}, "erro-modelo": {"llm"}}

app = FastAPI(title="Radar do negócio (protótipo)", version="0.1.0",
              description="Protótipo de desafio técnico. Não é um produto oficial da Serasa Experian. Dados fictícios.")


# ------------------------------------------------------------------ sessão por cookie
@app.middleware("http")
async def sessao_por_cookie(request: Request, call_next):
    s, nova = sessoes.obter(request.cookies.get(COOKIE))
    request.state.sessao = s
    resp = await call_next(request)
    if nova:
        resp.set_cookie(COOKIE, s.id, httponly=True, samesite="lax", max_age=7 * 24 * 3600,
                        secure=request.url.scheme == "https")
    return resp


def S(request: Request) -> sessoes.Sessao:
    return request.state.sessao


def erro(status: int, tipo: str, mensagem: str, pode_tentar_de_novo: bool = False, **extra) -> JSONResponse:
    return JSONResponse(status_code=status, content={"erro": {"tipo": tipo, "mensagem": mensagem,
                                                              "pode_tentar_de_novo": pode_tentar_de_novo, **extra}})


def falhas_de(simular: str | None) -> set[str]:
    return set(SIMULACOES.get(simular or "", set())) if config.demo_falhas else set()


def cota(s: sessoes.Sessao) -> dict:
    return {"usadas": s.cota_usadas, "total": config.cota_consultas_mes}


# ------------------------------------------------------------------ informações gerais
@app.get("/api/saude")
async def saude():
    return {"ok": True, "llm_ativo": llm.disponivel(), "modelo_linguagem": llm.nome_modelo(), "modelo_risco": risco.VERSAO,
            "transparencia_ativa": bool(config.transparencia_api_key), "demo_falhas": config.demo_falhas}


@app.get("/api/demo")
async def demo(request: Request):
    s = S(request)
    return {"empresa": EMPRESA, "usuario": USUARIO, "documentos_demo": DOCUMENTOS_DEMO, "cota": cota(s),
            "llm_ativo": llm.disponivel(), "modelo": {"risco": risco.VERSAO, "linguagem": llm.nome_modelo()},
            "transparencia_ativa": bool(config.transparencia_api_key), "demo_falhas": config.demo_falhas,
            "csv_exemplo": CSV_EXEMPLO_NOME, "max_linhas": config.max_linhas_planilha,
            "max_valor_venda": config.max_valor_venda}


@app.post("/api/demo/reiniciar")
async def reiniciar(request: Request):
    sessoes.reiniciar(S(request).id)
    return {"ok": True}


@app.get("/api/demo/planilha-exemplo")
async def planilha_exemplo():
    return StreamingResponse(iter([csv_exemplo().encode("utf-8")]), media_type="text/csv",
                             headers={"Content-Disposition": f'attachment; filename="{CSV_EXEMPLO_NOME}"'})


@app.get("/api/historico")
async def historico(request: Request):
    return {"itens": S(request).historico}


# ------------------------------------------------------------------ Radar
def _resumo_cliente(c: dict) -> dict:
    a = c.get("analise", {})
    return {"id": c["id"], "nome": c["nome"], "documento": c["documento"], "ficticio": credito_sim.na_base_sintetica(c["documento"]),
            "faixa": c.get("faixa"), "valor_aberto": c["valor_aberto"], "proximo_vencimento": c.get("proximo_vencimento"),
            "motivo_principal": (a.get("motivos") or [{}])[0] if a.get("ok") else None, "pendente": not a.get("ok", False)}


async def _garantir_varredura(s: sessoes.Sessao) -> None:
    if s.ultima_varredura is None and s.clientes:
        await agente.varrer_carteira(s)


@app.get("/api/carteira")
async def carteira(request: Request):
    s = S(request)
    await _garantir_varredura(s)
    cl = list(s.clientes.values())
    ordem = {"risco": 0, "atencao": 1, "estavel": 2, None: 3}
    cl.sort(key=lambda c: (ordem.get(c.get("faixa")), -c["valor_aberto"]))

    def soma(f=None):
        return round(sum(c["valor_aberto"] for c in cl if f is None or c.get("faixa") == f), 2)

    piora = {"estavel": 0, "atencao": 1, "risco": 2}
    mud = [c for c in cl if c.get("faixa_anterior") and c.get("faixa") and
           piora.get(c["faixa"], 0) > piora.get(c["faixa_anterior"], 0)]
    mud.sort(key=lambda c: c.get("mudou_em") or "", reverse=True)
    alertas = [{"cliente_id": c["id"], "nome": c["nome"], "de": c["faixa_anterior"], "para": c["faixa"],
                "em": c.get("mudou_em"), "motivo": (c["analise"].get("motivos") or [{}])[0]} for c in mud[:3]]
    return {
        "empresa": EMPRESA,
        "atualizado_em": (s.ultima_varredura or {}).get("em"),
        "totais": {"a_receber": soma(), "em_risco": soma("risco"), "em_atencao": soma("atencao")},
        "faixas": {f: sum(1 for c in cl if c.get("faixa") == f) for f in ("risco", "atencao", "estavel")},
        "alertas": alertas, "alertas_omitidos": max(0, len(mud) - 3),
        "trace": (s.ultima_varredura or {}).get("trace", []),
        "pendentes": (s.ultima_varredura or {}).get("pendentes", 0),
        "atualizacoes": {"hoje": s.atualizacoes_hoje, "max": config.max_atualizacoes_dia},
        "clientes": [_resumo_cliente(c) for c in cl],
    }


class Atualizar(BaseModel):
    simular: str | None = None


@app.post("/api/carteira/atualizar")
async def atualizar(request: Request, body: Atualizar | None = None):
    s = S(request)
    if s.atualizacoes_hoje >= config.max_atualizacoes_dia:
        return erro(429, "limite", f"Você já atualizou a carteira {config.max_atualizacoes_dia} vezes hoje. É o limite do "
                                   "protótipo para controlar custo. A próxima atualização automática é amanhã às 6h.")
    s.atualizacoes_hoje += 1
    v = await agente.varrer_carteira(s, falhas_de(body.simular if body else None))
    return {"ok": True, "atualizado_em": v["em"], "pendentes": v["pendentes"]}


@app.get("/api/clientes/{cid}")
async def cliente(request: Request, cid: str):
    s = S(request)
    await _garantir_varredura(s)
    c = s.clientes.get(cid)
    if not c:
        return erro(404, "nao_encontrado", "Este cliente não está na sua carteira.")
    a = c.get("analise", {})
    explicacao = None
    if a.get("ok"):
        chave = f"{cid}|{a['sinal']}|" + "|".join(m["texto"] for m in a["motivos"])
        explicacao = s.explicacoes.get(chave)
        if not explicacao or not explicacao.get("ok"):
            explicacao = await agente.explicar_motivos(s, a["sinal"], a["motivos"], f"cliente {c['nome']} na carteira da PME")
            s.explicacoes[chave] = explicacao
    return {**_resumo_cliente(c), "faixa_anterior": c.get("faixa_anterior"), "mudou_em": c.get("mudou_em"),
            "limite_atual": c.get("limite_atual"), "limite_sugerido": a.get("limite_sugerido"),
            "prob_atraso": a.get("prob_atraso"), "sinal": a.get("sinal"), "motivos": a.get("motivos", []),
            "explicacao": explicacao, "acao_sugerida": c.get("acao_sugerida"), "fontes": a.get("fontes", []),
            "trace": a.get("trace", []), "parcial": a.get("parcial", False),
            "modelo": {"risco": risco.VERSAO, "linguagem": llm.nome_modelo()}}


# ------------------------------------------------------------------ Sinal Verde (agente, streaming SSE)
class PedidoSinal(BaseModel):
    documento: str = Field(..., max_length=20)
    valor: float = Field(..., gt=0)
    parcelas: int = Field(..., ge=1, le=12)
    simular: str | None = None


def sse(evento: dict) -> bytes:
    return f"event: {evento['evento']}\ndata: {json.dumps(evento, ensure_ascii=False)}\n\n".encode("utf-8")


@app.post("/api/sinais")
async def sinais(request: Request, p: PedidoSinal):
    s = S(request)
    tipo = tipo_documento(p.documento)
    if not tipo:
        return erro(422, "entrada_invalida", "Digite um CPF (11 números) ou um CNPJ (14 números).")
    if s.cota_usadas >= config.cota_consultas_mes:
        return erro(429, "limite", f"Você usou as {config.cota_consultas_mes} consultas do mês. O limite existe para "
                                   "controlar custo e renova no próximo mês.", cota=cota(s))
    if p.valor > config.max_valor_venda:
        return erro(422, "fora_do_escopo", f"O Sinal Verde cobre vendas de até {brl(config.max_valor_venda)}. "
                                           "Para valores maiores, faça uma análise de crédito completa.")
    ficticio = credito_sim.na_base_sintetica(p.documento)
    if tipo == "CPF" and not ficticio:
        return erro(422, "fora_do_escopo", "Para proteger dados pessoais, o protótipo só consulta os CPFs fictícios da "
                                           "demonstração. CPFs reais nunca são usados.")
    if tipo == "CNPJ" and not ficticio and not cnpj_valido(p.documento):
        return erro(422, "entrada_invalida", "Este CNPJ não é válido. Confira os números.")

    fila: asyncio.Queue = asyncio.Queue()

    async def emit(ev: dict):
        await fila.put(ev)

    async def trabalho():
        try:
            r = await agente.consultar_sinal(s, p.documento, p.valor, p.parcelas, falhas_de(p.simular), emit)
            if "erro" in r:
                await fila.put({"evento": "erro", **r})
            else:
                s.cota_usadas += 1  # só conta consulta concluída (parar não consome cota)
                r["cota"] = cota(s)
                s.guardar_consulta(r)
                await fila.put({"evento": "resultado", **r})
        except Exception as e:  # nunca deixa o stream pendurado
            await fila.put({"evento": "erro", "erro": {"tipo": "interno", "mensagem": "Erro inesperado. Nada foi registrado.",
                                                       "pode_tentar_de_novo": True, "detalhe": type(e).__name__}})
        finally:
            await fila.put(None)

    async def stream():
        tarefa = asyncio.create_task(trabalho())
        try:
            while (ev := await fila.get()) is not None:
                yield sse(ev)
        finally:
            if not tarefa.done():
                tarefa.cancel()  # usuário tocou em "Parar consulta" (conexão fechada)

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ------------------------------------------------------------------ perguntas ao agente
class Pergunta(BaseModel):
    contexto: str = Field(..., pattern="^(cliente|consulta)$")
    id: str = Field(..., max_length=40)
    pergunta: str = Field(..., min_length=2, max_length=200)


@app.post("/api/agente/perguntas")
async def perguntar(request: Request, q: Pergunta):
    s = S(request)
    if q.contexto == "cliente":
        await _garantir_varredura(s)
        c = s.clientes.get(q.id)
        a = (c or {}).get("analise", {})
        if not a.get("ok"):
            return erro(404, "nao_encontrado", "Resultado não encontrado.")
        ctx = {"nome": c["nome"], "sinal": a["sinal"], "faixa": a["faixa"], "limite_sugerido": a["limite_sugerido"],
               "motivos": a["motivos"], "acao_sugerida": c.get("acao_sugerida")}
    else:
        r = s.consultas.get(q.id)
        if not r:
            return erro(404, "nao_encontrado", "Consulta não encontrada.")
        ctx = {"nome": r["nome"], "sinal": r["sinal"], "limite_sugerido": r["limite_sugerido"], "parcelas_max": r["parcelas_max"],
               "motivos": r["motivos"], "alternativa": r["alternativa"]}
    return await textos.responder_pergunta(s, q.pergunta, ctx)


# ------------------------------------------------------------------ rascunho e registro de venda (requer confirmação)
class NovoRascunho(BaseModel):
    tipo: str = Field("venda", pattern="^venda$")
    consulta_id: str = Field(..., max_length=40)
    condicao: str = Field(..., pattern="^(alternativa|original)$")


@app.post("/api/rascunhos")
async def criar_rascunho(request: Request, b: NovoRascunho):
    s = S(request)
    r = s.consultas.get(b.consulta_id)
    if not r:
        return erro(404, "nao_encontrado", "Consulta não encontrada. Faça a consulta de novo.")
    e = r["entrada"]
    if b.condicao == "alternativa":
        if not r["alternativa"]:
            return erro(422, "entrada_invalida", "Esta consulta não tem alternativa: a proposta já está dentro do sugerido.")
        alt = r["alternativa"]
        financiado = 0.0 if alt["tipo"] == "a_vista" else round(e["valor"] - alt["entrada"], 2)
        descricao, parcelas = alt["descricao"], alt["parcelas"]
    else:
        financiado, descricao, parcelas = e["valor"], r["proposta"]["descricao"], e["parcelas"]
    rid = s.novo_id("rv")
    s.rascunhos[rid] = {"rascunho_id": rid, "consulta_id": r["consulta_id"], "condicao": b.condicao, "descricao": descricao,
                        "financiado": financiado, "parcelas": parcelas, "token": None, "usado": False}
    return {"rascunho_id": rid}


@app.get("/api/rascunhos/{rid}")
async def abrir_rascunho(request: Request, rid: str):
    """Abre a tela de revisão. Emite o token de confirmação de uso único."""
    s = S(request)
    rs = s.rascunhos.get(rid)
    if not rs or rs["usado"]:
        return erro(404, "nao_encontrado", "Não há venda para revisar.")
    r = s.consultas[rs["consulta_id"]]
    rs["token"] = secrets.token_urlsafe(16)
    venc1 = (agora() + timedelta(days=30)).date()
    acima = rs["condicao"] == "original" and not r["dentro_do_sugerido"]
    efeito = ("A venda e as parcelas entram na sua carteira e o Radar passa a acompanhar este cliente. "
              if rs["financiado"] > 0 else "Venda à vista: nada entra no contas a receber. ")
    return {
        "rascunho_id": rid, "token_confirmacao": rs["token"], "sinal": r["sinal"], "consultado_em": r["consultado_em"],
        "acima_do_sugerido": acima, "documento": r["entrada"]["documento"], "tipo_documento": r["entrada"]["tipo"],
        "nome": r["nome"], "ficticio": r["ficticio"], "valor": r["entrada"]["valor"],
        "resumo": {
            "o_que": f"Venda de {brl(r['entrada']['valor'])} · condição: {rs['descricao']}",
            "para_quem": f"{r['nome']} · {r['entrada']['tipo']} {r['entrada']['documento']}" + (" (fictício)" if r["ficticio"] else ""),
            "quando": "Agora." + (f" A primeira parcela vence em {data_br(venc1)}." if rs["financiado"] > 0 else ""),
            "efeito": efeito + "Nada é cobrado nem enviado ao comprador. Você pode desfazer depois.",
        },
    }


class Confirmacao(BaseModel):
    rascunho_id: str = Field(..., max_length=40)
    token_confirmacao: str = Field(..., max_length=64)


@app.post("/api/vendas")
async def registrar_venda(request: Request, b: Confirmacao):
    s = S(request)
    rs = s.rascunhos.get(b.rascunho_id)
    if not rs or rs["usado"] or not rs["token"] or not secrets.compare_digest(rs["token"], b.token_confirmacao):
        return erro(403, "confirmacao_invalida", "Confirmação inválida ou já usada. Nada foi gravado. Abra a revisão de novo.")
    rs["usado"] = True  # token de uso único
    r = s.consultas[rs["consulta_id"]]
    doc = r["entrada"]["documento"]
    cliente = next((c for c in s.clientes.values() if digitos(c["documento"]) == digitos(doc)), None)
    criado = False
    if rs["financiado"] > 0:
        venc1 = (agora() + timedelta(days=30)).date().isoformat()
        if cliente:
            cliente["valor_aberto"] = round(cliente["valor_aberto"] + rs["financiado"], 2)
            cliente["proximo_vencimento"] = min(filter(None, [cliente.get("proximo_vencimento"), venc1]))
        else:
            criado = True
            cliente = {"id": s.novo_id("n"), "nome": r["nome"], "documento": doc, "valor_aberto": rs["financiado"],
                       "proximo_vencimento": venc1, "limite_atual": None, "atraso_medio_dias": None,
                       "faixa": risco.FAIXA[r["sinal"]],
                       "analise": {"ok": True, "sinal": r["sinal"], "faixa": risco.FAIXA[r["sinal"]], "motivos": r["motivos"],
                                   "limite_sugerido": r["limite_sugerido"], "prob_atraso": r["prob_atraso"],
                                   "fontes": r["fontes"], "trace": r["trace"], "ficticio": r["ficticio"]},
                       "acao_sugerida": agente.ACOES[risco.FAIXA[r["sinal"]]]}
            s.clientes[cliente["id"]] = cliente
    vid = s.novo_id("v")
    texto = f"Venda de {brl(r['entrada']['valor'])} para {r['nome']} registrada ({rs['descricao']})"
    h = s.registrar(texto, "registro")
    s.vendas[vid] = {"venda_id": vid, "cliente_id": cliente["id"] if cliente else None, "criado": criado,
                     "acrescimo": rs["financiado"], "historico_id": h["id"], "desfeita": False}
    return {"venda_id": vid, "registrado_em": agora().isoformat(timespec="seconds"), "desfazivel": True, "texto": texto}


@app.delete("/api/vendas/{vid}")
async def desfazer_venda(request: Request, vid: str):
    s = S(request)
    v = s.vendas.get(vid)
    if not v or v["desfeita"]:
        return erro(404, "nao_encontrado", "Venda não encontrada ou já desfeita.")
    c = s.clientes.get(v["cliente_id"]) if v["cliente_id"] else None
    if c:
        if v["criado"]:
            s.clientes.pop(c["id"], None)
        else:
            c["valor_aberto"] = round(c["valor_aberto"] - v["acrescimo"], 2)
    v["desfeita"] = True
    for h in s.historico:
        if h["id"] == v["historico_id"]:
            h["desfeito"] = True
    return {"ok": True}


# ------------------------------------------------------------------ e-mails (sempre SIMULADOS)
class PedidoEmail(BaseModel):
    cliente_id: str | None = Field(None, max_length=40)


@app.post("/api/emails/rascunho")
async def rascunho_email(request: Request, b: PedidoEmail):
    s = S(request)
    await _garantir_varredura(s)
    c = s.clientes.get(b.cliente_id) if b.cliente_id else None
    if b.cliente_id and not c:
        return erro(404, "nao_encontrado", "Cliente não encontrado.")
    return await textos.redigir_email(s, EMPRESA, c)


class SimulacaoEmail(BaseModel):
    para: str = Field(..., max_length=120)
    assunto: str = Field(..., min_length=1, max_length=150)
    corpo: str = Field(..., min_length=1, max_length=3000)
    simular: str | None = None


@app.post("/api/emails/simulacoes")
async def simular_email(request: Request, b: SimulacaoEmail):
    s = S(request)
    if "credito" in falhas_de(b.simular):
        return erro(503, "api_indisponivel", "O serviço de e-mail não respondeu. Nada foi enviado. Tente de novo.", True)
    # SIMULAÇÃO: nenhum e-mail sai do protótipo, nem com chave de provedor configurada.
    s.registrar(f"E-mail “{b.assunto}” para {b.para}", "simulado")
    return {"simulado": True, "enviado": False, "registrado_no_historico": True}


# ------------------------------------------------------------------ importação da carteira
@app.post("/api/importacoes")
async def propor_importacao(request: Request, arquivo: UploadFile | None = File(None), exemplo: bool = Form(False),
                            primeiras: bool = Form(False), simular: str | None = Form(None)):
    s = S(request)
    try:
        if exemplo:
            nome, conteudo = CSV_EXEMPLO_NOME, csv_exemplo().encode("utf-8")
        elif arquivo is not None:
            nome = (arquivo.filename or "planilha.csv")[:120]
            if not nome.lower().endswith(".csv"):
                return erro(422, "formato", "Envie a planilha em CSV. No Excel: Arquivo > Salvar como > CSV.")
            conteudo = await arquivo.read(importacao.MAX_BYTES + 1)
        else:
            return erro(422, "entrada_invalida", "Escolha um arquivo ou use a planilha de exemplo.")
        colunas, linhas = importacao.ler_csv(conteudo)
        importacao.checar_escopo(colunas)
    except importacao.ErroImportacao as e:
        return erro(422, e.tipo, e.mensagem, **e.extra)
    if len(linhas) > config.max_linhas_planilha and not primeiras:
        return erro(422, "limite", f"Sua planilha tem {len(linhas)} linhas. O protótipo aceita até {config.max_linhas_planilha} "
                                   "por vez, para controlar custo e tempo.", linhas=len(linhas))
    linhas = linhas[: config.max_linhas_planilha]
    exemplos = {c: next((r.get(c, "") for r in linhas if r.get(c)), "") for c in colunas}
    if "llm" in falhas_de(simular):
        prop = {"mapeamento": [{"coluna": c, "campo": "", "confianca": None} for c in colunas], "gerado_por": "llm",
                "ok": False, "erro": "Falha simulada do modelo de linguagem"}
    else:
        prop = await textos.mapear_colunas(s, colunas, exemplos)
    iid = s.novo_id("imp")
    token = secrets.token_urlsafe(16)
    s.importacoes[iid] = {"linhas": linhas, "colunas": colunas, "token": token, "usado": False, "arquivo": nome}
    for m in prop["mapeamento"]:
        m["exemplo"] = exemplos.get(m["coluna"], "")
    return {"importacao_id": iid, "arquivo": nome, "linhas": len(linhas), "colunas": colunas, **prop,
            "campos": textos.CAMPOS, "token_confirmacao": token,
            "trace": [{"indice": 1, "tool": "(leitura do arquivo no servidor)", "titulo": f"Li o arquivo: {len(linhas)} linhas e {len(colunas)} colunas",
                       "origem": "planilha", "status": "ok", "porque": "Leitura do arquivo, sem IA."},
                      {"indice": 2, "tool": "(saída estruturada do modelo de linguagem)" if prop["gerado_por"] == "llm" else "(regras por nome de coluna)",
                       "titulo": "Propus onde cada coluna deve entrar", "origem": "ia" if prop["gerado_por"] == "llm" else "planilha",
                       "status": "ok" if prop["ok"] else "erro",
                       "porque": "O modelo de linguagem compara nomes e exemplos das colunas." if prop["gerado_por"] == "llm"
                       else "Sem IA neste ambiente: regras simples por nome de coluna.",
                       "nota": None if prop["ok"] else "Não consegui propor. Você pode ligar as colunas à mão."}]}


class ConfirmarImportacao(BaseModel):
    token_confirmacao: str = Field(..., max_length=64)
    mapeamento: dict[str, str]
    simular: str | None = None


@app.post("/api/importacoes/{iid}/confirmar")
async def confirmar_importacao(request: Request, iid: str, b: ConfirmarImportacao):
    s = S(request)
    imp = s.importacoes.get(iid)
    if not imp or imp["usado"] or not secrets.compare_digest(imp["token"], b.token_confirmacao):
        return erro(403, "confirmacao_invalida", "Confirmação inválida ou já usada. Nada foi importado.")
    campos = [v for v in b.mapeamento.values() if v and v != "ignorar"]
    if set(b.mapeamento) - set(imp["colunas"]) or any(v not in textos.IDS_CAMPOS for v in b.mapeamento.values() if v):
        return erro(422, "entrada_invalida", "Mapeamento com coluna ou campo desconhecido.")
    if "documento" not in campos or "valor_aberto" not in campos:
        return erro(422, "entrada_invalida", "Ligue pelo menos as colunas de CNPJ ou CPF e de valor em aberto.")
    if len(campos) != len(set(campos)):
        return erro(422, "entrada_invalida", "Cada campo só pode receber uma coluna.")
    clientes, avisos = importacao.converter(imp["linhas"], b.mapeamento)
    if not clientes:
        return erro(422, "entrada_invalida", "Nenhuma linha válida encontrada. Nada foi importado.", avisos=avisos[:10])
    imp["usado"] = True
    s.clientes = {}
    for i, c in enumerate(clientes, 1):
        c["id"] = f"i{i}"
        s.clientes[c["id"]] = c
    s.explicacoes.clear()
    v = await agente.varrer_carteira(s, falhas_de(b.simular))
    s.registrar(f"Importação de {len(clientes)} clientes confirmada por você ({imp['arquivo']})", "registro")
    faixas = {f: sum(1 for c in s.clientes.values() if c.get("faixa") == f) for f in ("risco", "atencao", "estavel")}
    return {"importados": len(clientes), "avisos": avisos[:10], "pendentes": v["pendentes"], "faixas": faixas, "trace": v["trace"]}


# ------------------------------------------------------------------ interface (arquivos estáticos)
if FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
