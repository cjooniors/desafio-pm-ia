/*
 * app.js · interface funcional do Radar do negócio (sem build, sem dependências).
 * Componentes visuais idênticos ao protótipo aprovado (docs/2-refinamento/prototipo/app.js); os dados vêm da API FastAPI.
 * Mapa para Next.js: ver docs/2-refinamento/02c-ux.md, seção 9 (cada função de componente vira components/*.tsx).
 */
(function () {
  "use strict";
  var main = document.getElementById("conteudo");
  var sel = document.getElementById("demo-estado");
  var DEMO = null;           // GET /api/demo
  var filtro = "todos";
  var primeira = true;
  var abortar = null;        // AbortController da consulta em andamento

  // ---------- utilidades ----------
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function brl(v) { return Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" }); }
  function digits(s) { return String(s || "").replace(/\D/g, ""); }
  function parseValor(s) {
    var t = String(s || "").replace(/[^\d,.]/g, "");
    if (t.indexOf(",") >= 0) t = t.replace(/\./g, "").replace(",", ".");
    else if (/^\d{1,3}(\.\d{3})+$/.test(t)) t = t.replace(/\./g, "");
    var n = parseFloat(t);
    return isFinite(n) ? n : 0;
  }
  // Máscara de moeda: os dígitos entram pela direita (centavos), como em maquininha. "300000" -> "3.000,00".
  var MAX_DIGITOS_VALOR = 11; // até 999.999.999,99
  function formatarCentavos(dg) {
    dg = digits(dg).replace(/^0+/, "").slice(0, MAX_DIGITOS_VALOR);
    if (!dg) return "";
    return (Number(dg) / 100).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function valorParaMascara(v) { return v > 0 ? formatarCentavos(String(Math.round(v * 100))) : ""; }
  function mascararMoeda(input) {
    function aplicar() {
      input.value = formatarCentavos(input.value);
      var fim = input.value.length;
      try { input.setSelectionRange(fim, fim); } catch (e) { /* alguns tipos de input não aceitam */ }
    }
    input.addEventListener("input", aplicar);
    input.addEventListener("focus", function () { setTimeout(aplicar, 0); });
    input.addEventListener("click", function () { var fim = input.value.length; try { input.setSelectionRange(fim, fim); } catch (e) { /* idem */ } });
    input.addEventListener("paste", function (ev) {
      var txt = (ev.clipboardData || window.clipboardData).getData("text");
      ev.preventDefault();
      input.value = valorParaMascara(parseValor(txt));
      aplicar();
    });
  }
  function dataBR(iso) { if (!iso) return "—"; var p = String(iso).slice(0, 10).split("-"); return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : iso; }
  function dataHoraBR(iso) {
    if (!iso) return "—";
    var d = new Date(iso);
    return isNaN(d) ? iso : d.toLocaleDateString("pt-BR") + " " + d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
  }
  function $(s) { return main.querySelector(s); }
  function on(s, ev, fn) { var el = $(s); if (el) el.addEventListener(ev, fn); }
  function simular() { return sel.value && sel.value !== "normal" ? sel.value : null; }

  async function api(metodo, caminho, corpo, extra) {
    var opts = Object.assign({ method: metodo, credentials: "same-origin", headers: {} }, extra || {});
    if (corpo instanceof FormData) opts.body = corpo;
    else if (corpo !== undefined) { opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(corpo); }
    var r;
    try { r = await fetch(caminho, opts); } catch (e) {
      if (e.name === "AbortError") throw e;
      return { ok: false, status: 0, data: { erro: { tipo: "rede", mensagem: "Sem conexão com o servidor. Nada foi gravado. Tente de novo." } } };
    }
    var data = null;
    try { data = await r.json(); } catch (e) { data = null; }
    if (!r.ok && !(data && data.erro)) data = { erro: { tipo: "interno", mensagem: "O servidor respondeu com erro (" + r.status + "). Nada foi gravado." } };
    return { ok: r.ok, status: r.status, data: data };
  }

  // ---------- componentes (=> components/*.tsx) ----------
  var SINAL = {
    verde: ["✓", "Sinal verde: pode vender a prazo"], amarelo: ["!", "Sinal amarelo: venda com cuidado"],
    vermelho: ["✕", "Sinal vermelho: prefira à vista"],
    estavel: ["✓", "Estável"], atencao: ["!", "Atenção"], risco: ["✕", "Risco"]
  };
  function signalBadge(k, lg) { // <SignalBadge kind size/>
    if (!SINAL[k]) return '<span class="signal-badge">Sem dados</span>';
    return '<span class="signal-badge signal-badge--' + k + (lg ? " signal-badge--lg" : "") + '"><span class="signal-badge__icon" aria-hidden="true">' +
      SINAL[k][0] + "</span>" + SINAL[k][1] + "</span>";
  }
  var FONTE = { publico: "Dado público", simulado: "Dado simulado", planilha: "Sua planilha", modelo: "Modelo de risco", ia: "Texto gerado por IA" };
  function sourceLabel(t) { // <SourceLabel type/>
    var cls = t === "publico" || t === "simulado" ? t : "planilha";
    return '<span class="source-label source-label--' + cls + '">' + (FONTE[t] || t) + "</span>";
  }
  function reasonList(ms) { // <ReasonList reasons/>
    if (!ms || !ms.length) return '<p class="muted">Nenhum motivo relevante: os fatores ficaram perto da média.</p>';
    return '<ul class="reason-list">' + ms.map(function (m) {
      return '<li><span class="reason-list__dir reason-list__dir--' + m.direcao + '">' +
        (m.direcao === "aumenta" ? "▲ Aumenta o risco" : "▼ Reduz o risco") + "</span><div>" + esc(m.texto) + " " + sourceLabel(m.origem) +
        '<div class="reason-list__bar" aria-hidden="true"><span style="width:' + Math.round(m.peso * 100) + '%"></span></div></div></li>';
    }).join("") + '</ul><p class="muted">Motivos calculados pelo modelo de risco, do mais forte para o mais fraco. A barra mostra o peso de cada um.</p>';
  }
  function explanation(ex) { // <AiExplanation/> ou texto automático
    if (!ex) return "";
    if (!ex.ok) return stateMessage("parcial", "A explicação em texto não ficou pronta", "O sinal foi calculado normalmente pelo modelo de risco. Os motivos abaixo vêm direto dele.");
    var tag = ex.gerado_por === "llm" ? "Explicação escrita por IA a partir dos motivos do modelo. Ela não muda o sinal."
      : "Resumo automático dos motivos (modelo de linguagem não configurado neste ambiente).";
    return '<div class="ai-explanation"><div class="ai-explanation__tag">' + tag + "</div><p>" + esc(ex.texto) + "</p></div>";
  }
  function sourceList(fs) { // <SourceList sources/>
    if (!fs || !fs.length) return '<p class="muted">Nenhuma fonte consultada.</p>';
    return '<ul class="source-list">' + fs.map(function (f) {
      return "<li><span><strong>" + esc(f.nome) + "</strong> " + sourceLabel(f.origem) + '</span><span class="muted">' +
        (f.ok ? (f.consultado_em ? "Consultado em " + esc(dataHoraBR(f.consultado_em)) + " · " : "") + esc(f.resumo)
          : "✕ Não respondeu nesta consulta. " + esc(f.resumo || "")) + "</span></li>";
    }).join("") + "</ul>";
  }
  var ICONE = { erro: "✕", parcial: "!", limite: "‖", "fora-escopo": "⊘", sucesso: "✓", vazio: "○" };
  function stateMessage(v, titulo, corpo, acoes) { // <StateMessage variant title actions>{corpo}</StateMessage>
    return '<div class="state-message state-message--' + v + '" role="' + (v === "erro" ? "alert" : "status") + '"><p class="state-message__title"><span aria-hidden="true">' +
      ICONE[v] + "</span>" + titulo + "</p><p>" + corpo + "</p>" + (acoes ? '<div class="btn-row">' + acoes + "</div>" : "") + "</div>";
  }
  function erroMessage(e, acoes) { // erro da API => StateMessage
    var er = (e && e.erro) || { tipo: "interno", mensagem: "Erro inesperado." };
    var map = { limite: ["limite", "Limite de uso atingido"], fora_do_escopo: ["fora-escopo", "Isso está fora do que o protótipo faz"],
      entrada_invalida: ["erro", "Confira os dados"], formato: ["erro", "Formato não suportado"], api_indisponivel: ["erro", "Uma fonte não respondeu"],
      confirmacao_invalida: ["erro", "Nada foi gravado"], nao_encontrado: ["fora-escopo", "Não encontrado"], rede: ["erro", "Sem conexão"] };
    var m = map[er.tipo] || ["erro", "Algo deu errado"];
    return stateMessage(m[0], m[1], esc(er.mensagem), acoes);
  }
  function kpiCard(label, valor, sub, risco) { // <KpiCard/>
    return '<div class="card kpi-card' + (risco ? " kpi-card--risk" : "") + '"><div class="kpi-card__label">' + label + '</div><div class="kpi-card__value">' +
      valor + '</div><div class="muted">' + sub + "</div></div>";
  }
  function activityLog(itens) { // <ActivityLog items/>
    if (!itens.length) return '<p class="muted">Nenhuma ação ainda.</p>';
    return '<ul class="activity-log">' + itens.slice(0, 8).map(function (h) {
      return '<li><span class="muted">' + esc(h.quando) + "</span><br>" + esc(h.texto) + " " +
        (h.tipo === "simulado" ? '<span class="source-label source-label--simulado">Simulação: nada foi enviado</span>'
          : '<span class="source-label source-label--planilha">Registrado na base do protótipo</span>') +
        (h.desfeito ? " <strong>(desfeito por você)</strong>" : "") + "</li>";
    }).join("") + "</ul>";
  }
  var STATUS = { running: ["…", "Em andamento"], ok: ["✓", "Concluído"], erro: ["✕", "Falhou"], pulado: ["–", "Não se aplica"], parado: ["■", "Parado por você"] };
  function agentTrace(steps, trabalhando) { // <AgentTrace steps/>
    var html = steps.map(function (s, i) {
      var k = s.status || "ok", st = STATUS[k] || STATUS.ok;
      var det = { tool: s.tool, fonte: s.fonte, status: k, duracao_ms: s.duracao_ms, args: s.args_resumo };
      var tecnico = "<details><summary>Detalhe técnico</summary><pre>" + esc(JSON.stringify(det, null, 2)) + "</pre></details>";
      return '<li class="agent-trace__step agent-trace__step--' + k + '"><span class="agent-trace__status" aria-hidden="true">' + (st[0] || i + 1) +
        "</span><div><strong>" + esc(s.titulo) + "</strong> " + sourceLabel(s.origem) + '<div class="muted">' + st[1] + " · " + esc(s.nota || s.porque || "") + "</div>" + tecnico + "</div></li>";
    }).join("");
    if (trabalhando) html += '<li class="agent-trace__step agent-trace__step--running"><span class="agent-trace__status" aria-hidden="true">…</span><div><strong>O agente está decidindo o próximo passo</strong><div class="muted">Em andamento</div></div></li>';
    return '<ol class="agent-trace">' + html + "</ol>";
  }
  function askAgentHtml() { // <AskAgent/>
    return '<section class="card ask-agent" aria-labelledby="h-ask"><h2 id="h-ask">Pergunte ao agente sobre este resultado</h2>' +
      '<div class="chips"><button type="button" class="chip" data-q="Por que este sinal?">Por que este sinal?</button>' +
      '<button type="button" class="chip" data-q="O que melhora o sinal deste cliente?">O que melhora o sinal?</button></div>' +
      '<form id="ask-form" class="field" novalidate><label for="ask-q">Sua pergunta</label><div class="ask-agent__row"><input id="ask-q" maxlength="200" autocomplete="off">' +
      '<button class="btn" type="submit">Perguntar</button></div><span class="field__hint">O agente só explica este resultado. Ele não muda o sinal nem consulta outras pessoas.</span></form>' +
      '<div class="ask-agent__answer" id="ask-a" aria-live="polite"></div></section>';
  }
  function bindAsk(contexto, id) {
    async function responder(q) {
      $("#ask-a").innerHTML = '<p class="muted">O agente está pensando…</p>';
      var r = await api("POST", "/api/agente/perguntas", { contexto: contexto, id: id, pergunta: q });
      var html = "<p><strong>Você:</strong> " + esc(q) + "</p>";
      if (!r.ok) html += erroMessage(r.data);
      else if (r.data.fora_do_escopo) html += stateMessage("fora-escopo", "Isso está fora do que eu posso fazer", "Só explico o sinal e os motivos deste resultado. Não busco dados de outras pessoas, não dou conselho jurídico e não mudo o sinal. Para outro comprador, use Nova venda a prazo.");
      else if (!r.data.resposta) html += stateMessage("parcial", "Não consegui responder agora", "O modelo de linguagem não respondeu. Os motivos acima continuam valendo.");
      else html += explanation({ ok: true, texto: r.data.resposta, gerado_por: r.data.gerado_por });
      $("#ask-a").innerHTML = html;
    }
    main.querySelectorAll("[data-q]").forEach(function (b) { b.addEventListener("click", function () { responder(b.dataset.q); }); });
    on("#ask-form", "submit", function (ev) { ev.preventDefault(); var q = $("#ask-q").value.trim(); if (q.length >= 2) responder(q); });
  }

  // ---------- Tela 1: Radar ----------
  async function renderRadar() {
    main.innerHTML = '<div class="page__head"><h1>Radar de clientes</h1></div><section class="card" role="status"><h2>Analisando sua carteira</h2><p>O agente está consultando as fontes de cada cliente.</p></section>';
    var r = await api("GET", "/api/carteira");
    if (!r.ok) { main.innerHTML = '<div class="page__head"><h1>Radar de clientes</h1></div>' + erroMessage(r.data, '<a class="btn" href="#/radar">Tentar de novo</a>'); return; }
    var d = r.data, cl = d.clientes;
    var hist = (await api("GET", "/api/historico")).data || { itens: [] };
    if (!cl.length) {
      main.innerHTML = '<div class="page__head"><h1>Radar de clientes</h1></div>' + stateMessage("vazio", "Sua carteira ainda está vazia",
        "Importe a planilha de clientes e contas a receber. O agente lê as colunas, você confere, e o Radar mostra quem está piorando antes do próximo pedido.",
        '<a class="btn btn--primary" href="#/importar">Importar planilha</a><a class="btn" href="#/nova-venda">Fazer uma consulta avulsa</a>');
      return;
    }
    function soma(f) { return cl.filter(function (x) { return x.faixa === f; }).reduce(function (a, x) { return a + x.valor_aberto; }, 0); }
    var alertas = d.alertas.map(function (a) {
      var m = a.motivo || {};
      return "<li>" + signalBadge(a.para) + ' <a href="#/cliente/' + a.cliente_id + '">' + esc(a.nome) + "</a> passou de " + SINAL[a.de][1] + " para " +
        SINAL[a.para][1] + " em " + dataBR(a.em) + ". " + esc(m.texto || "") + " " + (m.origem ? sourceLabel(m.origem) : "") + "</li>";
    }).join("") || '<li class="muted">Nenhum cliente piorou de faixa.</li>';
    var extra = d.alertas_omitidos ? '<p class="muted">Mais ' + d.alertas_omitidos + " mudança(s) ficaram para o resumo semanal. Mostramos no máximo 3 alertas por semana para não virar ruído.</p>" : "";
    function lista() {
      return cl.filter(function (x) { return filtro === "todos" || x.faixa === filtro; }).map(function (x) {
        var m = x.motivo_principal;
        return '<li><a class="risk-card risk-card--' + (x.faixa || "") + '" href="#/cliente/' + x.id + '"><span class="risk-card__top"><span class="risk-card__name">' + esc(x.nome) +
          "</span>" + signalBadge(x.faixa) + '</span><span class="risk-card__meta">' + esc(x.documento) + (x.ficticio ? " (fictício)" : "") + " · Em aberto: " + brl(x.valor_aberto) +
          " · Vence " + dataBR(x.proximo_vencimento) + '</span><span class="risk-card__meta">' + (x.pendente ? "Sem dados nesta atualização" : esc(m ? m.texto : "Sem motivo relevante")) + "</span></a></li>";
      }).join("");
    }
    var resumo = ["risco", "atencao", "estavel"].map(function (f) {
      return '<button type="button" data-filtro="' + f + '" aria-pressed="' + (filtro === f) + '"><span aria-hidden="true">' + SINAL[f][0] + "</span> " + SINAL[f][1] +
        "<strong>" + d.faixas[f] + '</strong><span class="muted">' + brl(soma(f)) + "</span></button>";
    }).join("");
    var aviso = d.pendentes ? stateMessage("parcial", d.pendentes + " cliente(s) sem dados nesta atualização", "Alguma fonte não respondeu. Eles aparecem como pendentes até a próxima atualização.") : "";
    main.innerHTML =
      '<div class="page__head"><h1>Radar de clientes</h1><p class="muted">' + esc(d.empresa) + " · " + cl.length + " clientes · atualizado em " + dataHoraBR(d.atualizado_em) + "</p></div>" +
      '<div class="stack">' + aviso + '<div id="msg-atualizar"></div>' +
      '<div class="grid grid--3">' + kpiCard("Total a receber", brl(d.totais.a_receber), cl.length + " clientes") +
        kpiCard("Valor em risco", brl(d.totais.em_risco), d.faixas.risco + " clientes na faixa risco", true) +
        kpiCard("Em atenção", brl(d.totais.em_atencao), d.faixas.atencao + " clientes para acompanhar") + "</div>" +
      '<div class="layout-main-aside"><div class="stack">' +
        '<section class="card" aria-labelledby="h-alertas"><h2 id="h-alertas">Alertas da semana</h2><ul class="alert-list">' + alertas + "</ul>" + extra + "</section>" +
        '<section class="card stack" aria-labelledby="h-clientes"><h2 id="h-clientes">Clientes</h2><div class="risk-summary" role="group" aria-label="Filtrar clientes por faixa">' + resumo + "</div>" +
          '<p><button type="button" class="btn btn--ghost" data-filtro="todos">Mostrar todos</button></p><ul class="risk-list" id="lista">' + lista() + "</ul></section>" +
      '</div><aside class="stack" aria-label="Agente e ações">' +
        '<section class="card"><h2>Ações</h2><div class="btn-row"><a class="btn btn--primary" href="#/nova-venda">Nova venda a prazo</a>' +
          '<button class="btn" type="button" id="atualizar">Atualizar carteira agora (' + d.atualizacoes.hoje + "/" + d.atualizacoes.max + ")</button>" +
          '<a class="btn" href="#/confirmar?acao=email">Enviar resumo por e-mail (simulação)</a></div></section>' +
        '<section class="card" aria-labelledby="h-agente"><h2 id="h-agente">O que o agente fez na última atualização</h2>' + agentTrace(d.trace) + "</section>" +
        '<section class="card"><h2>Histórico de ações</h2>' + activityLog(hist.itens || []) + "</section>" +
      "</aside></div></div>";
    main.querySelectorAll("[data-filtro]").forEach(function (b) {
      b.addEventListener("click", function () {
        filtro = filtro === b.dataset.filtro ? "todos" : b.dataset.filtro;
        $("#lista").innerHTML = lista();
        main.querySelectorAll(".risk-summary [data-filtro]").forEach(function (x) { x.setAttribute("aria-pressed", String(filtro === x.dataset.filtro)); });
      });
    });
    on("#atualizar", "click", async function () {
      var b = $("#atualizar"); b.disabled = true; b.textContent = "Atualizando…";
      var u = await api("POST", "/api/carteira/atualizar", { simular: simular() });
      if (!u.ok) { $("#msg-atualizar").innerHTML = erroMessage(u.data); b.disabled = false; b.textContent = "Atualizar carteira agora"; return; }
      renderRadar();
    });
  }

  // ---------- Tela 2: Importar ----------
  function renderImportar() {
    main.innerHTML = '<div class="page__head"><h1>Importar carteira</h1><p class="muted">Envie a planilha de clientes e contas a receber. O agente entende as colunas e você confere antes de importar.</p></div><div id="imp" class="stack"></div>';
    var box = $("#imp"), envio = null;
    function etapaUpload(msg) {
      box.innerHTML = (msg || "") + '<form class="card stack" id="form-up" novalidate><div class="field"><label for="arquivo">Planilha em CSV</label>' +
        '<input type="file" id="arquivo" accept=".csv,text/csv" aria-describedby="arq-hint arq-err"><span class="field__hint" id="arq-hint">Precisa ter o CNPJ ou CPF e o valor em aberto de cada cliente. Até ' +
        DEMO.max_linhas + ' linhas. No Excel: Arquivo &gt; Salvar como &gt; CSV. Use só dados fictícios ou públicos.</span>' +
        '<span class="field__error" id="arq-err"></span></div><div class="btn-row"><button class="btn btn--primary" type="submit">Enviar planilha</button>' +
        '<button class="btn" type="button" id="exemplo">Usar planilha de exemplo</button><a class="btn btn--ghost" href="/api/demo/planilha-exemplo">Baixar a planilha de exemplo</a></div>' +
        '<p class="muted">Importar substitui a carteira atual da sua sessão de demonstração. Numa versão real, os dados ficariam só na sua conta, com a finalidade (proteção ao crédito, LGPD) informada aqui.</p></form>';
      on("#form-up", "submit", function (ev) {
        ev.preventDefault();
        var f = $("#arquivo");
        if (!f.files.length) { $("#arq-err").textContent = "Escolha um arquivo ou use a planilha de exemplo."; f.setAttribute("aria-invalid", "true"); f.focus(); return; }
        var fd = new FormData(); fd.append("arquivo", f.files[0]); enviar(fd, f.files[0].name);
      });
      on("#exemplo", "click", function () { var fd = new FormData(); fd.append("exemplo", "true"); enviar(fd, DEMO.csv_exemplo); });
    }
    async function enviar(fd, nome) {
      envio = { fd: fd, nome: nome };
      if (simular()) fd.set("simular", simular());
      box.innerHTML = '<section class="card"><h2>O agente está lendo ' + esc(nome) + '</h2><div aria-live="polite">' + agentTrace([], true) + "</div></section>";
      var r = await api("POST", "/api/importacoes", fd);
      if (!r.ok) {
        var er = r.data.erro || {};
        if (er.tipo === "limite" && er.linhas) {
          box.innerHTML = stateMessage("limite", "Sua planilha tem " + er.linhas + " linhas", esc(er.mensagem) + " Divida o arquivo ou importe só as " + DEMO.max_linhas + " primeiras.",
            '<button class="btn btn--primary" type="button" id="primeiras">Importar as ' + DEMO.max_linhas + ' primeiras</button><button class="btn" type="button" id="outro">Escolher outro arquivo</button>');
          on("#primeiras", "click", function () { envio.fd.set("primeiras", "true"); enviar(envio.fd, envio.nome); });
          on("#outro", "click", function () { etapaUpload(); });
          return;
        }
        etapaUpload(erroMessage(r.data));
        return;
      }
      etapaRevisar(r.data);
    }
    function etapaRevisar(p) {
      var manual = !p.ok;
      var linhas = p.mapeamento.map(function (m, i) {
        var opts = '<option value="">Escolha…</option>' + p.campos.map(function (f) {
          return '<option value="' + f.id + '"' + (!manual && f.id === m.campo ? " selected" : "") + ">" + f.rotulo + "</option>";
        }).join("");
        var conf = manual ? "—" : { alta: "✓ Alta", media: "! Média", baixa: "! Baixa · confira" }[m.confianca] || "—";
        return "<tr" + (!manual && m.confianca === "baixa" ? ' class="needs-review"' : "") + "><td><strong>" + esc(m.coluna) + "</strong></td><td>" + esc(m.exemplo) +
          '</td><td><label class="sr-only" for="map-' + i + '">Campo para a coluna ' + esc(m.coluna) + '</label><select id="map-' + i + '" data-col="' + esc(m.coluna) + '">' + opts + "</select></td><td>" + conf + "</td></tr>";
      }).join("");
      var quem = p.gerado_por === "llm" ? "O agente (modelo de linguagem) sugeriu" : "Regras automáticas sugeriram (modelo de linguagem não configurado)";
      box.innerHTML = '<section class="card"><h2>O que o agente fez</h2>' + agentTrace(p.trace) + "</section>" +
        (manual ? stateMessage("erro", "Não consegui ler as colunas automaticamente", "O modelo de linguagem não respondeu como esperado. Escolha o campo de cada coluna abaixo; o resto do processo funciona normalmente.") : "") +
        '<section class="card stack"><h2>Confira como as colunas de ' + esc(p.arquivo) + " foram lidas</h2><p>" +
        (manual ? "Ligue cada coluna a um campo." : quem + " um campo para cada coluna. Confira principalmente as de confiança média ou baixa.") + " Nada é importado até você confirmar.</p>" +
        '<div class="table-wrap"><table class="mapping-table"><caption class="sr-only">Mapeamento das colunas da planilha</caption><thead><tr><th scope="col">Coluna da planilha</th><th scope="col">Exemplo</th><th scope="col">Vai para</th><th scope="col">Confiança</th></tr></thead><tbody>' +
        linhas + '</tbody></table></div><span class="field__error" id="map-err" role="alert"></span></section>' +
        '<section class="card confirm-dialog" aria-labelledby="h-conf"><h2 id="h-conf">Revise antes de importar</h2><dl><dt>O quê</dt><dd>Importar ' + p.linhas + " linhas de " + esc(p.arquivo) + "</dd>" +
        "<dt>Para onde</dt><dd>Sua carteira no Radar (base do protótipo). A carteira atual desta sessão é substituída.</dd><dt>Quando</dt><dd>Agora</dd><dt>Efeito</dt><dd>O agente consulta dados públicos e o provedor simulado de cada cliente e calcula o risco. Nenhum cliente é contatado. Você pode importar de novo depois.</dd></dl>" +
        '<div class="btn-row"><button class="btn btn--primary" type="button" id="confirmar">Confirmar e importar ' + p.linhas + ' clientes</button><button class="btn btn--ghost" type="button" id="cancelar">Cancelar</button></div></section>';
      on("#cancelar", "click", function () { etapaUpload(); });
      on("#confirmar", "click", async function () {
        var mapa = {}, vals = [];
        main.querySelectorAll("[data-col]").forEach(function (s) { mapa[s.dataset.col] = s.value; vals.push(s.value); });
        var usados = vals.filter(function (v) { return v && v !== "ignorar"; });
        var err = (usados.indexOf("documento") < 0 || usados.indexOf("valor_aberto") < 0) ? "Ligue pelo menos as colunas de CNPJ ou CPF e de valor em aberto."
          : usados.length !== new Set(usados).size ? "Cada campo só pode receber uma coluna."
          : vals.indexOf("") >= 0 ? "Escolha um campo para cada coluna (ou “Não importar esta coluna”)." : "";
        $("#map-err").textContent = err;
        if (err) return;
        var b = $("#confirmar"); b.disabled = true; b.textContent = "Importando e analisando…";
        var r = await api("POST", "/api/importacoes/" + p.importacao_id + "/confirmar", { token_confirmacao: p.token_confirmacao, mapeamento: mapa, simular: simular() });
        if (!r.ok) { $("#map-err").innerHTML = ""; box.insertAdjacentHTML("afterbegin", erroMessage(r.data)); b.disabled = false; b.textContent = "Tentar de novo"; return; }
        var d = r.data, irRadar = '<a class="btn btn--primary" href="#/radar">Ver o Radar</a>';
        box.innerHTML = '<section class="card"><h2>O que o agente fez</h2>' + agentTrace(d.trace) + "</section>" +
          (d.pendentes ? stateMessage("parcial", "Carteira importada, com " + d.pendentes + " cliente(s) pendente(s)", d.importados + " clientes gravados. Alguns ainda não têm dados porque uma fonte não respondeu; aparecem como pendentes até a próxima atualização.", irRadar)
            : stateMessage("sucesso", "Carteira importada", d.importados + " clientes analisados: " + d.faixas.risco + " em risco, " + d.faixas.atencao + " em atenção e " + d.faixas.estavel + " estáveis.", irRadar)) +
          (d.avisos.length ? '<section class="card"><h2>Linhas ignoradas</h2><ul>' + d.avisos.map(function (a) { return "<li>" + esc(a) + "</li>"; }).join("") + "</ul></section>" : "");
      });
    }
    etapaUpload();
  }

  // ---------- Tela 3: Cliente ----------
  async function renderCliente(c) {
    var voltar = '<a class="back-link" href="#/radar">← Voltar ao Radar</a>';
    main.innerHTML = voltar + '<p class="muted">Carregando cliente…</p>';
    var r = await api("GET", "/api/clientes/" + encodeURIComponent(c.parts[1] || ""));
    if (!r.ok) { main.innerHTML = voltar + "<h1>Cliente não encontrado</h1>" + erroMessage(r.data, '<a class="btn btn--primary" href="#/radar">Ver carteira</a>'); return; }
    var x = r.data;
    var head = '<div class="page__head"><h1>' + esc(x.nome) + '</h1><p class="muted">' + esc(x.documento) + (x.ficticio ? " (fictício)" : "") + "</p>" + signalBadge(x.faixa, true) +
      (x.faixa_anterior && x.faixa_anterior !== x.faixa ? "<p>Passou de " + SINAL[x.faixa_anterior][1] + " para " + SINAL[x.faixa][1] + " em " + dataBR(x.mudou_em) + ".</p>" : "") + "</div>";
    if (x.pendente) {
      main.innerHTML = voltar + head + stateMessage("erro", "Sem dados deste cliente na última atualização", "Uma fonte não respondeu. Atualize a carteira no Radar para tentar de novo.", '<a class="btn" href="#/radar">Ir ao Radar</a>');
      return;
    }
    main.innerHTML = voltar + head + '<div class="stack">' + (x.parcial ? stateMessage("parcial", "Resultado com fonte faltando", "Alguma fonte pública não respondeu. O risco foi calculado sem ela, então a confiança é menor.") : "") +
      '<div class="layout-main-aside"><div class="stack">' +
      '<section class="card stack"><h2>Por que este sinal</h2>' + explanation(x.explicacao) + reasonList(x.motivos) + "</section>" +
      '<section class="card"><h2>O que fazer agora</h2><p><strong>' + esc(x.acao_sugerida) + '</strong></p><p class="muted">Sugestão do agente. A decisão é sua.</p><div class="btn-row">' +
        '<a class="btn btn--primary" href="#/nova-venda?doc=' + encodeURIComponent(x.documento) + '">Simular nova venda para este cliente</a>' +
        '<a class="btn" href="#/confirmar?acao=email&cliente=' + encodeURIComponent(x.id) + '">Enviar lembrete por e-mail (simulação)</a></div></section>' +
      askAgentHtml() +
      '</div><aside class="stack" aria-label="Valores, fontes e agente">' +
        '<section class="card"><h2>Valores</h2><dl class="facts"><dt>Em aberto</dt><dd>' + brl(x.valor_aberto) + "</dd><dt>Próximo vencimento</dt><dd>" + dataBR(x.proximo_vencimento) +
        "</dd><dt>Limite atual</dt><dd>" + (x.limite_atual != null ? brl(x.limite_atual) : "—") + "</dd><dt>Limite sugerido</dt><dd>" + brl(x.limite_sugerido) +
        "</dd><dt>Chance estimada de atraso</dt><dd>" + Math.round((x.prob_atraso || 0) * 100) + ' em 100</dd></dl><p class="muted">Estimativas do modelo de risco (' + esc(x.modelo.risco) + "). Não é aprovação de crédito.</p></section>" +
        '<section class="card"><h2>Fontes consultadas</h2>' + sourceList(x.fontes) + "</section>" +
        '<section class="card"><h2>O que o agente fez</h2>' + agentTrace(x.trace) + "</section>" +
      "</aside></div></div>";
    bindAsk("cliente", x.id);
  }

  // ---------- Tela 4: Nova venda / Sinal Verde ----------
  function renderNovaVenda(c) {
    var p = c.params, parc = p.get("parcelas") || "1", opts = "";
    for (var n = 1; n <= 10; n++) opts += '<option value="' + n + '"' + (String(n) === parc ? " selected" : "") + ">" + n + (n === 1 ? " parcela" : " parcelas") + "</option>";
    var chips = DEMO.documentos_demo.map(function (d) { return '<button type="button" class="chip" data-doc="' + d.doc + '">' + d.doc + " · " + d.rotulo + "</button>"; }).join("");
    main.innerHTML = '<div class="page__head"><h1>Nova venda a prazo</h1><p class="muted">Sinal Verde: antes de vender a prazo, veja o sinal, o limite sugerido e as parcelas para este comprador.</p></div>' +
      '<div class="layout-main-aside"><div class="stack">' +
      '<form class="card stack" id="form-venda" novalidate>' +
        '<div class="field"><label for="doc">CPF ou CNPJ do comprador</label><input id="doc" inputmode="numeric" autocomplete="off" value="' + esc(p.get("doc") || "") + '" aria-describedby="doc-hint doc-err">' +
        '<span class="field__hint" id="doc-hint">Use um documento fictício da demonstração ou o CNPJ de qualquer empresa (o cadastro vem de fonte pública real). CPFs reais não são aceitos.</span><div class="chips">' + chips + '</div><span class="field__error" id="doc-err"></span></div>' +
        '<div class="field"><label for="valor">Valor da venda (R$)</label><input id="valor" inputmode="numeric" autocomplete="off" placeholder="0,00" value="' + esc(valorParaMascara(parseValor(p.get("valor")))) + '" aria-describedby="valor-hint valor-err"><span class="field__hint" id="valor-hint">Digite só os números: os centavos entram por último. Ex.: 300000 vira 3.000,00.</span><span class="field__error" id="valor-err"></span></div>' +
        '<div class="field"><label for="parcelas">Em quantas parcelas</label><select id="parcelas">' + opts + "</select></div>" +
        '<p class="muted" id="cota">Consultas usadas no mês: ' + DEMO.cota.usadas + " de " + DEMO.cota.total + ". O valor da venda é obrigatório para evitar consultas fora da finalidade.</p>" +
        '<div class="btn-row"><button class="btn btn--primary" type="submit">Ver sinal</button></div></form>' +
      '<div id="saida" class="stack"></div></div>' +
      '<aside class="stack"><section class="card"><h2>Como o agente decide</h2><p>Um modelo de risco estatístico calcula o sinal e o limite. ' +
      (DEMO.llm_ativo ? "A IA de linguagem (" + esc(DEMO.modelo.linguagem) + ") escolhe quais fontes consultar e explica os motivos em português simples, mas nunca muda o resultado."
        : "Neste ambiente o modelo de linguagem não está configurado: o agente segue um plano fixo e o texto é um resumo automático dos motivos.") + "</p>" +
      '<p class="muted">Score, negativação e protesto são dados simulados. Para CNPJ real fora da base de demonstração, o perfil de crédito simulado é neutro: não inventamos restrições para empresas reais.</p></section></aside></div>';
    main.querySelectorAll("[data-doc]").forEach(function (b) { b.addEventListener("click", function () { $("#doc").value = b.dataset.doc; $("#valor").focus(); }); });
    mascararMoeda($("#valor"));
    function setErr(id, msg) { $("#" + id + "-err").textContent = msg; $("#" + id).setAttribute("aria-invalid", msg ? "true" : "false"); }
    on("#form-venda", "submit", function (ev) {
      ev.preventDefault();
      var doc = $("#doc").value.trim(), dg = digits(doc), valor = parseValor($("#valor").value);
      var docOk = dg.length === 11 || dg.length === 14, valOk = valor > 0;
      setErr("doc", docOk ? "" : "Digite um CPF (11 números) ou um CNPJ (14 números).");
      setErr("valor", valOk ? "" : "Informe o valor da venda. Ex.: digite 300000 para R$ 3.000,00.");
      if (!docOk) { $("#doc").focus(); return; }
      if (!valOk) { $("#valor").focus(); return; }
      consultar({ documento: doc, valor: valor, parcelas: Number($("#parcelas").value) });
    });
  }
  async function consultar(q) {
    var out = $("#saida"), passos = [];
    if (abortar) abortar.abort();
    abortar = new AbortController();
    var meu = abortar;
    out.innerHTML = '<section class="card stack" aria-labelledby="h-trace"><h2 id="h-trace">O agente está consultando</h2><div id="trace" aria-live="polite">' + agentTrace([], true) +
      '</div><div class="btn-row"><button type="button" class="btn" id="parar">Parar consulta</button></div></section><div id="resultado" class="stack"></div>';
    on("#parar", "click", function () {
      meu.abort();
      $("#trace").innerHTML = agentTrace(passos.concat([{ titulo: "Consulta interrompida", origem: "modelo", status: "parado", nota: "Você parou o agente." }]));
      $("#parar").hidden = true;
      $("#resultado").innerHTML = stateMessage("parcial", "Você parou a consulta", "Nada foi registrado e esta consulta não contou no seu limite. Para tentar de novo, toque em Ver sinal.");
    });
    var resp;
    try {
      resp = await fetch("/api/sinais", { method: "POST", credentials: "same-origin", signal: meu.signal,
        headers: { "Content-Type": "application/json" }, body: JSON.stringify({ documento: q.documento, valor: q.valor, parcelas: q.parcelas, simular: simular() }) });
    } catch (e) {
      if (e.name !== "AbortError") { $("#parar").hidden = true; $("#resultado").innerHTML = erroMessage({ erro: { tipo: "rede", mensagem: "Sem conexão com o servidor." } }); }
      return;
    }
    if (!resp.ok) {
      var j = null; try { j = await resp.json(); } catch (e) { /* sem corpo */ }
      out.innerHTML = erroMessage(j || { erro: { tipo: "interno", mensagem: "Erro " + resp.status } });
      return;
    }
    var reader = resp.body.getReader(), dec = new TextDecoder(), buf = "";
    try {
      for (;;) {
        var r = await reader.read();
        if (r.done) break;
        buf += dec.decode(r.value, { stream: true });
        var blocos = buf.split("\n\n"); buf = blocos.pop();
        blocos.forEach(function (b) {
          var linha = b.split("\n").filter(function (l) { return l.indexOf("data: ") === 0; })[0];
          if (!linha) return;
          var ev = JSON.parse(linha.slice(6));
          if (ev.evento === "passo") { passos.push(ev); $("#trace").innerHTML = agentTrace(passos, true); }
          else if (ev.evento === "resultado") fim(ev);
          else if (ev.evento === "erro") fimErro(ev, q);
        });
      }
    } catch (e) { if (e.name !== "AbortError") throw e; }
    function terminar() { $("#parar").hidden = true; $("#h-trace").textContent = "O que o agente fez"; $("#trace").innerHTML = agentTrace(passos); }
    function fim(res) { terminar(); DEMO.cota = res.cota; renderResultado(q, res); }
    function fimErro(ev, q2) {
      terminar();
      $("#resultado").innerHTML = ev.erro.tipo === "api_indisponivel"
        ? stateMessage("erro", "Não deu para calcular o sinal agora", esc(ev.erro.mensagem) + " Tente de novo em alguns minutos ou decida sem o sinal.", '<button class="btn btn--primary" type="button" id="tentar">Tentar de novo</button>')
        : erroMessage(ev);
      on("#tentar", "click", function () { sel.value = "normal"; consultar(q2); });
    }
  }
  function renderResultado(q, s) {
    function choice(v, txt) { return '<label class="choice"><input type="radio" name="cond" value="' + v + '"><span>' + esc(txt) + "</span></label>"; }
    var alt = s.alternativa ? s.alternativa.descricao : null;
    var neutro = !s.ficticio && s.entrada.tipo === "CNPJ";
    $("#resultado").innerHTML =
      '<section class="card stack" aria-labelledby="h-res"><h2 id="h-res" tabindex="-1">Resultado para ' + esc(s.nome) + '</h2><p class="muted">' + s.entrada.tipo + " " + esc(s.entrada.documento) +
      (s.ficticio ? " (fictício)" : "") + " · consulta de " + dataHoraBR(s.consultado_em) + "</p>" +
      "<div>" + signalBadge(s.sinal, true) + "</div>" +
      (s.parcial ? stateMessage("parcial", "Resultado com fonte faltando", "Alguma fonte pública não respondeu. O sinal foi calculado sem ela, então a confiança é menor.") : "") +
      (neutro ? '<p class="muted">Empresa real: cadastro vindo de fonte pública. O crédito (score, negativação, protesto) é um perfil neutro simulado e não reflete esta empresa.</p>' : "") +
      '<dl class="facts"><dt>Limite sugerido</dt><dd>' + brl(s.limite_sugerido) + "</dd><dt>Parcelas no máximo</dt><dd>" + (s.parcelas_max || "Só à vista") +
      "</dd><dt>Chance estimada de atraso</dt><dd>" + Math.round(s.prob_atraso * 100) + " em 100</dd></dl>" +
      '<p class="muted">Estimativas do modelo de risco (' + esc(s.modelo.risco) + "). Não é aprovação de crédito.</p>" +
      stateMessage(s.dentro_do_sugerido ? "sucesso" : "parcial", "Sua proposta: " + esc(s.proposta.descricao), s.dentro_do_sugerido ? "Está dentro do sugerido." :
        (s.sinal === "vermelho" ? "O agente sugere não vender a prazo para este comprador." : "Está acima do sugerido.") + " Alternativa do agente: <strong>" + esc(alt) + "</strong>.") +
      "<h3>Por que</h3>" + explanation(s.explicacao) + reasonList(s.motivos) + "<h3>Fontes consultadas</h3>" + sourceList(s.fontes) + "</section>" +
      '<form class="card stack" id="form-registrar" novalidate><h2>Vai vender?</h2><p>A decisão é sua. Escolha a condição e revise antes de registrar.</p>' +
      '<fieldset class="field"><legend>Condição a registrar</legend>' + (alt ? choice("alternativa", "Alternativa do agente: " + alt) : "") +
      choice("original", "Minha proposta: " + s.proposta.descricao + (s.dentro_do_sugerido ? "" : " (acima do sugerido)")) + '<span class="field__error" id="cond-err" role="alert"></span></fieldset>' +
      '<div class="btn-row"><button class="btn btn--primary" type="submit">Revisar e registrar venda</button><button class="btn" type="button" id="nova">Nova consulta</button></div></form>' +
      askAgentHtml();
    $("#cota").textContent = "Consultas usadas no mês: " + s.cota.usadas + " de " + s.cota.total + ". O valor da venda é obrigatório para evitar consultas fora da finalidade.";
    $("#h-res").focus();
    on("#form-registrar", "submit", async function (ev) {
      ev.preventDefault();
      var r = main.querySelector('input[name="cond"]:checked');
      if (!r) { $("#cond-err").textContent = "Escolha uma condição para continuar."; return; }
      var rr = await api("POST", "/api/rascunhos", { tipo: "venda", consulta_id: s.consulta_id, condicao: r.value });
      if (!rr.ok) { $("#cond-err").textContent = (rr.data.erro || {}).mensagem || "Erro ao preparar a revisão."; return; }
      location.hash = "#/confirmar?acao=venda&rascunho=" + encodeURIComponent(rr.data.rascunho_id) +
        "&doc=" + encodeURIComponent(q.documento) + "&valor=" + encodeURIComponent(String(q.valor).replace(".", ",")) + "&parcelas=" + q.parcelas;
    });
    on("#nova", "click", function () { location.hash = "#/nova-venda?t=" + Date.now(); });
    bindAsk("consulta", s.consulta_id);
  }

  // ---------- Tela 5: Confirmar ----------
  function renderConfirmar(c) {
    var acao = c.params.get("acao");
    if (acao === "venda") return confirmarVenda(c.params);
    if (acao === "email") return confirmarEmail(c.params.get("cliente"));
    main.innerHTML = "<h1>Nada para confirmar</h1>" + stateMessage("vazio", "Não há nenhuma ação esperando sua confirmação", "Ações com efeito, como registrar uma venda, sempre passam por esta tela antes de acontecer.", '<a class="btn btn--primary" href="#/radar">Ir para o Radar</a>');
  }
  async function confirmarVenda(params) {
    var rid = params.get("rascunho");
    var semVenda = "<h1>Revise antes de registrar</h1>" + stateMessage("vazio", "Não há venda para revisar", "Faça uma consulta em Nova venda a prazo e escolha a condição. Depois você revisa aqui antes de registrar.", '<a class="btn btn--primary" href="#/nova-venda">Nova venda a prazo</a>');
    if (!rid) { main.innerHTML = semVenda; return; }
    var r = await api("GET", "/api/rascunhos/" + encodeURIComponent(rid));
    if (!r.ok) { main.innerHTML = semVenda; return; }
    var d = r.data, editar = "#/nova-venda?doc=" + encodeURIComponent(params.get("doc") || d.documento) + "&valor=" + encodeURIComponent(params.get("valor") || "") + "&parcelas=" + (params.get("parcelas") || 1);
    main.innerHTML = '<div class="page__head"><h1>Revise antes de registrar</h1><p class="muted">Nada acontece até você confirmar.</p></div>' +
      '<section class="card confirm-dialog" aria-labelledby="h-conf"><h2 id="h-conf">Registrar venda</h2><dl>' +
      "<dt>O quê</dt><dd>" + esc(d.resumo.o_que) + "</dd><dt>Para quem</dt><dd>" + esc(d.resumo.para_quem) + "</dd>" +
      "<dt>Quando</dt><dd>" + esc(d.resumo.quando) + "</dd><dt>Efeito</dt><dd>" + esc(d.resumo.efeito) + "</dd>" +
      "<dt>Sinal da consulta</dt><dd>" + signalBadge(d.sinal) + ' <span class="muted">' + dataHoraBR(d.consultado_em) + "</span></dd></dl>" +
      (d.acima_do_sugerido ? stateMessage("parcial", "Esta condição está acima do sugerido", "Você pode registrar assim mesmo. A decisão é sua.") : "") +
      '<div id="conf-msg"></div><div class="btn-row"><button class="btn btn--primary" type="button" id="confirmar">Confirmar registro</button>' +
      '<a class="btn" href="' + editar + '">Voltar e editar</a><button class="btn btn--ghost" type="button" id="cancelar">Cancelar</button></div></section>';
    on("#cancelar", "click", function () { location.hash = "#/radar"; });
    on("#confirmar", "click", async function () {
      var b = $("#confirmar"); b.disabled = true; b.textContent = "Registrando…";
      var v = await api("POST", "/api/vendas", { rascunho_id: rid, token_confirmacao: d.token_confirmacao });
      if (!v.ok) { $("#conf-msg").innerHTML = erroMessage(v.data, '<a class="btn" href="' + editar + '">Refazer a consulta</a>'); b.hidden = true; return; }
      main.innerHTML = "<h1>Venda registrada</h1>" + stateMessage("sucesso", "Pronto. A venda foi registrada.", esc(v.data.texto) + ". Registro feito só na base de demonstração do protótipo, em " + dataHoraBR(v.data.registrado_em) + ".",
        '<a class="btn btn--primary" href="#/radar">Ver no Radar</a><button class="btn" type="button" id="desfazer">Desfazer registro</button>');
      on("#desfazer", "click", async function () {
        var u = await api("DELETE", "/api/vendas/" + encodeURIComponent(v.data.venda_id));
        main.innerHTML = u.ok ? "<h1>Registro desfeito</h1>" + stateMessage("sucesso", "A venda saiu da sua carteira", "O histórico guarda que ela foi registrada e desfeita por você.", '<a class="btn btn--primary" href="#/radar">Ver o Radar</a>')
          : erroMessage(u.data, '<a class="btn" href="#/radar">Ver o Radar</a>');
      });
    });
  }
  async function confirmarEmail(id) {
    var voltar = id ? "#/cliente/" + encodeURIComponent(id) : "#/radar";
    main.innerHTML = '<a class="back-link" href="' + voltar + '">← Voltar</a><p class="muted">O agente está escrevendo o rascunho…</p>';
    var r = await api("POST", "/api/emails/rascunho", { cliente_id: id || null });
    if (!r.ok) { main.innerHTML = '<a class="back-link" href="' + voltar + '">← Voltar</a>' + erroMessage(r.data); return; }
    var e = r.data;
    main.innerHTML = '<a class="back-link" href="' + voltar + '">← Voltar</a><div class="page__head"><h1>Revise o e-mail</h1></div>' +
      '<section class="card confirm-dialog stack" aria-labelledby="h-conf">' +
      '<div class="simulation-label" role="note">Simulação: nada será enviado de verdade. Este protótipo não envia e-mails.</div>' +
      '<h2 id="h-conf">' + (id ? "Lembrete amigável ao cliente" : "Resumo semanal para você") + "</h2><dl>" +
      "<dt>O quê</dt><dd>Enviar 1 e-mail (simulação)</dd><dt>Para quem</dt><dd>" + esc(e.para) + " (endereço fictício)</dd><dt>Quando</dt><dd>Agora</dd>" +
      "<dt>Efeito</dt><dd>Nenhum: é uma simulação e o e-mail não sai do protótipo. Na versão real, ele só seria enviado depois desta mesma confirmação.</dd></dl>" +
      '<div class="field"><label for="assunto">Assunto</label><input id="assunto" maxlength="150" value="' + esc(e.assunto) + '"></div>' +
      '<div class="field"><label for="corpo">Texto do e-mail</label><textarea id="corpo" rows="10" maxlength="3000" aria-describedby="corpo-hint">' + esc(e.corpo) + "</textarea>" +
      '<span class="field__hint" id="corpo-hint">' + (e.gerado_por === "llm" ? "Rascunho escrito por IA." : "Rascunho automático (modelo de linguagem não configurado).") +
      " Você pode editar. " + (id ? "O texto não expõe a dívida a terceiros e não usa tom de ameaça." : "") + "</span></div>" +
      '<div id="conf-msg"></div><div class="btn-row"><button class="btn btn--primary" type="button" id="confirmar">Simular envio</button><a class="btn btn--ghost" href="' + voltar + '">Cancelar</a></div></section>';
    on("#confirmar", "click", async function () {
      var b = $("#confirmar"); b.disabled = true; b.textContent = "Simulando…";
      var s = await api("POST", "/api/emails/simulacoes", { para: e.para, assunto: $("#assunto").value.trim() || e.assunto, corpo: $("#corpo").value.trim() || e.corpo, simular: simular() });
      if (!s.ok) { $("#conf-msg").innerHTML = erroMessage(s.data); b.disabled = false; b.textContent = "Tentar de novo"; sel.value = "normal"; return; }
      main.innerHTML = "<h1>E-mail simulado</h1>" + '<div class="stack"><div class="simulation-label" role="status">Simulação: nada foi enviado de verdade.</div>' +
        "<p>O e-mail para " + esc(e.para) + " ficou registrado no histórico como simulação.</p>" +
        '<div class="btn-row"><a class="btn btn--primary" href="#/radar">Voltar ao Radar</a></div></div>';
    });
  }

  // ---------- roteador por hash ----------
  var FALHAS = { normal: "Nenhuma (funcionamento normal)", parcial: "Fontes públicas não respondem (resultado parcial)",
    "erro-api": "Provedor de crédito ou serviço não responde", "erro-modelo": "Modelo de linguagem falha" };
  var ROTAS = {
    radar: { titulo: "Radar de clientes", nav: "radar", render: renderRadar, falhas: ["normal", "parcial", "erro-api"] },
    importar: { titulo: "Importar carteira", nav: "importar", render: renderImportar, falhas: ["normal", "erro-modelo", "erro-api"] },
    cliente: { titulo: "Cliente", nav: "radar", render: renderCliente, falhas: ["normal"] },
    "nova-venda": { titulo: "Nova venda a prazo", nav: "nova-venda", render: renderNovaVenda, falhas: ["normal", "parcial", "erro-api", "erro-modelo"] },
    confirmar: { titulo: "Confirmar ação", nav: "", render: renderConfirmar, falhas: ["normal", "erro-api"] }
  };
  function parseHash() {
    var h = location.hash.replace(/^#/, "") || "/radar";
    var i = h.indexOf("?");
    var path = i >= 0 ? h.slice(0, i) : h;
    return { parts: path.split("/").filter(Boolean), params: new URLSearchParams(i >= 0 ? h.slice(i + 1) : "") };
  }
  function route() {
    if (abortar) { abortar.abort(); abortar = null; }
    var h = parseHash();
    var nome = ROTAS[h.parts[0]] ? h.parts[0] : "radar";
    var r = ROTAS[nome];
    document.querySelectorAll("[data-nav]").forEach(function (a) {
      if (a.dataset.nav === r.nav) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    var disponiveis = DEMO.demo_falhas ? r.falhas : ["normal"];
    sel.innerHTML = disponiveis.map(function (s) { return '<option value="' + s + '">' + FALHAS[s] + "</option>"; }).join("");
    document.title = r.titulo + " · Radar do negócio (protótipo)";
    r.render({ parts: h.parts, params: h.params });
    window.scrollTo(0, 0);
    if (primeira) primeira = false; else main.focus({ preventScroll: true });
  }
  document.getElementById("demo-reset").addEventListener("click", async function () {
    await api("POST", "/api/demo/reiniciar");
    DEMO = (await api("GET", "/api/demo")).data;
    filtro = "todos";
    if (location.hash === "#/radar") route(); else location.hash = "#/radar";
  });
  window.addEventListener("hashchange", route);

  (async function iniciar() {
    var r = await api("GET", "/api/demo");
    if (!r.ok) { main.innerHTML = stateMessage("erro", "Não consegui falar com o servidor", "Confira se o back-end está rodando e recarregue a página."); return; }
    DEMO = r.data;
    document.getElementById("status-ia").textContent = DEMO.llm_ativo ? " Modelo de linguagem: " + DEMO.modelo.linguagem + "." : " Modelo de linguagem não configurado: textos automáticos.";
    route();
  })();
})();
