# Discovery: dores de PMEs para a Serasa Experian

> Agente: product-designer · Fonte: [doc no Claude](https://claude.ai/artifact/12wgjkpUxs9gmrGNddtbDw) · exportado em 11/12/2026

## Resumo executivo

**Recomendação:** atacar a dor de **vender a prazo no escuro**. A PME concede crédito ao próprio cliente por intuição e só descobre o calote quando o dinheiro já não entrou.

- **Por que agora:** 9,4 milhões de empresas inadimplentes em setembro de 2026, recorde, 95% delas micro e pequenas. As dívidas das famílias com mais de 90 dias subiram 28,7% em um ano, e esse calote chega ao caixa da PME.
- **Por que a Serasa:** é a dor em que os dados de pagamento de CPFs e CNPJs dão a maior vantagem. O portfólio já tem as peças (consulta, monitoramento, Recupera), mas elas são avulsas e ficam fora do momento da venda.
- **Por que essa e não outra:** teve a maior nota na matriz (4,70 de 5). A cobrança (D2) acabou de receber um agente de IA. Crédito (D3) e falta de clientes (D6) doem muito, mas a Serasa tem menos vantagem ali. Resolver D1 prepara o terreno para o crédito via PagueVeloz.
- **Próximo passo:** validar em 3 semanas com dados internos, 12 a 15 entrevistas e um protótipo de "limite sugerido na hora da venda".

## Escopo e premissas

Este discovery assume o desafio amplo: qual dor das pequenas e médias empresas (PMEs) a Serasa Experian deve atacar a seguir. Não houve briefing formal; se existir um, os critérios e a recomendação devem ser revistos contra ele.

- **Público:** micro, pequenas e médias empresas (de MEI a médio porte), com foco nas que vendem a prazo para outras empresas ou consumidores.
- **Base de evidências:** pesquisa secundária (indicadores públicos da Serasa Experian, Sebrae, Banco Central e imprensa) feita em dezembro de 2026. Nenhuma entrevista com cliente foi feita ainda.
- **Postura:** product design orientado a problema. A recomendação é uma hipótese forte para validar, não uma decisão de roadmap.

## Contexto: mercado e portfólio

As PMEs vivem em 2026 o pior momento de inadimplência da série histórica, com crédito caro e restrito. A Serasa Experian já tem peças para várias dores, mas vendidas como produtos avulsos.

### Mercado de PMEs no Brasil

- **Inadimplência recorde:** 9,4 milhões de empresas inadimplentes em setembro de 2026 (+12% em 12 meses), com R$ 247,8 bilhões em dívidas. Micro e pequenas são 95,2% delas e R$ 214,4 bilhões do valor ([Serasa Experian](https://serasaexperian.com.br/sala-de-imprensa/indicadores/novo-recorde-inadimplencia-das-empresas-chegou-a-94-milhoes-em-setembro-revela-serasa-experian)).
- **Setores mais expostos:** serviços (56,1% das inadimplentes) e comércio (31,9%). Ticket médio de cada dívida nas micro e pequenas: R$ 3.448.
- **Crédito caro e difícil:** juro médio do crédito livre para empresas de 25,2% a.a. em maio de 2026, e 61% dos donos de pequenos negócios que buscaram financiamento usaram empréstimo pessoal ([Forbes Brasil](https://forbes.com.br/forbes-money/2026/08/credito-pequenas-empresas-brasil/), citando Banco Central e Sebrae).
- **Sebrae, março de 2026 (8.273 respondentes):** principais dificuldades são falta de clientes (~35%), aumento de custos (~31%) e dívidas (~21%, em alta). Cerca de 1 em 4 buscou empréstimo e só ~43% conseguiu. 28% estão com dívidas em atraso ([Pulso dos Pequenos Negócios, 12ª ed.](https://datasebrae.com.br/wp-content/uploads/2026/05/Pulso-dos-Peq-Neg-12-ed_Principais-Resultados-v4.2.pdf)).
- **Caixa apertado:** 62% das PMEs operam com restrição de caixa e 38% relatam aumento da inadimplência dos próprios clientes (pesquisa G4 citada pela [Omie](https://www.omie.com.br/blog/pmes-aperto-caixa-pesquisa-g4-inadimplencia/), novembro de 2026; amostra não divulgada).
- **Efeito cascata:** dívidas com mais de 90 dias somaram R$ 371,1 bilhões no 3º trimestre de 2026, maior patamar desde 2011; as das famílias subiram 28,7% em um ano. O cliente final que não paga vira o caixa que falta na PME ([SBT News](https://sbtnews.sbt.com.br/colunas/nova-economia/vender-a-prazo-virou-um-risco-maior-para-pequenas-empresas), citando FecomercioSP).

### Portfólio atual da Serasa Experian para PMEs

| Solução | Dor que endereça | Observação |
| --- | --- | --- |
| [Consulta de CPF e CNPJ](https://www.serasaexperian.com.br/blog-pme/g2-solucoes-serasa/) | Saber se o cliente paga antes de vender | Pré-pago, consulta avulsa |
| [Monitoramento de clientes](https://www.serasaexperian.com.br/blog-pme/g2-solucoes-serasa/) | Saber quando um cliente piora | Alerta de mudanças |
| [Saúde do seu negócio](https://www.serasaexperian.com.br/blog-pme/g2-solucoes-serasa/) | Cuidar do CPF/CNPJ da empresa e dos sócios | Monitoramento próprio |
| [Serasa Recupera + agente de IA](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-lanca-agente-de-ia-que-recomenda-estrategia-de-cobranca-para-pmes/) | Receber o que já venceu | IA lançada em 3/12/2026; R$ 30 mi recuperados; 30% a 40% de recuperação |
| [Serasa Descomplica](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-lanca-solucao-de-gestao-financeira-com-ia-para-empoderar-pequenos-negocios-no-brasil/) | Organizar o fluxo de caixa | Open Finance, parceria com Celero (2025) |
| [PagueVeloz](https://www.serasaexperian.com.br/sala-de-imprensa/cobranca/pagueveloz-empresa-de-tecnologia-financeira-da-serasa-experian-estrutura-fidc-de-rdollar-2-bilhoes-com-itau-bba-para-expandir-credito-para-pmes/) | Pagamentos e crédito para PMEs | FIDC de R$ 2 bi com Itaú BBA (março de 2026) |

O portfólio cobre o antes (consulta), o durante (monitoramento) e o depois (cobrança) de uma venda a prazo, mas cada etapa é um produto separado que a PME precisa lembrar de usar.

## Mapa de dores

Sete dores aparecem nas evidências. Elas se concentram em três momentos: conseguir cliente, vender a prazo e receber, e ter caixa para operar.

| # | Dor (na voz do empreendedor) | Evidência principal | Força da evidência | O que a Serasa já tem |
| --- | --- | --- | --- | --- |
| D1 | "Vendo a prazo no escuro e só descubro o calote quando já é tarde" | 9,4 mi de empresas inadimplentes; 38% das PMEs viram a inadimplência dos clientes subir; dívidas de famílias +28,7% em 12 meses | Alta | Consulta e monitoramento avulsos, pouco usados no momento da venda (hipótese) |
| D2 | "Não consigo receber o que já venceu sem gastar tempo e queimar o cliente" | Recupera recupera 30% a 40%; ticket médio de R$ 931 (PF) | Alta | Serasa Recupera + agente de IA (dez/2026) |
| D3 | "Falta caixa e o crédito é caro ou negado" | 62% com caixa restrito; só ~43% obtêm empréstimo; juro de 25,2% a.a.; 61% usam crédito pessoal | Alta | PagueVeloz (crédito e pagamentos) |
| D4 | "Minha empresa está negativada e isso me trava" | 28% dos pequenos negócios com dívidas em atraso; 54% com dívidas acima de 30% dos custos | Alta | Limpa Nome, Saúde do seu negócio |
| D5 | "Não sei quanto tenho de caixa nem para onde vai o dinheiro" | 1 em 4 PMEs cita gestão financeira como preocupação (pesquisa Serasa, 313 PMEs) | Média | Serasa Descomplica |
| D6 | "Me faltam clientes" | Principal dificuldade para ~35% (Sebrae, mar/2026) | Alta | Pouco: prospecção não é foco do portfólio PME |
| D7 | "Tenho medo de golpe com boleto, Pix ou cliente falso" | Não levantada nesta rodada | Baixa | Antifraude (voltado a grandes empresas) |

D1 e D2 são a mesma jornada: o ciclo de recebíveis da venda a prazo. D1 é a causa que a PME ainda controla; D2 é o sintoma, quando o dinheiro já não veio. D3 e D4 são, em boa parte, consequências de D1 e D2: quem não recebe fica sem caixa, atrasa as próprias contas e perde acesso a crédito.

## Critérios de priorização

D1 (vender a prazo no escuro) lidera com 4,70 de 5, seguida de D2 (cobrança), com 4,10. As notas são julgamento do time a partir das evidências acima e devem ser recalibradas após as entrevistas.

**Critérios e pesos**

- **Intensidade (25%):** quanto a dor dói e com que frequência, pela evidência.
- **Alcance (20%):** quantas PMEs sentem a dor.
- **Direito de vencer (25%):** quanto os dados e ativos da Serasa dão vantagem real frente a bancos, ERPs e fintechs.
- **Lacuna no portfólio (15%):** espaço para valor novo, e não para repetir o que já foi lançado.
- **Viabilidade (15%):** esforço, risco regulatório e de capital para entregar em até 2 trimestres.

**Matriz (notas de 1 a 5)**

| Dor | Intensidade | Alcance | Direito de vencer | Lacuna | Viabilidade | Nota ponderada |
| --- | --- | --- | --- | --- | --- | --- |
| D1 Vender a prazo no escuro | 5 | 5 | 5 | 4 | 4 | **4,70** |
| D2 Receber o que venceu | 4 | 4 | 5 | 2 | 5 | 4,10 |
| D4 Empresa negativada | 4 | 4 | 4 | 3 | 4 | 3,85 |
| D6 Falta de clientes | 5 | 5 | 2 | 4 | 2 | 3,65 |
| D3 Falta de caixa e crédito | 5 | 4 | 3 | 3 | 2 | 3,55 |
| D7 Golpes e fraude | 3 | 3 | 4 | 3 | 3 | 3,25 |
| D5 Gestão de caixa | 3 | 4 | 2 | 2 | 3 | 2,80 |

D2 perde pontos em lacuna porque o agente de IA do Recupera acabou de ser lançado. D3 e D6 doem muito, mas a Serasa compete ali com bancos e plataformas de marketing, e o crédito exige capital e apetite a risco que a PagueVeloz ainda está construindo.

## Recomendação: atacar a venda a prazo no escuro (D1)

A dor a atacar é: **"a PME vende a prazo sem saber se o cliente vai pagar e só descobre o calote quando já é tarde"**. O alvo inicial são PMEs de serviços e comércio que vendem a prazo (boleto, crediário, faturamento B2B).

**Problema em uma frase:** a PME decide crédito para o próprio cliente todo dia, por intuição, porque consultar, monitorar e cobrar são três produtos avulsos fora do momento da venda.

### Justificativa de negócio

1. **Dor no pico:** inadimplência empresarial e das famílias em recorde, e 38% das PMEs já sentem o calote dos clientes subir. Cada R$ 50 mil não recebidos exigem cerca de R$ 500 mil em vendas para compensar, com margem de 10%.
2. **Vantagem que ninguém copia:** a Serasa tem o histórico de pagamento de CPFs e CNPJs, mais de 6,5 milhões de consultas por dia. Bancos e ERPs não têm essa visão do cliente da PME.
3. **Une o portfólio que já existe:** consulta, monitoramento, Recupera e Limpa Nome viram uma única jornada de recebíveis, com mais uso e receita recorrente em vez de compra pré-paga avulsa.
4. **Abre a porta para crédito (D3):** recebíveis com risco conhecido são a melhor garantia para antecipação via PagueVeloz e o FIDC de R$ 2 bi. Atacar D1 agora prepara a monetização de D3 depois.
5. **Previne D4:** PME que recebe em dia atrasa menos as próprias contas e preserva o próprio score.

### Hipóteses de solução a testar

São hipóteses para explorar no discovery, não um escopo fechado.

- **Limite sugerido na hora da venda:** ao gerar boleto, link de pagamento ou pedido, a PME vê um semáforo e um limite sugerido para aquele cliente.
- **Carteira de clientes monitorada:** a PME importa ou conecta a base (ERP, Open Finance, planilha) e recebe alertas quando um cliente piora, antes do vencimento.
- **Cobrança preventiva automática:** lembretes antes do vencimento e entrada automática no Recupera após o atraso, usando o agente de IA.
- **Preço por carteira:** assinatura por número de clientes monitorados, em vez de consulta avulsa.

### Hipóteses críticas (o que pode matar a recomendação)

- [ ] PMEs reconhecem a venda a prazo como causa do aperto de caixa, e não só "falta de clientes".
- [ ] Elas aceitam um passo a mais (ou uma integração) no momento da venda.
- [ ] A inadimplência evitada vale mais que o preço da assinatura, para um ticket médio de R$ 3,4 mil.
- [ ] Há canal de distribuição: ERP, maquininha ou banco parceiro, além do site.

### Métricas de sucesso

| Métrica | Tipo | Como medir |
| --- | --- | --- |
| Redução da inadimplência da carteira da PME | Resultado para o cliente | Atraso acima de 30 dias, antes e depois, vs. grupo de controle |
| % das vendas a prazo com consulta antes da venda | Adoção | Consultas por venda registrada |
| Clientes monitorados por PME | Engajamento | Tamanho médio da carteira ativa |
| Receita recorrente mensal por PME | Negócio | Assinaturas e upgrade para Recupera e crédito |
| Conversão para antecipação de recebíveis | Expansão | PMEs que usam PagueVeloz em 6 meses |

## Próximos passos do discovery

O próximo passo é validar D1 com clientes reais em duas a três semanas, antes de qualquer ideação de solução.

1. **Dados internos (semana 1):** cruzar a base de PMEs que compram consulta, monitoramento e Recupera. Quantas consultam antes de vender? Quantas só chegam ao Recupera depois do calote?
2. **Entrevistas (semanas 1 e 2):** 12 a 15 PMEs de serviços e comércio que vendem a prazo, misturando clientes e não clientes. Foco em como decidem dar prazo hoje e o que fazem quando o cliente atrasa.
3. **Teste de valor (semana 3):** protótipo de baixa fidelidade do "limite sugerido na hora da venda" com 5 PMEs, medindo intenção de uso e disposição a pagar.
4. **Decisão:** seguir, ajustar a dor ou voltar para D2 ou D4, conforme as hipóteses críticas.

**Perguntas em aberto**

- Existe um briefing ou desafio específico (segmento, meta de receita, produto) que muda os critérios?
- Qual a fatia de PMEs da base que vende a prazo, e com qual prazo médio?
- Quais canais de distribuição a Serasa já tem com ERPs, maquininhas e bancos?
- Qual o papel esperado da PagueVeloz no roadmap de 2027?

## Fontes

Páginas consultadas em 11 de dezembro de 2026.

- [Serasa Experian: inadimplência das empresas chega a 9,4 milhões em setembro (12/11/2026)](https://serasaexperian.com.br/sala-de-imprensa/indicadores/novo-recorde-inadimplencia-das-empresas-chegou-a-94-milhoes-em-setembro-revela-serasa-experian)
- [Serasa Experian: agente de IA que recomenda estratégia de cobrança para PMEs (03/12/2026)](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-lanca-agente-de-ia-que-recomenda-estrategia-de-cobranca-para-pmes/)
- [Serasa Experian: Serasa Descomplica, gestão financeira com IA (04/07/2025)](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-lanca-solucao-de-gestao-financeira-com-ia-para-empoderar-pequenos-negocios-no-brasil/)
- [Serasa Experian: soluções para PMEs](https://www.serasaexperian.com.br/blog-pme/g2-solucoes-serasa/)
- [Serasa Experian: PagueVeloz estrutura FIDC de R$ 2 bilhões com Itaú BBA (25/03/2026)](https://www.serasaexperian.com.br/sala-de-imprensa/cobranca/pagueveloz-empresa-de-tecnologia-financeira-da-serasa-experian-estrutura-fidc-de-rdollar-2-bilhoes-com-itau-bba-para-expandir-credito-para-pmes/)
- [Sebrae: Pulso dos Pequenos Negócios, 12ª edição (mar/2026)](https://datasebrae.com.br/wp-content/uploads/2026/05/Pulso-dos-Peq-Neg-12-ed_Principais-Resultados-v4.2.pdf)
- [Forbes Brasil: crédito para pequenas empresas (25/08/2026)](https://forbes.com.br/forbes-money/2026/08/credito-pequenas-empresas-brasil/)
- [Omie: PMEs com aperto de caixa, pesquisa G4 (26/11/2026)](https://www.omie.com.br/blog/pmes-aperto-caixa-pesquisa-g4-inadimplencia/)
- [SBT News: vender a prazo virou um risco maior para pequenas empresas (25/11/2026)](https://sbtnews.sbt.com.br/colunas/nova-economia/vender-a-prazo-virou-um-risco-maior-para-pequenas-empresas)
