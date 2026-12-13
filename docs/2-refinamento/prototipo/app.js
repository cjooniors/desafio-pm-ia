/*
 * app.js · protótipo navegável (sem build, sem dependências)
 * Vira no Next.js:
 *   - funções de componente (signalBadge, agentTrace...) => componentes em `components/` (nomes no styles.css)
 *   - renderRadar/renderImportar/renderCliente/renderNovaVenda/renderConfirmar => páginas em `app/(pme)/...`
 *   - runTrace (atrasos simulados) => streaming real dos passos do agente (SSE) do back-end
 *   - S (sessionStorage) => estado do servidor (banco) + React Query/SWR
 *   - painel de demonstração (?estado=) => NÃO vai para produção; vira testes/stories dos estados
 */
(function () {
  "use strict";
  var M = window.MOCK;
  var main = document.getElementById("conteudo");
  var sel = document.getElementById("demo-estado");
  var KEY = "radar-do-negocio-demo";
  var timers = [];
  var filtro = "todos";
  var primeira = true;

  // ---------- utilidades ----------
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function brl(v) { return Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
  function digits(s) { return String(s || "").replace(/\D/g, ""); }
  function parseValor(s) {
    var t = String(s || "").replace(/[^\d,.]/g, "");
    if (t.indexOf(",") >= 0) t = t.replace(/\./g, "").replace(",", ".");
    else if (/^\d{1,3}(\.\d{3})+$/.test(t)) t = t.replace(/\./g, "");
    var n = parseFloat(t);
    return isFinite(n) ? n : 0;
  }
  function semAcento(s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
  function later(ms, fn) { timers.push(setTimeout(fn, ms)); }
  function stopTimers() { timers.forEach(clearTimeout); timers = []; }
  function agora() { return M.hoje + " " + new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }); }
  function $(s) { return main.querySelector(s); }
  function on(s, ev, fn) { var el = $(s); if (el) el.addEventListener(ev, fn); }
  function docFormatado(d) {
    var f = M.documentosDemo.filter(function (x) { return digits(x.doc) === digits(d); })[0];
    return f ? f.doc : d;
  }

  // ---------- estado da demo (sessionStorage; no produto: banco) ----------
  function estadoInicial() {
    return { importado: true, rascunho: null, historico: [
      { id: 2, quando: "10/12/2026 18:20", texto: "Resumo semanal enviado por e-mail para você", tipo: "simulado" },
      { id: 1, quando: "09/12/2026 14:05", texto: "Importação de 12 clientes confirmada por você", tipo: "registro" }
    ] };
  }
  var S;
  try { S = JSON.parse(sessionStorage.getItem(KEY)) || estadoInicial(); } catch (e) { S = estadoInicial(); }
  function salvar() { try { sessionStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* sem storage: segue em memória */ } }

  // ---------- componentes (=> components/*.tsx) ----------
  var SINAL = {
    verde: ["✓", "Sinal verde: pode vender a prazo"], amarelo: ["!", "Sinal amarelo: venda com cuidado"],
    vermelho: ["✕", "Sinal vermelho: prefira à vista"],
    estavel: ["✓", "Estável"], atencao: ["!", "Atenção"], risco: ["✕", "Risco"]
  };
  function signalBadge(k, lg) { // <SignalBadge kind size/>
    return '<span class="signal-badge signal-badge--' + k + (lg ? " signal-badge--lg" : "") + '"><span class="signal-badge__icon" aria-hidden="true">' +
      SINAL[k][0] + "</span>" + SINAL[k][1] + "</span>";
  }
  var FONTE = { publico: "Dado público", simulado: "Dado simulado", planilha: "Sua planilha", modelo: "Modelo de risco", ia: "Texto gerado por IA" };
  function sourceLabel(t) { // <SourceLabel type/>
    var cls = t === "publico" || t === "simulado" ? t : "planilha";
    return '<span class="source-label source-label--' + cls + '">' + FONTE[t] + "</span>";
  }
  function reasonList(ms) { // <ReasonList reasons/>
    var ord = ms.slice().sort(function (a, b) { return b.peso - a.peso; });
    return '<ul class="reason-list">' + ord.map(function (m) {
      return '<li><span class="reason-list__dir reason-list__dir--' + m.direcao + '">' +
        (m.direcao === "aumenta" ? "▲ Aumenta o risco" : "▼ Reduz o risco") + "</span><div>" + esc(m.texto) + " " + sourceLabel(m.tipo) +
        '<div class="reason-list__bar" aria-hidden="true"><span style="width:' + Math.round(m.peso * 100) + '%"></span></div></div></li>';
    }).join("") + '</ul><p class="muted">Motivos calculados pelo modelo de risco, do mais forte para o mais fraco. A barra mostra o peso de cada um.</p>';
  }
  function aiExplanation(txt) { // <AiExplanation text/>
    return '<div class="ai-explanation"><div class="ai-explanation__tag">Explicação escrita por IA a partir dos motivos do modelo. Ela não muda o sinal.</div><p>' + esc(txt) + "</p></div>";
  }
  function sourceList(fs, fora) { // <SourceList sources unavailable/>
    return '<ul class="source-list">' + fs.map(function (f) {
      var off = fora && f.nome.indexOf(fora) === 0;
      return "<li><span><strong>" + esc(f.nome) + "</strong> " + sourceLabel(f.tipo) + '</span><span class="muted">' +
        (off ? "✕ Não respondeu nesta consulta. Último dado: 10/12/2026." : "Consultado em " + esc(f.data) + " · " + esc(f.resumo)) + "</span></li>";
    }).join("") + "</ul>";
  }
  var ICONE = { erro: "✕", parcial: "!", limite: "‖", "fora-escopo": "⊘", sucesso: "✓", vazio: "○" };
  function stateMessage(v, titulo, corpo, acoes) { // <StateMessage variant title actions>{corpo}</StateMessage>
    return '<div class="state-message state-message--' + v + '" role="' + (v === "erro" ? "alert" : "status") + '"><p class="state-message__title"><span aria-hidden="true">' +
      ICONE[v] + "</span>" + titulo + "</p><p>" + corpo + "</p>" + (acoes ? '<div class="btn-row">' + acoes + "</div>" : "") + "</div>";
  }
  function kpiCard(label, valor, sub, risco) { // <KpiCard/>
    return '<div class="card kpi-card' + (risco ? " kpi-card--risk" : "") + '"><div class="kpi-card__label">' + label + '</div><div class="kpi-card__value">' +
      valor + '</div><div class="muted">' + sub + "</div></div>";
  }
  function activityLog() { // <ActivityLog items/>
    if (!S.historico.length) return '<p class="muted">Nenhuma ação ainda.</p>';
    return '<ul class="activity-log">' + S.historico.map(function (h) {
      return '<li><span class="muted">' + esc(h.quando) + "</span><br>" + esc(h.texto) + " " +
        (h.tipo === "simulado" ? '<span class="source-label source-label--simulado">Simulação: nada foi enviado</span>'
          : '<span class="source-label source-label--planilha">Registrado na base do protótipo</span>') +
        (h.desfeito ? " <strong>(desfeito por você)</strong>" : "") + "</li>";
    }).join("") + "</ul>";
  }
  var STATUS = { pendente: ["", "Aguardando"], running: ["…", "Em andamento"], ok: ["✓", "Concluído"], erro: ["✕", "Falhou"], pulado: ["–", "Não se aplica"], parado: ["■", "Parado por você"] };
  function agentTrace(steps) { // <AgentTrace steps/>
    return '<ol class="agent-trace">' + steps.map(function (s, i) {
      var k = s.status || "pendente", st = STATUS[k];
      var tecnico = k === "ok" || k === "erro"
        ? "<details><summary>Detalhe técnico</summary><pre>" + esc(JSON.stringify({ tool: s.tool, fonte: s.fonte, status: k, duracao_ms: s.ms || 420 }, null, 2)) + "</pre></details>" : "";
      return '<li class="agent-trace__step agent-trace__step--' + k + '"><span class="agent-trace__status" aria-hidden="true">' + (st[0] || i + 1) +
        "</span><div><strong>" + esc(s.titulo) + "</strong> " + sourceLabel(s.tipo) + '<div class="muted">' + st[1] + " · " + esc(s.nota || s.porque) + "</div>" + tecnico + "</div></li>";
    }).join("") + "</ol>";
  }
  // Simula o agente passo a passo. opts: { falhas: {i: nota}, parada: i (fica "em andamento"), abortarEm: i, onDone(steps, abortou) }
  function runTrace(el, steps, opts) {
    var i = 0;
    function tick() {
      if (i >= steps.length) { el.innerHTML = agentTrace(steps); if (opts.onDone) opts.onDone(steps, false); return; }
      if (steps[i].status === "pulado") { i++; tick(); return; }
      steps[i].status = "running";
      el.innerHTML = agentTrace(steps);
      if (opts.parada === i) return;
      later(opts.passo || 650, function () {
        var f = opts.falhas && opts.falhas[i];
        steps[i].status = f ? "erro" : "ok";
        if (f) steps[i].nota = f;
        if (f && opts.abortarEm === i) { el.innerHTML = agentTrace(steps); opts.onDone(steps, true); return; }
        i++;
        tick();
      });
    }
    tick();
  }
  function askAgentHtml() { // <AskAgent/>
    return '<section class="card ask-agent" aria-labelledby="h-ask"><h2 id="h-ask">Pergunte ao agente sobre este resultado</h2>' +
      '<div class="chips"><button type="button" class="chip" data-q="Por que este sinal?">Por que este sinal?</button>' +
      '<button type="button" class="chip" data-q="O que melhora o sinal deste cliente?">O que melhora o sinal?</button></div>' +
      '<form id="ask-form" class="field" novalidate><label for="ask-q">Sua pergunta</label><div class="ask-agent__row"><input id="ask-q" maxlength="200" autocomplete="off">' +
      '<button class="btn" type="submit">Perguntar</button></div><span class="field__hint">O agente só explica este resultado. Ele não muda o sinal nem consulta outras pessoas.</span></form>' +
      '<div class="ask-agent__answer" id="ask-a" aria-live="polite"></div></section>';
  }
  function bindAsk(ref, preset) {
    function responder(q) {
      $("#ask-a").innerHTML = '<p class="muted">O agente está pensando…</p>';
      later(600, function () {
        var t = semAcento(q);
        var ok = digits(q).length < 11 && /(por ?que|motivo|sinal|risco|limite|parcela|fazer|melhor|reduz|aument|explica)/.test(t);
        $("#ask-a").innerHTML = "<p><strong>Você:</strong> " + esc(q) + "</p>" + (ok
          ? aiExplanation(ref.explicacao + (/melhor|reduz/.test(t) ? " O que mais ajuda: pagar em dia e resolver as pendências citadas nos motivos." : ""))
          : stateMessage("fora-escopo", "Isso está fora do que eu posso fazer", "Só explico o sinal e os motivos deste resultado. Não busco dados de outras pessoas, não dou conselho jurídico e não mudo o sinal. Para outro comprador, use Nova venda a prazo."));
      });
    }
    main.querySelectorAll("[data-q]").forEach(function (b) { b.addEventListener("click", function () { responder(b.dataset.q); }); });
    on("#ask-form", "submit", function (ev) { ev.preventDefault(); var q = $("#ask-q").value.trim(); if (q) responder(q); });
    if (preset) { $("#ask-q").value = "Qual o CPF e o telefone do sócio desta empresa?"; responder($("#ask-q").value); }
  }

  // ---------- dados derivados (=> respostas da API) ----------
  function buscarSinal(dg) {
    if (M.sinais[dg]) return M.sinais[dg];
    var x = M.clientes.filter(function (k) { return digits(k.cnpj) === dg; })[0];
    if (!x) return null;
    var m = { estavel: ["verde", 6, 0.04], atencao: ["amarelo", 3, 0.14], risco: ["vermelho", 0, 0.38] }[x.faixa];
    return { nome: x.nome, tipoDoc: "CNPJ", sinal: m[0], limite: m[0] === "vermelho" ? 0 : x.limiteSugerido, parcelasMax: m[1], prob: m[2],
      motivos: x.motivos, explicacao: x.explicacao, fontes: x.fontes };
  }
  function sinalSteps(tipoDoc) {
    var cpf = tipoDoc === "CPF";
    return [
      { titulo: "Consultei o cadastro da empresa", porque: "Para saber se o CNPJ está ativo e há quanto tempo existe.", tipo: "publico", tool: "buscar_dados_publicos", fonte: "CNPJá", status: cpf ? "pulado" : "pendente", nota: cpf ? "Não se aplica a CPF." : "" },
      { titulo: "Procurei sanções do governo", porque: "Empresas punidas costumam ter mais risco.", tipo: "publico", tool: "buscar_dados_publicos", fonte: "Portal da Transparência (CEIS/CNEP)", status: cpf ? "pulado" : "pendente", nota: cpf ? "Não se aplica a CPF: não há fonte pública gratuita." : "" },
      { titulo: "Consultei score, negativação e protesto", porque: "É o histórico de pagamento no mercado.", tipo: "simulado", tool: "buscar_credito_simulado", fonte: "Provedor de crédito simulado" },
      { titulo: "Calculei o sinal, o limite e as parcelas", porque: "O modelo de risco decide; a IA só explica.", tipo: "modelo", tool: "calcular_sinal", fonte: M.modelo.risco },
      { titulo: "Escrevi a explicação em português simples", porque: "Para você entender os motivos.", tipo: "ia", tool: "(resposta final do modelo de linguagem)", fonte: M.modelo.linguagem }
    ];
  }
  function varreduraSteps(e) {
    var s = [
      { titulo: "Consultei o cadastro dos 12 CNPJs", porque: "06:00 · situação cadastral e idade da empresa", tipo: "publico", tool: "buscar_dados_publicos", fonte: "CNPJá", status: "ok" },
      { titulo: "Procurei sanções e diários oficiais", porque: "06:01 · empresas punidas ou citadas", tipo: "publico", tool: "buscar_dados_publicos", fonte: "Portal da Transparência; Querido Diário", status: "ok" },
      { titulo: "Consultei score, negativação e protesto", porque: "06:02 · histórico de pagamento no mercado", tipo: "simulado", tool: "buscar_credito_simulado", fonte: "Provedor de crédito simulado", status: "ok" },
      { titulo: "Recalculei o risco: 4 clientes mudaram de faixa", porque: "06:03 · gerei 3 alertas, o máximo da semana", tipo: "modelo", tool: "calcular_sinal", fonte: M.modelo.risco, status: "ok" },
      { titulo: "Escrevi as explicações dos alertas", porque: "06:03 · texto simples a partir dos motivos", tipo: "ia", tool: "(resposta do modelo de linguagem)", fonte: M.modelo.linguagem, status: "ok" }
    ];
    if (e === "carregando") { s[1].status = "running"; s[2].status = s[3].status = s[4].status = "pendente"; }
    if (e === "parcial") { s[0].status = "erro"; s[0].nota = "3 de 12 não responderam; usei o dado de ontem"; }
    if (e === "erro-api") { s[0].status = s[1].status = "erro"; s[0].nota = s[1].nota = "Fonte fora do ar"; s[2].status = s[3].status = s[4].status = "pendente"; }
    if (e === "erro-modelo") { s[4].status = "erro"; s[4].nota = "O texto falhou; o risco não foi afetado"; }
    return s;
  }

  // ---------- Tela 1: Radar (=> app/(pme)/radar/page.tsx) ----------
  function renderRadar(c) {
    var e = c.estado, cl = M.clientes;
    if (e === "vazio" || !S.importado) {
      main.innerHTML = '<div class="page__head"><h1>Radar de clientes</h1></div>' + stateMessage("vazio", "Sua carteira ainda está vazia",
        "Importe a planilha de clientes e contas a receber. O agente lê as colunas, você confere, e o Radar mostra quem está piorando antes do próximo pedido.",
        '<a class="btn btn--primary" href="#/importar">Importar planilha</a><a class="btn" href="#/nova-venda">Fazer uma consulta avulsa</a>');
      return;
    }
    function soma(f) { return cl.filter(function (x) { return !f || x.faixa === f; }).reduce(function (a, x) { return a + x.valorAberto; }, 0); }
    function qtd(f) { return cl.filter(function (x) { return x.faixa === f; }).length; }
    var aviso = {
      carregando: '<section class="card" role="status"><h2>Atualizando sua carteira</h2><p>7 de 12 clientes consultados. Os números abaixo são do retrato de ontem até terminar.</p><div class="progress" aria-hidden="true"><span style="width:58%"></span></div></section>',
      parcial: stateMessage("parcial", "3 clientes não foram atualizados hoje", "O cadastro de CNPJ (CNPJá, dado público) não respondeu para 3 clientes. Mostramos o último dado deles, de 10/12/2026. Vamos tentar de novo em 1 hora.", '<button class="btn" type="button" data-retry>Tentar agora</button>'),
      "erro-api": stateMessage("erro", "Não conseguimos atualizar a carteira hoje", "As fontes públicas não responderam. Os dados abaixo são de 10/12/2026 às 06:01. Nada foi perdido.", '<button class="btn" type="button" data-retry>Tentar de novo</button>'),
      "erro-modelo": stateMessage("parcial", "As explicações em texto não ficaram prontas", "O risco de cada cliente foi calculado normalmente pelo modelo de risco. Só o texto escrito por IA falhou. Os motivos continuam na tela de cada cliente."),
      limite: stateMessage("limite", "Você já atualizou a carteira 3 vezes hoje", "É o limite do protótipo para controlar custo. A próxima atualização automática é amanhã às 6h. Você ainda pode consultar um comprador em Nova venda a prazo.")
    }[e] || "";
    var mud = cl.filter(function (x) { return x.faixaAnterior && x.faixaAnterior !== x.faixa; });
    var alertas = mud.slice(0, 3).map(function (x) {
      var m = x.motivos[0];
      return "<li>" + signalBadge(x.faixa) + ' <a href="#/cliente/' + x.id + '">' + esc(x.nome) + "</a> passou de " + SINAL[x.faixaAnterior][1] + " para " +
        SINAL[x.faixa][1] + " em " + x.mudouEm + ". " + esc(m.texto) + " " + sourceLabel(m.tipo) + "</li>";
    }).join("");
    var extra = mud.length > 3 ? '<p class="muted">Mais ' + (mud.length - 3) + " mudança ficou para o resumo semanal. Mostramos no máximo 3 alertas por semana para não virar ruído.</p>" : "";
    function lista() {
      return cl.filter(function (x) { return filtro === "todos" || x.faixa === filtro; }).map(function (x) {
        return '<li><a class="risk-card risk-card--' + x.faixa + '" href="#/cliente/' + x.id + '"><span class="risk-card__top"><span class="risk-card__name">' + esc(x.nome) +
          "</span>" + signalBadge(x.faixa) + '</span><span class="risk-card__meta">CNPJ ' + x.cnpj + " (fictício) · Em aberto: " + brl(x.valorAberto) +
          " · Vence " + x.proximoVencimento + '</span><span class="risk-card__meta">' + esc(x.motivos[0].texto) + "</span></a></li>";
      }).join("");
    }
    var resumo = ["risco", "atencao", "estavel"].map(function (f) {
      return '<button type="button" data-filtro="' + f + '" aria-pressed="' + (filtro === f) + '"><span aria-hidden="true">' + SINAL[f][0] + "</span> " + SINAL[f][1] +
        "<strong>" + qtd(f) + '</strong><span class="muted">' + brl(soma(f)) + "</span></button>";
    }).join("");
    main.innerHTML =
      '<div class="page__head"><h1>Radar de clientes</h1><p class="muted">' + M.empresa + " · " + cl.length + " clientes · atualizado em " + (e === "erro-api" ? "10/12/2026 06:01" : M.atualizadoEm) + "</p></div>" +
      '<div class="stack">' + aviso +
      '<div class="grid grid--3">' + kpiCard("Total a receber", brl(soma()), cl.length + " clientes") +
        kpiCard("Valor em risco", brl(soma("risco")), qtd("risco") + " clientes na faixa risco", true) +
        kpiCard("Em atenção", brl(soma("atencao")), qtd("atencao") + " clientes para acompanhar") + "</div>" +
      '<div class="layout-main-aside"><div class="stack">' +
        '<section class="card" aria-labelledby="h-alertas"><h2 id="h-alertas">Alertas da semana</h2><ul class="alert-list">' + alertas + "</ul>" + extra + "</section>" +
        '<section class="card stack" aria-labelledby="h-clientes"><h2 id="h-clientes">Clientes</h2><div class="risk-summary" role="group" aria-label="Filtrar clientes por faixa">' + resumo + "</div>" +
          '<p><button type="button" class="btn btn--ghost" data-filtro="todos">Mostrar todos</button></p><ul class="risk-list" id="lista">' + lista() + "</ul></section>" +
      '</div><aside class="stack" aria-label="Agente e ações">' +
        '<section class="card"><h2>Ações</h2><div class="btn-row"><a class="btn btn--primary" href="#/nova-venda">Nova venda a prazo</a><a class="btn" href="#/confirmar?acao=email">Enviar resumo por e-mail (simulação)</a></div></section>' +
        '<section class="card" aria-labelledby="h-agente"><h2 id="h-agente">O que o agente fez hoje</h2>' + agentTrace(varreduraSteps(e)) + "</section>" +
        '<section class="card"><h2>Histórico de ações</h2>' + activityLog() + "</section>" +
      "</aside></div></div>";
    main.querySelectorAll("[data-filtro]").forEach(function (b) {
      b.addEventListener("click", function () {
        filtro = filtro === b.dataset.filtro ? "todos" : b.dataset.filtro;
        $("#lista").innerHTML = lista();
        main.querySelectorAll(".risk-summary [data-filtro]").forEach(function (x) { x.setAttribute("aria-pressed", String(filtro === x.dataset.filtro)); });
      });
    });
    on("[data-retry]", "click", function () { location.hash = "#/radar"; });
  }

  // ---------- Tela 2: Importar (=> app/(pme)/importar/page.tsx) ----------
  function renderImportar(c) {
    var e = c.estado, I = M.importacao;
    var irRadar = '<a class="btn btn--primary" href="#/radar">Ver o Radar</a>';
    main.innerHTML = '<div class="page__head"><h1>Importar carteira</h1><p class="muted">Envie a planilha de clientes e contas a receber. O agente entende as colunas e você confere antes de importar.</p></div><div id="imp" class="stack"></div>';
    var box = $("#imp");
    function etapaUpload() {
      box.innerHTML = '<form class="card stack" id="form-up" novalidate><div class="field"><label for="arquivo">Planilha (CSV ou Excel)</label>' +
        '<input type="file" id="arquivo" accept=".csv,.xlsx,.xls" aria-describedby="arq-hint arq-err"><span class="field__hint" id="arq-hint">Precisa ter o CNPJ ou CPF e o valor em aberto de cada cliente. Até 200 linhas. Use só dados fictícios neste protótipo.</span>' +
        '<span class="field__error" id="arq-err"></span></div><div class="btn-row"><button class="btn btn--primary" type="submit">Enviar planilha</button>' +
        '<button class="btn" type="button" id="exemplo">Usar planilha de exemplo</button></div>' +
        '<p class="muted">No protótipo navegável o arquivo não é lido nem sai do seu navegador: usamos sempre a planilha de exemplo. Numa versão real, os dados ficariam só na sua conta, com a finalidade (proteção ao crédito, LGPD) informada aqui.</p></form>';
      on("#form-up", "submit", function (ev) {
        ev.preventDefault();
        var f = $("#arquivo");
        if (!f.files.length) { $("#arq-err").textContent = "Escolha um arquivo ou use a planilha de exemplo."; f.setAttribute("aria-invalid", "true"); f.focus(); return; }
        etapaLer(f.files[0].name);
      });
      on("#exemplo", "click", function () { etapaLer(I.arquivo); });
    }
    function etapaLer(nome) {
      if (e === "limite") {
        box.innerHTML = stateMessage("limite", "Sua planilha tem 1.250 linhas", "O protótipo aceita até 200 linhas por vez, para controlar custo e tempo. Divida o arquivo ou importe só as 200 primeiras.",
          '<button class="btn btn--primary" type="button" id="primeiras">Importar as 200 primeiras</button><button class="btn" type="button" id="outro">Escolher outro arquivo</button>');
        on("#primeiras", "click", function () { e = "normal"; etapaLer(nome); });
        on("#outro", "click", function () { e = "normal"; etapaUpload(); });
        return;
      }
      if (e === "fora-escopo") {
        box.innerHTML = stateMessage("fora-escopo", "Este arquivo não parece uma lista de clientes", "Encontramos colunas como “Salário” e “Data de nascimento”, que parecem dados pessoais de funcionários. O Radar só importa clientes com CNPJ ou CPF e valores a receber. Nada foi guardado.",
          '<button class="btn btn--primary" type="button" id="outro">Escolher outro arquivo</button>');
        on("#outro", "click", function () { e = "normal"; etapaUpload(); });
        return;
      }
      box.innerHTML = '<section class="card"><h2>O agente está lendo ' + esc(nome) + '</h2><div id="trace" aria-live="polite"></div></section>';
      var steps = [
        { titulo: "Li o arquivo: 12 linhas e 6 colunas", porque: "Leitura do arquivo, sem IA.", tipo: "planilha", tool: "(leitura do arquivo no servidor)", fonte: nome },
        { titulo: "Propus onde cada coluna deve entrar", porque: "O modelo de linguagem compara nomes e exemplos das colunas.", tipo: "ia", tool: "(saída estruturada do modelo de linguagem)", fonte: M.modelo.linguagem }
      ];
      runTrace($("#trace"), steps, {
        parada: e === "carregando" ? 1 : -1,
        falhas: e === "erro-modelo" ? { 1: "Não consegui propor. Você pode ligar as colunas à mão." } : {},
        onDone: function () { etapaRevisar(nome, e === "erro-modelo"); }
      });
    }
    function etapaRevisar(nome, manual) {
      var total = M.clientes.reduce(function (a, x) { return a + x.valorAberto; }, 0);
      var linhas = I.mapeamento.map(function (m, i) {
        var opts = '<option value="">Escolha…</option>' + I.campos.map(function (f) {
          return '<option value="' + f.id + '"' + (!manual && f.id === m.campo ? " selected" : "") + ">" + f.rotulo + "</option>";
        }).join("");
        var conf = manual ? "—" : { alta: "✓ Alta", media: "! Média", baixa: "! Baixa · confira" }[m.confianca];
        return "<tr" + (!manual && m.confianca === "baixa" ? ' class="needs-review"' : "") + "><td><strong>" + esc(m.coluna) + "</strong></td><td>" + esc(m.exemplo) +
          '</td><td><label class="sr-only" for="map-' + i + '">Campo para a coluna ' + esc(m.coluna) + '</label><select id="map-' + i + '" data-col="' + i + '">' + opts + "</select></td><td>" + conf + "</td></tr>";
      }).join("");
      box.innerHTML = (manual ? stateMessage("erro", "Não consegui ler as colunas automaticamente", "O modelo de linguagem não respondeu como esperado. Escolha o campo de cada coluna abaixo; o resto do processo funciona normalmente.") : "") +
        '<section class="card stack"><h2>Confira como o agente leu ' + esc(nome) + "</h2><p>" +
        (manual ? "Ligue cada coluna a um campo." : "O agente sugeriu um campo para cada coluna. Confira principalmente as de confiança média ou baixa.") + " Nada é importado até você confirmar.</p>" +
        '<div class="table-wrap"><table class="mapping-table"><caption class="sr-only">Mapeamento das colunas da planilha</caption><thead><tr><th scope="col">Coluna da planilha</th><th scope="col">Exemplo</th><th scope="col">Vai para</th><th scope="col">Confiança</th></tr></thead><tbody>' +
        linhas + '</tbody></table></div><span class="field__error" id="map-err" role="alert"></span></section>' +
        '<section class="card confirm-dialog" aria-labelledby="h-conf"><h2 id="h-conf">Revise antes de importar</h2><dl><dt>O quê</dt><dd>Importar ' + I.linhas + " clientes e " + brl(total) + " a receber</dd>" +
        "<dt>Para onde</dt><dd>Sua carteira no Radar (base do protótipo)</dd><dt>Quando</dt><dd>Agora</dd><dt>Efeito</dt><dd>O agente consulta dados públicos e o provedor simulado de cada cliente e calcula o risco. Nenhum cliente é contatado. Você pode apagar a importação depois.</dd></dl>" +
        '<div class="btn-row"><button class="btn btn--primary" type="button" id="confirmar">Confirmar e importar ' + I.linhas + ' clientes</button><button class="btn btn--ghost" type="button" id="cancelar">Cancelar</button></div></section>';
      on("#cancelar", "click", function () { e = "normal"; etapaUpload(); });
      on("#confirmar", "click", function () {
        var vals = Array.prototype.map.call(main.querySelectorAll("[data-col]"), function (s) { return s.value; });
        var falta = ["documento", "valorAberto"].filter(function (f) { return vals.indexOf(f) < 0; });
        var dup = vals.filter(function (v, i) { return v && v !== "ignorar" && vals.indexOf(v) !== i; });
        var err = falta.length ? "Ligue pelo menos as colunas de CNPJ ou CPF e de valor em aberto." : dup.length ? "Cada campo só pode receber uma coluna."
          : vals.indexOf("") >= 0 ? "Escolha um campo para cada coluna (ou “Não importar esta coluna”)." : "";
        $("#map-err").textContent = err;
        if (!err) etapaImportar();
      });
    }
    function etapaImportar() {
      box.innerHTML = '<section class="card"><h2>Importando e analisando sua carteira</h2><div id="trace" aria-live="polite"></div></section><div id="fim"></div>';
      var steps = [
        { titulo: "Gravei 12 clientes na sua carteira", porque: "Ação que você confirmou.", tipo: "planilha", tool: "(ação confirmada: POST /api/carteira/importacoes)", fonte: "Base do protótipo" },
        { titulo: "Consultei cadastro e sanções de 12 CNPJs", porque: "Para ver situação cadastral e punições.", tipo: "publico", tool: "buscar_dados_publicos", fonte: "CNPJá; Portal da Transparência" },
        { titulo: "Consultei score, negativação e protesto", porque: "Histórico de pagamento no mercado.", tipo: "simulado", tool: "buscar_credito_simulado", fonte: "Provedor de crédito simulado" },
        { titulo: "Calculei o risco de cada cliente", porque: "O modelo de risco decide a faixa.", tipo: "modelo", tool: "calcular_sinal", fonte: M.modelo.risco }
      ];
      runTrace($("#trace"), steps, {
        falhas: e === "erro-api" ? { 1: "3 de 12 CNPJs não responderam. Vamos tentar de novo em 1 hora." } : {},
        onDone: function () {
          S.importado = true;
          S.historico.unshift({ id: Date.now(), quando: agora(), texto: "Importação de 12 clientes confirmada por você", tipo: "registro" });
          salvar();
          $("#fim").innerHTML = e === "erro-api"
            ? stateMessage("parcial", "Carteira importada, com 3 clientes pendentes", "Os 12 clientes foram gravados. 3 ainda não têm dados públicos porque a fonte não respondeu; aparecem como pendentes até a próxima tentativa.", irRadar)
            : stateMessage("sucesso", "Carteira importada", "12 clientes analisados. 3 estão na faixa risco.", irRadar);
        }
      });
    }
    if (e === "normal") etapaUpload(); else etapaLer(I.arquivo); // na demo, estados alternativos já começam com a planilha de exemplo
  }

  // ---------- Tela 3: Cliente (=> app/(pme)/clientes/[id]/page.tsx) ----------
  function renderCliente(c) {
    var e = c.estado;
    var x = M.clientes.filter(function (k) { return k.id === c.parts[1]; })[0];
    var voltar = '<a class="back-link" href="#/radar">← Voltar ao Radar</a>';
    if (!x) {
      main.innerHTML = voltar + "<h1>Cliente não encontrado</h1>" + stateMessage("fora-escopo", "Este cliente não está na sua carteira", "Confira o link ou volte ao Radar.", '<a class="btn btn--primary" href="#/radar">Ver carteira</a>');
      return;
    }
    var head = '<div class="page__head"><h1>' + esc(x.nome) + '</h1><p class="muted">CNPJ ' + x.cnpj + " (fictício)</p>" + signalBadge(x.faixa, true) +
      (x.faixaAnterior && x.faixaAnterior !== x.faixa ? "<p>Passou de " + SINAL[x.faixaAnterior][1] + " para " + SINAL[x.faixa][1] + " em " + x.mudouEm + ".</p>" : "") + "</div>";
    if (e === "carregando") {
      main.innerHTML = voltar + head + '<section class="card stack"><h2>Atualizando este cliente</h2><div id="trace" aria-live="polite"></div><div class="btn-row"><button class="btn" type="button" id="parar">Parar</button></div></section>';
      var st = sinalSteps("CNPJ");
      runTrace($("#trace"), st, { parada: 2 });
      on("#parar", "click", function () {
        stopTimers();
        st.forEach(function (s) { if (s.status === "running") s.status = "parado"; });
        $("#trace").innerHTML = agentTrace(st);
        $("#parar").outerHTML = stateMessage("parcial", "Você parou a atualização", "Nada mudou neste cliente. Mostramos o último retrato quando você voltar.", '<a class="btn" href="#/cliente/' + x.id + '">Ver último retrato</a>');
      });
      return;
    }
    var aviso = {
      parcial: stateMessage("parcial", "Resultado sem checagem de sanções", "O Portal da Transparência não respondeu. O risco foi calculado sem essa fonte, então a confiança é menor. Vamos tentar de novo na próxima atualização."),
      "erro-api": stateMessage("erro", "Não conseguimos atualizar este cliente agora", "As fontes não responderam. Mostramos o último retrato, de 10/12/2026 às 06:01. Tente de novo em alguns minutos.", '<a class="btn" href="#/cliente/' + x.id + '">Tentar de novo</a>')
    }[e] || "";
    var trace = sinalSteps("CNPJ").map(function (s) { s.status = "ok"; return s; });
    if (e === "parcial") { trace[1].status = "erro"; trace[1].nota = "Não respondeu. Segui sem checar sanções."; }
    if (e === "erro-modelo") { trace[4].status = "erro"; trace[4].nota = "O texto não ficou pronto. O sinal não foi afetado."; }
    main.innerHTML = voltar + head + '<div class="stack">' + aviso + '<div class="layout-main-aside"><div class="stack">' +
      '<section class="card stack"><h2>Por que este sinal</h2>' +
        (e === "erro-modelo" ? stateMessage("parcial", "A explicação em texto não ficou pronta", "O risco foi calculado normalmente. Os motivos abaixo vêm direto do modelo de risco.") : aiExplanation(x.explicacao)) + reasonList(x.motivos) + "</section>" +
      '<section class="card"><h2>O que fazer agora</h2><p><strong>' + esc(x.acao) + '</strong></p><p class="muted">Sugestão do agente. A decisão é sua.</p><div class="btn-row">' +
        '<a class="btn btn--primary" href="#/nova-venda?doc=' + encodeURIComponent(x.cnpj) + '">Simular nova venda para este cliente</a>' +
        '<a class="btn" href="#/confirmar?acao=email&cliente=' + x.id + '">Enviar lembrete por e-mail (simulação)</a></div></section>' +
      askAgentHtml() +
      '</div><aside class="stack" aria-label="Valores, fontes e agente">' +
        '<section class="card"><h2>Valores</h2><dl class="facts"><dt>Em aberto</dt><dd>' + brl(x.valorAberto) + "</dd><dt>Próximo vencimento</dt><dd>" + x.proximoVencimento +
        "</dd><dt>Limite atual</dt><dd>" + brl(x.limiteAtual) + "</dd><dt>Limite sugerido</dt><dd>" + brl(x.limiteSugerido) + '</dd></dl><p class="muted">Limite sugerido é estimativa do modelo de risco.</p></section>' +
        '<section class="card"><h2>Fontes consultadas</h2>' + sourceList(x.fontes, e === "parcial" ? "Portal da Transparência" : "") + "</section>" +
        '<section class="card"><h2>O que o agente fez</h2>' + agentTrace(trace) + "</section>" +
      "</aside></div></div>";
    bindAsk(x, e === "fora-escopo");
  }

  // ---------- Tela 4: Nova venda / Sinal Verde (=> app/(pme)/nova-venda/page.tsx) ----------
  function renderNovaVenda(c) {
    var p = c.params, e = c.estado, parc = p.get("parcelas") || "1", opts = "";
    for (var n = 1; n <= 10; n++) opts += '<option value="' + n + '"' + (String(n) === parc ? " selected" : "") + ">" + n + (n === 1 ? " parcela" : " parcelas") + "</option>";
    var chips = M.documentosDemo.map(function (d) { return '<button type="button" class="chip" data-doc="' + d.doc + '">' + d.doc + " · " + d.rotulo + "</button>"; }).join("");
    main.innerHTML = '<div class="page__head"><h1>Nova venda a prazo</h1><p class="muted">Sinal Verde: antes de vender a prazo, veja o sinal, o limite sugerido e as parcelas para este comprador.</p></div>' +
      '<div class="layout-main-aside"><div class="stack">' +
      '<form class="card stack" id="form-venda" novalidate>' +
        '<div class="field"><label for="doc">CPF ou CNPJ do comprador</label><input id="doc" inputmode="numeric" autocomplete="off" value="' + esc(p.get("doc") || "") + '" aria-describedby="doc-hint doc-err">' +
        '<span class="field__hint" id="doc-hint">Neste protótipo, use um documento fictício:</span><div class="chips">' + chips + '</div><span class="field__error" id="doc-err"></span></div>' +
        '<div class="field"><label for="valor">Valor da venda (R$)</label><input id="valor" inputmode="decimal" autocomplete="off" placeholder="Ex.: 3.000,00" value="' + esc(p.get("valor") || "") + '" aria-describedby="valor-err"><span class="field__error" id="valor-err"></span></div>' +
        '<div class="field"><label for="parcelas">Em quantas parcelas</label><select id="parcelas">' + opts + "</select></div>" +
        '<p class="muted">Consultas usadas no mês: ' + (e === "limite" ? M.cota.total : M.cota.usadas) + " de " + M.cota.total + ". O valor da venda é obrigatório para evitar consultas fora da finalidade.</p>" +
        '<div class="btn-row"><button class="btn btn--primary" type="submit">Ver sinal</button></div></form>' +
      '<div id="saida" class="stack"></div></div>' +
      '<aside class="stack"><section class="card"><h2>Como o agente decide</h2><p>Um modelo de risco estatístico calcula o sinal e o limite. A IA de linguagem escolhe quais fontes consultar e explica os motivos em português simples, mas nunca muda o resultado.</p>' +
      '<p class="muted">Score, negativação e protesto são dados simulados. Cadastro e sanções de CNPJ vêm de fontes públicas na versão funcional.</p></section></aside></div>';
    main.querySelectorAll("[data-doc]").forEach(function (b) { b.addEventListener("click", function () { $("#doc").value = b.dataset.doc; $("#valor").focus(); }); });
    function setErr(id, msg) { $("#" + id + "-err").textContent = msg; $("#" + id).setAttribute("aria-invalid", msg ? "true" : "false"); }
    on("#form-venda", "submit", function (ev) {
      ev.preventDefault();
      stopTimers();
      var doc = $("#doc").value.trim(), dg = digits(doc), valor = parseValor($("#valor").value);
      var docOk = dg.length === 11 || dg.length === 14, valOk = valor > 0;
      setErr("doc", docOk ? "" : "Digite um CPF (11 números) ou um CNPJ (14 números).");
      setErr("valor", valOk ? "" : "Informe o valor da venda. Ex.: 3.000,00");
      if (!docOk) { $("#doc").focus(); return; }
      if (!valOk) { $("#valor").focus(); return; }
      consultar({ doc: docFormatado(doc), dg: dg, valor: valor, parcelas: Number($("#parcelas").value) }, e);
    });
    if (e !== "normal") { // demo: estados alternativos já rodam uma consulta de exemplo
      if (!$("#doc").value) { $("#doc").value = "00.000.103/0001-00"; $("#valor").value = "3.000,00"; $("#parcelas").value = "5"; }
      $("#form-venda").dispatchEvent(new Event("submit", { cancelable: true }));
    }
  }
  function consultar(q, e) {
    var out = $("#saida");
    if (e === "limite") {
      out.innerHTML = stateMessage("limite", "Você usou as 50 consultas do mês", "O limite existe para controlar custo. Ele renova em 01/01/2027 e suas consultas anteriores continuam no histórico. Se precisar decidir agora, prefira pagamento à vista.", '<a class="btn" href="#/radar">Voltar ao Radar</a>');
      return;
    }
    var s = buscarSinal(q.dg);
    if (e === "fora-escopo" || !s) {
      out.innerHTML = stateMessage("fora-escopo", "Este documento não está na base de demonstração", "Para proteger dados pessoais, o protótipo só consulta os CPFs e CNPJs fictícios sugeridos acima. Na versão funcional, um CNPJ real consultaria fontes públicas; CPFs reais nunca são usados no protótipo.");
      return;
    }
    if (q.valor > 100000) {
      out.innerHTML = stateMessage("fora-escopo", "Valor acima do que o Sinal Verde cobre", "O Sinal Verde foi feito para vendas de até R$ 100.000,00. Para valores maiores, faça uma análise de crédito completa.");
      return;
    }
    out.innerHTML = '<section class="card stack" aria-labelledby="h-trace"><h2 id="h-trace">O agente está consultando</h2><div id="trace" aria-live="polite"></div><div class="btn-row"><button type="button" class="btn" id="parar">Parar consulta</button></div></section><div id="resultado" class="stack"></div>';
    var steps = sinalSteps(s.tipoDoc), falhas = {};
    if (e === "parcial") falhas[1] = "Não respondeu. Segui sem checar sanções.";
    if (e === "erro-api") falhas[2] = "Não respondeu depois de 2 tentativas.";
    if (e === "erro-modelo") falhas[4] = "O texto não ficou pronto. O sinal não foi afetado.";
    on("#parar", "click", function () {
      stopTimers();
      steps.forEach(function (st) { if (st.status === "running") st.status = "parado"; });
      $("#trace").innerHTML = agentTrace(steps);
      $("#parar").hidden = true;
      $("#resultado").innerHTML = stateMessage("parcial", "Você parou a consulta", "Nada foi registrado e esta consulta não contou no seu limite. Para tentar de novo, toque em Ver sinal.");
    });
    runTrace($("#trace"), steps, {
      falhas: falhas, parada: e === "carregando" ? 3 : -1, abortarEm: e === "erro-api" ? 2 : -1,
      onDone: function (st, abortou) {
        $("#parar").hidden = true;
        $("#h-trace").textContent = "O que o agente fez";
        if (abortou) {
          $("#resultado").innerHTML = stateMessage("erro", "Não deu para calcular o sinal agora", "O provedor de dados de crédito não respondeu. Sem esse dado o sinal ficaria pouco confiável, então preferimos não mostrar um. Nada foi registrado. Tente de novo em alguns minutos ou decida sem o sinal.",
            '<button class="btn btn--primary" type="button" id="tentar">Tentar de novo</button>');
          on("#tentar", "click", function () { consultar(q, "normal"); });
          return;
        }
        renderResultado(q, s, e);
      }
    });
  }
  function condicoes(q, s) {
    var dentro = s.sinal !== "vermelho" && q.valor <= s.limite && q.parcelas <= s.parcelasMax;
    var original = brl(q.valor) + " em " + q.parcelas + (q.parcelas === 1 ? " parcela" : " parcelas");
    var alt = null;
    if (s.sinal === "vermelho") alt = "pagamento à vista (Pix ou cartão)";
    else if (!dentro) {
      var entrada = Math.max(0, q.valor - s.limite), np = Math.max(1, Math.min(q.parcelas, s.parcelasMax));
      alt = (entrada > 0 ? "entrada de " + brl(entrada) + " no Pix + " : "") + np + "x de " + brl((q.valor - entrada) / np) + " no boleto";
    }
    return { dentro: dentro, original: original, alt: alt };
  }
  function renderResultado(q, s, e) {
    var c = condicoes(q, s);
    function choice(v, txt) { return '<label class="choice"><input type="radio" name="cond" value="' + v + '"><span>' + esc(txt) + "</span></label>"; }
    $("#resultado").innerHTML =
      '<section class="card stack" aria-labelledby="h-res"><h2 id="h-res" tabindex="-1">Resultado para ' + esc(s.nome) + '</h2><p class="muted">' + s.tipoDoc + " " + esc(q.doc) + " (fictício) · consulta de " + agora() + "</p>" +
      "<div>" + signalBadge(s.sinal, true) + "</div>" +
      (e === "parcial" ? stateMessage("parcial", "Resultado sem checagem de sanções", "O Portal da Transparência não respondeu. O sinal foi calculado sem essa fonte, então a confiança é menor.") : "") +
      '<dl class="facts"><dt>Limite sugerido</dt><dd>' + brl(s.limite) + "</dd><dt>Parcelas no máximo</dt><dd>" + (s.parcelasMax || "Só à vista") +
      "</dd><dt>Chance estimada de atraso</dt><dd>" + Math.round(s.prob * 100) + " em 100</dd></dl>" +
      '<p class="muted">Estimativas do modelo de risco (' + esc(M.modelo.risco) + "). Não é aprovação de crédito.</p>" +
      stateMessage(c.dentro ? "sucesso" : "parcial", "Sua proposta: " + c.original, c.dentro ? "Está dentro do sugerido." : (s.sinal === "vermelho" ? "O agente sugere não vender a prazo para este comprador." : "Está acima do sugerido.") +
        " Alternativa do agente: <strong>" + esc(c.alt) + "</strong>.") +
      "<h3>Por que</h3>" + (e === "erro-modelo" ? stateMessage("parcial", "A explicação em texto não ficou pronta", "O sinal foi calculado normalmente. Os motivos abaixo vêm direto do modelo de risco.") : aiExplanation(s.explicacao)) +
      reasonList(s.motivos) + "<h3>Fontes consultadas</h3>" + sourceList(s.fontes, e === "parcial" ? "Portal da Transparência" : "") + "</section>" +
      '<form class="card stack" id="form-registrar" novalidate><h2>Vai vender?</h2><p>A decisão é sua. Escolha a condição e revise antes de registrar.</p>' +
      '<fieldset class="field"><legend>Condição a registrar</legend>' + (c.alt ? choice("alt", "Alternativa do agente: " + c.alt) : "") +
      choice("original", "Minha proposta: " + c.original + (c.dentro ? "" : " (acima do sugerido)")) + '<span class="field__error" id="cond-err" role="alert"></span></fieldset>' +
      '<div class="btn-row"><button class="btn btn--primary" type="submit">Revisar e registrar venda</button><button class="btn" type="button" id="nova">Nova consulta</button></div></form>' +
      askAgentHtml();
    $("#h-res").focus();
    on("#form-registrar", "submit", function (ev) {
      ev.preventDefault();
      var r = main.querySelector('input[name="cond"]:checked');
      if (!r) { $("#cond-err").textContent = "Escolha uma condição para continuar."; return; }
      S.rascunho = { doc: q.doc, nome: s.nome, tipoDoc: s.tipoDoc, valor: q.valor, parcelas: q.parcelas, sinal: s.sinal, consultaEm: agora(),
        condicao: r.value === "alt" ? c.alt : c.original, acimaDoSugerido: r.value === "original" && !c.dentro };
      salvar();
      location.hash = "#/confirmar?acao=venda";
    });
    on("#nova", "click", function () { if (location.hash === "#/nova-venda") route(); else location.hash = "#/nova-venda"; });
    bindAsk(s, false);
  }

  // ---------- Tela 5: Confirmar (=> app/(pme)/confirmar/page.tsx ou <ConfirmDialog/> em rota modal) ----------
  function renderConfirmar(c) {
    var acao = c.params.get("acao");
    if (acao === "venda") return confirmarVenda(c.estado);
    if (acao === "email") return confirmarEmail(c.params.get("cliente"), c.estado);
    main.innerHTML = "<h1>Nada para confirmar</h1>" + stateMessage("vazio", "Não há nenhuma ação esperando sua confirmação", "Ações com efeito, como registrar uma venda, sempre passam por esta tela antes de acontecer.", '<a class="btn btn--primary" href="#/radar">Ir para o Radar</a>');
  }
  function confirmarVenda(e) {
    var r = S.rascunho;
    if (!r) {
      main.innerHTML = "<h1>Revise antes de registrar</h1>" + stateMessage("vazio", "Não há venda para revisar", "Faça uma consulta em Nova venda a prazo e escolha a condição. Depois você revisa aqui antes de registrar.", '<a class="btn btn--primary" href="#/nova-venda">Nova venda a prazo</a>');
      return;
    }
    var editar = "#/nova-venda?doc=" + encodeURIComponent(r.doc) + "&valor=" + encodeURIComponent(String(r.valor).replace(".", ",")) + "&parcelas=" + r.parcelas;
    main.innerHTML = '<div class="page__head"><h1>Revise antes de registrar</h1><p class="muted">Nada acontece até você confirmar.</p></div>' +
      '<section class="card confirm-dialog" aria-labelledby="h-conf"><h2 id="h-conf">Registrar venda</h2><dl>' +
      "<dt>O quê</dt><dd>Venda de " + brl(r.valor) + " · condição: " + esc(r.condicao) + "</dd>" +
      "<dt>Para quem</dt><dd>" + esc(r.nome) + " · " + r.tipoDoc + " " + esc(r.doc) + " (fictício)</dd>" +
      "<dt>Quando</dt><dd>Agora. A primeira parcela vence em 10/01/2027.</dd>" +
      "<dt>Efeito</dt><dd>A venda e as parcelas entram na sua carteira e o Radar passa a acompanhar este cliente. Nada é cobrado nem enviado ao comprador. Você pode desfazer depois.</dd>" +
      "<dt>Sinal da consulta</dt><dd>" + signalBadge(r.sinal) + ' <span class="muted">' + esc(r.consultaEm) + "</span></dd></dl>" +
      (r.acimaDoSugerido ? stateMessage("parcial", "Esta condição está acima do sugerido", "Você pode registrar assim mesmo. A decisão é sua.") : "") +
      '<div id="conf-msg"></div><div class="btn-row"><button class="btn btn--primary" type="button" id="confirmar">Confirmar registro</button>' +
      '<a class="btn" href="' + editar + '">Voltar e editar</a><button class="btn btn--ghost" type="button" id="cancelar">Cancelar</button></div></section>';
    on("#cancelar", "click", function () { S.rascunho = null; salvar(); location.hash = "#/radar"; });
    on("#confirmar", "click", function () {
      var b = $("#confirmar");
      b.disabled = true; b.textContent = "Registrando…";
      later(700, function () {
        if (e === "erro-api") {
          $("#conf-msg").innerHTML = stateMessage("erro", "Não registramos a venda", "O servidor não respondeu. Nada foi gravado. Tente de novo em alguns instantes.");
          b.disabled = false; b.textContent = "Tentar de novo"; e = "normal";
          return;
        }
        var item = { id: Date.now(), quando: agora(), texto: "Venda de " + brl(r.valor) + " para " + r.nome + " registrada (" + r.condicao + ")", tipo: "registro" };
        S.historico.unshift(item); S.rascunho = null; salvar();
        main.innerHTML = "<h1>Venda registrada</h1>" + stateMessage("sucesso", "Pronto. A venda foi registrada.", esc(item.texto) + ". Registro feito só na base de demonstração do protótipo, em " + item.quando + ". O Radar vai acompanhar este cliente.",
          '<a class="btn btn--primary" href="#/radar">Ver no Radar</a><button class="btn" type="button" id="desfazer">Desfazer registro</button>');
        on("#desfazer", "click", function () {
          S.historico.forEach(function (h) { if (h.id === item.id) h.desfeito = true; }); salvar();
          main.innerHTML = "<h1>Registro desfeito</h1>" + stateMessage("sucesso", "A venda saiu da sua carteira", "O histórico guarda que ela foi registrada e desfeita por você.", '<a class="btn btn--primary" href="#/radar">Ver o Radar</a>');
        });
      });
    });
  }
  function confirmarEmail(id, e) {
    var x = id ? M.clientes.filter(function (k) { return k.id === id; })[0] : null;
    var voltar = x ? "#/cliente/" + x.id : "#/radar";
    var riscos = M.clientes.filter(function (k) { return k.faixa === "risco"; });
    var totalRisco = riscos.reduce(function (a, k) { return a + k.valorAberto; }, 0);
    var para = x ? "financeiro@" + semAcento(x.nome).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + ".exemplo" : "ricardo@limpafacil.exemplo";
    var assunto = x ? "Lembrete: boleto de " + brl(x.valorAberto) + " vence em " + x.proximoVencimento : "Resumo semanal do Radar: " + riscos.length + " clientes em risco";
    var corpo = x
      ? "Olá, equipe " + x.nome + ".\n\nPassando para lembrar que o boleto de " + brl(x.valorAberto) + " vence em " + x.proximoVencimento + ". Se já pagou, pode desconsiderar.\n\nQualquer dúvida, é só responder este e-mail.\n\n" + M.empresa
      : "Olá, Ricardo.\n\nEsta semana, " + riscos.length + " clientes estão na faixa risco, somando " + brl(totalRisco) + " a receber:\n\n" +
        riscos.map(function (k) { return "- " + k.nome + ": " + k.motivos[0].texto + " (" + FONTE[k.motivos[0].tipo].toLowerCase() + ")"; }).join("\n") + "\n\nAbra o Radar para ver os detalhes e as ações sugeridas.";
    main.innerHTML = '<a class="back-link" href="' + voltar + '">← Voltar</a><div class="page__head"><h1>Revise o e-mail</h1></div>' +
      '<section class="card confirm-dialog stack" aria-labelledby="h-conf">' +
      '<div class="simulation-label" role="note">Simulação: nada será enviado de verdade. Este protótipo não envia e-mails.</div>' +
      '<h2 id="h-conf">' + (x ? "Lembrete amigável ao cliente" : "Resumo semanal para você") + "</h2><dl>" +
      "<dt>O quê</dt><dd>Enviar 1 e-mail (simulação)</dd><dt>Para quem</dt><dd>" + esc(para) + " (endereço fictício)</dd><dt>Quando</dt><dd>Agora</dd>" +
      "<dt>Efeito</dt><dd>Nenhum: é uma simulação e o e-mail não sai do protótipo. Na versão funcional, ele só seria enviado depois desta mesma confirmação.</dd></dl>" +
      '<div class="field"><label for="assunto">Assunto</label><input id="assunto" value="' + esc(assunto) + '"></div>' +
      '<div class="field"><label for="corpo">Texto do e-mail</label><textarea id="corpo" rows="10" aria-describedby="corpo-hint">' + esc(corpo) + "</textarea>" +
      '<span class="field__hint" id="corpo-hint">Rascunho escrito por IA. Você pode editar. ' + (x ? "O texto não expõe a dívida a terceiros e não usa tom de ameaça." : "") + "</span></div>" +
      '<div id="conf-msg"></div><div class="btn-row"><button class="btn btn--primary" type="button" id="confirmar">Simular envio</button><a class="btn btn--ghost" href="' + voltar + '">Cancelar</a></div></section>';
    on("#confirmar", "click", function () {
      var b = $("#confirmar");
      b.disabled = true; b.textContent = "Simulando…";
      later(600, function () {
        if (e === "erro-api") {
          $("#conf-msg").innerHTML = stateMessage("erro", "A simulação do envio falhou", "O serviço de e-mail não respondeu. Nada foi enviado. Tente de novo.");
          b.disabled = false; b.textContent = "Tentar de novo"; e = "normal";
          return;
        }
        S.historico.unshift({ id: Date.now(), quando: agora(), texto: "E-mail “" + $("#assunto").value + "” para " + para, tipo: "simulado" });
        salvar();
        main.innerHTML = "<h1>E-mail simulado</h1>" + '<div class="stack"><div class="simulation-label" role="status">Simulação: nada foi enviado de verdade.</div>' +
          "<p>O e-mail para " + esc(para) + " ficou registrado no histórico como simulação.</p>" +
          '<div class="btn-row"><a class="btn btn--primary" href="#/radar">Voltar ao Radar</a></div></div>';
      });
    });
  }

  // ---------- roteador por hash (=> App Router do Next.js) ----------
  var ROT = { normal: "Normal (sucesso)", vazio: "Vazio", carregando: "Carregando (agente trabalhando)", parcial: "Resultado parcial", "erro-api": "Erro de API",
    "erro-modelo": "Erro do modelo de linguagem", "fora-escopo": "Fora do escopo", limite: "Limite de uso atingido" };
  var ROTAS = {
    radar: { titulo: "Radar de clientes", nav: "radar", render: renderRadar, estados: ["normal", "vazio", "carregando", "parcial", "erro-api", "erro-modelo", "limite"] },
    importar: { titulo: "Importar carteira", nav: "importar", render: renderImportar, estados: ["normal", "carregando", "erro-modelo", "erro-api", "fora-escopo", "limite"] },
    cliente: { titulo: "Cliente", nav: "radar", render: renderCliente, estados: ["normal", "carregando", "parcial", "erro-api", "erro-modelo", "fora-escopo"] },
    "nova-venda": { titulo: "Nova venda a prazo", nav: "nova-venda", render: renderNovaVenda, estados: ["normal", "carregando", "parcial", "erro-api", "erro-modelo", "fora-escopo", "limite"] },
    confirmar: { titulo: "Confirmar ação", nav: "", render: renderConfirmar, estados: ["normal", "erro-api"] }
  };
  function parseHash() {
    var h = location.hash.replace(/^#/, "") || "/radar";
    var i = h.indexOf("?");
    var path = i >= 0 ? h.slice(0, i) : h;
    return { parts: path.split("/").filter(Boolean), params: new URLSearchParams(i >= 0 ? h.slice(i + 1) : "") };
  }
  function route() {
    stopTimers();
    var h = parseHash();
    var nome = ROTAS[h.parts[0]] ? h.parts[0] : "radar";
    var r = ROTAS[nome];
    var est = h.params.get("estado");
    var estado = r.estados.indexOf(est) >= 0 ? est : "normal";
    document.querySelectorAll("[data-nav]").forEach(function (a) {
      if (a.dataset.nav === r.nav) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    sel.innerHTML = r.estados.map(function (s) { return '<option value="' + s + '"' + (s === estado ? " selected" : "") + ">" + ROT[s] + "</option>"; }).join("");
    document.title = r.titulo + " · Radar do negócio (protótipo)";
    r.render({ parts: h.parts, params: h.params, estado: estado });
    window.scrollTo(0, 0);
    if (primeira) primeira = false; else main.focus({ preventScroll: true });
  }
  sel.addEventListener("change", function () {
    var h = parseHash();
    if (sel.value === "normal") h.params.delete("estado"); else h.params.set("estado", sel.value);
    var qs = h.params.toString();
    location.hash = "#/" + (h.parts.length ? h.parts.join("/") : "radar") + (qs ? "?" + qs : "");
  });
  document.getElementById("demo-reset").addEventListener("click", function () {
    S = estadoInicial(); filtro = "todos"; salvar();
    if (location.hash === "#/radar") route(); else location.hash = "#/radar";
  });
  window.addEventListener("hashchange", route);
  route();
})();
