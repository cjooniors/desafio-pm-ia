# Notas de construção · fase 1 (Radar + Sinal Verde)

> Autor: construtor (agente) · 2026-12-11 · Visão geral e instruções de uso no [`README.md`](../../README.md).

## Para o próximo agente

**Decisões travadas (aguardam só a validação do humano):**
- Backend FastAPI (Python 3.12, `uv`) servindo também a interface estática (`frontend/`, HTML/JS puro). Um único serviço, sem banco: sessões em memória por cookie.
- As tools do agente são **só de leitura**: `buscar_dados_publicos`, `buscar_credito_simulado`, `calcular_sinal`. Registrar venda e importar carteira são endpoints com **token de uso único**; e-mail é **sempre simulado**.
- O **modelo de risco decide** (regressão logística, pesos de especialista, intercepto = taxa do Banco Central); o LLM (Gemini via REST) orquestra e explica. Sem chave, o mesmo plano roda de forma determinística e é rotulado na interface.
- CNPJ real fora da base sintética recebe **perfil de crédito neutro**; CPF real é recusado.

**Para o revisor, verificar em especial:**
- Contrato 4.1: `backend/app/main.py` (`/api/vendas`, `/api/importacoes/{id}/confirmar`, `/api/emails/simulacoes`) e `backend/app/agente.py` (cabeçalho com a tabela de tools).
- Travas do loop em `agente._loop_llm` e `agente.consultar_sinal` (testes em `backend/tests/test_agente_llm.py`).
- Textos de rótulo de origem e de "simulado" na interface (`frontend/app.js`).

**Dúvidas abertas (só o humano resolve):**
- Validar com uma chave real do Gemini: o loop só foi testado com o modelo simulado (`httpx.MockTransport`).
- Escolher o host do deploy (Render sugerido, blueprint pronto) e criar a conta. Pedir a chave gratuita do Portal da Transparência.
- Os coeficientes e limiares do modelo de risco são premissas: aceitá-los para a demo?

**Riscos:**
- Plano gratuito do Render "dorme": a primeira requisição pode levar dezenas de segundos. Abrir o link antes da apresentação.
- BrasilAPI/CNPJá podem limitar requisições; há cache de 24 h e fallback, mas a demo com CNPJ real depende de rede.
- Dockerfile não foi executado (sem Docker no ambiente).

## O que foi feito

| Item | Onde | Verificado como |
|---|---|---|
| 5 telas funcionais ligadas à API, a partir do protótipo aprovado | `frontend/` | capturas de tela headless (Edge) do Radar, Cliente, Nova venda e Importar com o servidor no ar |
| Agente com function calling + plano determinístico | `backend/app/agente.py`, `llm.py` | 7 testes com Gemini simulado; smoke test sem IA |
| Streaming dos passos do agente (SSE) e "Parar consulta" | `main.py` `/api/sinais`, `app.js` | testes de API; cota não consumida em erro |
| Fontes públicas reais | `providers/publico.py` | `curl`: BrasilAPI 200 (CNPJ real) e 400 (fictício), CNPJá 200, BCB SGS 200, Transparência 401 sem chave |
| Modelo de risco + motivos | `risco.py` | testes: 3 vermelhos, 3 amarelos, 6 verdes na carteira demo; CPFs fictícios verde/amarelo |
| Importação de CSV com mapeamento proposto e confirmação | `importacao.py`, `textos.py` | testes: exemplo, colunas sensíveis, limite de linhas, só CSV, token |
| Venda com revisão, token de uso único, histórico e desfazer | `main.py` | teste ponta a ponta |
| Painel de falhas simuladas (parcial, erro de API, erro do modelo) | `DEMO_FALHAS` | testes de parcial e erro de API |
| 54 testes sem rede | `backend/tests/` | `uv run pytest -q` → 54 passed |
| Deploy: Dockerfile + `render.yaml` | raiz | **não executado** |

## O que ficou de fora (e por quê)

- **Régua Gentil (cobrança preventiva)**: fase 2 da proposta.
- **Querido Diário, Asaas sandbox, Resend**: não são necessários para a fase 1; e-mail é simulado por contrato.
- **Persistência (Supabase/Postgres)**: escopo pequeno; o estado em memória basta para a demo.
- **XLSX na importação**: CSV evita dependência extra; a tela explica como exportar do Excel.
- **WhatsApp**: fora do escopo (CLAUDE.md, seção 2).

## Desvios em relação ao `docs/02b` e ao `docs/2-refinamento/02c-ux.md`

| Planejado | Feito | Motivo |
|---|---|---|
| Next.js na Vercel + FastAPI separado | FastAPI servindo HTML/JS puro, um serviço | sem Node no ambiente; menos peças; sessão em memória não funciona em serverless |
| LightGBM + SHAP | regressão logística com contribuições (SHAP linear) | sem dados reais para treinar; auditável |
| Tool `propor_acao` | endpoint `POST /api/rascunhos` | escolher a condição é decisão humana |
| `docs/2-refinamento/02-arquitetura.md` | não existe; arquitetura no README | o arquiteto não foi acionado |

## Problemas encontrados e corrigidos na construção

- A demo "resultado parcial" não tinha efeito para CNPJs fictícios (a checagem de falha vinha depois do "pular fictício").
- O LLM podia escrever a explicação antes de calcular o sinal; agora o texto é descartado nesse caso (`sinal_via_llm`).
- O motivo de idade dizia "20 anos" para empresas mais antigas (limite da feature); agora diz "20 anos ou mais".
- `/api/agente/perguntas` respondia 404 para cliente do Radar numa sessão nova (a varredura não tinha rodado); achado pelos testes.
- Linha do tempo do Radar dizia "Consultei o cadastro de 0 CNPJ(s) reais" quando a carteira só tinha fictícios.

## Problemas conhecidos

- Estado em memória: reinício do servidor apaga sessões; só 1 worker.
- O texto da IA depende da qualidade do Gemini; não há avaliação automática do conteúdo (só das travas).
- O alerta de mudança de faixa do Radar usa uma faixa anterior **semeada** na demo (não há histórico real de varreduras).
