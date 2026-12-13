# Personas e propostas de produto: venda a prazo no escuro

> Agente: product-designer · Fonte: [doc no Claude](https://claude.ai/artifact/3qJ68wTJ7HbWaXHGvq1hT4) · exportado em 11/12/2026

## Resumo

Três personas e três produtos digitais atacam a dor priorizada no discovery: a PME vende a prazo sem saber se vai receber. A recomendação é testar primeiro o **Radar de Clientes**.

| Proposta | O que é | Persona principal |
| --- | --- | --- |
| P1 Sinal Verde | Sinal de risco e limite sugerido em segundos, no balcão ou no WhatsApp | Marta, lojista do crediário |
| P2 Radar de Clientes | Painel com o risco de toda a carteira de clientes e alertas antes do próximo pedido | Ricardo, distribuidor B2B |
| P3 Régua Gentil | Lembretes antes do vencimento, cobrança amigável e escalada automática para o Recupera | Juliana, escola de idiomas |

## Personas

Três proto-personas cobrem os jeitos mais comuns de vender a prazo nas PMEs: crediário para pessoa física, faturamento B2B e serviço recorrente. Elas foram montadas a partir da pesquisa secundária do [discovery](01-discovery.md), sem entrevistas, e devem ser validadas em campo.

### Marta, a lojista do crediário

- **Perfil:** 46 anos, dona de uma loja de calçados e roupas em cidade média. Microempresa, 4 funcionários, faturamento de cerca de R$ 60 mil por mês.
- **Como vende a prazo:** crediário próprio em 3 a 5 parcelas, anotado em caderno ou planilha. Cerca de 40% das vendas.
- **Como decide:** conhece o cliente "de vista" ou pela indicação. Consulta CPF só quando desconfia, porque cada consulta custa e demora.
- **Dor:** "Eu só sei que o cliente não vai pagar quando a segunda parcela atrasa. Aí já dei a mercadoria."
- **O que ela quer:** uma resposta em segundos, no balcão, sem constranger o cliente.
- **Canais:** WhatsApp, maquininha, celular no balcão.

### Ricardo, o distribuidor B2B

- **Perfil:** 38 anos, sócio de uma distribuidora de material de limpeza. Pequena empresa, 18 funcionários, cerca de 250 clientes CNPJ (mercadinhos, condomínios, restaurantes).
- **Como vende a prazo:** boleto em 28 ou 42 dias, quase 100% das vendas. Usa ERP para faturar.
- **Como decide:** limite definido na abertura do cadastro e raramente revisto. O vendedor pressiona para liberar pedido.
- **Dor:** "O cliente bom de ontem quebra hoje e eu continuo mandando mercadoria. Descubro pelo boleto vencido."
- **O que ele quer:** saber quais clientes estão piorando antes do próximo pedido e ter uma regra de limite que o vendedor respeite.
- **Canais:** ERP, e-mail, planilha de contas a receber.

### Juliana, a prestadora de serviço recorrente

- **Perfil:** 33 anos, dona de uma escola de idiomas com 220 alunos. Microempresa do setor de serviços, o que mais concentra inadimplência (56,1% das empresas inadimplentes).
- **Como vende a prazo:** mensalidade por boleto ou Pix, com o serviço prestado antes do pagamento.
- **Como decide:** matrícula aceita sem análise. Cobra por WhatsApp quando lembra.
- **Dor:** "Eu passo o dia 10 de cada mês cobrando aluno. Tenho vergonha e perco tempo."
- **O que ela quer:** que a cobrança aconteça sozinha e com tom gentil, e saber na matrícula quem tem risco alto.
- **Canais:** WhatsApp, sistema de gestão escolar, banco digital.

### O que as três têm em comum

| Momento | Marta | Ricardo | Juliana |
| --- | --- | --- | --- |
| Antes de vender | Decide no olho | Limite fixo, desatualizado | Não analisa |
| Durante o prazo | Não acompanha | Não acompanha | Não acompanha |
| Ao vencer | Liga e cobra | Descobre pelo boleto | Cobra no WhatsApp |
| Depois do calote | Desiste ou negativa tarde | Negativa tarde | Perde o aluno e o valor |

## Proposta 1: Sinal Verde, o limite na hora da venda

Um sinal verde, amarelo ou vermelho e um limite sugerido para o cliente, em segundos, no lugar onde a venda acontece. Persona principal: Marta.

- **Problema que resolve:** a decisão de dar prazo é tomada no olho porque a consulta avulsa é cara, lenta e fica fora do balcão.
- **Como funciona:**
  1. A lojista digita o CPF ou CNPJ no app, no WhatsApp ou na maquininha parceira.
  2. Recebe o sinal, o limite sugerido em reais e o número máximo de parcelas.
  3. Se aprovar, registra a venda e as parcelas, que entram na carteira monitorada (Proposta 2).
- **Diferencial Serasa:** score e histórico de pagamento de CPF e CNPJ, mais o comportamento de pagamento do cliente com a própria loja ao longo do tempo.
- **Modelo de receita:** pacote mensal de consultas simplificadas (ex.: 50 sinais por mês), mais barato que a consulta completa. Preço a testar.
- **Canais:** portal e app da Serasa para PMEs, bot de WhatsApp, integração com maquininhas e PDVs.
- **MVP:** bot de WhatsApp que devolve o sinal e o limite para um CPF, sem integração.
- **Riscos:** cliente constrangido no balcão; uso do dado precisa seguir LGPD e as regras do cadastro positivo; lojista pode ignorar o sinal vermelho para não perder a venda.

## Proposta 2: Radar de Clientes, a carteira monitorada

Um painel que mostra a saúde de todos os clientes que devem à empresa e avisa quando alguém piora, antes do próximo pedido ou vencimento. Persona principal: Ricardo.

- **Problema que resolve:** o limite do cliente é definido uma vez e nunca revisto; a empresa descobre a piora pelo boleto vencido.
- **Como funciona:**
  1. A empresa conecta o ERP, importa uma planilha ou usa Open Finance para trazer a lista de clientes e o contas a receber.
  2. O Radar classifica cada cliente (estável, atenção, risco) e mostra quanto da carteira a receber está em risco, em reais.
  3. Alertas por e-mail ou WhatsApp quando um cliente é negativado, tem protesto, pede recuperação judicial ou cai de score.
  4. Sugestão de ação: reduzir limite, pedir pagamento à vista ou antecipar a cobrança.
- **Diferencial Serasa:** evolui o Monitoramento de clientes atual de alertas avulsos para uma visão da carteira inteira, com valor em risco.
- **Modelo de receita:** assinatura por faixa de clientes monitorados (ex.: até 100, até 500). Preço a testar.
- **Canais:** integração com ERPs usados por PMEs, portal da Serasa, contadores como canal de indicação.
- **MVP:** upload de planilha com CNPJs e valores a receber, relatório semanal por e-mail com os clientes em risco.
- **Riscos:** esforço de integração com ERPs; excesso de alertas vira ruído; o vendedor pode ignorar a sugestão de limite.

## Proposta 3: Régua Gentil, o recebimento no piloto automático

Uma régua de comunicação que lembra o cliente antes do vencimento, cobra com tom amigável no atraso e só escala para o Serasa Recupera quando faz sentido. Persona principal: Juliana.

- **Problema que resolve:** a cobrança é manual, constrangedora e começa tarde. A PME só age depois do calote.
- **Como funciona:**
  1. A empresa cadastra a cobrança recorrente (mensalidade, parcela, boleto) ou conecta o sistema de gestão.
  2. A régua envia lembretes por WhatsApp, SMS e e-mail antes do vencimento, com Pix e boleto no próprio link.
  3. No atraso, envia mensagens amigáveis e oferece renegociação simples.
  4. Após X dias, o agente de IA do Recupera recomenda recuperação amigável ou negativação, com um clique.
  5. Na matrícula ou contratação, um sinal de risco (reuso da Proposta 1) sugere exigir pagamento antecipado ou garantia.
- **Diferencial Serasa:** une o momento anterior ao vencimento, que hoje fica fora do portfólio, ao Recupera e ao Limpa Nome que já existem. O peso da marca Serasa na mensagem tende a aumentar o pagamento em dia (hipótese).
- **Modelo de receita:** assinatura mensal com cobranças incluídas, mais taxa de sucesso sobre o valor recuperado no Recupera.
- **Canais:** portal da Serasa, sistemas de gestão de nicho (escolas, academias, clínicas), PagueVeloz para a liquidação dos pagamentos.
- **MVP:** lembretes por WhatsApp antes do vencimento e no atraso, com link de Pix, para uma lista importada de cobranças.
- **Riscos:** concorrência com bancos digitais e plataformas de cobrança que já fazem régua; regras de comunicação de cobrança e opt-in de WhatsApp; parte da dor (decidir antes de vender) fica só no sinal da matrícula.

## Proposta 4: Venda Segura, Sinal Verde e Régua Gentil em uma jornada só

A combinação é viável e mais forte que as duas separadas: o registro da venda feito no Sinal Verde já é o dado de que a Régua precisa para cobrar. Uma venda cadastrada uma vez percorre todo o ciclo, da decisão de dar prazo até o Recupera ou a negativação. Personas principais: Marta e Juliana. Proposta sugerida por Carlos.

### Jornada

1. **Simulação da venda:** a lojista informa CPF ou CNPJ do comprador e o valor no portal, app ou WhatsApp.
2. **Recomendação:** a IA, a partir do score e do histórico do comprador, sugere a forma de pagamento (Pix à vista, boleto, crediário, cartão), o número máximo de parcelas e, se o risco for alto, entrada mínima.
3. **Efetivação:** confirmada a venda, a lojista registra parcelas e vencimentos. O comprador recebe o resumo da compra e aceita receber lembretes (opt-in).
4. **Régua antes do vencimento:** lembretes por WhatsApp, SMS e e-mail com link de Pix ou boleto.
5. **Régua no atraso:** mensagens amigáveis e oferta de renegociação simples.
6. **Escalada:** após um prazo definido pela lojista, o agente de IA do Recupera recomenda recuperação amigável ou negativação, e a lojista aciona com um clique.
7. **Baixa automática:** pagamento confirmado encerra a régua e, se houver negativação, dispara a exclusão do registro.

### Papel da IA

- **Na venda:** traduz o score em uma recomendação de condição comercial, não em "aprovado ou negado". A decisão final é sempre da lojista.
- **Na régua:** escolhe canal, horário e tom da mensagem conforme o perfil de pagamento do comprador.
- **Na escalada:** reaproveita o agente do Recupera, lançado em dezembro de 2026.
- **Aprendizado:** o pagamento ou atraso de cada venda alimenta o histórico do comprador com aquela loja e melhora as próximas recomendações.

### Riscos e cuidados

| Tema | Risco | Cuidado no produto |
| --- | --- | --- |
| Negativação | Inscrição indevida gera dano moral | Dívida só vai à negativação se vencida e registrada com comprovante da venda; o comprador é notificado antes da inscrição pelo cadastro ([Súmula 359 do STJ](https://www.tjba.jus.br/portal/wp-content/uploads/2020/09/STJ-S%C3%BAmula-359.pdf)) |
| Baixa após pagamento | O credor responde por manter a negativação de quem pagou | Exclusão automática em até 5 dias úteis do pagamento integral ([Súmula 548 do STJ](https://scon.stj.jus.br/SCON/sumstj/doc.jsp?b=SUMU&sumula=548)) |
| Dívida falsa | Lojista cadastra venda que não existiu | Aceite do comprador no passo 3 e comprovante obrigatório antes de negativar |
| LGPD e decisão automatizada | Uso de score e recomendação por IA precisam de base legal e explicação | Validar com o jurídico a base de proteção ao crédito, mostrar os motivos da recomendação e manter a decisão com a lojista |
| Cobrança abusiva | Mensagens que constrangem o comprador | Tom e frequência limitados por padrão, horários comerciais, sem expor a dívida a terceiros |
| WhatsApp | Bloqueio por spam ou falta de opt-in | Opt-in no aceite da compra e templates aprovados |
| Constrangimento no balcão | Comprador se sente avaliado | Recomendação mostrada como condição de pagamento, não como nota do cliente |

Os pontos jurídicos acima são um ponto de partida de produto e precisam ser revisados pelo jurídico da Serasa.

### Como fica a recomendação

A Venda Segura passa a ser a melhor proposta para varejo e serviços (Marta e Juliana), e o Radar de Clientes continua a melhor para B2B (Ricardo). As duas usam a mesma base de vendas e clientes, então o segmento com mais volume na base da Serasa deve definir qual entra primeiro. O MVP sugerido é um bot de WhatsApp que recomenda a condição, registra as parcelas e envia os lembretes, com o Recupera acionado manualmente.

## Comparação e recomendação

A recomendação é testar primeiro o **Radar de Clientes (Proposta 2)**, com o Sinal Verde entrando logo depois como funcionalidade dentro dele. As notas abaixo são julgamento de produto e devem ser recalibradas após os testes.

| Critério | P1 Sinal Verde | P2 Radar de Clientes | P3 Régua Gentil |
| --- | --- | --- | --- |
| Ataca a venda no escuro | Direto, no momento da venda | Antes do próximo pedido ou vencimento | Parcial, só na contratação |
| Persona principal | Marta (varejo PF) | Ricardo (B2B) | Juliana (serviços) |
| Vantagem dos dados Serasa | Alta | Alta | Média |
| Concorrência | Média | Baixa | Alta |
| Receita recorrente | Média (pacote de consultas) | Alta (assinatura por carteira) | Alta (assinatura + sucesso) |
| Esforço do MVP | Baixo | Baixo (planilha) | Médio |
| Ponte para crédito (PagueVeloz) | Fraca | Forte: contas a receber com risco conhecido | Média: liquidação dos pagamentos |

**Por que o Radar primeiro**

1. **Gera o ativo que as outras usam:** a carteira de clientes e o contas a receber da PME. O Sinal Verde e a Régua passam a ser funcionalidades da mesma base.
2. **Menos concorrência:** bancos e plataformas de cobrança já fazem régua; quase ninguém mostra o risco da carteira de clientes de uma PME com dados de bureau.
3. **Abre o crédito:** contas a receber com risco medido são a base para antecipação de recebíveis via PagueVeloz e o FIDC de R$ 2 bilhões.
4. **Evolução do que existe:** parte do Monitoramento de clientes atual, o que reduz risco técnico e comercial.

O risco desta escolha é que o Radar fala melhor com o B2B (Ricardo) do que com o varejo (Marta). Se as entrevistas mostrarem que o volume está no crediário de pessoa física, o Sinal Verde deve vir primeiro.

## Como validar

Cada proposta tem um teste barato de 2 a 3 semanas, com um critério de corte definido antes de começar.

| Proposta | Experimento | Sinal de sucesso |
| --- | --- | --- |
| P2 Radar de Clientes | 10 PMEs B2B enviam a planilha de clientes; recebem o relatório de risco feito à mão por 3 semanas | 6 de 10 mudam o limite ou a condição de algum cliente; 4 de 10 aceitam pagar |
| P1 Sinal Verde | Bot de WhatsApp com 10 lojistas por 2 semanas | Uso em pelo menos 30% das vendas a prazo; lojistas citam uma venda evitada |
| P3 Régua Gentil | Lembretes por WhatsApp para a lista de cobranças de 5 prestadoras de serviço | Queda no atraso acima de 30 dias contra o mês anterior |

**Perguntas em aberto**

- Qual o mix da base de PMEs da Serasa entre varejo PF, B2B e serviços? Isso define qual persona é a principal.
- O uso de score para sugerir limite a PMEs exige algum cuidado regulatório adicional (LGPD, cadastro positivo)?
- Com quais ERPs, maquininhas e sistemas de gestão a Serasa já tem parceria?
- A PagueVeloz quer antecipar recebíveis de PMEs em 2027?
