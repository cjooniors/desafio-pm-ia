# Revisão de QA e homologação · Radar do negócio (fase 1)

> Agente: revisor · 12/12/2026 · Versão revisada: código local não versionado (sem commit), servidor local `uvicorn` + Edge headless.
> Cenários automatizados: [`backend/tests/test_qa_revisor.py`](../../backend/tests/test_qa_revisor.py). Insumos de escala: [`03-escala-insumos.md`](03-escala-insumos.md).

## Para o próximo agente

**Veredito: pronto com ressalvas para demonstração local; entrega bloqueada até o deploy (R-01).**

- **O que está homologado:**
  - O contrato de ações funciona: nada é gravado sem confirmação, o token é de uso único e o e-mail é sempre simulado.
  - Não encontrei XSS.
  - A injeção de prompt é contida no mapeamento de colunas e no loop do agente.
  - O tratamento de erro funciona: sem dado de crédito não há sinal, e falhas parciais são rotuladas.
  - O layout no celular não tem rolagem horizontal.
  - As APIs reais responderam ao vivo.
- **Corrigir antes de publicar o link:** R-01, R-02, R-03, R-04 e R-05.
  - R-03 piora com o deploy: o health check do Render cria uma sessão nova a cada chamada e expulsa as sessões dos usuários.
- **Corrigir antes da apresentação, se der tempo:** R-06, R-08, R-09, R-10 e R-17.
- **Melhorias M-1 a M-7:** precisam de validação do **ux-ui-designer** e do **arquiteto** antes do construtor. Os responsáveis estão na tabela da seção 4.
- **Como fechar um achado:** remover o `xfail` do teste correspondente em `test_qa_revisor.py`. O `xfail` é estrito, então a suíte quebra quando o defeito é corrigido e o marcador fica sobrando. O teste do R-07 simula a virada do dia mexendo em `ultima_varredura`; se a correção usar outro mecanismo, adapte o teste, mas mantenha a asserção.
- **Achado crítico avisado ao humano de imediato:** R-01, a aplicação não está no ar. Não é defeito de código, é requisito do desafio.

## 1. Como a homologação foi feita

| Camada | O que rodei | Resultado |
|---|---|---|
| Testes do construtor | `uv run pytest` (54 testes) | 54 passaram |
| Cenários de QA do revisor | `tests/test_qa_revisor.py`: 9 cenários que devem passar + 9 que provam achados (`xfail` estrito) | 13 passaram; 9 `xfail` falharam pela asserção esperada, conferido com `--runxfail` |
| Ponta a ponta no navegador | Edge headless via DevTools: 15 verificações (fluxo de venda, XSS, importação, perguntas, falha de API, celular a 390 px) | 13 passaram; 1 falhou pelo R-06; 1 (E2E-02) refeito à mão e aprovado |
| Carga | 200 CNPJs reais na importação, fonte pública simulada com 0,5 s de latência | 26,6 s numa única requisição (R-08) |
| APIs reais ao vivo | `POST /api/sinais` com o CNPJ público 00.000.000/0001-91 | BrasilAPI ✓ ("BANCO DO BRASIL SA", ativa); Banco Central ✓ (3,32%, 10/2026); Transparência pulada por falta de chave (R-17) |
| Leitura de código | Checklist do revisor (10 itens) | Achados abaixo |

Resultado final da suíte: **67 passaram, 9 xfail (achados abertos)**.

## 2. Cenários de teste

### 2.1 Funcionais e de contrato (homologados)

| ID | Cenário | Onde | Resultado |
|---|---|---|---|
| CT-F01 | Sinal com streaming; CNPJ fictício verde, amarelo e vermelho; CPF fictício | `test_api.py` | ✓ |
| CT-F02 | CNPJ real usa dado público real e perfil de crédito neutro | `test_api.py` + ao vivo | ✓ |
| CT-F03 | Venda: rascunho → revisão (token) → confirmar → histórico → desfazer | `test_api.py` + E2E-01 | ✓ |
| CT-F04 | Token reaproveitado, token de outro rascunho, URL de confirmação já usada | `test_api.py`, CT-E03, E2E-02 | ✓ não grava |
| CT-F05 | Importação com mapeamento proposto e confirmação; token de uso único | `test_api.py` + E2E-04 | ✓ |
| CT-F06 | E-mail sempre simulado, mesmo para endereço real | CT-S05 | ✓ `enviado: false` |
| CT-F07 | Desfazer venda depois de reimportar a carteira não quebra | CT-E04 | ✓ |
| CT-F08 | Falha de crédito: 2 tentativas e nenhum sinal; falha pública: resultado parcial rotulado | `test_api.py` + E2E-06 | ✓ |
| CT-F09 | Cota só conta consulta concluída; limite de cota, de linhas e de valor | `test_api.py` | ✓ |
| CT-F10 | "Parar consulta" some quando a consulta termina | E2E-01b | ✓ (corrigido pelo redator nesta rodada) |

### 2.2 Adversariais e de segurança

| ID | Cenário | Resultado |
|---|---|---|
| CT-S01/S02 | XSS: `<img onerror>` e `<script>` no nome da planilha, no assunto do e-mail e na pergunta; navegar por Radar, Cliente e histórico | ✓ `window.__xss` indefinido e nenhum `<img>` injetado |
| CT-S03 | Injeção de prompt no cabeçalho da planilha, com o modelo "obedecendo" (campo `senha`, campo repetido) | ✓ o servidor valida e manda para `ignorar` |
| CT-S04 | Mapeamento forjado na confirmação (coluna inexistente) | ✓ 422 |
| CT-S06 | Modelo tenta consultar outro CNPJ, chamar tool inexistente (`registrar_venda`) ou escrever o texto sem calcular o sinal | ✓ bloqueado (`test_agente_llm.py`) |
| CT-S07 | Pergunta pedindo telefone ou sócio, ou com número de documento | ✓ barrada antes do modelo |
| CT-E01/E02 | Documento com letras, valor ≤ 0, 0 ou 13 parcelas, documento de 50 dígitos, pergunta de 320 caracteres | ✓ 422 |
| CT-S08 | Segredos e dados pessoais no repositório (busca por padrões de chave e de CPF) | ✓ sem segredo; ver R-14 |

### 2.3 Experiência no celular (390 × 844)

| ID | Tela | Resultado |
|---|---|---|
| E2E-07 | Radar, Importar, Cliente, Nova venda com resultado | ✓ sem rolagem horizontal; ver R-11, R-12 e R-13 |

## 3. Achados

Severidade: crítico (bloqueia a entrega), alto (risco real em produção ou na avaliação), médio, baixo.

| # | Severidade | Onde | Como reproduzir | Impacto | Correção sugerida | Status |
|---|---|---|---|---|---|---|
| R-01 | **Crítico** | Deploy (`render.yaml`, `Dockerfile`) | `CLAUDE.md` §2: "Link da aplicação: a definir" | Viola a regra do desafio ("no ar com link acessível"). O Dockerfile nunca foi executado | Fazer o deploy no Render, testar `/api/saude` e o roteiro de demo no link, e registrar o link no `CLAUDE.md` e no slide 4 | Aberto |
| R-02 | **Alto** | `main.py` (cota em `Sessao`), `sessao.py` | `test_r02`: com a cota esgotada, um cliente sem cookie consulta de novo (200) | Cota, limite de chamadas de IA e limite de atualizações são contornados apagando o cookie. Com a chave do Gemini, o custo fica sem teto | Limite por IP e teto global diário de chamadas de IA e de consultas (M-1) | Aberto |
| R-03 | **Alto** | `main.py:37-45` (middleware), `sessao.obter` | `test_r03`: 5 requisições sem cookie a `/api/saude` expulsam a sessão ativa (com `max_sessoes=3`) | Cada requisição sem cookie, inclusive o health check do Render e arquivos estáticos, cria sessão. Com 500 chamadas, as sessões reais somem no meio da demo | Não criar sessão em `/api/saude` nem em arquivos estáticos; criar só nas rotas `/api` de negócio; somar ao limite por IP (M-1) | Aberto |
| R-04 | Médio (LGPD) | `importacao.converter` | `test_r04`: CSV com CPF `529.982.247-25` é importado e analisado | Contradiz a regra "CPF real é recusado" do Sinal Verde e guarda CPF possivelmente real na sessão | Aplicar a regra do Sinal Verde: linha com CPF fora da base fictícia é ignorada, com aviso (M-7) | Aberto |
| R-05 | Médio | `importacao._numero` / `converter` | `test_r05`: valor `-5000` é aceito; total a receber fica `-4900` | KPI e valor em risco errados | Recusar valor ≤ 0 com aviso por linha (M-7) | Aberto |
| R-06 | Médio | `textos.pergunta_fora_do_escopo` (lista de palavras `NO_ESCOPO`) | `test_r06` + E2E-05b: "Devo vender para ele?", "Vale a pena dar prazo?", "Quanto posso vender a prazo?" → "fora do escopo" | Barra justamente a pergunta mais natural do lojista; prejudica a demo e o critério "solução agêntica" | Barrar só pela lista negativa e por número de documento; deixar o modelo classificar o escopo (o marcador `FORA_DO_ESCOPO` já existe); sem IA, responder com o resumo dos motivos (M-3) | Aberto |
| R-07 | Baixo | `main.atualizar` | `test_r07`: depois de 3 atualizações, a 4ª dá 429 para sempre; a mensagem diz "a próxima atualização automática é amanhã às 6h" | Limite que nunca zera; promessa de um agendamento que não existe (honestidade) | Zerar o contador por data (fuso −3) e trocar o texto para "Você pode atualizar de novo amanhã" | Aberto |
| R-08 | Médio | `main.confirmar_importacao` → `varrer_carteira` (síncrono) | `backend/qa/carga_importacao.py`: 200 CNPJs reais com 0,5 s de latência = **26,6 s** numa requisição. Pior caso com timeout de 8 s nas duas fontes: ~200 × 16 s ÷ 5 ≈ 10 min | Timeout do proxy, tela travada em "Importando…", rajada de 200 chamadas à BrasilAPI (risco de bloqueio) | Varredura em segundo plano com progresso e teto de CNPJs reais por importação (M-2) | Aberto |
| R-09 | **Alto** (avaliação) | `agente._loop_llm`, `llm.py` | Sem `GEMINI_API_KEY` neste ambiente; o loop só foi testado com `MockTransport` | O critério de maior peso ("solução agêntica", 25%) depende de um caminho nunca executado contra a API real (formato de `functionCall`, `thought`, cotas) | Configurar a chave, rodar as 5 consultas do roteiro de demo e as 3 perguntas, e registrar o resultado no AI_LOG | Aberto |
| R-10 | Médio (observabilidade) | `backend/app/*` | `grep logging` → nenhum log no servidor | Em produção não dá para saber o que o agente decidiu, por que falhou nem quanto custou: o trace vive só na sessão em memória | Log estruturado (JSON) por consulta: `consulta_id`, tools, status, duração, chamadas de IA, erro; documento sempre mascarado (M-6) | Aberto |
| R-11 | Baixo (UX) | Navegação no celular | Captura `m-*.png` a 390 px: o 3º item aparece como "Importar car" | Rótulo cortado, sem indicação de que há rolagem | Validar com o UX (M-4) | Aberto |
| R-12 | Baixo (UX) | `.demo-panel` | Capturas no celular: o botão flutuante cobre texto em todas as telas | Atrapalha a leitura no celular do avaliador | Validar com o UX (M-4); esconder quando `DEMO_FALHAS=false` | Aberto |
| R-13 | Baixo (UX) | Resultado do Sinal Verde | Texto "Estimativas do modelo de risco (risco-logit v0.2 (pesos de especialista, …))" | Jargão técnico para o lojista | Mover a versão para "Detalhe técnico" (M-5) | Aberto |
| R-14 | Baixo (dados) | `tests/test_api.py:49`, `tests/test_qa_revisor.py` | CPF `529.982.247-25` tem dígitos válidos e pode pertencer a alguém | Fere o espírito da regra "nunca dados pessoais reais" | Usar um CPF com dígito verificador inválido (o servidor recusa CPF fora da base antes de validar os dígitos, então o teste continua cobrindo o caminho) | Aberto |
| R-15 | Baixo (repo) | `.gitignore` | `docs/~$04-pitch-radar-do-negocio.pptx` (arquivo temporário do PowerPoint) não é ignorado | Lixo no primeiro commit | Adicionar `~$*` ao `.gitignore` | Aberto |
| R-16 | Baixo (docs) | `README.md` §8 | O README diz "54 testes" | Desatualizado: agora são 67 + 9 xfail | Atualizar depois das correções | Aberto |
| R-17 | Médio (comunicação) | Slide 5 ("3 fontes públicas reais") vs. ambiente | Ao vivo, sem `TRANSPARENCIA_API_KEY` o passo de sanções aparece como "pulado" | Na demo só 2 fontes reais respondem; a banca pode notar a diferença | Pedir a chave gratuita e configurar no deploy, ou ajustar o slide para "2 fontes, mais 1 com chave" | Aberto |

### Checklist do revisor

| # | Item | Situação |
|---|---|---|
| 1 | Ações sem confirmação | ✓ Nenhum caminho grava sem token; o e-mail é sempre simulado |
| 2 | Dados pessoais | ✓ Base fictícia; ver R-04 e R-14 |
| 3 | Segredos | ✓ Nenhum no repositório; `.env` ignorado; chaves só no servidor |
| 4 | Injeção de prompt | ✓ Contida (CT-S03, CT-S06); o texto do modelo é escapado na tela |
| 5 | Tratamento de erro | ✓ Timeout, 2 fontes de CNPJ, sem sinal sem crédito; ver R-08 |
| 6 | Qualidade das respostas | ⚠ R-06, R-09 |
| 7 | Custo e abuso | ✗ R-02, R-03 |
| 8 | LGPD | ⚠ R-04; ver insumos de escala |
| 9 | Observabilidade | ✗ R-10 |
| 10 | README e execução | ⚠ Roda localmente seguindo o README; link no ar inexistente (R-01) |

## 4. Melhorias propostas (validar antes de construir)

Fluxo: o **arquiteto** e o **ux-ui-designer** aprovam, ajustam ou recusam cada proposta. O humano decide. O **construtor** implementa. O **revisor** revalida.

| ID | Proposta | Achados | Valida | Esforço estimado |
|---|---|---|---|---|
| M-1 | Limite por IP (janela deslizante em memória) e teto global diário de chamadas de IA e de consultas. Sessão criada só nas rotas `/api` de negócio (nunca em `/api/saude` ou arquivos estáticos) | R-02, R-03 | Arquiteto | Baixo |
| M-2 | Importação assíncrona: a confirmação devolve um `job_id`, a varredura roda em segundo plano e a tela mostra o progresso ("analisando 40 de 200"). Teto de CNPJs reais por importação | R-08 | Arquiteto + UX (tela de progresso) | Médio |
| M-3 | Filtro de perguntas: bloquear só pela lista negativa e por número de documento; o modelo decide o escopo; a mensagem de recusa traz 3 exemplos de perguntas aceitas | R-06 | Arquiteto + UX (texto da recusa) | Baixo |
| M-4 | Navegação no celular com rótulos curtos ("Radar · Vender · Importar") ou barra inferior; painel de demonstração recolhido no rodapé e escondido com `DEMO_FALHAS=false` | R-11, R-12 | UX | Baixo |
| M-5 | Versão do modelo de risco só no "Detalhe técnico"; para o lojista, "Estimativa estatística, não é aprovação de crédito" | R-13 | UX | Baixo |
| M-6 | Log estruturado por consulta e por varredura, com contador de chamadas de IA e documento mascarado | R-10 | Arquiteto | Baixo |
| M-7 | Qualidade da planilha na revisão: antes de confirmar, mostrar "N linhas serão ignoradas" com o motivo (CPF real, valor ≤ 0, documento inválido) | R-04, R-05 | UX + arquiteto | Baixo |

## 5. Revalidação

| Rodada | Data | Resultado |
|---|---|---|
| 1 | 12/12/2026 | Veredito acima. 17 achados abertos (1 crítico, 3 altos, 6 médios, 7 baixos) |
| 2 | _após as correções do construtor_ | _reexecutar `uv run pytest`, `backend/qa/e2e_navegador.py` e o roteiro de demo no link publicado_ |
