/*
 * mock-data.js
 * Vira no Next.js: fixtures de teste (ex.: `lib/fixtures.ts`) e o formato de
 * resposta dos endpoints descritos em docs/2-refinamento/02c-ux.md, seção "Mapa para o construtor".
 * TODOS os dados são fictícios: CNPJs/CPFs no padrão 00.000.1NN/0001-00 e
 * 000.000.00N-NN não pertencem a ninguém; nomes de empresas inventados.
 * Datas de "hoje" fixadas em 11/12/2026 para a demo.
 */
window.MOCK = (function () {
  var HOJE = "11/12/2026";

  // Fontes reutilizáveis. tipo: "publico" (API real) | "simulado" (provedor simulado) | "planilha" (dado do usuário)
  function fCnpja(hora, resumo) { return { nome: "CNPJá (cadastro do CNPJ)", tipo: "publico", data: HOJE + " " + hora, resumo: resumo }; }
  function fTransp(hora, resumo) { return { nome: "Portal da Transparência (CEIS/CNEP)", tipo: "publico", data: HOJE + " " + hora, resumo: resumo }; }
  function fDiario(hora, resumo) { return { nome: "Querido Diário (diários oficiais)", tipo: "publico", data: HOJE + " " + hora, resumo: resumo }; }
  function fBC(resumo) { return { nome: "Banco Central (inadimplência por setor)", tipo: "publico", data: "série mensal, ref. 10/2026", resumo: resumo }; }
  function fSim(hora, resumo) { return { nome: "Provedor de crédito simulado (score, negativação, protesto)", tipo: "simulado", data: HOJE + " " + hora, resumo: resumo }; }
  function fPlan(resumo) { return { nome: "Sua planilha importada", tipo: "planilha", data: "importada em 09/12/2026", resumo: resumo }; }

  // direcao: "aumenta" (aumenta o risco) | "reduz" (reduz o risco). peso: 0 a 1 (SHAP normalizado)
  var clientes = [
    { id: "c1", nome: "Restaurante Sabor da Serra", cnpj: "00.000.101/0001-00", faixa: "risco", faixaAnterior: "atencao", mudouEm: "10/12/2026",
      valorAberto: 8400, proximoVencimento: "18/12/2026", limiteAtual: 10000, limiteSugerido: 0,
      explicacao: "Este cliente passou para risco porque apareceu um protesto recente e ele vem atrasando mais os boletos com você. Ele é uma empresa antiga, o que ajuda, mas não compensa os dois sinais.",
      motivos: [
        { texto: "Protesto registrado há 5 dias", direcao: "aumenta", peso: 0.9, tipo: "simulado" },
        { texto: "Atraso médio com você subiu de 4 para 19 dias", direcao: "aumenta", peso: 0.6, tipo: "planilha" },
        { texto: "Empresa aberta há 9 anos", direcao: "reduz", peso: 0.3, tipo: "publico" }
      ],
      acao: "Peça pagamento à vista (Pix) nos próximos pedidos até o protesto ser resolvido.",
      fontes: [fCnpja("06:02", "Situação ativa, aberta em 2017, CNAE 5611-2/01"), fTransp("06:02", "Nenhuma sanção encontrada"), fSim("06:03", "1 protesto, score em queda"), fPlan("8 boletos, 3 pagos com atraso")] },
    { id: "c2", nome: "Mercadinho Vila Aurora", cnpj: "00.000.102/0001-00", faixa: "risco", faixaAnterior: "estavel", mudouEm: "09/12/2026",
      valorAberto: 5200, proximoVencimento: "15/12/2026", limiteAtual: 6000, limiteSugerido: 0,
      explicacao: "A Receita Federal mostra este CNPJ como inapto desde 02/12/2026. Empresa inapta pode ter dificuldade para operar e pagar. Vale falar com o cliente antes de mandar mercadoria.",
      motivos: [
        { texto: "Situação cadastral inapta desde 02/12/2026", direcao: "aumenta", peso: 1.0, tipo: "publico" },
        { texto: "Score caiu de faixa no último mês", direcao: "aumenta", peso: 0.5, tipo: "simulado" }
      ],
      acao: "Suspenda vendas a prazo até o cliente regularizar o CNPJ. Venda só com pagamento à vista.",
      fontes: [fCnpja("06:02", "Situação INAPTA desde 02/12/2026"), fTransp("06:02", "Nenhuma sanção encontrada"), fSim("06:03", "Score caiu de faixa")] },
    { id: "c10", nome: "Bar e Petiscaria Esquina", cnpj: "00.000.110/0001-00", faixa: "risco", faixaAnterior: "risco", mudouEm: "02/11/2026",
      valorAberto: 3150, proximoVencimento: "20/12/2026", limiteAtual: 4000, limiteSugerido: 0,
      explicacao: "A empresa aparece no cadastro de empresas punidas do governo (CEIS) e tem negativação ativa. Os dois sinais juntos indicam risco alto de não pagamento.",
      motivos: [
        { texto: "Consta no CEIS (empresas inidôneas e suspensas)", direcao: "aumenta", peso: 0.8, tipo: "publico" },
        { texto: "Negativação ativa", direcao: "aumenta", peso: 0.7, tipo: "simulado" }
      ],
      acao: "Venda só à vista e acompanhe os boletos em aberto.",
      fontes: [fCnpja("06:02", "Situação ativa"), fTransp("06:02", "1 registro no CEIS"), fSim("06:03", "Negativação ativa")] },
    { id: "c3", nome: "Lanchonete Ponto Certo", cnpj: "00.000.103/0001-00", faixa: "atencao", faixaAnterior: "atencao", mudouEm: "25/11/2026",
      valorAberto: 2950, proximoVencimento: "22/12/2026", limiteAtual: 3000, limiteSugerido: 2000,
      explicacao: "A empresa é nova (5 meses) e o setor de alimentação tem inadimplência acima da média. Ainda não há atraso com você, então vale vender com limite menor.",
      motivos: [
        { texto: "Empresa aberta há 5 meses", direcao: "aumenta", peso: 0.6, tipo: "publico" },
        { texto: "Setor de alimentação com inadimplência acima da média", direcao: "aumenta", peso: 0.4, tipo: "publico" },
        { texto: "Sem atrasos com você até agora", direcao: "reduz", peso: 0.3, tipo: "planilha" }
      ],
      acao: "Mantenha o limite em até R$ 2.000 e prefira parcelas curtas.",
      fontes: [fCnpja("06:02", "Ativa, aberta em 07/2026"), fTransp("06:02", "Nenhuma sanção"), fBC("Alimentação acima da média"), fSim("06:03", "Sem negativação")] },
    { id: "c5", nome: "Padaria Trigo Dourado", cnpj: "00.000.105/0001-00", faixa: "atencao", faixaAnterior: "estavel", mudouEm: "08/12/2026",
      valorAberto: 3700, proximoVencimento: "16/12/2026", limiteAtual: 5000, limiteSugerido: 3500,
      explicacao: "O score deste cliente caiu de faixa este mês. Ele ainda paga você em dia, por isso o sinal é de atenção, não de risco.",
      motivos: [
        { texto: "Score caiu de faixa este mês", direcao: "aumenta", peso: 0.5, tipo: "simulado" },
        { texto: "Paga você em dia há 2 anos", direcao: "reduz", peso: 0.5, tipo: "planilha" }
      ],
      acao: "Acompanhe o próximo vencimento. Não aumente o limite agora.",
      fontes: [fCnpja("06:02", "Ativa"), fTransp("06:02", "Nenhuma sanção"), fSim("06:03", "Score caiu de faixa")] },
    { id: "c8", nome: "Academia Corpo Ativo", cnpj: "00.000.108/0001-00", faixa: "atencao", faixaAnterior: "estavel", mudouEm: "06/12/2026",
      valorAberto: 2400, proximoVencimento: "28/12/2026", limiteAtual: 3000, limiteSugerido: 2500,
      explicacao: "Encontramos uma menção a esta empresa num diário oficial municipal, sobre cobrança de imposto. Isso pode indicar aperto de caixa.",
      motivos: [
        { texto: "Menção em diário oficial: cobrança de ISS", direcao: "aumenta", peso: 0.5, tipo: "publico" },
        { texto: "Empresa aberta há 6 anos", direcao: "reduz", peso: 0.2, tipo: "publico" }
      ],
      acao: "Confirme o próximo pagamento antes de liberar novo pedido.",
      fontes: [fCnpja("06:02", "Ativa"), fDiario("06:02", "1 menção em 04/12/2026"), fSim("06:03", "Sem negativação")] },
    { id: "c6", nome: "Hotel Recanto Azul", cnpj: "00.000.106/0001-00", faixa: "estavel", valorAberto: 9800, proximoVencimento: "30/12/2026", limiteAtual: 12000, limiteSugerido: 12000,
      explicacao: "Nada mudou: empresa antiga, sem sanções e pagando em dia.", motivos: [{ texto: "Paga você em dia há 3 anos", direcao: "reduz", peso: 0.6, tipo: "planilha" }],
      acao: "Nenhuma ação necessária.", fontes: [fCnpja("06:02", "Ativa"), fTransp("06:02", "Nenhuma sanção"), fSim("06:03", "Sem negativação")] },
    { id: "c4", nome: "Condomínio Jardim das Acácias", cnpj: "00.000.104/0001-00", faixa: "estavel", valorAberto: 6100, proximoVencimento: "14/12/2026", limiteAtual: 8000, limiteSugerido: 8000,
      explicacao: "Nada mudou: sem sanções, sem negativação e pagando em dia.", motivos: [{ texto: "Sem negativação nem protesto", direcao: "reduz", peso: 0.5, tipo: "simulado" }],
      acao: "Nenhuma ação necessária.", fontes: [fCnpja("06:02", "Ativa"), fTransp("06:02", "Nenhuma sanção"), fSim("06:03", "Sem negativação")] },
    { id: "c9", nome: "Clínica Sorriso Pleno", cnpj: "00.000.109/0001-00", faixa: "estavel", valorAberto: 4300, proximoVencimento: "19/12/2026", limiteAtual: 5000, limiteSugerido: 5000,
      explicacao: "Nada mudou.", motivos: [{ texto: "Empresa aberta há 12 anos", direcao: "reduz", peso: 0.4, tipo: "publico" }],
      acao: "Nenhuma ação necessária.", fontes: [fCnpja("06:02", "Ativa"), fSim("06:03", "Sem negativação")] },
    { id: "c12", nome: "Pet Shop Quatro Patas", cnpj: "00.000.112/0001-00", faixa: "estavel", valorAberto: 2600, proximoVencimento: "21/12/2026", limiteAtual: 3000, limiteSugerido: 3000,
      explicacao: "Nada mudou.", motivos: [{ texto: "Sem negativação nem protesto", direcao: "reduz", peso: 0.4, tipo: "simulado" }],
      acao: "Nenhuma ação necessária.", fontes: [fCnpja("06:02", "Ativa"), fSim("06:03", "Sem negativação")] },
    { id: "c7", nome: "Mercearia Dois Irmãos", cnpj: "00.000.107/0001-00", faixa: "estavel", valorAberto: 1900, proximoVencimento: "17/12/2026", limiteAtual: 2500, limiteSugerido: 2500,
      explicacao: "Nada mudou.", motivos: [{ texto: "Paga você em dia", direcao: "reduz", peso: 0.4, tipo: "planilha" }],
      acao: "Nenhuma ação necessária.", fontes: [fCnpja("06:02", "Ativa"), fSim("06:03", "Sem negativação")] },
    { id: "c11", nome: "Escritório Contábil Exato", cnpj: "00.000.111/0001-00", faixa: "estavel", valorAberto: 1200, proximoVencimento: "23/12/2026", limiteAtual: 2000, limiteSugerido: 2000,
      explicacao: "Nada mudou.", motivos: [{ texto: "Empresa aberta há 15 anos", direcao: "reduz", peso: 0.4, tipo: "publico" }],
      acao: "Nenhuma ação necessária.", fontes: [fCnpja("06:02", "Ativa"), fSim("06:03", "Sem negativação")] }
  ];

  // Sinal Verde: respostas pré-calculadas por documento (só dígitos). Qualquer outro documento = fora do escopo do protótipo.
  var sinais = {
    "00000104000100": { nome: "Condomínio Jardim das Acácias", tipoDoc: "CNPJ", sinal: "verde", limite: 8000, parcelasMax: 6, prob: 0.04,
      motivos: [{ texto: "Sem negativação nem protesto", direcao: "reduz", peso: 0.5, tipo: "simulado" }, { texto: "Paga você em dia há 2 anos", direcao: "reduz", peso: 0.5, tipo: "planilha" }],
      explicacao: "Cliente com bom histórico e sem sinais de alerta. Pode vender a prazo dentro do limite.",
      fontes: [fCnpja("10:41", "Ativa, aberta em 2009"), fTransp("10:41", "Nenhuma sanção"), fSim("10:41", "Sem negativação")] },
    "00000103000100": { nome: "Lanchonete Ponto Certo", tipoDoc: "CNPJ", sinal: "amarelo", limite: 2000, parcelasMax: 3, prob: 0.14,
      motivos: clientes[3].motivos, explicacao: clientes[3].explicacao,
      fontes: [fCnpja("10:41", "Ativa, aberta em 07/2026"), fTransp("10:41", "Nenhuma sanção"), fBC("Alimentação acima da média"), fSim("10:41", "Sem negativação")] },
    "00000110000100": { nome: "Bar e Petiscaria Esquina", tipoDoc: "CNPJ", sinal: "vermelho", limite: 0, parcelasMax: 0, prob: 0.41,
      motivos: clientes[2].motivos, explicacao: clientes[2].explicacao,
      fontes: [fCnpja("10:41", "Ativa"), fTransp("10:41", "1 registro no CEIS"), fSim("10:41", "Negativação ativa")] },
    "00000000191": { nome: "Comprador fictício A", tipoDoc: "CPF", sinal: "verde", limite: 1500, parcelasMax: 5, prob: 0.05,
      motivos: [{ texto: "Sem negativação", direcao: "reduz", peso: 0.6, tipo: "simulado" }, { texto: "Score em faixa boa", direcao: "reduz", peso: 0.4, tipo: "simulado" }],
      explicacao: "Sem sinais de alerta no histórico de crédito (dado simulado). Pode vender a prazo dentro do limite.",
      fontes: [fSim("10:41", "Score em faixa boa, sem negativação")] },
    "00000000272": { nome: "Comprador fictício B", tipoDoc: "CPF", sinal: "amarelo", limite: 800, parcelasMax: 3, prob: 0.16,
      motivos: [{ texto: "1 atraso acima de 30 dias no último ano", direcao: "aumenta", peso: 0.6, tipo: "simulado" }, { texto: "Sem negativação ativa", direcao: "reduz", peso: 0.3, tipo: "simulado" }],
      explicacao: "Houve um atraso longo no último ano (dado simulado). Venda com valor menor ou peça uma entrada.",
      fontes: [fSim("10:41", "1 atraso > 30 dias em 12 meses")] }
  };

  var documentosDemo = [
    { doc: "00.000.104/0001-00", rotulo: "CNPJ fictício (sinal verde)" },
    { doc: "00.000.103/0001-00", rotulo: "CNPJ fictício (sinal amarelo)" },
    { doc: "00.000.110/0001-00", rotulo: "CNPJ fictício (sinal vermelho)" },
    { doc: "000.000.001-91", rotulo: "CPF fictício (verde)" },
    { doc: "000.000.002-72", rotulo: "CPF fictício (amarelo)" }
  ];

  // Importação: o que o modelo de linguagem "propõe" para a planilha de exemplo.
  var importacao = {
    arquivo: "clientes_contas_a_receber_exemplo.xlsx", linhas: 12,
    mapeamento: [
      { coluna: "Razão Soc.", exemplo: "Restaurante Sabor da Serra", campo: "nome", confianca: "alta" },
      { coluna: "CNPJ/CPF", exemplo: "00.000.101/0001-00", campo: "documento", confianca: "alta" },
      { coluna: "Vlr. Aberto", exemplo: "8.400,00", campo: "valorAberto", confianca: "alta" },
      { coluna: "Dt Venc", exemplo: "18/12/2026", campo: "vencimento", confianca: "media" },
      { coluna: "Lim. Créd.", exemplo: "10.000", campo: "limiteAtual", confianca: "media" },
      { coluna: "Obs", exemplo: "cliente antigo", campo: "ignorar", confianca: "baixa" }
    ],
    campos: [
      { id: "nome", rotulo: "Nome do cliente" }, { id: "documento", rotulo: "CNPJ ou CPF" },
      { id: "valorAberto", rotulo: "Valor em aberto (R$)" }, { id: "vencimento", rotulo: "Próximo vencimento" },
      { id: "limiteAtual", rotulo: "Limite atual (R$)" }, { id: "ignorar", rotulo: "Não importar esta coluna" }
    ]
  };

  return {
    hoje: HOJE,
    empresa: "Distribuidora Limpa Fácil (fictícia)",
    usuario: "Ricardo (persona fictícia)",
    atualizadoEm: HOJE + " 06:03",
    cota: { usadas: 12, total: 50 },
    clientes: clientes,
    sinais: sinais,
    documentosDemo: documentosDemo,
    importacao: importacao,
    modelo: { risco: "risco-lgbm v0.1 (base sintética)", linguagem: "modelo de linguagem (a definir pelo arquiteto)" }
  };
})();
