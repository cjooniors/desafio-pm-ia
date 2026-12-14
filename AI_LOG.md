# AI_LOG.md — Registro de uso de IA

Entregável obrigatório. Preencha **enquanto trabalha**, não no final.

## Ferramentas usadas

| Ferramenta / modelo | Para que foi usada | Onde (agente / etapa) |
|---|---|---|
| Claude (app, Claude Docs) | Discovery, personas e propostas, pesquisa secundária com fontes | product-designer → `docs/1-discovery/01-discovery.md`, `docs/1-discovery/01b-personas-e-propostas.md` |
| Claude (app, Claude Docs) + agente de planejamento | Viabilidade técnica, regulatória e arquitetura do protótipo | arquiteto → `docs/2-refinamento/02a-viabilidade-sinal-verde.md`, `docs/2-refinamento/02b-viabilidade-propostas.md` |
| Claude Code (VS Code) | Trazer os docs do Claude para o repositório e atualizar CLAUDE.md | 11/12/2026 |

## Prompts importantes

### 2026-12-11 — construtor — construir a fase 1 (Radar + Sinal Verde)
**Prompt:**
```
Contrutor, desenvolva a solução, utilizando precefencialmente um backend em python e apis utilizando fast API. Crie um arquivo de README claro e detalhado para documentar o desenvolvimento.
```
**Resultado (resumo):** backend FastAPI + frontend HTML/JS a partir do protótipo aprovado; agente com 3 tools de leitura e Gemini (opcional); APIs reais BrasilAPI/CNPJá, Banco Central e Portal da Transparência; 54 testes sem rede; README e `docs/3-desenvolvimento/build-notes.md`.
**O que funcionou / o que não funcionou:** os testes acharam um bug real (pergunta ao agente sobre cliente numa sessão nova dava 404). A IA desviou do 02b (LightGBM → regressão logística; Next.js → HTML/JS) e registrou como "aguarda aprovação". O loop com Gemini real e o deploy ainda não foram validados.

### 2026-12-12 — redator — pitch e roteiro
**Prompt:**
```
Redator, crie o roteiro e os slides editáveis (pptx) da apresentação
```
**Resultado (resumo):** deck de 8 slides + apêndice, com fala nas notas; roteiro de 9:45 com demo e perguntas difíceis. Números só dos docs da squad e da API do Banco Central.
**O que funcionou / o que não funcionou:** ao tirar as capturas para o slide 4, apareceu um bug: o botão "Parar consulta" não sumia após o resultado (CSS do botão anulava o atributo `hidden`); corrigido. Ficaram lacunas para o humano: link, tempo investido, nº de PMEs que vendem a prazo.

### 2026-12-12 — revisor — QA e homologação
**Prompt:**
```
Revisor, como QA da solução, crie cenários de teste e homologue a solução. Caso necessário proponha melhorias que devem ser validadas pelo UX e arquiteto e posteriormente desenvolvidas pelo construtor.
```
**Resultado (resumo):** `docs/3-desenvolvimento/03-revisao.md` com 17 achados (1 crítico: app não publicado), 7 melhorias para validar com UX e arquiteto; `backend/tests/test_qa_revisor.py` (cenários adversariais, achados como xfail estrito); E2E no navegador e teste de carga em `backend/qa/`; `docs/3-desenvolvimento/03-escala-insumos.md`.
**O que funcionou / o que não funcionou:** os testes provaram defeitos que o construtor (a mesma IA) não viu: cota contornável sem cookie, health check expulsando sessões, CPF real entrando pela planilha, filtro barrando "Devo vender para ele?". Duas falhas do E2E eram do próprio script de teste e foram descartadas depois de conferidas.

### 2026-12-13 — redator — documento de produto
**Prompt:**
```
Redator crie o Documento de produto (até 2 páginas). A análise da dor (quem sofre, tamanho, impacto no cliente e no negócio, alternativas atuais), a hipótese, a métrica de sucesso, o que ficou fora do escopo e por quê.
```
**Resultado (resumo):** `docs/3-desenvolvimento/06-documento-produto.md`, com números só do discovery, das personas e do pitch. A primeira versão tinha cerca de 1.500 palavras e passava de 2 páginas; foi cortada até caber (conferido no Word, A4, Calibri 11).
**O que funcionou / o que não funcionou:** o redator propôs uma métrica nova de proteção ("vendas a prazo por loja não podem cair"), marcada como proposta para o humano confirmar. A lacuna do nº de PMEs que vendem a prazo continua visível, sem estimativa inventada.

### 2026-12-14 — redator — visão de escala
**Prompt:**
```
Crie um aquivo pdf com 1 página falando da visão de escala. Aqui foque em como a solução se relaciona com o portifólio de produtos criando oportunidade de interação com produtos já existe e/ou corrigindo dores que já possam existis neles. Também mencione que vários processos como, autenticação, segurança, observabilidade e limitações juridicas foram abstraidos no projeto e que devem ser revistos antes dos próximos
```
**Resultado (resumo):** `docs/3-desenvolvimento/07-visao-escala.md` e `.pdf` (1 página). O humano mudou o foco que o redator tinha previsto (segurança, LGPD, custo, observabilidade como lista técnica) para a relação com o portfólio Serasa; os temas técnicos viraram a tabela "o que foi abstraído e precisa ser revisto".
**O que funcionou / o que não funcionou:** a primeira versão passou de 1 página e foi enxugada (linhas de tabela unidas). A exportação pelo Word travou com processos ocultos; o PDF passou a ser gerado pelo Edge headless.

### [data] — [agente] — [objetivo]
**Prompt:**
```
(cole aqui)
```
**Resultado (resumo):**
**O que funcionou / o que não funcionou:**

## Correções e discordâncias da IA (mínimo 1, ideal 3 ou mais)

> Estes são os exemplos mais valiosos para a banca e para o slide 5.

### Caso 1 — 2026-12-11 — product-designer
- **O que a IA propôs:** três propostas separadas (Sinal Verde, Radar de Clientes, Régua Gentil), recomendando o Radar primeiro.
- **Por que discordei / o que estava errado:** _(completar: por que achei que separadas eram mais fracas)_
- **O que fiz no lugar:** sugeri a Proposta 4, Venda Segura, unindo Sinal Verde e Régua Gentil numa só jornada; a IA reavaliou e ela passou a ser a recomendação de maior impacto.
- **Aprendizado:** _(completar)_

### Caso 2 — 2026-12-11 — arquiteto (a confirmar)
- **O que a IA propôs:** Sinal Verde com MVP via bot de WhatsApp (`docs/02a`).
- **Por que discordei / o que estava errado:** _(completar: o doc `02b` traz "P1 revisado sem WhatsApp"; confirme se a restrição foi sua e o motivo)_
- **O que fiz no lugar:** protótipo web + e-mail, com dados exclusivos da Serasa simulados.
- **Aprendizado:** _(completar)_

### Caso 3 — 2026-12-12 — ux-ui-designer / construtor
- **O que a IA propôs:** nome provisório "Prazo Claro" para o app (`docs/2-refinamento/02c-ux.md`), usado no protótipo e na aplicação.
- **Por que discordei / o que estava errado:** já existe uma marca com nome muito parecido; usar o nome traria risco de conflito de marca. A IA não checou nomes existentes antes de propor.
- **O que fiz no lugar:** renomeei o portal para **"Radar do negócio"**.
- **Aprendizado:** pedir à IA uma checagem de anterioridade (busca de marcas/nomes) antes de adotar qualquer nome, mesmo provisório.

## O que a IA fez vs. o que eu fiz

| Etapa | IA | Eu (decisão / julgamento) |
|---|---|---|
| Discovery | | |
| Arquitetura | | |
| Código | Construtor escreveu backend, frontend, testes e README; testou com APIs reais (curl) e capturas de tela | _(preencher: o que você revisou, aprovou ou mudou)_ |
| Revisão | Revisor criou cenários de QA, rodou E2E e carga, e listou 17 achados com evidência | _(preencher: quais achados você priorizou ou rejeitou)_ |
| Pitch | Redator escreveu os 8 slides + apêndice (`docs/3-desenvolvimento/04-pitch-radar-do-negocio.pptx`) e o roteiro com perguntas difíceis (`docs/3-desenvolvimento/05-roteiro.md`); recusou estimar o nº de PMEs que vendem a prazo (sem fonte) e deixou a lacuna visível | _(preencher: o que você reescreveu, cortou ou rejeitou)_ |

## O que não funcionou

-
