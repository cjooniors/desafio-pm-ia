# Radar do negócio: visão de escala

> Desafio técnico PM Tech Specialist – IA · Produtos PME · Carlos Moreira Jr. · dezembro de 2026
>
> Protótipo de desafio técnico, não é produto oficial da Serasa Experian.

**A tese:** o Radar não é um produto isolado. É a camada que leva produtos que a Serasa já tem ao momento em que a PME decide dar prazo. Escalar é trocar cada peça simulada por um produto existente e, com isso, corrigir dores que esses produtos têm hoje.

## Como se conecta ao portfólio

| Produto existente | Papel no Radar | Dor do produto atual que o Radar corrige |
|---|---|---|
| **Consulta de CPF e CNPJ** | Fonte do Sinal Verde na hora da venda | Pré-paga e avulsa: a PME só consulta quando já desconfia. Vira pacote mensal de sinais, usado em toda venda a prazo |
| **Serasa Recomenda; Score e relatórios** | Substituem o modelo e o crédito simulados; o agente só explica | O Recomenda chega à PME por ERP parceiro (Conta Azul); o Radar leva o motor ao balcão e à carteira. Score é o plano B se não houver API |
| **Monitoramento de clientes** | Alimenta o Radar da carteira | Alertas avulsos viram valor em risco em reais e ação sugerida |
| **Serasa Recupera + agente de IA** | Escalada depois do atraso (fase 2) | Só entra depois do calote. Com o Radar, chega menos dívida, já registrada e com histórico |
| **PagueVeloz** | Boleto e Pix das parcelas; antecipação (fase 3) | Recebível com risco medido é a melhor garantia para antecipar (FIDC de R$ 2 bi) |
| **Limpa Nome, Saúde do seu negócio** | Efeito indireto | Quem recebe em dia atrasa menos as próprias contas e preserva o CNPJ |

**O que muda no negócio:** a receita passa de consulta pré-paga avulsa para assinatura por carteira; cada venda registrada cria um dado que hoje não existe (o histórico do comprador com aquela loja), que melhora o próprio Recomenda; e a escala vem de ERPs parceiros e da maquininha PagueVeloz, não de a PME lembrar de abrir um site.

## O que foi abstraído no protótipo e precisa ser revisto antes das próximas fases

Para entregar pouco e funcionando, simplifiquei estes processos de propósito. Nenhum está pronto para dado real:

| Processo | Como está no protótipo | O que precisa antes da fase 2 |
|---|---|---|
| **Autenticação** | Sessão anônima por cookie; sem login nem separação por empresa; limites contornáveis apagando o cookie | Login da PME (conta Serasa), isolamento por empresa, limites por empresa e por IP |
| **Segurança** | Segredos em variável de ambiente; agente só lê; gravar exige confirmação | Cofre e rotação de chaves, auditoria por decisão, CSP, teste de intrusão |
| **Observabilidade** | Passo a passo do agente na tela, mas nenhum log no servidor | Logs estruturados, latência p95 ≤ 3 s, erro por fonte, alertas quando uma fonte cai |
| **Jurídico e LGPD** | Finalidade e minimização aplicadas, CPF real recusado; nada revisado pelo jurídico | Base legal por consulta (Lei 12.414, art. 7º), revisão de decisão automatizada (LGPD, art. 20), relatório de impacto (RIPD) com o DPO, regras de cobrança e de negativação (Súmulas 359 e 548 do STJ) |
| **Dados, IA e infra** | Crédito simulado; pesos do modelo são premissas; Gemini grátis usa os dados; estado em memória | Dados reais e recalibração, IA sem retenção, avaliação do agente, banco de dados e fila |

**O que ainda não sei e define a escala:** o custo interno por consulta ao bureau (que define o preço), se o Recomenda está exposto por API e quantas PMEs da base vendem a prazo.

<!-- Para o próximo agente: base em docs/3-desenvolvimento/03-escala-insumos.md, docs/2-refinamento/02a (tabela de integrações) e docs/1-discovery/01-discovery.md (portfólio). "Recomenda chega à PME por ERP parceiro" vem da parceria Conta Azul citada no 02a; confirmar se há outros canais. -->
