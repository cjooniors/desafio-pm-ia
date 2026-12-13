# Sinal Verde: avaliação de viabilidade técnica

> Agente: arquiteto · Fonte: [doc no Claude](https://claude.ai/artifact/1Jz4Xjupze5gyXvL4jhJYo) · exportado em 11/12/2026
> Observação: o diagrama de arquitetura do doc original não é exportável; veja-o no link acima.

## Resumo executivo

**Veredito: viável, com risco técnico baixo e risco de produto e regulatório médio.** O motor de decisão do Sinal Verde já existe: o [Serasa Recomenda](https://www.serasaexperian.com.br/solucoes/recomenda) entrega limite sugerido, parcelamento, termômetro de risco e os critérios usados, para CPF e CNPJ, e já roda dentro do ERP da Conta Azul desde março de 2024. O trabalho novo está no canal (WhatsApp, app, maquininha), no registro da venda e no desenho de conformidade.

- **Dados:** suficientes para o MVP. Score, histórico de pagamento e Cadastro Positivo já estão na Serasa; o histórico do comprador com a própria loja só existe depois que a loja registra vendas.
- **Base legal:** a Lei do Cadastro Positivo permite usar os dados do bureau para "subsidiar a concessão ou extensão de crédito e a realização de venda a prazo" ([Lei 12.414, art. 7º](https://www.planalto.gov.br/ccivil_03/_Ato2011-2014/2011/lei/L12414.htm)), que é exatamente o caso de uso.
- **Pontos de atenção:** explicar os motivos do sinal e oferecer revisão (art. 5º da mesma lei e art. 20 da LGPD), impedir que o bot vire uma "consulta de CPF" barata usada para outros fins, e definir como o Sinal Verde convive com o Recomenda sem canibalizá-lo.
- **MVP:** bot de WhatsApp sobre o Recomenda, para lojistas que já são clientes Serasa, em cerca de 10 a 12 semanas com um squad de 6 a 7 pessoas (estimativa, detalhada adiante).

Esta avaliação foi feita sem acesso a sistemas internos da Serasa. Tudo que depende de APIs, contratos e custos internos está marcado como suposição.

## Contexto: a dor e a proposta

O Sinal Verde ataca a dor priorizada no [discovery](../1-discovery/01-discovery.md): a PME vende a prazo no escuro e só descobre o calote quando a parcela atrasa. A [Proposta 1](../1-discovery/01b-personas-e-propostas.md) põe um sinal verde, amarelo ou vermelho e um limite sugerido no lugar onde a venda acontece, em segundos.

- **Persona principal:** Marta, lojista de crediário, decide "no olho" porque a consulta avulsa é cara, lenta e fica fora do balcão.
- **Fluxo proposto:** a lojista digita CPF ou CNPJ e o valor; recebe sinal, limite em reais e parcelas máximas; se vender, registra as parcelas, que alimentam o Radar (P2) e a Régua (P3).
- **Requisitos que guiam a arquitetura:** resposta em poucos segundos; canal que a lojista já usa (WhatsApp, celular, maquininha); recomendação apresentada como condição de pagamento, não como nota do cliente; decisão final sempre da lojista.

A Proposta 4 (Venda Segura) junta Sinal Verde e Régua Gentil. Esta avaliação cobre o Sinal Verde, mas a arquitetura foi desenhada para que o registro da venda sirva às duas.

## Dados e integrações

Todas as peças de dados e quase todas as integrações já existem no grupo Serasa Experian; nenhuma precisa ser construída do zero para o MVP. O que falta confirmar internamente é se o Recomenda está exposto por API, com que latência e a que custo por consulta.

| Peça | O que entrega ao Sinal Verde | Situação pública | Viabilidade | Suposição ou dúvida |
| --- | --- | --- | --- | --- |
| [Serasa Recomenda](https://www.serasaexperian.com.br/solucoes/recomenda) | Limite sugerido, limite de parcela, termômetro de risco, tipo de pagamento ideal, critérios da análise | Em produção para CPF e CNPJ; integrado ao ERP da [Conta Azul](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-e-conta-azul-firmam-parceria-para-simplificar-os-processos-de-venda-das-pmes/) (03/2024) | Alta | A integração com a Conta Azul indica uma API, mas ela não é documentada publicamente |
| [Serasa Score e relatórios de crédito](https://www.serasaexperian.com.br/portal-integracao/) | Score, pendências, protestos, Cadastro Positivo | APIs documentadas no portal de integração: HTTPS POST, TLS 1.2+, login e senha, homologação por 90 dias | Alta | Plano B caso o Recomenda não tenha API: montar a regra de limite sobre o score |
| Histórico do comprador com a loja | Comportamento de pagamento daquele cliente naquela loja | Não existe; nasce do registro de vendas do Sinal Verde | Média | Leva meses para acumular; tem regras próprias (ver Regulatório) |
| [Serasa Recupera + agente de IA](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-lanca-agente-de-ia-que-recomenda-estrategia-de-cobranca-para-pmes/) | Cobrança amigável ou negativação das parcelas vencidas | Lançado em 03/12/2026; nenhuma API pública citada | Média | No MVP, a lojista aciona o Recupera manualmente pelo portal |
| [PagueVeloz](https://www.serasaexperian.com.br/sala-de-imprensa/cobranca/pagueveloz-empresa-de-tecnologia-financeira-da-serasa-experian-estrutura-fidc-de-rdollar-2-bilhoes-com-itau-bba-para-expandir-credito-para-pmes/) | Boleto e Pix das parcelas, maquininha como canal, antecipação depois | Conta digital, boleto, Pix e maquininha com antecipação ([Finsiders](https://finsidersbrasil.com.br/reportagem-exclusiva-fintechs/a-estrategia-da-pagueveloz-para-atrair-os-pmes-incluindo-novas-parcerias)); FIDC de R$ 2 bi | Média | Fora do MVP; sem documentação de API pública encontrada |
| [WhatsApp Business Platform](https://developers.facebook.com/docs/whatsapp/pricing) | Canal do MVP | Cobrança por mensagem desde 01/07/2025; mensagens de serviço dentro da janela aberta pelo usuário são gratuitas | Alta | Supondo que a Serasa já tenha conta oficial e um provedor (BSP) |

Três consequências para o produto:

1. **Custo do canal é quase zero no fluxo principal.** Como é a lojista quem inicia a conversa, as respostas do bot caem na janela de atendimento gratuita. Paga-se só por mensagens proativas, como lembretes da Régua.
2. **O custo que importa é o da consulta ao bureau.** O preço do "sinal simplificado" da proposta depende de um custo interno por chamada do Recomenda ou do score, que não é público.
3. **O diferencial "histórico com a loja" não existe no dia 1.** O MVP deve vender o sinal do bureau e tratar o histórico próprio como evolução.

## Arquitetura de alto nível

O Sinal Verde é uma camada fina de canal, regra e registro sobre serviços que a Serasa já opera. A única peça com lógica de decisão nova é o motor do sinal, que traduz a resposta do Recomenda em verde, amarelo ou vermelho, limite, motivos e uma alternativa de pagamento.

*[Diagrama no doc original: arquitetura do Sinal Verde · canais, camada nova e serviços existentes]*

A lojista fala com o bot; o gateway confere contrato, identidade e valor da venda; o motor consulta o Recomenda (ou o score, no plano B) e responde; a venda registrada vira evento para o Radar, a Régua e, nas fases seguintes, o Recupera e a PagueVeloz.

- **Gateway e acesso:** vincula o número de WhatsApp ao CNPJ com contrato, autentica por OTP, aplica limite diário e exige o valor da venda em toda consulta.
- **Motor do sinal:** regra versionada e configurável por segmento; guarda a versão usada em cada resposta; cache de poucos minutos por CPF e loja para não cobrar duas vezes a mesma venda.
- **Registro de vendas:** base única de vendas e parcelas por loja, origem dos dados do Radar e da Régua; publica eventos (venda criada, parcela vencida, parcela paga).
- **Auditoria e pacote:** registra quem consultou, quando, para qual venda e o que foi respondido; controla a cota do pacote mensal e alimenta a cobrança.
- **Metas não funcionais (suposição):** resposta em até 3 s no p95 do bot; disponibilidade de 99,5% no horário comercial; dados do comprador fora das mensagens além do mínimo.

## Requisitos regulatórios

O caso de uso tem base legal clara; o trabalho está em transparência, revisão da decisão e controle de finalidade. Nenhum ponto abaixo impede o MVP, mas os itens 2, 3 e 5 precisam de parecer do jurídico e do DPO da Serasa antes do piloto.

1. **Finalidade permitida.** A Lei do Cadastro Positivo autoriza o uso das informações do bureau para "subsidiar a concessão ou extensão de crédito e a realização de venda a prazo ou outras transações comerciais e empresariais que impliquem risco financeiro ao consulente" ([Lei 12.414, art. 7º, II](https://www.planalto.gov.br/ccivil_03/_Ato2011-2014/2011/lei/L12414.htm)). A LGPD tem base equivalente na proteção do crédito (art. 7º, X). A lojista é a consulente e precisa de contrato com a Serasa.
2. **Direito de conhecer os critérios.** O cadastrado pode "conhecer os principais elementos e critérios considerados para a análise de risco, resguardado o segredo empresarial" (Lei 12.414, art. 5º, IV). O sinal precisa vir com 2 ou 3 motivos em linguagem simples, como o Recomenda já faz.
3. **Revisão de decisão automatizada.** O cadastrado pode "solicitar ao consulente a revisão de decisão realizada exclusivamente por meios automatizados" (art. 5º, VI), e a LGPD dá direito equivalente no art. 20. Como a lojista é quem decide e o produto só recomenda, o risco cai, mas não some: a [Nota Técnica nº 12/2025 da ANPD](https://www.ba.gov.br/ssp/sites/site-ssp/files/2026-01/26.%20Nota%20a%20t%C3%A9cnica%20n.%C2%BA%2012%20ANPD%20sobre%20AI%20e%20decis%C3%B5es%20automatizadas.pdf) registra que intervenção humana que só carimba o resultado do algoritmo não tira a decisão do art. 20. O produto deve dar à lojista um caminho de revisão e um texto pronto para orientar o comprador.
4. **Dados vedados no modelo.** A nota de crédito não pode usar origem social e étnica, saúde, sexo, convicções e outros dados listados no art. 7º-A. Isso já vale para o score da Serasa; o cuidado novo é não acrescentar variáveis próprias da loja que funcionem como substitutas desses dados.
5. **Histórico do comprador com a loja.** Dentro da loja, é dado da lojista (controladora) tratado pela Serasa (operadora). Se a Serasa usar esse histórico para melhorar o sinal de outras lojas, a lojista vira fonte de um banco de dados de crédito e entram as obrigações de fonte e gestor da Lei 12.414. Recomendação: no MVP, o histórico de cada loja serve só àquela loja.
6. **Controle de finalidade e abuso.** Um bot que devolve risco para qualquer CPF pode virar ferramenta de consulta para outros fins. Requisitos: lojista identificada e com contrato, valor da venda obrigatório em cada consulta, limite diário por lojista, trilha de auditoria (quem, quando, para qual venda, qual resposta e versão do modelo) e retenção definida.
7. **WhatsApp e transferência internacional.** O CPF digitado e a resposta passam pela infraestrutura da Meta. Requisitos: mínimo de dados na mensagem (sinal, limite e motivos, nunca o score numérico nem pendências), avaliação de transferência internacional (LGPD, art. 33) e relatório de impacto (RIPD).
8. **Negativação na jornada completa.** Quando o Sinal Verde alimentar a Régua e o Recupera, valem os cuidados já listados na Proposta 4: notificação prévia ([Súmula 359 do STJ](https://www.tjba.jus.br/portal/wp-content/uploads/2020/09/STJ-S%C3%BAmula-359.pdf)) e baixa em até 5 dias úteis após o pagamento ([Súmula 548 do STJ](https://scon.stj.jus.br/SCON/sumstj/doc.jsp?b=SUMU&sumula=548)).

Esta seção é leitura técnica de produto a partir do texto da lei, não parecer jurídico.

## Riscos e mitigação

O maior risco não é técnico: é o Sinal Verde virar um Recomenda com outra embalagem, disputando o mesmo cliente e a mesma receita. Os riscos técnicos são conhecidos e têm mitigação barata.

| Risco | Tipo | Probabilidade | Impacto | Mitigação |
| --- | --- | --- | --- | --- |
| Canibaliza o Recomenda ou confunde a oferta | Produto | Alta | Alto | Posicionar o Sinal Verde como o canal de balcão do Recomenda, com o mesmo motor e preço por pacote, e alinhar com o dono do Recomenda antes do piloto |
| Recomenda sem API utilizável ou com latência alta | Técnico | Média | Alto | Spike na semana 1; plano B com score + regra de limite própria; cache curto por CPF e loja |
| Custo por consulta inviabiliza o pacote barato | Negócio | Média | Alto | Levantar custo interno antes de definir preço; versão "sinal" que usa só o score, mais barata que o relatório completo |
| Bot usado como consulta de CPF para outros fins | Regulatório | Média | Alto | Contrato, valor da venda obrigatório, limite diário, auditoria, alerta de padrão anômalo |
| Sinal tratado como decisão automática sem revisão | Regulatório | Média | Médio | Motivos em linguagem simples, texto de orientação ao comprador, canal de revisão |
| Lojista ignora o vermelho para não perder a venda | Adoção | Alta | Médio | Mostrar alternativa em vez de "não": entrada mínima, menos parcelas, Pix à vista |
| Constrangimento do comprador no balcão | Adoção | Média | Médio | Resposta só para a lojista, formulada como condição de pagamento |
| Bloqueio ou queda de qualidade no WhatsApp | Técnico | Baixa | Médio | Número oficial verificado, só mensagens de serviço no fluxo principal, app e portal como canal alternativo |
| Vazamento de CPF e risco pelo canal | Segurança | Baixa | Alto | Dados mínimos na mensagem, autenticação da lojista com OTP, criptografia, RIPD |

Probabilidade e impacto são julgamento de arquitetura, a recalibrar depois do spike técnico e da conversa com o jurídico.

## MVP e esforço estimado

O MVP recomendado é um bot de WhatsApp sobre o Recomenda, para 20 a 50 lojistas de crediário que já são clientes Serasa, entregue em 10 a 12 semanas depois de um teste de valor de 2 a 3 semanas. As durações supõem um squad de 1 PM, 1 designer, 3 a 4 engenheiros e meio cientista de dados, mais horas de jurídico, DPO e segurança.

### Escopo do MVP

- **Dentro:** onboarding de lojista já cliente (CNPJ, contrato, OTP); consulta por CPF ou CNPJ com valor da venda; resposta com sinal, limite, parcelas máximas, 2 ou 3 motivos e alternativa no amarelo e no vermelho; registro simples da venda e das parcelas; pacote mensal de sinais com contador; trilha de auditoria; painel interno de uso.
- **Fora:** maquininha e PDV, app nativo, histórico próprio da loja no cálculo, Régua automática, acionamento do Recupera por API, boleto e Pix da PagueVeloz.

### Fases

| Fase | Entrega | Duração estimada | Critério para seguir |
| --- | --- | --- | --- |
| 0. Teste de valor | Bot "mágico de Oz" com 10 lojistas: operador interno consulta o Recomenda e responde no WhatsApp | 2 a 3 semanas | Uso em 30% ou mais das vendas a prazo; lojistas citam venda evitada (critério da Proposta 1) |
| 0b. Spike técnico e jurídico (em paralelo) | API do Recomenda, latência, custo por chamada; parecer sobre finalidade, revisão e WhatsApp | 2 semanas | API com p95 abaixo de 3 s e custo compatível com o pacote; parecer sem bloqueio |
| 1. MVP | Escopo acima, em produção controlada | 10 a 12 semanas | Retenção mensal de lojistas; queda de atraso acima de 30 dias contra grupo de controle |
| 2. Jornada completa | App ou portal, Régua Gentil, gatilho para o Recupera, histórico da loja no sinal | 1 a 2 trimestres | Proposta 4 validada; parecer sobre uso do histórico |
| 3. Distribuição | Maquininha PagueVeloz, ERPs e PDVs parceiros, boleto e Pix das parcelas, ponte para antecipação | 2 trimestres ou mais | Parcerias fechadas |

As durações são estimativa de ordem de grandeza, sem conhecer a stack, os times e os contratos internos. O caminho crítico do MVP é a API do Recomenda: sem ela, somam-se 4 a 6 semanas para construir a regra de limite sobre o score e calibrá-la.

## Suposições, perguntas abertas e próximos passos

A viabilidade depende de quatro respostas internas, todas obtidas em uma conversa com o time do Recomenda e uma com o jurídico.

### Suposições desta avaliação

- O Recomenda tem uma API usada pela integração com a Conta Azul e pode ser chamada por outro produto interno.
- A Serasa já tem conta oficial no WhatsApp Business Platform e um provedor contratado.
- O piloto usa lojistas que já têm contrato de consulente com a Serasa, sem onboarding novo de KYC.
- A lojista é sempre quem decide; o produto não aprova nem nega crédito.

### Perguntas abertas

- [ ] Qual o custo interno por chamada do Recomenda e do score, e existe uma versão "sinal" mais barata?
- [ ] Qual a latência (p95) e o SLA da API do Recomenda?
- [ ] O time dono do Recomenda vê o Sinal Verde como canal dele ou como produto concorrente?
- [ ] O jurídico aceita CPF e resposta de risco trafegando pelo WhatsApp, com dados mínimos?
- [ ] O histórico do comprador com a loja pode, no futuro, melhorar o sinal de outras lojas?
- [ ] A maquininha da PagueVeloz aceita apps de terceiros ou só integrações próprias?

### Próximos passos

1. Agendar o spike técnico com o time do Recomenda e o parecer com jurídico e DPO, em paralelo ao teste de valor.
2. Desenhar os textos do sinal (motivos, alternativa, orientação ao comprador) e testá-los com 5 lojistas.
3. Decidir, com os resultados do teste de valor, se o MVP segue como Sinal Verde isolado ou já como Venda Segura (Proposta 4).

## Fontes

Páginas consultadas em 11 de dezembro de 2026.

- [Serasa Experian: Serasa Recomenda](https://www.serasaexperian.com.br/solucoes/recomenda)
- [Serasa Experian: recomendação de crédito para PMEs](https://www.serasaexperian.com.br/blog-pme/recomendacao-de-credito-para-pmes/)
- [Serasa Experian e Conta Azul firmam parceria (06/03/2024)](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-e-conta-azul-firmam-parceria-para-simplificar-os-processos-de-venda-das-pmes/)
- [Serasa Experian: portal de integração](https://www.serasaexperian.com.br/portal-integracao/)
- [Serasa Experian: agente de IA do Recupera (03/12/2026)](https://www.serasaexperian.com.br/sala-de-imprensa/pmes/serasa-experian-lanca-agente-de-ia-que-recomenda-estrategia-de-cobranca-para-pmes/)
- [Serasa Experian: PagueVeloz estrutura FIDC de R$ 2 bilhões (25/03/2026)](https://www.serasaexperian.com.br/sala-de-imprensa/cobranca/pagueveloz-empresa-de-tecnologia-financeira-da-serasa-experian-estrutura-fidc-de-rdollar-2-bilhoes-com-itau-bba-para-expandir-credito-para-pmes/)
- [Finsiders: a estratégia da PagueVeloz para atrair PMEs](https://finsidersbrasil.com.br/reportagem-exclusiva-fintechs/a-estrategia-da-pagueveloz-para-atrair-os-pmes-incluindo-novas-parcerias)
- [Lei 12.414/2011 (Cadastro Positivo)](https://www.planalto.gov.br/ccivil_03/_Ato2011-2014/2011/lei/L12414.htm)
- [ANPD: Nota Técnica nº 12/2025, IA e decisões automatizadas](https://www.ba.gov.br/ssp/sites/site-ssp/files/2026-01/26.%20Nota%20a%20t%C3%A9cnica%20n.%C2%BA%2012%20ANPD%20sobre%20AI%20e%20decis%C3%B5es%20automatizadas.pdf)
- [Meta: preços da WhatsApp Business Platform](https://developers.facebook.com/docs/whatsapp/pricing)
