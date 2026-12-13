"""Modelo de risco: decide o sinal, o limite e as parcelas. NÃO é o modelo de linguagem.

Escolha: regressão logística com coeficientes explícitos (pesos de especialista), calibrada
pela taxa pública de inadimplência do Banco Central, que entra como intercepto.

Por que não LightGBM (sugerido no doc 02b): não há dados reais de pagamento para treinar
nada; um modelo "treinado" em dados inventados só pareceria mais sofisticado. O modelo
linear é auditável linha a linha e a contribuição de cada fator, coef × (x − referência),
é exatamente o valor SHAP de um modelo linear com features independentes. Os coeficientes
são premissas documentadas no README, a recalibrar com dados reais.

Variáveis vedadas pelo art. 7º-A da Lei 12.414 (origem social e étnica, saúde, sexo,
convicções etc.) não existem neste modelo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .util import brl

VERSAO = "risco-logit v0.2 (pesos de especialista, intercepto calibrado pelo Banco Central)"

# Limiares de probabilidade de atraso
LIMIAR_VERDE = 0.06
LIMIAR_AMARELO = 0.15

PARCELAS_MAX = {"verde": 6, "amarelo": 3, "vermelho": 0}
FATOR_LIMITE = {"verde": 1.0, "amarelo": 0.5, "vermelho": 0.0}
FAIXA = {"verde": "estavel", "amarelo": "atencao", "vermelho": "risco"}


@dataclass
class Fator:
    chave: str
    coef: float
    ref: float
    origem: str  # "simulado" | "publico" | "planilha"


FATORES = [
    Fator("score", -0.008, 650, "simulado"),
    Fator("negativacao", 1.6, 0, "simulado"),
    Fator("protestos", 1.2, 0, "simulado"),
    Fator("score_caiu", 0.5, 0, "simulado"),
    Fator("atrasos_12m", 0.6, 0, "simulado"),
    Fator("atraso_medio_dias", 0.06, 3, "planilha"),
    Fator("idade_anos", -0.12, 5, "publico"),
    Fator("situacao_irregular", 2.0, 0, "publico"),
    Fator("sancionada", 1.5, 0, "publico"),
]


def _logit(p: float) -> float:
    return math.log(p / (1 - p))


def _texto(chave: str, x: float, aumenta: bool) -> str:
    if chave == "score":
        faixa = "baixa" if x < 450 else "média" if x < 700 else "boa"
        return f"Score em faixa {faixa} ({int(x)} de 1000)"
    if chave == "negativacao":
        return "Negativação ativa"
    if chave == "protestos":
        n = int(x)
        return f"{n} protesto registrado" if n == 1 else f"{n} protestos registrados"
    if chave == "score_caiu":
        return "Score caiu de faixa no último mês"
    if chave == "atrasos_12m":
        n = int(x)
        return f"{n} atraso acima de 30 dias nos últimos 12 meses" if n == 1 else f"{n} atrasos acima de 30 dias nos últimos 12 meses"
    if chave == "atraso_medio_dias":
        return f"Atraso médio com você: {int(x)} dias" if x > 0 else "Paga você em dia"
    if chave == "idade_anos":
        if x < 1:
            meses = max(1, round(x * 12))
            return f"Empresa aberta há {meses} {'mês' if meses == 1 else 'meses'}"
        anos = int(x)
        if anos >= 20:  # a feature é limitada em 20 anos
            return "Empresa aberta há 20 anos ou mais"
        return f"Empresa aberta há {anos} {'ano' if anos == 1 else 'anos'}"
    if chave == "situacao_irregular":
        return "Situação cadastral irregular na Receita Federal"
    if chave == "sancionada":
        return "Consta em cadastro de sanções do governo (CEIS/CNEP)"
    return chave


def montar_features(credito: dict | None, publico: dict | None, planilha: dict | None) -> dict[str, float]:
    """Junta as fontes num vetor de features. Fonte ausente = fator fica de fora (não vira zero)."""
    f: dict[str, float] = {}
    if credito:
        f["score"] = float(credito.get("score", 650))
        f["negativacao"] = 1.0 if credito.get("negativacao") else 0.0
        f["protestos"] = float(min(int(credito.get("protestos", 0)), 3))
        f["score_caiu"] = 1.0 if credito.get("score_caiu") else 0.0
        f["atrasos_12m"] = float(min(int(credito.get("atrasos_12m", 0)), 3))
    if publico:
        if publico.get("idade_anos") is not None:
            f["idade_anos"] = float(min(max(publico["idade_anos"], 0), 20))
        if publico.get("situacao"):
            f["situacao_irregular"] = 0.0 if publico["situacao"].upper() == "ATIVA" else 1.0
        if publico.get("sancionada") is not None:
            f["sancionada"] = 1.0 if publico["sancionada"] else 0.0
    if planilha and planilha.get("atraso_medio_dias") is not None:
        f["atraso_medio_dias"] = float(min(max(planilha["atraso_medio_dias"], 0), 90))
    return f


def calcular(
    *,
    tipo: str,
    features: dict[str, float],
    taxa_base_pct: float,
    valor: float | None = None,
    parcelas: int | None = None,
    limite_referencia: float | None = None,
) -> dict:
    """Probabilidade de atraso, sinal, limite, parcelas e motivos (contribuições SHAP)."""
    intercepto = _logit(min(max(taxa_base_pct / 100, 0.001), 0.5))
    contribs = []
    z = intercepto
    for fat in FATORES:
        if fat.chave not in features:
            continue
        x = features[fat.chave]
        c = fat.coef * (x - fat.ref)
        z += c
        contribs.append((fat, x, c))
    prob = 1 / (1 + math.exp(-z))
    sinal = "verde" if prob < LIMIAR_VERDE else "amarelo" if prob < LIMIAR_AMARELO else "vermelho"

    relevantes = [t for t in contribs if abs(t[2]) >= 0.1]
    relevantes.sort(key=lambda t: abs(t[2]), reverse=True)
    maior = max((abs(t[2]) for t in relevantes), default=1.0)
    motivos = [
        {
            "fator": fat.chave,
            "texto": _texto(fat.chave, x, c > 0),
            "direcao": "aumenta" if c > 0 else "reduz",
            "peso": round(abs(c) / maior, 2),
            "contribuicao": round(c, 3),
            "origem": fat.origem,
        }
        for fat, x, c in relevantes[:5]
    ]

    # Limite: capacidade de referência (limite atual do cliente ou função do score) × fator do sinal.
    score = features.get("score", 650)
    if limite_referencia is None:
        limite_referencia = (10000 if tipo == "CNPJ" else 3000) * score / 1000
    limite = math.floor(limite_referencia * FATOR_LIMITE[sinal] / 100) * 100
    pmax = PARCELAS_MAX[sinal]

    out = {
        "versao": VERSAO,
        "prob_atraso": round(prob, 3),
        "sinal": sinal,
        "faixa": FAIXA[sinal],
        "limite_sugerido": float(limite),
        "parcelas_max": pmax,
        "motivos": motivos,
        "taxa_base_pct": taxa_base_pct,
    }
    if valor is not None and parcelas is not None:
        out.update(condicoes(sinal, limite, pmax, valor, parcelas))
    return out


def condicoes(sinal: str, limite: float, pmax: int, valor: float, parcelas: int) -> dict:
    """Compara a proposta da PME com o sugerido e monta a alternativa de pagamento."""
    dentro = sinal != "vermelho" and valor <= limite and parcelas <= pmax
    alternativa = None
    if sinal == "vermelho":
        alternativa = {"tipo": "a_vista", "descricao": "pagamento à vista (Pix ou cartão)", "entrada": valor,
                       "parcelas": 0, "valor_parcela": 0.0}
    elif not dentro:
        entrada = round(max(0.0, valor - limite), 2)
        np_ = max(1, min(parcelas, pmax))
        vp = round((valor - entrada) / np_, 2)
        desc = (f"entrada de {brl(entrada)} no Pix + " if entrada > 0 else "") + f"{np_}x de {brl(vp)} no boleto"
        alternativa = {"tipo": "entrada_e_parcelas", "descricao": desc, "entrada": entrada, "meio_entrada": "pix",
                       "parcelas": np_, "valor_parcela": vp, "meio_parcelas": "boleto"}
    return {"dentro_do_sugerido": dentro, "alternativa": alternativa}
