# CLAUDE.md — Memória compartilhada da squad

> Todos os agentes leem este arquivo antes de agir. Quem muda uma decisão atualiza a seção "Decisões" na hora.
> O decisor final é sempre o humano (o candidato). Agentes propõem, o humano decide.

## 1. O desafio (resumo fixo)

Desafio técnico: PM Tech Specialist – IA (Serasa, Produtos PME).
Entregar uma solução agêntica, publicada na web, conectada a pelo menos uma API real, construída com IA, para uma dor real de pequenas e médias empresas.

**Peso da avaliação:** entendimento do problema e visão de produto 25% · solução agêntica e uso de IA 25% · execução técnica 20% · confiabilidade, segurança e escala 15% · comunicação e processo 15%. Polimento visual pesa pouco.

**Regras que não podem ser violadas:**
- IA generativa central, de preferência agente que decide e age (tool calling), não só chat de perguntas e respostas.
- Pelo menos uma API real (pública ou sandbox).
- No ar com link acessível, código em Git, deploy em Vercel, Netlify ou equivalente.
- Somente dados públicos, fictícios ou sintéticos. Nunca dados pessoais reais ou confidenciais.
- Qualquer ação com efeito no mundo real (enviar mensagem, mover dinheiro, registrar algo) é simulada ou exige confirmação humana.
- Registrar o uso de IA em `AI_LOG.md`, incluindo pelo menos um caso em que o humano corrigiu ou discordou da IA.
- Preferimos pouco e funcionando a muito e incompleto.

**Entregáveis (um único e-mail):** aplicação publicada · repositório com README · documento de produto (até 2 páginas) · registro de uso de IA · visão de escala (até 1 página) · pitch de 8 slides.

**Pitch (8 slides obrigatórios, até 10 min):** 1 Capa e resumo · 2 A dor · 3 Tamanho e impacto · 4 A solução · 5 Como foi construído · 6 Hipótese, métrica e aprendizados · 7 Escala e riscos · 8 Próximos passos.

## 2. Projeto (preencher conforme o discovery avança)

> Documentos da squad: `docs/1-discovery/01-discovery.md`, `docs/1-discovery/01b-personas-e-propostas.md`, `docs/2-refinamento/02a-viabilidade-sinal-verde.md`, `docs/2-refinamento/02b-viabilidade-propostas.md` (originais no Claude, links no topo de cada arquivo). Itens marcados _(proposta)_ ainda precisam de confirmação do humano.

- **Dor escolhida:** D1, "vender a prazo no escuro": a PME concede prazo ao próprio cliente por intuição e só descobre o calote quando a parcela atrasa (nota 4,70 na matriz do discovery).
- **Persona / segmento (porte, setor, região):** micro e pequenas empresas de comércio e serviços que vendem a prazo. Proto-personas: Marta (loja de crediário, PF), Ricardo (distribuidor B2B), Juliana (escola de idiomas, serviço recorrente). Sem entrevistas ainda.
- **Momento da jornada em que a dor aparece:** decisão de dar prazo na hora da venda, acompanhamento durante o prazo e cobrança no vencimento/atraso.
- **Hipótese:** _(proposta)_ se a PME recebe um sinal de risco com limite e condição de pagamento sugeridos na hora da venda, e a cobrança preventiva roda sozinha, a inadimplência da carteira cai.
- **Métrica de sucesso:** _(proposta)_ queda do atraso acima de 30 dias vs. controle; % das vendas a prazo com consulta antes da venda.
- **Fora do escopo (e por quê):** _(proposta)_ WhatsApp (canal = web + e-mail); dados exclusivos da Serasa (score, negativação, protesto, Recupera) e todo CPF ficam em provedor **simulado**, porque as APIs da Serasa são pagas e não há fonte pública de crédito PF.
- **Solução recomendada:** _(proposta)_ Venda Segura (P4) incremental, começando pelo Radar de Clientes (P2) + Sinal Verde (P1), depois Régua Gentil (P3).
- **API(s) real(is):** implementadas na fase 1: BrasilAPI (CNPJ) com CNPJá como reserva, Portal da Transparência CEIS/CNEP (exige `TRANSPARENCIA_API_KEY`), Banco Central SGS 21083/21084 (calibração), Gemini (LLM, opcional via `GEMINI_API_KEY`; plano grátis usa os dados). Score/negativação/protesto: provedor **simulado**. _(Não implementadas, previstas no 02b: Querido Diário, Asaas Sandbox, Resend.)_
- **Stack e deploy:** construído: FastAPI (Python 3.12, `uv`) servindo API + frontend HTML/JS puro, um serviço, sessões em memória; modelo de risco = regressão logística com pesos de especialista (intercepto pelo BC), LLM orquestra tools e explica. Deploy sugerido: Render (Docker, `render.yaml`), ainda não feito. Detalhes em `README.md` e `docs/3-desenvolvimento/build-notes.md`.
- **Link da aplicação:** _a definir_
- **Link do repositório:** _a definir_
- **Prazo de entrega (confirmado com o avaliador):** _a definir_

## 3. Decisões (log curto, mais recente no topo)

| Data | Decisão | Motivo | Quem decidiu |
|---|---|---|---|
| 2026-12-12 | Nome do portal: **"Radar do negócio"** (substitui o provisório "Prazo Claro") | Já existe marca com nome muito parecido; risco de conflito | Humano |
| 2026-12-12 | Campo "Valor da venda" com máscara de moeda: só dígitos, centavos entram pela direita (300000 → 3.000,00) | Menos erro de digitação de pontos e vírgulas | Humano |
| 2026-12-11 | Stack construída: FastAPI servindo API e frontend HTML/JS puro num só serviço, sem banco (sessão em memória); deploy em host com processo persistente (Render/Docker), não serverless | Sem Node no ambiente, menos peças, sessão em memória não funciona em serverless; desvio do 02b (Next.js + Supabase) | construtor (aguarda aprovação) |
| 2026-12-11 | Modelo de risco = regressão logística com pesos de especialista e intercepto pela taxa do Banco Central, em vez de LightGBM; motivos = contribuições lineares (SHAP) | Sem dados reais para treinar; auditável; coeficientes são premissas a recalibrar | construtor (aguarda aprovação) |
| 2026-12-11 | Tools do agente só de leitura (`buscar_dados_publicos`, `buscar_credito_simulado`, `calcular_sinal`); `propor_acao` virou endpoint de rascunho; venda e importação exigem token de uso único; e-mail sempre simulado | Contrato 4.1; escolher a condição é decisão humana | construtor (aguarda aprovação) |
| 2026-12-11 | CNPJ real fora da base sintética recebe perfil de crédito neutro; CPF real é recusado; sem chave do Gemini o app roda plano fixo rotulado como "texto automático" | Nunca inventar restrição para empresa real; LGPD; app funciona sem segredo | construtor (aguarda aprovação) |
| 2026-12-11 | UX fase 1 (Radar + Sinal Verde): 5 telas, rotas `#/radar`, `#/importar`, `#/cliente/:id`, `#/nova-venda`, `#/confirmar`; web responsiva mobile-first, sem WhatsApp. Protótipo navegável em `docs/2-refinamento/prototipo/` e spec em `docs/2-refinamento/02c-ux.md` | Escopo pequeno da fase 1 do `02b`; navegável para validar antes de construir | ux-ui-designer (aguarda aprovação) |
| 2026-12-11 | Agente sem tool com efeito: 4 tools propostas (`buscar_dados_publicos`, `buscar_credito_simulado`, `calcular_sinal`, `propor_acao`) só leem ou criam rascunho; importar carteira e registrar venda = **requer confirmação** na tela de revisão; e-mail = **simulada** | Contrato 4.1; não existe `docs/2-refinamento/02-arquitetura.md` com tabela de tools, então é proposta a validar pelo arquiteto | ux-ui-designer (aguarda aprovação) |
| 2026-12-11 | Transparência: linha do tempo "O que o agente fez" com detalhe técnico recolhível; rótulos de origem `Dado público` (fonte + data), `Dado simulado`, `Sua planilha`, `Texto gerado por IA`; sinal (modelo de risco) separado da explicação (IA) | Critérios "solução agêntica" e "confiabilidade"; honestidade sobre dado simulado | ux-ui-designer (aguarda aprovação) |
| 2026-12-11 | Tokens em `docs/2-refinamento/prototipo/tokens.css`, inspirados em guias públicos e sujeitos a validação; cores de estado, raios e espaços são decisão de design; sem logo; nome provisório "Prazo Claro" em texto; aviso de protótipo em todas as telas | Limites de uso da marca; perguntar ao avaliador se há UI kit autorizado | ux-ui-designer (aguarda aprovação) |
| 2026-12-11 | Proposta 4 (Venda Segura = Sinal Verde + Régua Gentil) adicionada às propostas | Sugestão do humano; o registro da venda alimenta a cobrança | Humano |
| 2026-12-11 | Dor D1 "vender a prazo no escuro" priorizada no discovery | Maior nota na matriz (4,70); dados de pagamento dão vantagem | product-designer (aguarda confirmação) |

## 4. A squad e o fluxo de trabalho

Ordem de acionamento (cada etapa lê o que a anterior escreveu em `docs/`):

1. **product-designer** → `docs/1-discovery/01-discovery.md`
2. **arquiteto** → `docs/2-refinamento/02-arquitetura.md`
3. **construtor** → código e app no ar
4. **revisor** → `docs/3-desenvolvimento/03-revisao.md` (achados, severidade, correções pedidas)
5. construtor corrige → revisor revalida
6. **redator** → `docs/3-desenvolvimento/04-pitch.md`, `docs/3-desenvolvimento/05-roteiro.md` e as versões finais dos documentos pedidos

Os agentes podem ser acionados fora de ordem quando necessário (por exemplo, o redator pode rascunhar os slides 1 e 2 assim que o discovery estiver pronto).

**Regra de handoff:** ao terminar, cada agente deixa no topo do seu documento uma seção "Para o próximo agente" com decisões travadas, dúvidas abertas e riscos.

## 4.1 Contrato de ações com efeito no mundo real

O agente do produto nunca executa sozinho enviar mensagem, registrar algo ou mover dinheiro. Essas ações são **simuladas** (resultado fictício claramente rotulado como simulação) ou **exigem confirmação humana explícita** na interface antes de executar. O arquiteto classifica cada tool como `leitura`, `simulada` ou `requer confirmação`. O revisor verifica isso.

## 5. Registro de uso de IA

Toda vez que o humano **corrigir, rejeitar ou discordar** de uma saída de agente, registrar em `AI_LOG.md`. Prompts importantes também. É entregável obrigatório e não dá para reconstruir depois.

## 6. Princípios de trabalho

- Escopo pequeno, funcionando e publicado cedo, mesmo feio.
- Mostrar raciocínio e premissas: estimativas valem pelo caminho, não pelo número.
- Honestidade sobre limites e sobre o que não funcionou.
- Nunca inventar fontes, números ou dados de API. Se não souber, dizer que não sabe e marcar como premissa.
- Segredos (chaves de API) apenas em variáveis de ambiente, nunca no repositório.
- Dúvida que só o humano resolve: parar e perguntar, em vez de assumir.
