# Insumos para a visão de escala (rascunho do revisor)

> Agente: revisor · 12/12/2026 · Base: [`03-revisao.md`](03-revisao.md) e leitura do código. Material para o redator escrever `docs/3-desenvolvimento/07-visao-escala.md` (máx. 1 página). Cada item diz o que existe hoje e o que muda para operar com dados reais.

## Para o próximo agente

- **Já existe no protótipo:** tools só de leitura, token de confirmação, e-mail simulado, finalidade por documento, minimização, limites por sessão e trace por consulta.
- **O que falta para escalar** está nos achados R-02, R-03, R-08 e R-10 e nas melhorias M-1, M-2 e M-6.
- **O que não sei, e o redator não deve inventar:** custo interno por consulta ao bureau, volume real de PMEs, metas de SLA da Serasa.

## Segurança

| Hoje | Para escalar |
|---|---|
| Segredos só em variável de ambiente; nenhum no repositório (verificado) | Cofre de segredos e rotação de chaves |
| O agente não tem tool com efeito; gravar exige token de uso único emitido na tela de revisão | Manter. Somar autenticação da PME e trilha de auditoria por decisão (quem confirmou, quando, com qual versão do modelo) |
| Sessão anônima por cookie `httponly`, `samesite=lax`, `secure` em HTTPS | Login, isolamento por empresa, limite por usuário e por IP (R-02, R-03) |
| Textos da IA e da planilha escapados na tela (XSS testado) | Política CSP no servidor |

## LGPD

| Hoje | Para escalar |
|---|---|
| Finalidade: só o documento da venda pode ser consultado; o valor da venda é obrigatório | Registrar a base legal por consulta: proteção ao crédito e venda a prazo (Lei 12.414, art. 7º) |
| Minimização: sócios, telefones e e-mails da BrasilAPI descartados; documento mascarado na trilha | Manter; retenção definida (ex.: apagar consultas não convertidas em venda após X dias) |
| CPF real recusado no Sinal Verde, mas aceito na importação (R-04) | Regra única nos dois caminhos; direito de revisão da decisão automatizada (LGPD, art. 20) com motivos já explicados |
| O plano gratuito do Gemini usa os dados enviados | Plano pago ou modelo sem retenção antes de qualquer dado real; RIPD com o DPO |

## Qualidade das respostas

- **Como está:**
  - O sinal vem só do modelo de risco; a IA não altera números.
  - O texto da IA é descartado se ela não viu o resultado.
  - Sem dado de crédito, não há sinal.
- **Riscos abertos:**
  - Os pesos do modelo são premissas, não foram treinados.
  - O loop com o Gemini real não foi validado (R-09).
  - O filtro de perguntas barra perguntas legítimas (R-06).
- **Para escalar:**
  - Recalibrar o modelo com dados de pagamento reais e monitorar a calibração (previsto × atraso observado).
  - Criar um conjunto fixo de casos de avaliação do agente (tools chamadas, recusas, texto sem número inventado), rodado a cada mudança de prompt ou de modelo.

## Custo

- **Tetos que existem hoje, por sessão:**
  - 80 chamadas de IA e 6 iterações por consulta.
  - 50 consultas por mês e 3 atualizações por dia.
  - 200 linhas e 300 KB por planilha.
  - Venda de até R$ 100 mil.
- **Problema:** os tetos são por cookie e são contornados apagando o cookie (R-02).
- **Para escalar:**
  - Teto por empresa e teto global diário.
  - Cache das fontes públicas (já existe, 24 h).
  - Fila para varrer carteiras grandes (R-08).
- **Incógnita principal:** o custo por consulta ao bureau, que define o preço. Não está nos documentos.

## Observabilidade

- **Hoje:** cada consulta guarda o trace (tool, fonte, duração, status) e o mostra ao usuário. No servidor não há nenhum log (R-10).
- **Para escalar:**
  - Log estruturado por consulta.
  - Métricas de latência (meta de p95 até 3 s, do `02a`), taxa de erro por fonte e chamadas de IA por consulta.
  - Alertas quando uma fonte pública cai.

## Riscos de operação

| Risco | Evidência | Mitigação |
|---|---|---|
| Estado em memória: reinício apaga sessões; 1 worker | `sessao.py`, `Dockerfile` | Banco de dados (Postgres) antes de escalar horizontalmente |
| Health check e tráfego sem cookie expulsam sessões | R-03 | M-1 |
| Importação síncrona trava com carteiras reais | R-08 (26,6 s com 200 CNPJs a 0,5 s; pior caso ~10 min) | M-2 |
| APIs gratuitas sem SLA | BrasilAPI e CNPJá com fallback e cache de 24 h; Banco Central com valor de reserva rotulado | Em produção, fontes contratadas da própria Serasa |
| Plano gratuito do Render dorme | Configuração do blueprint | Plano pago ou abrir o link antes da demo |
