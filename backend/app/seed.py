"""Dados de demonstração. TODOS FICTÍCIOS: empresas inventadas, CNPJs no padrão
00.000.1NN/0001-00 e CPFs 000.000.00N-NN, que não pertencem a ninguém."""

EMPRESA = "Distribuidora Limpa Fácil (fictícia)"
USUARIO = "Ricardo (persona fictícia)"

# faixa_anterior/mudou_em: retrato da semana anterior, para gerar os alertas da demo.
CLIENTES_DEMO = [
    {"id": "c1", "nome": "Restaurante Sabor da Serra", "documento": "00.000.101/0001-00", "valor_aberto": 8400.0,
     "proximo_vencimento": "2026-12-18", "limite_atual": 10000.0, "atraso_medio_dias": 19,
     "faixa_anterior": "atencao", "mudou_em": "2026-12-10"},
    {"id": "c2", "nome": "Mercadinho Vila Aurora", "documento": "00.000.102/0001-00", "valor_aberto": 5200.0,
     "proximo_vencimento": "2026-12-15", "limite_atual": 6000.0, "atraso_medio_dias": 6,
     "faixa_anterior": "estavel", "mudou_em": "2026-12-09"},
    {"id": "c10", "nome": "Bar e Petiscaria Esquina", "documento": "00.000.110/0001-00", "valor_aberto": 3150.0,
     "proximo_vencimento": "2026-12-20", "limite_atual": 4000.0, "atraso_medio_dias": 12,
     "faixa_anterior": "risco", "mudou_em": "2026-11-02"},
    {"id": "c3", "nome": "Lanchonete Ponto Certo", "documento": "00.000.103/0001-00", "valor_aberto": 2950.0,
     "proximo_vencimento": "2026-12-22", "limite_atual": 3000.0, "atraso_medio_dias": 0,
     "faixa_anterior": "atencao", "mudou_em": "2026-11-25"},
    {"id": "c5", "nome": "Padaria Trigo Dourado", "documento": "00.000.105/0001-00", "valor_aberto": 3700.0,
     "proximo_vencimento": "2026-12-16", "limite_atual": 5000.0, "atraso_medio_dias": 0,
     "faixa_anterior": "estavel", "mudou_em": "2026-12-08"},
    {"id": "c8", "nome": "Academia Corpo Ativo", "documento": "00.000.108/0001-00", "valor_aberto": 2400.0,
     "proximo_vencimento": "2026-12-28", "limite_atual": 3000.0, "atraso_medio_dias": 2,
     "faixa_anterior": "estavel", "mudou_em": "2026-12-06"},
    {"id": "c6", "nome": "Hotel Recanto Azul", "documento": "00.000.106/0001-00", "valor_aberto": 9800.0,
     "proximo_vencimento": "2026-12-30", "limite_atual": 12000.0, "atraso_medio_dias": 0},
    {"id": "c4", "nome": "Condomínio Jardim das Acácias", "documento": "00.000.104/0001-00", "valor_aberto": 6100.0,
     "proximo_vencimento": "2026-12-14", "limite_atual": 8000.0, "atraso_medio_dias": 1},
    {"id": "c9", "nome": "Clínica Sorriso Pleno", "documento": "00.000.109/0001-00", "valor_aberto": 4300.0,
     "proximo_vencimento": "2026-12-19", "limite_atual": 5000.0, "atraso_medio_dias": 0},
    {"id": "c12", "nome": "Pet Shop Quatro Patas", "documento": "00.000.112/0001-00", "valor_aberto": 2600.0,
     "proximo_vencimento": "2026-12-21", "limite_atual": 3000.0, "atraso_medio_dias": 2},
    {"id": "c7", "nome": "Mercearia Dois Irmãos", "documento": "00.000.107/0001-00", "valor_aberto": 1900.0,
     "proximo_vencimento": "2026-12-17", "limite_atual": 2500.0, "atraso_medio_dias": 0},
    {"id": "c11", "nome": "Escritório Contábil Exato", "documento": "00.000.111/0001-00", "valor_aberto": 1200.0,
     "proximo_vencimento": "2026-12-23", "limite_atual": 2000.0, "atraso_medio_dias": 0},
]

DOCUMENTOS_DEMO = [
    {"doc": "00.000.104/0001-00", "rotulo": "CNPJ fictício (sinal verde)"},
    {"doc": "00.000.103/0001-00", "rotulo": "CNPJ fictício (sinal amarelo)"},
    {"doc": "00.000.110/0001-00", "rotulo": "CNPJ fictício (sinal vermelho)"},
    {"doc": "000.000.001-91", "rotulo": "CPF fictício (verde)"},
    {"doc": "000.000.002-72", "rotulo": "CPF fictício (amarelo)"},
]

NOMES_CPF_DEMO = {"00000000191": "Comprador fictício A", "00000000272": "Comprador fictício B"}

# Planilha de exemplo, no formato "bagunçado" de um ERP, para o agente mapear as colunas.
CSV_EXEMPLO_NOME = "clientes_contas_a_receber_exemplo.csv"


def csv_exemplo() -> str:
    linhas = ["Razão Soc.;CNPJ/CPF;Vlr. Aberto;Dt Venc;Lim. Créd.;Atraso méd. (d);Obs"]
    obs = {"c6": "cliente antigo", "c1": "ligar antes do pedido"}
    for c in CLIENTES_DEMO:
        v = f"{c['valor_aberto']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        venc = "/".join(reversed(c["proximo_vencimento"].split("-")))
        linhas.append(f"{c['nome']};{c['documento']};{v};{venc};{int(c['limite_atual'])};{c['atraso_medio_dias']};{obs.get(c['id'], '')}")
    return "\n".join(linhas) + "\n"
