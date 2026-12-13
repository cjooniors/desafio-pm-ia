# Roteiro da apresentação · Radar do negócio (10 min + 10 min de perguntas)

> Agente: redator · 12/12/2026 · Slides editáveis: [`04-pitch-radar-do-negocio.pptx`](04-pitch-radar-do-negocio.pptx) (a fala de cada slide também está nas notas do apresentador).

## Para o próximo agente

- **Travado:** 8 slides obrigatórios + 1 apêndice (A1, "Como foi feito"), na ordem do desafio. O roadmap de integração com o portfólio (score, cobrança, Recupera, PagueVeloz) está no slide 8.
- **Lacunas que só o humano resolve antes de apresentar:**
  1. **Link da aplicação:** o slide 4 diz "Link: a publicar". Trocar pelo link depois do deploy.
  2. **Tempo investido:** o A1 diz "Discovery ao protótipo funcional em 11 e 12/12/2026", tirado do log de decisões. Confirmar e, se quiser, informar as horas.
  3. **Nome na capa:** "Carlos Moreira Jr.", tirado do usuário do Git. Ajustar se preferir outra forma.
  4. **Gemini real:** o slide 6 diz que o agente com o Gemini real só foi testado com modelo simulado. Se a chave for validada antes, mover esse item para "o que funcionou".
  5. **AI_LOG:** os Casos 1 e 2 têm campos "(completar)". O slide 5 usa o Caso 1 (Venda Segura) e o Caso 3 (nome).
- **Mercado endereçável:** não há nos documentos o número de PMEs que vendem a prazo. O slide 3 mostra essa lacuna em vez de estimar. Se a Serasa ou o Sebrae tiverem o dado, ele fecha o top-down.
- **Premissa do bottom-up:** perda da carteira da Marta igual à inadimplência PF do Banco Central (série 21084, 6,13% em out/2026, conferida na API em 12/12/2026).

## Tempo por slide

| # | Slide | Tempo | Acumulado |
|---|---|---|---|
| 1 | Capa | 0:30 | 0:30 |
| 2 | A dor | 1:15 | 1:45 |
| 3 | Tamanho e impacto | 1:00 | 2:45 |
| 4 | A solução + demo ao vivo | 3:00 | 5:45 |
| 5 | Como foi construído | 1:15 | 7:00 |
| 6 | Hipótese, métrica e aprendizados | 1:00 | 8:00 |
| 7 | Escala e riscos | 0:45 | 8:45 |
| 8 | Próximos passos e roadmap | 1:00 | 9:45 |
| A1 | Como foi feito | só se perguntarem | |

Folga de 15 segundos. Se a demo atrasar, encurte o slide 7 (fale só da coluna "Riscos").

## Fala por slide

### 1. Capa (0:30)
"Eu sou o Carlos, e em 10 minutos vou mostrar o Radar do negócio: um agente de IA para a pequena empresa parar de vender a prazo no escuro. Em uma frase: antes da venda, o agente reúne os dados e explica o risco; um modelo de risco decide o sinal; e quem decide a venda é sempre o lojista."
**Transição:** "Começo pela dor."

### 2. A dor (1:15)
"A pequena empresa dá crédito todo dia: crediário, boleto, mensalidade. E decide no olho. Hoje são 9,4 milhões de empresas inadimplentes, recorde, 95% delas micro e pequenas. E 38% das PMEs dizem que o calote dos próprios clientes subiu. As três proto-personas mostram o mesmo padrão: ninguém acompanha durante o prazo, e todo mundo descobre tarde. Sendo honesto: as personas ainda não foram validadas em entrevista. Escolhi esta dor porque ela teve a maior nota na matriz de priorização, 4,70 de 5, e porque é onde o dado de pagamento da Serasa dá mais vantagem."
**Transição:** "Quanto isso custa para uma PME?"

### 3. Tamanho e impacto (1:00)
"Dois caminhos. De cima para baixo: R$ 214 bilhões em dívidas das micro e pequenas inadimplentes, com ticket médio de R$ 3,4 mil. O número que fecha o mercado endereçável, quantas PMEs vendem a prazo, é dado interno; prefiro mostrar a lacuna a inventar. De baixo para cima, uma loja como a da Marta vende R$ 288 mil por ano a prazo. Se ela perde o mesmo que a inadimplência de pessoa física do Banco Central, 6,13%, são R$ 17,7 mil que não voltam. Com margem de 10%, ela precisa vender R$ 177 mil a mais só para repor. Cada ponto de inadimplência evitado vale R$ 2,9 mil de caixa por ano. É a régua para o preço."
**Transição:** "O que eu construí para atacar isso."

### 4. A solução + demo ao vivo (3:00)
Abra a aplicação. Fale enquanto clica, cerca de 2:15 de demo:

1. **Radar** (30 s): "Três alertas da semana. Abro o cliente em risco: cada motivo tem rótulo de origem: dado público, simulado ou da planilha."
2. **Nova venda** (60 s): clicar no chip "CNPJ fictício (sinal vermelho)", digitar `300000` no valor (a máscara mostra 3.000,00), 6 parcelas, "Ver sinal". "O agente trabalha ao vivo: consulta, calcula, explica. O sinal veio do modelo de risco; a IA só escreveu o porquê."
3. **Confirmar** (30 s): escolher a alternativa, revisar e confirmar. "Nada é gravado sem este clique." Mostrar no histórico e desfazer.
4. **Se sobrar tempo** (15 s): CNPJ real `00.000.000/0001-91`. "Cadastro real da BrasilAPI. O crédito vem neutro, porque eu não invento restrição para empresa real."
5. **Falha** (opcional): painel de demonstração → "Erro de API". "Sem dado de crédito, o app não mostra sinal."

**Plano B:** se a rede ou o servidor falhar, use as capturas do slide 4 e diga: "O serviço gratuito dorme sem uso; por isso abri o link antes."
**Antes de entrar:** abra o link 2 minutos antes (o plano gratuito demora a acordar) e, se tiver usado a demo, clique em "Reiniciar demo" no painel de demonstração.
**Transição:** "Como isso foi construído."

### 5. Como foi construído (1:15)
"Um serviço só, em FastAPI, que serve a API e a interface. O Gemini decide quais ferramentas chamar, mas as três ferramentas só leem dados. O sinal sai de um modelo de risco estatístico calibrado pela taxa do Banco Central; a IA de linguagem só explica e não pode mudar número. Tudo que tem efeito, como gravar a venda ou importar a carteira, exige confirmação na tela, e o e-mail é simulado. Dados reais: BrasilAPI, Portal da Transparência e Banco Central. Score, negativação e protesto são simulados, porque as APIs da Serasa são pagas. Construí com uma squad de agentes de IA, e meu papel foi decidir e corrigir. Dois exemplos: a IA propôs três produtos separados e eu propus a jornada única; e ela escolheu um nome com risco de marca, que eu troquei."
**Transição:** "Agora, o que eu ainda não sei."

### 6. Hipótese, métrica e aprendizados (1:00)
"A hipótese não foi testada com nenhum cliente. O que eu tenho é um protótipo que permite testá-la barato. A métrica de resultado é o atraso acima de 30 dias, comparado a um grupo de controle. Os cortes foram definidos antes: o Sinal Verde precisa entrar em 30% das vendas a prazo; no Radar, 6 de 10 PMEs precisam mudar algum limite e 4 de 10 aceitar pagar. Funcionou separar quem decide de quem explica, e os testes acharam um bug. Não funcionou ou não validei: zero entrevistas; desisti do LightGBM porque treinar em dado inventado só pareceria sofisticado; e o agente com o Gemini real ainda precisa ser validado."
**Transição:** "E se isso escalar?"

### 7. Escala e riscos (0:45)
"O desenho do agente já nasce com as travas certas: ferramentas só de leitura, confirmação humana, finalidade e minimização de dados. O que muda para escalar: dado real da Serasa no lugar do simulado, banco de dados no lugar da memória, plano pago de IA antes de qualquer dado real, e observabilidade de verdade. A maior incógnita de negócio é o custo interno por consulta ao bureau, que define o preço."
**Transição:** "Então, o que fazer agora."

### 8. Próximos passos e roadmap (1:00)
"O próximo passo não é código: é validar. Em 3 semanas, entrevistas e dois testes baratos com critério de corte definido antes. Se passar, a fase 2 fecha o ciclo com a cobrança preventiva, que escala para o Serasa Recupera depois do atraso. A fase 3 troca o simulado pelo score e pelo Recomenda, liga no monitoramento e abre a antecipação de recebíveis via PagueVeloz, porque recebível com risco medido é a melhor garantia. Evoluo se o sinal entra em 30% das vendas; pivoto para o Radar B2B se ninguém consulta no balcão; interrompo se a PME não paga pelo valor que evita. Obrigado; abro para perguntas."

## Perguntas difíceis prováveis

### Produto

| Pergunta | Resposta curta e honesta |
|---|---|
| Vocês falaram com algum cliente? | Não. As personas são hipóteses feitas com pesquisa secundária. O próximo passo é exatamente esse: 12 a 15 entrevistas e dois testes com critério de corte. |
| Isso já não existe? A Serasa tem consulta e monitoramento. | Existe em peças avulsas e fora do momento da venda. A aposta é juntar consulta, acompanhamento e cobrança numa jornada no momento em que a PME decide dar prazo. Se a PME não usa no balcão, o plano é pivotar para o Radar B2B. |
| Qual é o tamanho do mercado? | O top-down mostra o valor em jogo (R$ 214 bi em dívidas das micro e pequenas inadimplentes), mas falta o número de PMEs que vendem a prazo, que é dado interno. Preferi mostrar a lacuna a chutar. |
| Como vocês cobram? | Hipótese do discovery: assinatura por carteira monitorada ou pacote de sinais, em vez de consulta avulsa. O teto de preço é o valor evitado: cerca de R$ 2,9 mil por ano por ponto de inadimplência numa loja como a da Marta. O preço depende do custo interno por consulta, que eu não tenho. |
| E se o lojista ignorar o sinal vermelho? | A decisão é dele, de propósito. O produto oferece uma alternativa (entrada ou à vista) para não perder a venda. Se ignorar for comum, isso aparece na métrica de adoção. |
| Por que não WhatsApp, onde o lojista está? | No protótipo, por risco e custo: dados passando pela infraestrutura da Meta exigem avaliação de transferência internacional. É canal para depois da validação. |
| O que acontece com o Recupera? | Entra na fase 2: a cobrança preventiva escala para o Recupera depois do atraso. O Radar gera a base de clientes e títulos que a cobrança usa. |

### Engenharia

| Pergunta | Resposta curta e honesta |
|---|---|
| Onde está a IA de verdade? Não é só um if? | Há duas camadas. O Gemini, com function calling, decide quais ferramentas chamar e escreve a explicação. O sinal sai de um modelo de risco estatístico, de propósito: número de crédito não deve vir de um modelo de linguagem. |
| O agente pode fazer algo perigoso? | Não pelo desenho. As três ferramentas só leem dados; gravar exige um token de uso único emitido na tela de revisão. O servidor ainda bloqueia consulta de outro documento, limita iterações e descarta o texto da IA se ela escreveu sem ver o resultado do modelo. |
| O agente com o Gemini real foi testado? | O loop foi testado com o Gemini simulado nos testes automatizados. Com a chave real: [atualizar conforme o estado no dia]. Sem chave, o app roda o mesmo plano e rotula o texto como automático. |
| Por que regressão logística e não LightGBM? | Não há dado real de pagamento para treinar. Um modelo treinado em dado inventado só pareceria mais sofisticado. O linear é auditável e cada motivo é a contribuição do fator. Os pesos são premissas a recalibrar com dados da Serasa. |
| Como escala? | Hoje o estado fica em memória, com um processo só. Para escalar: banco de dados, fila para varrer carteiras grandes, cache das APIs públicas (já existe, de 24 h) e a API real do bureau no lugar do provedor simulado, que já tem a mesma interface. |
| E a LGPD? | Base legal da Lei do Cadastro Positivo para venda a prazo (art. 7º); finalidade (só o documento da venda); minimização (sócios e telefones descartados; CPF real recusado); motivos explicados e decisão humana. Precisa de parecer do jurídico e do DPO antes de um piloto. |
| Quanto custa por consulta? | Do lado da IA, há tetos (80 chamadas por sessão, 6 iterações por consulta). O custo que importa é a consulta ao bureau, que é interno e eu não tenho. É a primeira coisa a levantar. |
| E se a BrasilAPI cair na hora? | Há uma segunda fonte (CNPJá) e cache de 24 h. Se as duas falharem, o resultado sai como parcial e avisa. Se o crédito falhar, não há sinal. |
