# Viabilidade das propostas para a venda a prazo no escuro

> Agente: arquiteto · Fonte: [doc no Claude](https://claude.ai/artifact/NfgVqoVnGDReXk79AFy4bT) · exportado em 11/12/2026
> Observação: os dois diagramas do doc original (viabilidade × impacto e arquitetura do protótipo) não são exportáveis; veja-os no link acima.

## Resumo e recomendação

**Recomendação: prototipar a Venda Segura (P4) de forma incremental, começando pelo Radar de Clientes (P2).** O Radar é o mais viável e cria a base de clientes e títulos; a Venda Segura tem o maior impacto para a Serasa e para a PME. O Sinal Verde (P1) e a Régua Gentil (P3) entram como módulos no caminho, e as quatro propostas compartilham cerca de 70% dos componentes.

*[Gráfico no doc original: viabilidade × impacto das quatro propostas]*

O projeto entrega algo funcional ao fim de cada fase: Radar e Sinal Verde na semana 4, Régua na semana 7 e a jornada completa na semana 9. Sem WhatsApp, o canal é uma aplicação web com e-mail; os dados exclusivos da Serasa são simulados, e todo o resto usa APIs gratuitas reais. A IA decide o risco com um modelo estatístico explicável, e modelos de linguagem explicam, leem planilhas, escrevem a régua e negociam.

## Premissas do protótipo

O protótipo é uma aplicação web completa, sem WhatsApp, em que tudo que aparece na tela funciona de ponta a ponta. A única diferença para um produto real é que os dados exclusivos da Serasa (score, negativação, protesto) são simulados, porque as APIs da Serasa são pagas e não estão disponíveis ao projeto.

- **Canal:** web responsiva instalável no celular (PWA) para a PME, mais páginas públicas com link seguro para o comprador (aceite da compra, pagamento, renegociação). E-mail substitui o WhatsApp nos avisos.
- **100% funcional:** cadastro, consulta, registro de venda, cobrança, pagamento, baixa e relatórios rodam de verdade. Pagamentos usam o ambiente de testes de um meio de pagamento, sem dinheiro real.
- **Dados reais:** cadastro de CNPJ, sanções públicas, menções em diários oficiais e indicadores de inadimplência do Banco Central.
- **Dados simulados:** score de crédito, histórico de pagamento no mercado, negativação, protesto, recuperação judicial e o Serasa Recupera. Ficam atrás de uma interface própria ("provedor de dados de crédito"), para que a troca pela API real da Serasa seja uma substituição de módulo, não uma reescrita.
- **CPF:** não há fonte pública gratuita de crédito para pessoa física. Toda consulta por CPF usa o provedor simulado, e o protótipo usa apenas CPFs fictícios.
- **IA com papel central:** um modelo de risco decide o sinal, e modelos de linguagem explicam, leem planilhas, escrevem a régua e negociam dentro de limites. O detalhe está em "Papel da IA".

## Avaliação por proposta

As quatro propostas são viáveis como protótipo funcional; o que muda é o escopo. O Radar é o mais controlável, e a Venda Segura é a de maior impacto e maior escopo. Notas de 1 a 5, julgamento de arquitetura a recalibrar com o time.

| Proposta | Viabilidade do protótipo | Impacto Serasa | Impacto PME | Esforço (squad de 4 a 5) | Real no protótipo | Simulado |
| --- | --- | --- | --- | --- | --- | --- |
| P2 Radar de Clientes | 5 | 4 | 4 | 4 a 6 semanas | Upload de planilha, cadastro e situação de cada CNPJ, sanções, diários oficiais, valor em risco em R$, e-mail semanal | Negativação, protesto, recuperação judicial, queda de score |
| P4 Venda Segura | 3 | 5 | 5 | 8 a 10 semanas (6 a 7 enxuta) | Tudo que é real em P1 e P3, mais aceite do comprador por link com registro de data e IP | Score, Recupera, inscrição e baixa em cadastro de inadimplentes |
| P1 Sinal Verde | 4 | 3 | 4 | 4 a 5 semanas | Dados cadastrais do CNPJ, sanções, indicadores do BC, registro da venda | Score e histórico de crédito; CPF inteiro |
| P3 Régua Gentil | 4 | 3 | 4 | 5 a 6 semanas | Cobrança Pix e boleto em ambiente de testes, baixa automática por webhook, e-mail, feriados | Escalada ao Recupera |

### P1 Sinal Verde (revisado sem WhatsApp)

Viável em 4 a 5 semanas como tela web: a lojista informa CPF ou CNPJ e valor, recebe sinal, limite, parcelas máximas, motivos e uma alternativa de pagamento, e registra a venda. Para CNPJ, já dá para mostrar motivos genuínos com dados públicos ("empresa aberta há 4 meses", "situação inapta", "setor com inadimplência acima da média"). O impacto para a Serasa é menor porque repete o que o Serasa Recomenda já faz internamente, como mostra a [avaliação anterior](02a-viabilidade-sinal-verde.md).

### P2 Radar de Clientes

O escopo mais controlável: processamento em lote de planilha, painel e e-mail agendado. A maior parte dos alertas pode ser real, porque mudança de situação cadastral, entrada em lista de sanções e menção em diário oficial vêm de fontes abertas. Gera receita recorrente para a Serasa e cria a base de clientes e títulos que as outras propostas reaproveitam. Risco principal: limites de requisição das APIs de CNPJ com carteiras grandes, resolvido com fila e cache.

### P3 Régua Gentil

Sem WhatsApp, a régua roda por e-mail com link para uma página de pagamento e renegociação. Cobrança, Pix, boleto e baixa automática funcionam de verdade em ambiente de testes. O impacto para a Serasa é médio porque bancos e plataformas de cobrança já fazem régua; o diferencial é a ponte com o Recupera, que no protótipo é simulada. Riscos: idempotência dos webhooks e entregabilidade de e-mail.

### P4 Venda Segura

É a soma de P1 e P3, mais o aceite do comprador e uma máquina de estados por venda. A tecnologia é a mesma; o risco está no escopo e na integração entre módulos. É a única proposta que resolve a dor do início ao fim e une Recomenda e Recupera numa jornada inédita, por isso tem o maior impacto. Exige trilha de auditoria por decisão e a linha do tempo com os prazos das Súmulas 359 e 548 do STJ.

## Papel da IA

A IA tem dois papéis separados de propósito: um modelo de risco estatístico decide, e modelos de linguagem explicam, leem, escrevem e negociam. O modelo de linguagem nunca muda o sinal nem o limite, o que mantém a decisão explicável e auditável.

| Onde | Técnica | O que faz | Propostas | Proteção |
| --- | --- | --- | --- | --- |
| Modelo de risco | Gradient boosting (LightGBM) treinado em base sintética calibrada com a inadimplência pública do Banco Central | Recebe dados cadastrais, setor, indicadores, valor e prazo; devolve probabilidade de inadimplência, convertida em sinal, limite e parcelas | P1, P2, P4 | Variáveis vedadas pelo art. 7º-A da Lei 12.414 fora do modelo; teste de viés por região e setor |
| Motivos da decisão | Valores SHAP | Diz quais fatores mais pesaram em cada sinal | P1, P2, P4 | Motivos vêm do modelo, não do texto gerado |
| Explicação | Modelo de linguagem | Transforma os motivos em frase simples e responde "por que amarelo?" | P1, P2, P4 | Saída em formato fixo; não altera a decisão; botão de revisão humana |
| Leitura de planilhas | Modelo de linguagem com saída estruturada | Mapeia colunas de planilhas e exportações de ERP fora do padrão para o formato do sistema | P2 | Usuário confirma o mapeamento antes da importação |
| Detecção de piora | Comparação de retratos diários + detecção de anomalia | Dispara alerta quando um cliente muda de situação ou de faixa de risco | P2 | Limite de alertas por semana para não virar ruído |
| Recomendação de ação e condição | Otimização sobre a probabilidade de inadimplência + texto do modelo de linguagem | Sugere a condição de pagamento que maximiza o valor esperado da venda (entrada, parcelas, Pix à vista) ou a ação na carteira | P2, P4 | Regras de política da PME limitam as opções |
| Régua personalizada | Modelo de linguagem | Escreve cada lembrete com tom, momento e canal adequados ao histórico do comprador | P3, P4 | Modelos de mensagem aprovados, horário comercial, sem expor a dívida a terceiros |
| Agente de renegociação | Modelo de linguagem com ferramentas | Conversa com o devedor na página de pagamento e propõe acordo | P3, P4 | Descontos e parcelas validados no servidor dentro da política da PME |

**Escolha do modelo de linguagem.** O Gemini tem plano gratuito, mas a própria [tabela de preços](https://ai.google.dev/gemini-api/docs/pricing) informa que os dados do plano gratuito são usados para melhorar os produtos do Google. Com dados fictícios isso é aceitável no protótipo; com dados reais de clientes, não. A alternativa é uma API paga com custo de poucos dólares para o volume de um protótipo, ou um modelo aberto rodando localmente.

## APIs reais e gratuitas para o protótipo

Dez serviços gratuitos cobrem tudo o que não é dado exclusivo da Serasa. A coluna "Verificação" diz o que foi confirmado em 11/12/2026: a documentação oficial foi lida em todos os casos, e a chamada de teste só foi possível onde o ambiente desta análise alcançava o endereço. Confirme cada uma na primeira semana do projeto, porque limites gratuitos mudam.

| API | Uso no protótipo | Custo e acesso | Limite | Verificação |
| --- | --- | --- | --- | --- |
| [CNPJá API pública](https://cnpja.com/api/open) | Cadastro do CNPJ: situação, data, CNAE, sócios | Gratuita, sem chave | 5 por segundo por IP; "cortesia revogável, sem nível de serviço" | Documentação lida |
| [BrasilAPI](https://brasilapi.com.br/) | CNPJ (alternativa), feriados nacionais para a régua, bancos | Gratuita, sem chave, código aberto | Não publicado | Chamada bloqueada a robôs; testar no projeto |
| [Minha Receita](https://minhareceita.org/) | CNPJ (segunda alternativa); pode rodar instância própria | Gratuita, código aberto | Não publicado | Testar no projeto |
| [Portal da Transparência](https://portaldatransparencia.gov.br/api-de-dados) | Sanções: empresas inidôneas e punidas (CEIS, CNEP) | Gratuita, token pessoal com conta gov.br | 400 por minuto (700 de madrugada) | Limites lidos num [cliente aberto da API](https://github.com/guizsantos/portaldatransparencia) |
| [Banco Central SGS](https://dadosabertos.bcb.gov.br/dataset/26202-taxa-de-inadimplencia-de-pessoa-juridica---microempresa) | Inadimplência por porte, região e modalidade, para calibrar o modelo de risco | Gratuita, sem chave | Não publicado | Chamada respondeu; a série 26202 terminou em 2023, escolher uma série ativa |
| [Querido Diário](https://docs.queridodiario.ok.org.br/en/latest/using/public-api.html) | Menções ao cliente em diários oficiais municipais | Gratuita, sem chave | Referência de 60 por minuto | Documentação lida; não cobre todos os municípios nem a Justiça estadual |
| [Asaas Sandbox](https://docs.asaas.com/docs/sandbox) | Cobranças Pix e boleto, simulação de pagamento, webhooks para baixa automática | Conta de testes separada da produção, sem dinheiro real | Não publicado | Documentação lida; alternativas: Efí ou Mercado Pago em modo de teste |
| [Resend](https://resend.com/docs/knowledge-base/what-is-resend-pricing) | E-mails da régua, alertas e relatório semanal | Plano gratuito | 3.000 por mês, 100 por dia, 3 domínios | Documentação lida |
| [Gemini API](https://ai.google.dev/gemini-api/docs/pricing) | Modelo de linguagem: explicação, leitura de planilhas, régua, agente de renegociação | Plano gratuito nos modelos Flash e Flash-Lite | Por modelo; dados usados pelo Google no plano gratuito | Tabela de preços lida |
| [Banco Central dados abertos (SCR.data)](https://dadosabertos.bcb.gov.br/) | Base para gerar o histórico sintético de pagamentos com proporções realistas | Download gratuito | Não se aplica | Portal ativo |

**Sem alternativa gratuita:** score de crédito, negativação, protesto (a central de protestos não tem API aberta), recuperação judicial confiável e histórico de pagamento de CPF. Esses dados ficam no provedor simulado, com um painel de administração para injetar eventos durante a demonstração.

**Hospedagem gratuita sugerida:** Vercel para a interface, Render ou Fly.io para o serviço de back-end e Supabase para banco de dados, autenticação e arquivos. Os limites gratuitos desses serviços não foram verificados nesta análise.

## Arquitetura do protótipo

Uma única aplicação atende as quatro propostas: o Radar, o Sinal Verde, a Régua e a Venda Segura são telas e fluxos diferentes sobre os mesmos módulos. Os dados exclusivos da Serasa ficam num provedor simulado que pode ser trocado pela API real sem mexer no resto.

*[Diagrama no doc original: arquitetura única do protótipo · interfaces, módulos e serviços gratuitos]*

A PME e o comprador usam a interface web; o back-end consulta dados públicos, calcula o risco, chama o modelo de linguagem e gera cobranças de teste; tudo fica registrado no banco, inclusive cada decisão com seus motivos e a versão do modelo.

- **Interface:** Next.js (React) como web instalável, com área logada da PME e páginas públicas com link seguro para o comprador.
- **Back-end:** Python com FastAPI, escolhido por rodar o modelo de risco e o processamento de planilhas no mesmo serviço.
- **Conformidade no produto:** tela "por que esta recomendação", botão de revisão humana, registro da base legal e do aceite, e prazos das Súmulas 359 e 548 do STJ na linha do tempo de cada venda.

## Plano do protótipo, riscos e próximos passos

O plano entrega um protótipo funcional a cada fase, para que o projeto termine com algo completo mesmo se a última fase não couber. As durações supõem um squad de 4 a 5 pessoas.

| Fase | Semanas | Entrega funcional | Se o projeto parar aqui |
| --- | --- | --- | --- |
| 0. Fundação | 1 | Contas e chaves das APIs, base sintética calibrada, esqueleto do sistema | Nada demonstrável ainda |
| 1. Radar + Sinal Verde | 2 a 4 | Importação de planilha com IA, risco por cliente, valor em risco, alertas, e-mail semanal; consulta individual com sinal e motivos | Cobre o antes e o durante da venda |
| 2. Régua Gentil | 5 a 7 | Registro de vendas e parcelas, régua por e-mail, Pix e boleto de teste, baixa automática | Cobre antes, durante e depois, em módulos |
| 3. Venda Segura | 8 a 9 | Jornada única por venda, aceite do comprador, agente de renegociação, escalada simulada ao Recupera, linha do tempo legal | Jornada completa |

### Riscos do protótipo

| Risco | Mitigação |
| --- | --- |
| APIs gratuitas sem nível de serviço caem ou limitam na demonstração | Cache local de 24 h, duas fontes de CNPJ, modo offline com dados pré-carregados |
| Score simulado parecer arbitrário para a banca ou para a Serasa | Calibrar com dados do Banco Central, mostrar os motivos, documentar a metodologia |
| Modelo de linguagem inventa condição fora da política | Validação no servidor, saídas em formato fixo, registro de cada resposta |
| Escopo da Venda Segura não caber no prazo | Fases independentes; a fase 2 já é um entregável completo |
| Dados reais de clientes entrarem no plano gratuito do modelo de linguagem | Usar só dados fictícios no protótipo ou trocar para plano pago |

### Próximos passos

1. Confirmar com o time a sequência recomendada e o tamanho do squad.
2. Criar as contas gratuitas (Portal da Transparência, Asaas Sandbox, Resend, Gemini) e testar cada API na primeira semana.
3. Escolher uma série ativa de inadimplência do Banco Central e gerar a base sintética.
4. Desenhar as telas da fase 1 e testar o texto dos motivos com 3 a 5 PMEs.

## Fontes

Páginas consultadas em 11 de dezembro de 2026. As avaliações de P2, P3 e P4 foram feitas com o agente de planejamento (arquiteto de software) e revisadas.

- [Personas e propostas de produto](../1-discovery/01b-personas-e-propostas.md) e [Discovery](../1-discovery/01-discovery.md) do projeto
- [Sinal Verde: avaliação de viabilidade técnica](02a-viabilidade-sinal-verde.md)
- [CNPJá: API pública](https://cnpja.com/api/open)
- [Asaas: Sandbox](https://docs.asaas.com/docs/sandbox)
- [Resend: preços](https://resend.com/docs/knowledge-base/what-is-resend-pricing)
- [Google: preços da Gemini API](https://ai.google.dev/gemini-api/docs/pricing)
- [Querido Diário: API pública](https://docs.queridodiario.ok.org.br/en/latest/using/public-api.html)
- [Banco Central: taxa de inadimplência de PJ, microempresa](https://dadosabertos.bcb.gov.br/dataset/26202-taxa-de-inadimplencia-de-pessoa-juridica---microempresa)
- [Cliente aberto da API do Portal da Transparência (limites)](https://github.com/guizsantos/portaldatransparencia)
- [Lei 12.414/2011 (Cadastro Positivo)](https://www.planalto.gov.br/ccivil_03/_Ato2011-2014/2011/lei/L12414.htm)
