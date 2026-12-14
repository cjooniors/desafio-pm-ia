# Radar do negócio: documento de produto

> Desafio técnico PM Tech Specialist – IA · Produtos PME · Carlos Moreira Jr. · dezembro de 2026
>
> Protótipo de desafio técnico, não é produto oficial da Serasa Experian. Dados de crédito simulados.

## 1. A dor: vender a prazo no escuro

A pequena empresa dá crédito ao próprio cliente todo dia (crediário, boleto, mensalidade), decide por intuição e só descobre o calote quando a parcela atrasa e a mercadoria já foi entregue.

**Quem sofre.** Micro e pequenas empresas de comércio e serviços que vendem a prazo. Proto-personas de pesquisa secundária, **ainda sem entrevistas**:

| | Marta · crediário (PF) | Ricardo · distribuidor B2B | Juliana · escola de idiomas |
|---|---|---|---|
| Como vende a prazo | ~40% das vendas, 3 a 5 parcelas | Boleto 28/42 dias, ~250 CNPJs | Mensalidade, serviço antes do pagamento |
| Antes de vender | Decide "no olho" | Limite fixo, nunca revisto | Não analisa |
| Durante o prazo / no atraso | Não acompanha; liga e cobra | Não acompanha; descobre pelo boleto | Não acompanha; cobra no WhatsApp |

**Por que agora.** 9,4 milhões de empresas inadimplentes em set/2026, recorde, 95,2% micro e pequenas (Serasa Experian). 38% das PMEs viram o calote dos clientes subir (G4/Omie, amostra não divulgada), e as dívidas das famílias com mais de 90 dias cresceram 28,7% em um ano (FecomercioSP).

**Tamanho.**

- **De cima para baixo:** R$ 214,4 bi em dívidas das micro e pequenas inadimplentes, com ticket médio de R$ 3.448. Quantas PMEs vendem a prazo é dado interno da Serasa; não estimei, é a lacuna do mercado endereçável.
- **De baixo para cima, numa loja como a da Marta:** R$ 60 mil/mês × 40% a prazo × 12 = **R$ 288 mil por ano vendidos a prazo**. Com a inadimplência PF do Banco Central (6,13%, SGS 21084, out/2026), **R$ 17,7 mil não voltam**.

**Impacto no cliente.** Com margem de 10%, repor R$ 17,7 mil exige **R$ 177 mil em vendas novas**. Quem não recebe atrasa as próprias contas, perde acesso a um crédito já caro (25,2% a.a.; só ~43% de quem pede consegue) e pode ser negativado. **Cada ponto de inadimplência evitado vale ~R$ 2,9 mil de caixa por ano** para essa loja, e o preço do produto precisa ficar abaixo disso.

**Impacto no negócio.** O histórico de pagamento da Serasa é o dado que falta na hora da venda. O produto une consulta, monitoramento e Recupera numa jornada com receita recorrente e prepara a antecipação de recebíveis via PagueVeloz.

**Alternativas atuais.**

| Alternativa | Por que não resolve |
|---|---|
| Consulta avulsa de CPF/CNPJ | Pré-paga e fora do balcão: só é usada quando a PME já desconfia |
| Limite no ERP; monitoramento de clientes | Limite raramente revisto; alertas avulsos, sem valor em risco |
| Régua de bancos e plataformas; Serasa Recupera | Atuam depois do vencimento; o Recupera recupera 30% a 40% |

## 2. Solução e hipótese

**O que construí (fase 1):**

- **Sinal Verde:** antes da venda, um agente de IA reúne dados públicos e de crédito. Um modelo de risco calcula o sinal, o limite, as parcelas máximas e uma alternativa (entrada ou à vista), e a IA explica os motivos.
- **Radar:** importa a carteira por planilha, mostra o valor em risco e avisa quem piorou.

Quem decide a venda é o lojista. Gravar venda ou importar carteira exige confirmação, e o e-mail é simulado.

**Hipótese.** *Se a PME recebe, na hora da venda, um sinal de risco com limite e condição sugeridos, e acompanha a carteira durante o prazo, a inadimplência da carteira cai sem derrubar as vendas.*

Ainda não testadas: a PME vê a venda a prazo como causa do aperto, aceita um passo a mais no balcão, evita mais calote do que paga, e há canal até o balcão.

## 3. Métrica de sucesso

| Métrica | Tipo | Critério (definido antes do teste) |
|---|---|---|
| **Atraso acima de 30 dias da carteira** | Resultado (principal) | Queda contra grupo de controle sem o produto |
| % das vendas a prazo com sinal consultado antes | Adoção | ≥ 30% em 2 semanas, com 10 lojistas |
| PMEs que mudam limite ou condição após o Radar | Valor | 6 de 10 mudam; 4 de 10 aceitam pagar (3 semanas) |
| Vendas a prazo por loja | Proteção *(proposta, a validar)* | Não cair: reduzir calote vendendo menos não é sucesso |

O atraso é a métrica principal porque é o que a PME sente no caixa. Adoção e valor respondem em semanas; o resultado leva meses e precisa de controle.

## 4. Fora do escopo e por quê

| Fora do escopo | Por quê |
|---|---|
| **Score, negativação e protesto reais** (provedor **simulado**, rotulado na tela) | As APIs da Serasa são pagas e não há fonte pública de crédito PF; o provedor troca pela API real sem mexer no resto |
| **CPF real** (recusado); restrição para CNPJ real (recebe perfil neutro) | Regra do desafio e LGPD; nunca inventar restrição para empresa real |
| **WhatsApp** (canal web, e-mail simulado) | Exige opt-in, templates aprovados e conta comercial; a web testa a mesma decisão |
| **Régua de cobrança, escalada ao Recupera e negativação** | Fase 2. Preferi duas telas funcionando a quatro pela metade. Envio de mensagem é ação real, e negativar tem risco jurídico (Súmulas 359 e 548 do STJ) |
| ERP, maquininha, Open Finance; login e banco | Parcerias e produção ficam para depois; planilha e sessão em memória bastam para testar o valor |
| Modelo treinado (LightGBM) | Sem dado real seria só aparência. Usei regressão logística com pesos de especialista e base do Banco Central, auditável e a recalibrar |

**Próximo passo.** Rodar os testes da seção 3 em 2 a 3 semanas. O critério de decisão: **seguir** se os cortes forem atingidos, **trocar a persona** (B2B no lugar do crediário) se só uma responder, e **parar** se ninguém mudar a decisão de venda.

*Fontes (links no discovery): Serasa Experian (12/11/2026), Banco Central SGS 21084, Sebrae Pulso 12ª ed., Omie/G4, FecomercioSP, Forbes Brasil.*

<!-- Para o próximo agente (fora das 2 páginas): 1) "Vendas a prazo por loja" é métrica nova proposta pelo redator: confirmar com o humano; 2) citar o link na seção 2 quando o app estiver no ar; 3) se o Gemini real for homologado (R-09), não há mais ressalva a ajustar aqui. -->
