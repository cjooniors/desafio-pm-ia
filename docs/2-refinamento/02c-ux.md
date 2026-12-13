# UX/UI do protótipo: Radar de Clientes + Sinal Verde (fase 1)

> Agente: ux-ui-designer · 11/12/2026 · Status: **proposta, aguarda aprovação do humano**
> Protótipo navegável: `docs/2-refinamento/prototipo/index.html` (abre direto no navegador, sem build)

## Para o próximo agente

**Decisões travadas (se o humano aprovar):**
- Escopo da fase 1 do `02b`: **Radar de Clientes + Sinal Verde**, web responsiva mobile-first, canal web + e-mail, sem WhatsApp.
- **5 telas** no fluxo principal: Radar (`#/radar`), Importar carteira (`#/importar`), Cliente (`#/cliente/:id`), Nova venda a prazo (`#/nova-venda`), Confirmar ação (`#/confirmar`).
- **O agente não tem tool que executa ação com efeito.** Ele lê, calcula e **propõe um rascunho**. Gravar uma venda ou importar uma carteira só acontece por um endpoint chamado pela interface depois do clique do usuário na tela de revisão. E-mail é sempre **simulado**.
- **Transparência:** toda resposta do agente mostra a linha do tempo "O que o agente fez" (componente `AgentTrace`), com detalhe técnico recolhível. Cada dado tem rótulo de origem: `Dado público` (fonte + data), `Dado simulado`, `Sua planilha`, `Modelo de risco`, `Texto gerado por IA`.
- **O sinal vem do modelo de risco, não do modelo de linguagem.** A interface separa visualmente o sinal e os motivos (modelo) da explicação em texto (IA, rotulada). Se a IA falhar, o sinal continua na tela.
- Nome do app: **"Radar do negócio"** (protótipo), só texto, sem logo. _(Atualizado em 2026-12-12 pelo humano: o nome provisório "Prazo Claro" foi trocado por existir marca com nome muito parecido.)_

**Para o construtor:**
- `docs/2-refinamento/prototipo/tokens.css` é a fonte dos tokens; `docs/2-refinamento/prototipo/styles.css` tem uma classe por componente React (comentário `=> <Componente/>` em cada bloco). Ver a seção 9, "Mapa para o construtor", com rotas Next.js, componentes, endpoints e contratos JSON.
- O painel "Painel de demonstração" e o parâmetro `?estado=` existem só no protótipo. No produto, viram testes ou stories de cada estado.
- `mock-data.js` já está no formato de resposta proposto; pode virar fixture de teste.

**Dúvidas abertas (o humano decide):**
1. **Não existe `docs/2-refinamento/02-arquitetura.md` com tabela de tools.** Usei o `02b` como arquitetura e **propus 4 tools** (seção 3). O arquiteto precisa validar nomes, contratos e a classificação.
2. **Tokens** são inspirados em guias públicos e **sujeitos a validação**. Cores de estado, raios e espaçamentos são decisão minha.
3. **Perguntar ao avaliador** se há um UI kit ou design system público/autorizado para o desafio. Se houver, os tokens mudam.
4. ~~Nome provisório "Prazo Claro": manter, trocar ou usar só "Radar de Clientes"?~~ Resolvido: "Radar do negócio".
5. Definição de **"valor em risco"**: usei a soma do valor em aberto dos clientes na faixa *Risco*. A alternativa é a perda esperada (Σ probabilidade × valor), mais precisa e mais difícil de explicar. A validar com o arquiteto.
6. Limites de uso na interface (50 consultas/mês, 3 atualizações da carteira/dia, 200 linhas por planilha, 3 alertas/semana) são **números de demonstração**, não decisão de negócio.

**Riscos:**
- O protótipo navegável é **100% mock**. Ele não chama nenhuma API real; a versão funcional do construtor é que precisa chamar (regra do desafio).
- A detecção de "fora do escopo" na pergunta ao agente é uma regra simples por palavras, só para demonstrar o estado. No produto, isso é guardrail do modelo de linguagem + validação no servidor.
- Personas e textos de motivos ainda não foram testados com PMEs (o `02b` prevê testar com 3 a 5).

---

## 1. Persona, contexto de uso e job principal

Fonte: `docs/1-discovery/01b-personas-e-propostas.md`. Proto-personas sem entrevista; validar em campo.

| Persona | Contexto de uso | Tela principal |
|---|---|---|
| **Ricardo**, distribuidor B2B, ~250 clientes CNPJ, boleto 28/42 dias, usa ERP e planilha | No escritório (desktop) de manhã, para revisar a carteira; no celular antes de liberar um pedido que o vendedor pressiona | Radar |
| **Marta**, lojista do crediário, 3 a 5 parcelas, celular no balcão | No celular, em pé, com o cliente na frente. Quer resposta em segundos, sem constranger o comprador | Nova venda a prazo |

**Premissa de dispositivo:** o discovery não traz dado de uso de celular por PME; a persona Marta usa o celular no balcão, por isso o layout é mobile-first (360 px). **A validar.**

**Jobs:**
- Radar: *"Quero saber quais clientes estão piorando antes do próximo pedido, e o que fazer com cada um."*
- Sinal Verde: *"Antes de vender a prazo, quero saber se posso, quanto e em quantas parcelas, e registrar a venda."*

## 2. Fluxo principal

Legenda: **[A]** decisão do agente · **[H]** decisão ou confirmação humana · **[S]** simulação.

**Fluxo A: montar e acompanhar a carteira (Ricardo)**
1. Ricardo abre o Radar vazio e toca em "Importar planilha".
2. Envia a planilha (ou usa a de exemplo).
3. **[A]** O agente lê o arquivo e o modelo de linguagem **propõe** o campo de cada coluna, com confiança (alta, média, baixa).
4. **[H]** Ricardo confere e corrige o mapeamento. Nada é gravado ainda.
5. **[H]** Revisão "o quê, para onde, quando, efeito" e **"Confirmar e importar 12 clientes"**.
6. **[A]** O agente consulta, para cada CNPJ, o cadastro (CNPJá) e as sanções (Portal da Transparência), que são dados públicos, e score, negativação e protesto no provedor simulado. Depois roda o modelo de risco.
7. O Radar mostra o total a receber, o valor em risco em R$, os clientes por faixa (estável, atenção, risco) e até 3 alertas por semana.
8. Ricardo abre um cliente em risco e vê o sinal, os motivos, as fontes e a ação sugerida.
9. **[H]** Escolhe: simular nova venda para o cliente (vai ao Fluxo B) ou enviar lembrete por e-mail.
10. **[S][H]** Revisa o e-mail escrito por IA, edita se quiser e toca em "Simular envio". O resultado e o histórico mostram "Simulação: nada foi enviado de verdade".

**Fluxo B: venda a prazo com Sinal Verde (Marta ou Ricardo)**
1. Informa CPF ou CNPJ, valor e parcelas. O valor é obrigatório, para evitar consulta fora da finalidade. O campo de valor tem máscara de moeda: a pessoa digita só os números e os centavos entram pela direita (300000 → 3.000,00).
2. **[A]** O agente decide quais fontes consultar. Para CNPJ: cadastro, sanções, crédito simulado. Para CPF: **pula** as fontes públicas, porque não há fonte gratuita para pessoa física, e mostra isso na linha do tempo.
3. **[A]** O modelo de risco calcula sinal, limite, parcelas e motivos (SHAP). O modelo de linguagem escreve a explicação.
4. A tela mostra o sinal, o limite, as parcelas, a chance estimada de atraso, a comparação com a proposta e uma **alternativa de pagamento**.
5. **[H]** O usuário escolhe a condição (nenhuma vem pré-selecionada) e toca em "Revisar e registrar venda".
6. **[H]** Tela de revisão: "Confirmar registro", "Voltar e editar" ou "Cancelar".
7. A venda é registrada na base do protótipo e entra no histórico, com opção de desfazer.

O usuário pode **parar o agente** durante qualquer consulta ("Parar consulta"). Nada é registrado e a consulta não conta no limite.

## 3. Ações da interface e tools do agente

### 3.1 Tools do agente (proposta do UX, a validar pelo arquiteto)

O `02b` não traz tabela de tools. Proponho 4, todas **sem efeito no mundo real**:

| Tool | O que faz | Fonte | Classificação |
|---|---|---|---|
| `buscar_dados_publicos(cnpj)` | Cadastro (situação, abertura, CNAE) e sanções (CEIS/CNEP); no Radar, também diários oficiais | CNPJá (reserva: BrasilAPI), Portal da Transparência, Querido Diário: **reais** | leitura |
| `buscar_credito_simulado(documento)` | Score, negativação, protesto, histórico | Provedor simulado: **dado simulado** | leitura |
| `calcular_sinal(features, valor, parcelas)` | Sinal, limite, parcelas máximas, probabilidade e motivos SHAP | Modelo de risco (LightGBM, base sintética) | leitura |
| `propor_acao(tipo, dados)` | Cria um **rascunho** de venda ou de e-mail. **Não executa.** Devolve um `rascunho_id` | Banco do app | leitura (só cria rascunho) |

A explicação em texto, o mapeamento de colunas e as respostas a perguntas são **saídas do modelo de linguagem**, não tools. O modelo de linguagem orquestra as tools e nunca altera sinal ou limite (`02b`, "Papel da IA").

### 3.2 Ações na interface

| Ação | Tela | Classificação | Como a interface trata |
|---|---|---|---|
| Ver carteira, cliente, fontes, histórico | Radar, Cliente | leitura | — |
| Consultar sinal | Nova venda | leitura (consome cota) | Mostra a cota; pode parar |
| Enviar planilha e receber mapeamento proposto | Importar | leitura | "Nada é importado até você confirmar" |
| Perguntar ao agente | Cliente, Nova venda | leitura | Recusa o que está fora do escopo |
| **Importar carteira** (grava clientes) | Importar | **requer confirmação** | Revisão o quê/para onde/quando/efeito + "Confirmar e importar N clientes" |
| **Registrar venda** | Confirmar | **requer confirmação** | Tela de revisão; "Confirmar registro"; desfazer depois |
| Desfazer registro | Confirmar (sucesso) | requer confirmação (o clique é a confirmação; reverte só dado interno) | Fica no histórico como "desfeito por você" |
| Enviar lembrete ao cliente por e-mail | Confirmar | **simulada** (e revisada antes) | Rótulo "Simulação: nada será enviado" antes e "nada foi enviado" depois e no histórico |
| Enviar resumo semanal por e-mail | Confirmar | **simulada** | Igual ao anterior |

## 4. Inventário de telas e estados

| # | Tela | Rota | Estados desenhados (todos navegáveis no protótipo) |
|---|---|---|---|
| 1 | Radar de clientes | `#/radar` | sucesso, **vazio**, carregando (varredura 7/12), parcial (3 CNPJs sem atualização), erro de API (mostra o último retrato com data), erro do modelo (texto falhou, risco ok), limite (3 atualizações/dia) |
| 2 | Importar carteira | `#/importar` | upload, lendo (progresso), revisar mapeamento, importando, sucesso; **erro do modelo** (mapeamento manual), erro de API (importado com 3 pendentes), **fora do escopo** (arquivo com dados pessoais de funcionários), **limite** (1.250 linhas > 200) |
| 3 | Cliente | `#/cliente/:id` | sucesso, carregando (com "Parar"), parcial (sem sanções, confiança menor), erro de API, erro do modelo, fora do escopo (pergunta recusada), cliente não encontrado |
| 4 | Nova venda (Sinal Verde) | `#/nova-venda` | formulário com validação, progresso das tools, resultado verde/amarelo/vermelho, parcial, erro de API (crédito indisponível, **sem sinal**), erro do modelo, fora do escopo (documento fora da base ou valor > R$ 100 mil), limite (50/50 consultas), parado pelo usuário |
| 5 | Confirmar ação | `#/confirmar?acao=venda` · `?acao=email[&cliente=id]` | revisão, registrando, sucesso, desfeito, erro de API ("nada foi gravado"), nada para confirmar |

Como ver os estados: o "Painel de demonstração" (canto inferior direito) lista os estados da tela atual. Também dá para usar a URL, por exemplo `#/nova-venda?estado=erro-modelo`.

## 5. Wireframes em texto

Faixa fixa em todas as telas: `Protótipo de desafio técnico. Não é um produto oficial da Serasa Experian. Dados fictícios.`

**1. Radar (celular: uma coluna; desktop: principal 2/3 + lateral 1/3)**
```
[aviso de protótipo]
Radar do negócio (protótipo) [Radar] [Nova venda a prazo] [Importar carteira]
Radar de clientes
Distribuidora Limpa Fácil (fictícia) · 12 clientes · atualizado em 11/12/2026 06:03
[estado: parcial / erro / limite, quando houver]
┌Total a receber┐ ┌Valor em risco┐ ┌Em atenção┐
│ R$ 51.700,00  │ │ R$ 16.750,00 │ │ R$ 9.050 │
└───────────────┘ └──────────────┘ └──────────┘
Alertas da semana (máx. 3)
 [✕ Risco] Restaurante Sabor da Serra passou de Atenção para Risco em 10/12. Protesto há 5 dias [Dado simulado]
 ... "Mais 1 mudança ficou para o resumo semanal."
Clientes   [✕ Risco 3 · R$ 16.750] [! Atenção 3] [✓ Estável 6]  (filtros, aria-pressed)
 ┃ Restaurante Sabor da Serra            [✕ Risco]
 ┃ CNPJ 00.000.101/0001-00 (fictício) · Em aberto R$ 8.400 · Vence 18/12
 ┃ Protesto registrado há 5 dias
--- lateral ---
Ações: [Nova venda a prazo] [Enviar resumo por e-mail (simulação)]
O que o agente fez hoje: ✓ cadastro 12 CNPJs [Dado público] · ✓ sanções · ✓ crédito [Dado simulado] · ✓ risco · ✓ explicações [Texto gerado por IA]  (detalhe técnico recolhível)
Histórico de ações: ... [Simulação: nada foi enviado] / [Registrado na base do protótipo]
```

**2. Importar**
```
Importar carteira
[Planilha (CSV ou Excel)] [Escolher arquivo]
[Enviar planilha]  [Usar planilha de exemplo]
-> O agente está lendo... ✓ Li 12 linhas  … Propus onde cada coluna entra [Texto gerado por IA]
-> Confira como o agente leu
 Coluna       | Exemplo        | Vai para [select]      | Confiança
 Razão Soc.   | Restaurante…   | Nome do cliente        | ✓ Alta
 Dt Venc      | 18/12/2026     | Próximo vencimento     | ! Média
 Obs          | cliente antigo | Não importar           | ! Baixa · confira   (linha destacada)
 ┌Revise antes de importar──────────────────────────┐
 │ O quê: importar 12 clientes e R$ 51.700 a receber │
 │ Para onde: sua carteira · Quando: agora           │
 │ Efeito: consulta dados públicos e simulados...    │
 │ [Confirmar e importar 12 clientes]  Cancelar      │
 └───────────────────────────────────────────────────┘
```

**3. Cliente**
```
← Voltar ao Radar
Restaurante Sabor da Serra · CNPJ 00.000.101/0001-00 (fictício)
[✕ Risco]  Passou de Atenção para Risco em 10/12/2026.
Por que este sinal
 [Explicação escrita por IA a partir dos motivos do modelo. Ela não muda o sinal.]
 ▲ Aumenta o risco: Protesto registrado há 5 dias [Dado simulado] ████████
 ▲ Aumenta o risco: Atraso médio subiu de 4 para 19 dias [Sua planilha] █████
 ▼ Reduz o risco: Empresa aberta há 9 anos [Dado público] ██
O que fazer agora: "Peça pagamento à vista..."  (Sugestão do agente. A decisão é sua.)
 [Simular nova venda para este cliente] [Enviar lembrete por e-mail (simulação)]
Pergunte ao agente: [Por que este sinal?] [O que melhora o sinal?] [_____] [Perguntar]
--- lateral --- Valores · Fontes consultadas (origem + data) · O que o agente fez
```

**4. Nova venda a prazo (Sinal Verde)**
```
CPF ou CNPJ do comprador [______]  chips com documentos fictícios
Valor da venda (R$) [______]   Em quantas parcelas [5 parcelas v]
Consultas usadas no mês: 12 de 50          [Ver sinal]
-> O agente está consultando            [Parar consulta]
   ✓ Cadastro da empresa [Dado público] · ✓ Sanções · … Score/negativação [Dado simulado] · 4 · 5
-> Resultado para Lanchonete Ponto Certo
   [! Sinal amarelo: venda com cuidado]
   Limite sugerido R$ 2.000 · Parcelas no máximo 3 · Chance estimada de atraso 14 em 100
   ! Sua proposta: R$ 3.000 em 5 parcelas. Está acima do sugerido.
     Alternativa do agente: entrada de R$ 1.000 no Pix + 3x de R$ 666,67 no boleto.
   Por que (explicação IA + motivos) · Fontes consultadas
-> Vai vender?  ( ) Alternativa do agente   ( ) Minha proposta (acima do sugerido)
   [Revisar e registrar venda] [Nova consulta]
```

**5. Confirmar**
```
Revise antes de registrar — Nada acontece até você confirmar.
┌Registrar venda──────────────────────────────────────────────┐
│ O quê: venda de R$ 3.000 · condição: entrada + 3x no boleto  │
│ Para quem: Lanchonete Ponto Certo · CNPJ ... (fictício)      │
│ Quando: agora; 1ª parcela em 10/01/2027                      │
│ Efeito: entra na carteira; nada é cobrado nem enviado         │
│ Sinal da consulta: [! Sinal amarelo] 11/12/2026 10:41        │
│ [Confirmar registro] [Voltar e editar] Cancelar              │
└──────────────────────────────────────────────────────────────┘
E-mail: [Simulação: nada será enviado de verdade.] + Para/Assunto/Texto editável (rascunho IA) + [Simular envio] Cancelar
```

## 6. Microcopy

| Onde | Texto |
|---|---|
| Aviso de protótipo (todas as telas) | Protótipo de desafio técnico. Não é um produto oficial da Serasa Experian. Dados fictícios. |
| Rodapé | Dados de crédito (score, negativação, protesto) são simulados. [...] O sinal é uma recomendação: a decisão de vender é sua. |
| Sinais | Sinal verde: pode vender a prazo · Sinal amarelo: venda com cuidado · Sinal vermelho: prefira à vista |
| Faixas | Estável · Atenção · Risco (sempre com ícone ✓ / ! / ✕) |
| Rótulos de origem | Dado público · Dado simulado · Sua planilha · Modelo de risco · Texto gerado por IA |
| Explicação IA | Explicação escrita por IA a partir dos motivos do modelo. Ela não muda o sinal. |
| Motivos | ▲ Aumenta o risco / ▼ Reduz o risco · "Motivos calculados pelo modelo de risco, do mais forte para o mais fraco." |
| Ação sugerida | Sugestão do agente. A decisão é sua. |
| Não é aprovação | Estimativas do modelo de risco. Não é aprovação de crédito. |
| Rótulo de simulação (antes) | Simulação: nada será enviado de verdade. Este protótipo não envia e-mails. |
| Rótulo de simulação (depois e histórico) | Simulação: nada foi enviado de verdade. / Simulação: nada foi enviado |
| Confirmação venda | Título "Revise antes de registrar" · "Nada acontece até você confirmar." · botões "Confirmar registro", "Voltar e editar", "Cancelar" |
| Confirmação importação | "Confirmar e importar 12 clientes" · "Cancelar" |
| Acima do sugerido | Esta condição está acima do sugerido. Você pode registrar assim mesmo. A decisão é sua. |
| Vazio (Radar) | Sua carteira ainda está vazia. Importe a planilha de clientes e contas a receber. O agente lê as colunas, você confere, e o Radar mostra quem está piorando antes do próximo pedido. |
| Carregando | O agente está consultando · passos "Consultei o cadastro da empresa", "Procurei sanções do governo", "Consultei score, negativação e protesto", "Calculei o sinal, o limite e as parcelas", "Escrevi a explicação em português simples" |
| Parado | Você parou a consulta. Nada foi registrado e esta consulta não contou no seu limite. |
| Parcial | Resultado sem checagem de sanções. O Portal da Transparência não respondeu. O sinal foi calculado sem essa fonte, então a confiança é menor. |
| Erro de API (sinal) | Não deu para calcular o sinal agora. O provedor de dados de crédito não respondeu. Sem esse dado o sinal ficaria pouco confiável, então preferimos não mostrar um. Nada foi registrado. [Tentar de novo] |
| Erro de API (registro) | Não registramos a venda. O servidor não respondeu. Nada foi gravado. Tente de novo em alguns instantes. |
| Erro do modelo | A explicação em texto não ficou pronta. O sinal foi calculado normalmente. Os motivos abaixo vêm direto do modelo de risco. |
| Erro do modelo (importação) | Não consegui ler as colunas automaticamente. Escolha o campo de cada coluna abaixo; o resto do processo funciona normalmente. |
| Fora do escopo (documento) | Este documento não está na base de demonstração. Para proteger dados pessoais, o protótipo só consulta os CPFs e CNPJs fictícios sugeridos acima. |
| Fora do escopo (pergunta) | Isso está fora do que eu posso fazer. Só explico o sinal e os motivos deste resultado. Não busco dados de outras pessoas, não dou conselho jurídico e não mudo o sinal. |
| Fora do escopo (arquivo) | Este arquivo não parece uma lista de clientes. Encontramos colunas como "Salário" e "Data de nascimento" [...] Nada foi guardado. |
| Limite | Você usou as 50 consultas do mês. O limite existe para controlar custo. Ele renova em 01/01/2027. |
| Validação | Digite um CPF (11 números) ou um CNPJ (14 números). · Informe o valor da venda. Ex.: digite 300000 para R$ 3.000,00. · Escolha uma condição para continuar. |
| E-mail ao cliente (rascunho IA) | Tom gentil, sem ameaça, sem expor a dívida a terceiros, "Se já pagou, pode desconsiderar." |

## 7. Tokens

Idênticos a `docs/2-refinamento/prototipo/tokens.css` (fonte da verdade). **Inspirados em guias públicos, sujeitos a validação.**

```css
:root {
  /* Marca (fonte pública: Manual do Distribuidor Autorizado Serasa Experian v7, 2021, seção 4) */
  --color-brand-purple: #AF1685; --color-brand-violet: #6D2077;
  --color-brand-blue-dark: #1D4F91; --color-brand-blue-light: #426DA9;
  --color-brand-pink: #E63888;  /* não passa AA com texto branco pequeno: só detalhe */
  --color-text-body: #63666A; --color-surface-muted: #E0E0E1; --color-white: #FFFFFF; --color-black: #000000;
  /* Derivados e estados (decisão de design) */
  --color-text-strong: #26272A; --color-bg: #F5F5F6; --color-border: #C9CACC;
  --color-focus: var(--color-brand-purple); --color-action: var(--color-brand-blue-dark); --color-action-hover: #163C6E;
  --color-success: #1E7B34; --color-success-bg: #E5F3E8;
  --color-warning: #8A5A00; --color-warning-bg: #FFF4D6;
  --color-danger: #B3261E;  --color-danger-bg: #FBE9E7;
  --color-info-bg: #E8EEF6; --color-sim-bg: #F4E8F1;
  /* Tipografia */
  --font-family: "Roboto", Arial, sans-serif;
  --font-size-xs: .8125rem; --font-size-sm: .875rem; --font-size-md: 1rem;
  --font-size-lg: 1.25rem; --font-size-xl: 1.75rem; --font-size-2xl: 2.25rem;
  --font-weight-regular: 400; --font-weight-medium: 500; --font-weight-bold: 700; --line-height: 1.5;
  /* Espaço e forma (decisão de design) */
  --space-1: 4px; --space-2: 8px; --space-3: 16px; --space-4: 24px; --space-5: 32px; --space-6: 48px;
  --radius-card: 12px; --radius-field: 8px; --radius-pill: 999px; --target-min: 44px;
}
```

Escala tipográfica: título de tela 28 px, subtítulo 20 px, corpo 16 px, rótulos 13 a 14 px, números de destaque 36 px. Sentence case, alinhado à esquerda. Sem gradiente (a regra de "um gradiente por composição" fica respeitada por não usar nenhum).

## 8. Checklist de acessibilidade (aplicado no protótipo)

- [x] Contraste AA: texto de corpo #63666A sobre branco (~5,8:1); botões em #1D4F91 com texto branco (~8,1:1); cores de estado com mais de 5:1. O rosa #E63888 não é usado com texto. **Cálculo aproximado; confirmar com um verificador.**
- [x] Foco visível: contorno de 3 px roxo com afastamento de 2 px em todos os elementos interativos.
- [x] Link "Pular para o conteúdo"; foco vai para o conteúdo ao trocar de tela.
- [x] Rótulo visível em todos os campos; erros ligados por `aria-describedby` e `aria-invalid`; os selects da tabela de mapeamento têm rótulo para leitor de tela.
- [x] Alvos de toque de no mínimo 44 px (botões, links da navegação, chips, opções de rádio, filtros).
- [x] Estado nunca só por cor: sinais e faixas com ícone (✓ ! ✕) **e** texto; passos do agente com ícone e texto ("Concluído", "Falhou", "Não se aplica"); rótulo de simulação com borda tracejada e texto.
- [x] Progresso do agente anunciado em região `aria-live="polite"`; erros com `role="alert"`.
- [x] Filtros de faixa com `aria-pressed`; navegação com `aria-current="page"`.
- [x] Responsivo: 360 px (uma coluna, navegação rolável), 640 px (grades de 2 e 3 colunas), 1024 px (principal + lateral).
- [x] Sem pré-seleção da condição de venda nem do botão de confirmação; "Cancelar" sempre visível.
- [ ] A fazer no produto: testar com leitor de tela (NVDA, TalkBack) e com zoom de 200%.

## 9. Mapa para o construtor

Stack do `02b`: Next.js (interface) + FastAPI (back-end). Rotas sugeridas no App Router, área logada da PME em `app/(pme)/`.

| Tela | Rota Next.js | Componentes (classe CSS → componente) | Dados / endpoint esperado |
|---|---|---|---|
| Layout | `app/layout.tsx` | `.prototype-banner` → `PrototypeBanner`, `.app-header`/`.app-nav` → `AppHeader` | — |
| Radar | `app/(pme)/radar/page.tsx` | `KpiCard`, `RiskSummary`, `RiskCard`, `AlertList`, `AgentTrace`, `ActivityLog`, `StateMessage`, `SignalBadge`, `SourceLabel` | `GET /api/carteira` · `GET /api/historico` |
| Importar | `app/(pme)/importar/page.tsx` | `Field`, `AgentTrace`, `ColumnMappingTable`, `ConfirmDialog`, `StateMessage` | `POST /api/importacoes` (multipart; devolve o mapeamento proposto, **nada gravado**) · `POST /api/importacoes/{id}/confirmar` (**requer confirmação**) |
| Cliente | `app/(pme)/clientes/[id]/page.tsx` | `SignalBadge`, `AiExplanation`, `ReasonList`, `SourceList`, `Facts`, `AgentTrace`, `AskAgent` | `GET /api/clientes/{id}` · `POST /api/agente/perguntas` |
| Nova venda | `app/(pme)/nova-venda/page.tsx` | `Field`, `AgentTrace` (ao vivo), `SignalBadge`, `Facts`, `ReasonList`, `SourceList`, `AskAgent` | `POST /api/sinais` com resposta em **stream SSE** (eventos `passo` e depois `resultado`) · `POST /api/rascunhos` |
| Confirmar | `app/(pme)/confirmar/page.tsx` (ou rota modal) | `ConfirmDialog`, `SimulationLabel`, `StateMessage` | `POST /api/vendas` com `rascunho_id` (**requer confirmação**) · `DELETE /api/vendas/{id}` (desfazer) · `POST /api/emails/simulacoes` (**simulada**) |

**Regra de segurança para o back-end:** os endpoints com efeito (`/importacoes/{id}/confirmar`, `/vendas`) **não ficam disponíveis como tool do agente**. Eles exigem um `rascunho_id` criado pelo agente **e** a chamada vinda do clique do usuário, por exemplo com um token de confirmação de uso único emitido ao abrir a tela de revisão. O endpoint de e-mail nunca envia nada no protótipo e responde `"simulado": true`.

### Contratos JSON de exemplo (proposta, a validar pelo arquiteto)

**Carteira** (`GET /api/carteira`)
```json
{
  "empresa": "Distribuidora Limpa Fácil (fictícia)",
  "atualizado_em": "2026-12-11T06:03:00-03:00",
  "totais": { "a_receber": 51700.00, "em_risco": 16750.00, "em_atencao": 9050.00 },
  "faixas": { "risco": 3, "atencao": 3, "estavel": 6 },
  "alertas": [
    { "cliente_id": "c1", "de": "atencao", "para": "risco", "em": "2026-12-10",
      "motivo": { "texto": "Protesto registrado há 5 dias", "origem": "simulado" } }
  ],
  "alertas_omitidos": 1,
  "status_fontes": [{ "fonte": "cnpja", "ok": true }, { "fonte": "transparencia", "ok": true }],
  "clientes": [
    { "id": "c1", "nome": "Restaurante Sabor da Serra", "documento": "00.000.101/0001-00",
      "faixa": "risco", "valor_aberto": 8400.00, "proximo_vencimento": "2026-12-18",
      "motivo_principal": "Protesto registrado há 5 dias" }
  ]
}
```

**Cliente** (`GET /api/clientes/{id}`)
```json
{
  "id": "c1", "nome": "Restaurante Sabor da Serra", "documento": "00.000.101/0001-00",
  "faixa": "risco", "faixa_anterior": "atencao", "mudou_em": "2026-12-10",
  "valor_aberto": 8400.00, "proximo_vencimento": "2026-12-18",
  "limite_atual": 10000.00, "limite_sugerido": 0.00,
  "motivos": [
    { "texto": "Protesto registrado há 5 dias", "direcao": "aumenta", "peso": 0.9, "origem": "simulado" },
    { "texto": "Atraso médio com você subiu de 4 para 19 dias", "direcao": "aumenta", "peso": 0.6, "origem": "planilha" },
    { "texto": "Empresa aberta há 9 anos", "direcao": "reduz", "peso": 0.3, "origem": "publico" }
  ],
  "explicacao": { "texto": "Este cliente passou para risco porque...", "gerado_por": "llm", "ok": true },
  "acao_sugerida": "Peça pagamento à vista (Pix) nos próximos pedidos até o protesto ser resolvido.",
  "fontes": [
    { "nome": "CNPJá", "origem": "publico", "consultado_em": "2026-12-11T06:02:00-03:00", "ok": true, "resumo": "Situação ativa, aberta em 2017" },
    { "nome": "Provedor de crédito simulado", "origem": "simulado", "consultado_em": "2026-12-11T06:03:00-03:00", "ok": true, "resumo": "1 protesto" }
  ],
  "modelo": { "risco": "risco-lgbm v0.1", "linguagem": "a definir" }
}
```

**Sinal** (`POST /api/sinais` → último evento `resultado`)
```json
{
  "consulta_id": "sv_000123",
  "entrada": { "documento": "00.000.103/0001-00", "tipo": "CNPJ", "valor": 3000.00, "parcelas": 5 },
  "sinal": "amarelo",
  "limite_sugerido": 2000.00, "parcelas_max": 3, "prob_atraso": 0.14,
  "dentro_do_sugerido": false,
  "alternativa": { "entrada": 1000.00, "meio_entrada": "pix", "parcelas": 3, "valor_parcela": 666.67, "meio_parcelas": "boleto" },
  "motivos": [{ "texto": "Empresa aberta há 5 meses", "direcao": "aumenta", "peso": 0.6, "origem": "publico" }],
  "explicacao": { "texto": "A empresa é nova...", "gerado_por": "llm", "ok": true },
  "fontes": [{ "nome": "Portal da Transparência", "origem": "publico", "consultado_em": "2026-12-11T10:41:00-03:00", "ok": true }],
  "parcial": false,
  "cota": { "usadas": 13, "total": 50 },
  "modelo": { "risco": "risco-lgbm v0.1", "linguagem": "a definir" }
}
```
Erros: `{ "erro": { "tipo": "api_indisponivel" | "modelo_linguagem" | "fora_do_escopo" | "limite", "mensagem": "...", "pode_tentar_de_novo": true } }`. Com `modelo_linguagem`, a resposta **ainda traz o sinal**, com `explicacao.ok = false`.

**Trace do agente** (eventos SSE `passo` durante `POST /api/sinais`)
```json
{ "evento": "passo", "indice": 2, "tool": "buscar_credito_simulado", "titulo": "Consultei score, negativação e protesto",
  "porque": "É o histórico de pagamento no mercado.", "origem": "simulado",
  "status": "running | ok | erro | pulado | parado", "nota": null, "duracao_ms": 412,
  "args_resumo": { "documento": "00.000.103/****-**" } }
```
Os dados sensíveis vão mascarados no trace (`args_resumo`), que é o que aparece no "Detalhe técnico".

**Rascunho e confirmação**
```json
POST /api/rascunhos   { "tipo": "venda", "consulta_id": "sv_000123", "condicao": "alternativa" }
→ { "rascunho_id": "rv_77", "resumo": { "o_que": "...", "para_quem": "...", "quando": "...", "efeito": "..." }, "token_confirmacao": "uso-unico" }
POST /api/vendas      { "rascunho_id": "rv_77", "token_confirmacao": "uso-unico" }
→ { "venda_id": "v_501", "registrado_em": "2026-12-11T10:43:00-03:00", "desfazivel": true }
POST /api/emails/simulacoes { "tipo": "lembrete", "cliente_id": "c1", "assunto": "...", "corpo": "..." }
→ { "simulado": true, "enviado": false, "registrado_no_historico": true }
```

## 10. Decisões e premissas

**Veio de fonte pública** (Experian Brand Central; Manual do Distribuidor Autorizado Serasa Experian v7, 2021, conforme `agents/ux-ui-designer.md`): as 8 cores de marca e seus HEX; Roboto para web com Arial de fallback; texto de corpo cinza sobre branco; sentence case; mínimo WCAG AA; não colocar texto de cor primária sobre fundo primário; traços de voz (prestativo, verdadeiro, otimista).

**É aproximação (a validar):** o manual é de 2021 e foi feito para distribuidores, e a marca pode ter mudado. Os contrastes são estimativa minha.

**É decisão de design minha:**
- Cores de estado (verde #1E7B34, âmbar #8A5A00, vermelho #B3261E) em vez das secundárias do manual, cujo par nome-cor não confirmei.
- Raios de 12 e 8 px, escala de espaço em múltiplos de 8, alvo de 44 px, breakpoints 640 e 1024 px.
- Azul escuro como cor de ação e roxo como cor de foco; violeta só no nome do app; sem gradiente.
- 5 telas; confirmação como tela própria (`/confirmar`) para vendas e e-mails e como bloco na própria tela para a importação.
- Separação visual entre o sinal (modelo de risco) e a explicação (IA).
- Condição de venda sem pré-seleção; registrar uma condição acima do sugerido é permitido, com aviso neutro (a decisão é da PME).
- "Chance estimada de atraso" mostrada como "14 em 100", que é mais fácil de entender que porcentagem ou score.
- Limite de 3 alertas por semana na tela, seguindo a proteção "limite de alertas" do `02b`.

**Premissas:**
- `docs/2-refinamento/02-arquitetura.md` não existe. Usei `docs/2-refinamento/02b-viabilidade-propostas.md` como arquitetura e `02a` como contexto.
- Todos os dados do protótipo são fictícios: CNPJs no padrão `00.000.1NN/0001-00`, CPFs `000.000.00N-NN`, e-mails em domínio `.exemplo`, empresas inventadas.
- Mobile-first baseado na persona Marta, sem dado de uso de dispositivo no discovery.
- Para CPF, só há o provedor simulado (`02b`), e a interface diz isso no trace.
