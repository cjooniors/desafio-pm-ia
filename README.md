# Radar do negócio

> Protótipo de desafio técnico (PM Tech Specialist – IA, Produtos PME). **Não é um produto oficial da Serasa Experian.**
> Score, negativação e protesto são **simulados**; os documentos da demonstração são **fictícios**.

Um agente de IA que ajuda a pequena empresa a **não vender a prazo no escuro**: antes da venda, ele reúne dados públicos reais e dados de crédito (simulados), um modelo de risco calcula o **sinal (verde, amarelo ou vermelho), o limite e as parcelas**, e a IA explica o porquê em português simples. Depois, o **Radar** acompanha a carteira de clientes e avisa quem piorou.

- **Aplicação:** _a definir (link após o deploy)_
- **Documentos do produto:** [`docs/`](docs/) · **Registro de uso de IA:** [`AI_LOG.md`](AI_LOG.md) · **Notas de construção:** [`docs/3-desenvolvimento/build-notes.md`](docs/3-desenvolvimento/build-notes.md)

---

## Sumário

1. [O problema](#1-o-problema)
2. [O que o protótipo faz](#2-o-que-o-protótipo-faz)
3. [Arquitetura](#3-arquitetura)
4. [O agente](#4-o-agente)
5. [Dados: o que é real e o que é simulado](#5-dados-o-que-é-real-e-o-que-é-simulado)
6. [Modelo de risco](#6-modelo-de-risco)
7. [Como rodar](#7-como-rodar)
8. [Testes](#8-testes)
9. [API](#9-api)
10. [Segurança, LGPD e limites de uso](#10-segurança-lgpd-e-limites-de-uso)
11. [Deploy](#11-deploy)
12. [Limitações conhecidas e desvios do planejado](#12-limitações-conhecidas-e-desvios-do-planejado)
13. [Como foi construído](#13-como-foi-construído)

---

## 1. O problema

Micro e pequenas empresas de comércio e serviços vendem a prazo (crediário, boleto, mensalidade) **por intuição**. Em geral só descobrem que o cliente não paga quando a parcela atrasa. Detalhes e fontes em [`docs/1-discovery/01-discovery.md`](docs/1-discovery/01-discovery.md); personas (Marta, Ricardo, Juliana) em [`docs/1-discovery/01b-personas-e-propostas.md`](docs/1-discovery/01b-personas-e-propostas.md).

**Hipótese (proposta):** se a PME recebe um sinal de risco com limite e condição sugeridos **na hora da venda**, e acompanha a carteira de forma contínua, a inadimplência cai.
**Métricas propostas:** % das vendas a prazo consultadas antes da venda; atraso acima de 30 dias comparado a um grupo de controle.

Esta é a **fase 1** da proposta recomendada (Venda Segura): **Radar de Clientes + Sinal Verde**. A cobrança preventiva (Régua Gentil) fica para a fase 2.

## 2. O que o protótipo faz

| Tela | Rota | O que acontece |
|---|---|---|
| **Radar** | `#/radar` | Carteira de clientes em três faixas (risco, atenção, estável), valores a receber, alertas de quem piorou, linha do tempo "O que o agente fez", histórico. Botão "Atualizar agora" (limite diário). |
| **Importar carteira** | `#/importar` | Envio de CSV. O agente propõe onde cada coluna entra; **você revisa e confirma** antes de importar. Planilha de exemplo disponível. |
| **Cliente** | `#/cliente/:id` | Faixa, motivos com rótulo de origem, explicação (IA ou texto automático), fontes consultadas, ação sugerida, pergunta livre ao agente, rascunho de e-mail de lembrete (**envio simulado**). |
| **Nova venda a prazo (Sinal Verde)** | `#/nova-venda` | CPF/CNPJ, valor e parcelas. O agente trabalha **ao vivo** (streaming), passo a passo; resultado com sinal, limite, parcelas, alternativa (entrada + parcelas ou à vista) e motivos. "Parar consulta" interrompe sem consumir cota. |
| **Confirmar** | `#/confirmar` | Revisão do que vai ser gravado ("o quê, para quem, quando, efeito"). **Nada é gravado sem o clique de confirmação**. A venda pode ser desfeita. |

Um **painel de demonstração** (canto inferior direito) simula falhas para mostrar como o app se comporta: resultado parcial (fontes públicas fora do ar), erro de API (crédito fora do ar, sem sinal) e erro do modelo de linguagem (sinal mantido, texto indisponível).

**Roteiro sugerido de demonstração (3 minutos):**
1. Radar: ver os 3 alertas e abrir o cliente em risco.
2. Nova venda: clicar no chip "CNPJ fictício (sinal vermelho)", digitar `300000` no valor (a máscara mostra 3.000,00), 6 parcelas → ver o agente trabalhando e a alternativa sugerida.
3. Escolher a condição, revisar e confirmar; ver a venda no histórico e desfazer.
4. Nova venda com o CNPJ real `00.000.000/0001-91` → cadastro real vindo da BrasilAPI e perfil de crédito neutro (não inventamos restrição para empresa real).
5. Painel de demonstração → "Erro de API" → o app não mostra sinal sem dado de crédito.

## 3. Arquitetura

```mermaid
flowchart LR
    U[Navegador<br/>HTML/CSS/JS sem framework] -- "fetch + SSE" --> API[FastAPI<br/>backend/app/main.py]
    API --> AG[Agente<br/>agente.py]
    AG -- "function calling" --> LLM[(Gemini API<br/>opcional)]
    AG --> T1[buscar_dados_publicos]
    AG --> T2[buscar_credito_simulado]
    AG --> T3[calcular_sinal]
    T1 --> BR[(BrasilAPI / CNPJá<br/>REAL)]
    T1 --> PT[(Portal da Transparência<br/>CEIS/CNEP · REAL, exige chave)]
    T2 --> SIM[(Provedor de crédito<br/>SIMULADO)]
    T3 --> BC[(Banco Central SGS<br/>REAL)]
    T3 --> RM[Modelo de risco<br/>risco.py]
    API --> S[(Sessão em memória<br/>por cookie)]
```

- **Um único serviço**: o FastAPI serve a API (`/api/...`) e a interface estática (`frontend/`). Sem build de frontend, sem banco de dados.
- **Separação de responsabilidades**: o **modelo de risco decide** (sinal, limite, parcelas); o **modelo de linguagem orquestra e explica**. A IA não pode alterar números.
- **Sem chave do Gemini o app funciona**: o mesmo plano roda de forma determinística e os textos aparecem rotulados como "texto automático, sem IA".

```
desafio-pm-ia/
├── backend/
│   ├── app/
│   │   ├── main.py            # endpoints, sessão por cookie, SSE, contrato de confirmação
│   │   ├── agente.py          # tools, loop agêntico, plano determinístico, varredura do Radar
│   │   ├── risco.py           # modelo de risco (regressão logística + contribuições)
│   │   ├── llm.py             # cliente REST do Gemini (function calling, JSON)
│   │   ├── textos.py          # perguntas ao agente, mapeamento de colunas, rascunho de e-mail
│   │   ├── importacao.py      # leitura e validação de CSV
│   │   ├── sessao.py          # estado por sessão (em memória, LRU)
│   │   ├── seed.py            # carteira fictícia da demonstração
│   │   ├── config.py          # variáveis de ambiente
│   │   ├── util.py            # CPF/CNPJ, máscaras, moeda, datas
│   │   └── providers/
│   │       ├── publico.py     # BrasilAPI, CNPJá, Portal da Transparência, Banco Central
│   │       └── credito_sim.py # provedor de crédito simulado
│   ├── tests/                 # 54 testes, sem rede
│   └── pyproject.toml / uv.lock
├── frontend/                  # index.html, app.js, styles.css, tokens.css
├── docs/2-refinamento/prototipo/                 # protótipo navegável aprovado (dados mock), referência de UX
├── docs/                      # discovery, personas, viabilidade, UX, notas de construção
├── Dockerfile · render.yaml · .env.example
├── AI_LOG.md · CLAUDE.md
```

## 4. O agente

### 4.1 Tools e classificação (contrato de ações)

Todas as tools do agente são de **leitura**. Ações com efeito ficam **fora do alcance do modelo**: são endpoints que só a interface chama, depois de confirmação humana.

| Tool / ação | Classificação | Quem chama | Fonte |
|---|---|---|---|
| `buscar_dados_publicos(cnpj)` | leitura | agente (LLM) | BrasilAPI → CNPJá (reserva); Portal da Transparência |
| `buscar_credito_simulado(documento)` | leitura | agente (LLM) | provedor simulado |
| `calcular_sinal()` | leitura | agente (LLM) | modelo de risco + Banco Central |
| Registrar venda (`POST /api/vendas`) | **requer confirmação** | interface, com token de uso único | sessão |
| Importar carteira (`POST /api/importacoes/{id}/confirmar`) | **requer confirmação** | interface, com token de uso único | sessão |
| Enviar e-mail (`POST /api/emails/simulacoes`) | **simulada** | interface | nada sai do protótipo, nem com chave de e-mail |

A ideia de uma quarta tool `propor_acao` (doc de UX) virou o endpoint `POST /api/rascunhos`: escolher a condição de pagamento é decisão do lojista, não do modelo.

### 4.2 Loop

```mermaid
sequenceDiagram
    participant UI as Interface
    participant API as FastAPI
    participant LLM as Gemini
    participant T as Tools
    UI->>API: POST /api/sinais (documento, valor, parcelas)
    loop até 6 iterações
        API->>LLM: histórico + declarações das 3 tools
        LLM-->>API: functionCall(s) ou texto final
        API->>T: executa (com travas do servidor)
        T-->>API: resultado
        API-->>UI: evento SSE "passo"
    end
    API->>API: plano determinístico completa o que faltou
    API-->>UI: evento SSE "resultado" (ou "erro", sem sinal)
```

**Travas no servidor (não dependem do prompt):**
- Só o documento da venda pode ser consultado; pedido de outro documento é recusado e aparece na linha do tempo.
- Sem dado de crédito **não há sinal** (o app mostra erro, nunca um sinal "chutado").
- O crédito é tentado no máximo 2 vezes.
- Tool desconhecida não é executada.
- Máximo de 6 iterações por consulta e 80 chamadas ao modelo por sessão.
- Se o modelo escrever a explicação **sem** ter chamado `calcular_sinal`, o texto é descartado e o servidor calcula o sinal.
- Se o modelo falhar (rede, cota, resposta inválida), o plano determinístico completa a consulta: o sinal continua disponível e o texto aparece como indisponível.

**Transparência:** cada passo vira um item da linha do tempo "O que o agente fez" (tool, por quê, fonte, duração, documento mascarado). Cada motivo tem rótulo de origem: `Dado público`, `Dado simulado` ou `Sua planilha`. Textos de IA são rotulados como tal.

### 4.3 Outros usos do modelo de linguagem

| Uso | Onde | Sem chave do Gemini |
|---|---|---|
| Explicar motivos de um cliente do Radar | `agente.explicar_motivos` | texto automático montado a partir dos motivos |
| Responder pergunta livre sobre um resultado | `textos.responder_pergunta` | resposta automática; perguntas fora do escopo (CPF, telefone, sócios, outro documento, assuntos alheios) são barradas **antes** de chegar ao modelo |
| Mapear colunas da planilha (saída JSON) | `textos.mapear_colunas` | regras por nome de coluna; o JSON do modelo é validado contra a lista de campos |
| Rascunhar e-mail de lembrete | `textos.redigir_email` | modelo de texto fixo; destinatários sempre em domínio `.exemplo` |

## 5. Dados: o que é real e o que é simulado

| Dado | Fonte | Real? | Observação |
|---|---|---|---|
| Situação cadastral, abertura, atividade do CNPJ | [BrasilAPI](https://brasilapi.com.br/docs#tag/CNPJ), reserva [CNPJá aberta](https://cnpja.com/api/open) | **Real** | Sócios, telefones e e-mails da resposta são **descartados** (minimização). Cache de 24 h. |
| Sanções do governo (CEIS/CNEP) | [Portal da Transparência](https://portaldatransparencia.gov.br/api-de-dados) | **Real** | Exige chave gratuita (`TRANSPARENCIA_API_KEY`). Sem chave, o passo aparece como "pulado". |
| Taxa de inadimplência PJ e PF | [Banco Central SGS](https://dadosabertos.bcb.gov.br/) séries 21083 (PJ) e 21084 (PF) | **Real** | Calibra o intercepto do modelo. Se o BC não responder, usa um valor de reserva **rotulado** como tal. |
| Score, negativação, protesto, atrasos no mercado | `providers/credito_sim.py` | **Simulado** | As APIs de crédito da Serasa são pagas. Interface igual à que um cliente real teria: trocar = substituir o módulo. |
| Carteira de clientes da demo | `seed.py` | **Fictício** | CNPJs `00.000.1NN/0001-00` e CPFs `000.000.001-91` / `000.000.002-72`. |
| Sua planilha | upload CSV | do usuário | Fica só na sessão, em memória. Colunas sensíveis (salário, nascimento, RG…) são recusadas. |

**Regra de honestidade:** um CNPJ **real** fora da base sintética recebe perfil de crédito **neutro** (score 650, sem restrições). Nunca atribuímos uma restrição inventada a uma empresa real. **CPFs reais são recusados**: só os 2 CPFs fictícios da demo funcionam.

## 6. Modelo de risco

Regressão logística com **coeficientes de especialista** (premissas, não treinados), em [`backend/app/risco.py`](backend/app/risco.py).

- **Intercepto** = logit da taxa de inadimplência do Banco Central do tipo de documento (PJ ou PF), do último mês disponível.
- **Contribuição de cada fator** = `coef × (x − referência)`. Num modelo linear com fatores independentes, isso é exatamente o valor SHAP; os 5 maiores (|contribuição| ≥ 0,1) viram os **motivos**.
- **Fonte ausente = fator fora** (não vira zero). Por exemplo, para CPF não há fatores públicos.

| Fator | Coef. | Referência | Origem |
|---|---|---|---|
| score (0–1000) | −0,008 | 650 | simulado |
| negativação ativa | +1,6 | 0 | simulado |
| protestos (máx. 3) | +1,2 | 0 | simulado |
| score caiu de faixa no mês | +0,5 | 0 | simulado |
| atrasos > 30 dias em 12 meses (máx. 3) | +0,6 | 0 | simulado |
| atraso médio com você, dias (máx. 90) | +0,06 | 3 | planilha |
| idade da empresa, anos (máx. 20) | −0,12 | 5 | público |
| situação cadastral irregular | +2,0 | 0 | público |
| consta em CEIS/CNEP | +1,5 | 0 | público |

| Sinal | Probabilidade de atraso | Parcelas máx. | Limite |
|---|---|---|---|
| verde | < 6% | 6 | 100% da referência |
| amarelo | 6% a 15% | 3 | 50% |
| vermelho | ≥ 15% | 0 (à vista) | 0 |

**Referência de limite:** o limite atual do cliente (se veio na planilha) ou `10.000 × score/1000` para CNPJ e `3.000 × score/1000` para CPF, arredondado para baixo em centenas. Se a proposta passa do sugerido, o modelo monta uma **alternativa** (entrada + parcelas dentro do limite, ou à vista).

**Por que não LightGBM** (sugerido em `docs/02b`): não há dados reais de pagamento para treinar; um modelo treinado em dado inventado só pareceria mais sofisticado. O linear é auditável linha a linha. Os coeficientes e limiares **devem ser recalibrados com dados reais** antes de qualquer uso de verdade. Variáveis vedadas pela Lei 12.414, art. 7º-A, não existem no modelo.

## 7. Como rodar

Pré-requisito: [uv](https://docs.astral.sh/uv/) (instala o Python 3.12 sozinho).

```bash
cd backend
uv sync                                   # cria .venv e instala dependências
uv run uvicorn app.main:app --reload      # http://localhost:8000
```

Com chaves (opcional):

```bash
cp ../.env.example .env                   # preencha GEMINI_API_KEY e/ou TRANSPARENCIA_API_KEY
uv run --env-file .env uvicorn app.main:app --reload
```

Confira em `http://localhost:8000/api/saude`: `llm_ativo` e `transparencia_ativa` mostram o que está ligado.

### Variáveis de ambiente

| Variável | Padrão | Para quê |
|---|---|---|
| `GEMINI_API_KEY` | vazio | Liga o agente com IA. Vazio = plano fixo e textos automáticos. |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Modelo do Gemini. |
| `TRANSPARENCIA_API_KEY` | vazio | Liga a consulta de sanções (CEIS/CNEP). |
| `DEMO_FALHAS` | `true` | Habilita o painel de falhas simuladas. |
| `HTTP_TIMEOUT_S` | `8` | Timeout das APIs públicas. |
| `COTA_CONSULTAS_MES` | `50` | Consultas do Sinal Verde por sessão (a demo começa com 12 usadas). |
| `MAX_LINHAS_PLANILHA` | `200` | Linhas por importação. |
| `MAX_ATUALIZACOES_DIA` | `3` | "Atualizar agora" no Radar por dia. |
| `MAX_CHAMADAS_LLM_SESSAO` | `80` | Teto de custo de IA por sessão. |
| `MAX_ITERACOES_AGENTE` | `6` | Iterações do loop por consulta. |
| `MAX_VALOR_VENDA` | `100000` | Acima disso, o app recomenda análise completa. |
| `MAX_SESSOES` | `500` | Sessões em memória (as mais antigas saem primeiro). |

> Aviso sobre o Gemini: no plano gratuito, o Google pode usar os dados enviados para melhorar seus produtos. O protótipo só envia dados fictícios ou públicos.

## 8. Testes

```bash
cd backend
uv run pytest -q
```

**54 testes, sem rede**: as fontes públicas são substituídas por respostas fixas e o Gemini por um `httpx.MockTransport`.

| Arquivo | Cobre |
|---|---|
| `tests/test_unidades.py` | CPF/CNPJ, sinais da base sintética, motivos ordenados, calibração pela taxa do BC, fonte ausente, perfil neutro, descarte de sócios/telefone/e-mail da BrasilAPI, guardrail de perguntas, CSV (separador, latin-1, valores brasileiros, colunas sensíveis) |
| `tests/test_api.py` | streaming do sinal, CNPJ real com perfil neutro, CPF real recusado, valor acima do limite, erro de API sem sinal (2 tentativas), resultado parcial, cota só conta consulta concluída, limite de cota, fluxo venda → confirmação → token de uso único → histórico → desfazer, venda à vista, isolamento entre sessões, e-mail simulado, importação com confirmação, limite de linhas, só CSV, perguntas |
| `tests/test_agente_llm.py` | **loop com o Gemini simulado**: o modelo escolhe as tools; servidor bloqueia consulta de outro documento; texto escrito sem `calcular_sinal` é descartado; tool desconhecida não executa; limite de iterações; modelo fora do ar cai no plano fixo; limite de chamadas por sessão |

## 9. API

Erros sempre no formato `{"erro": {"tipo", "mensagem", "pode_tentar_de_novo"}}`. Tipos: `entrada_invalida`, `fora_do_escopo`, `limite`, `api_indisponivel`, `confirmacao_invalida`, `nao_encontrado`, `formato`.

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/saude` | Status: IA ligada, chave de sanções, versão do modelo de risco |
| GET | `/api/demo` | Empresa, documentos fictícios, cota, limites |
| POST | `/api/demo/reiniciar` | Volta a sessão ao estado inicial |
| GET | `/api/demo/planilha-exemplo` | CSV de exemplo |
| GET | `/api/carteira` | Radar: totais, faixas, alertas, clientes, linha do tempo |
| POST | `/api/carteira/atualizar` | Nova varredura (limite diário) |
| GET | `/api/clientes/{id}` | Detalhe, motivos, explicação, fontes |
| POST | `/api/sinais` | **SSE**: eventos `passo`, `resultado` ou `erro` |
| POST | `/api/agente/perguntas` | Pergunta sobre um resultado (`contexto`: `cliente` ou `consulta`) |
| POST | `/api/rascunhos` | Cria rascunho de venda (`condicao`: `alternativa` ou `original`) |
| GET | `/api/rascunhos/{id}` | Abre a revisão e **emite o token de confirmação** |
| POST | `/api/vendas` | Registra a venda (**exige token**, uso único) |
| DELETE | `/api/vendas/{id}` | Desfaz |
| POST | `/api/emails/rascunho` | Rascunho de e-mail (cliente ou resumo semanal) |
| POST | `/api/emails/simulacoes` | "Envia" (**simulação**: `enviado: false`) |
| POST | `/api/importacoes` | Lê CSV e propõe mapeamento (multipart) |
| POST | `/api/importacoes/{id}/confirmar` | Importa (**exige token**) e roda o Radar |
| GET | `/api/historico` | O que foi gravado ou simulado na sessão |

Documentação interativa gerada pelo FastAPI: `http://localhost:8000/docs`.

## 10. Segurança, LGPD e limites de uso

- **Segredos** só em variáveis de ambiente; `.env` está no `.gitignore`; `.env.example` sem valores.
- **Ações com efeito**: venda e importação exigem token de uso único emitido ao abrir a tela de revisão (comparado em tempo constante); e-mail é sempre simulado; tudo vai para o histórico e venda pode ser desfeita.
- **Finalidade**: só o documento da venda pode ser consultado; o valor da venda é obrigatório; consultas a terceiros pela pergunta livre são barradas.
- **Minimização**: sócios, telefones e e-mails das respostas públicas são descartados; documentos aparecem mascarados na linha do tempo; CPFs reais não são aceitos; planilhas com colunas sensíveis são recusadas.
- **Sessão**: cookie `httponly`, `samesite=lax`; estado isolado por sessão, em memória, sem persistência.
- **Custos e abuso**: cota de consultas, limite de chamadas ao modelo, de iterações do agente, de linhas, de tamanho de arquivo (300 KB), de atualizações por dia e de valor da venda.
- **Honestidade**: dado simulado sempre rotulado; sem dado de crédito não há sinal; o sinal é recomendação: a decisão de vender é do lojista.

## 11. Deploy

Recomendado: **um único serviço com processo persistente** (Render, Fly.io, Railway). Vercel ou Netlify serverless **não** servem para este backend, porque as sessões ficam em memória.

**Render (blueprint incluído):**
1. Suba o repositório no GitHub.
2. No Render: _New → Blueprint_ → escolha o repositório (`render.yaml` na raiz).
3. Preencha `GEMINI_API_KEY` e `TRANSPARENCIA_API_KEY` no painel (opcionais).
4. Health check: `/api/saude`.

O `Dockerfile` também serve para Fly.io, Railway ou qualquer host de contêiner. Ele roda com **1 worker de propósito** (estado em memória). No plano gratuito do Render, o serviço "dorme" sem uso e a primeira requisição demora; a sessão da demonstração recomeça quando ele reinicia.

## 12. Limitações conhecidas e desvios do planejado

- **Caminho com Gemini testado só com o modelo simulado**: sem chave neste ambiente, o loop foi validado com `httpx.MockTransport`. Validar com chave real antes da apresentação.
- **Dockerfile e `render.yaml` não executados** (Docker indisponível no ambiente de construção). O app foi rodado localmente com `uvicorn`.
- **Estado em memória**: reiniciar o servidor apaga as sessões. Escalar horizontalmente exige um armazenamento compartilhado (por exemplo, Postgres/Supabase, como planejado em `docs/02b`).
- **Apenas CSV** (não XLSX) na importação.
- **Querido Diário** e **Asaas sandbox** (citados em `docs/02b`) não foram implementados nesta fase.
- **Desvios do `docs/02b`**: Next.js + Supabase → FastAPI servindo HTML/JS puro, sem banco (escopo pequeno, um serviço só); LightGBM → regressão logística com pesos de especialista (sem dados para treinar); tool `propor_acao` → endpoint de rascunho (decisão humana).
- **Sem `docs/2-refinamento/02-arquitetura.md`**: a arquitetura foi decidida na construção e está documentada aqui e em [`docs/3-desenvolvimento/build-notes.md`](docs/3-desenvolvimento/build-notes.md).
- **Coeficientes do modelo são premissas**, não resultado de treino.

## 13. Como foi construído

Squad de agentes de IA (Claude) com papéis definidos em [`agents/`](agents/) e memória compartilhada em [`CLAUDE.md`](CLAUDE.md): product-designer (discovery), ux-ui-designer (protótipo navegável em `docs/2-refinamento/prototipo/` e spec em `docs/2-refinamento/02c-ux.md`), construtor (este código) e, em seguida, revisor e redator. O humano decide; as correções e discordâncias estão em [`AI_LOG.md`](AI_LOG.md).
