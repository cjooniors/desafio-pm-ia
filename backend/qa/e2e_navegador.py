"""Homologação E2E no Edge headless (CDP). Imprime PASSOU/FALHOU por cenário e salva capturas."""
import asyncio, base64, json, sys

import httpx
import websockets

BASE = "http://localhost:8765/"
OUT = sys.argv[1]
RES = []


def reg(cid, ok, det=""):
    RES.append((cid, ok, det))
    print(("PASSOU " if ok else "FALHOU ") + cid + (" · " + det if det else ""), flush=True)


async def main():
    alvos = httpx.get("http://127.0.0.1:9333/json").json()
    ws_url = next(a["webSocketDebuggerUrl"] for a in alvos if a["type"] == "page")
    async with websockets.connect(ws_url, max_size=80_000_000) as ws:
        n = 0
        dialogs = []

        async def cdp(metodo, **params):
            nonlocal n
            n += 1
            meu = n
            await ws.send(json.dumps({"id": meu, "method": metodo, "params": params}))
            while True:
                m = json.loads(await ws.recv())
                if m.get("method") == "Page.javascriptDialogOpening":
                    dialogs.append(m["params"])
                    await ws.send(json.dumps({"id": 999999, "method": "Page.handleJavaScriptDialog", "params": {"accept": True}}))
                if m.get("id") == meu:
                    return m.get("result", m)

        async def js(expr):
            r = await cdp("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
            if r.get("exceptionDetails"):
                return {"__erro": r["exceptionDetails"].get("text")}
            return r["result"].get("value")

        async def esperar(expr, t=20):
            for _ in range(int(t / 0.25)):
                await asyncio.sleep(0.25)
                v = await js("!!(" + expr + ")")
                if v and not (isinstance(v, dict) and "__erro" in v):
                    return True
            return False

        async def ir(h, espera="document.querySelector('main') && document.querySelector('main').innerText.length>20"):
            await cdp("Page.navigate", url=BASE + h)
            return await esperar(espera)

        async def foto(nome):
            img = await cdp("Page.captureScreenshot", format="png", captureBeyondViewport=False)
            open(f"{OUT}/{nome}.png", "wb").write(base64.b64decode(img["data"]))

        async def viewport(w, h, mobile=False):
            await cdp("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=mobile)

        await cdp("Page.enable")
        await cdp("Runtime.enable")
        await viewport(1280, 900)
        await ir("#/radar")
        await js("fetch('/api/demo/reiniciar',{method:'POST'})")

        # E2E-01 venda completa pela interface: consulta -> alternativa -> revisão -> confirmar -> desfazer
        await ir("#/nova-venda?doc=00.000.110/0001-00&valor=3000&parcelas=6", "!!document.querySelector('#form-venda')")
        await js("document.querySelector('#form-venda').requestSubmit()")
        ok = await esperar("document.querySelector('#form-registrar')", 30)
        parar_visivel = await js("(function(){var b=document.querySelector('#parar');return !!b && b.offsetParent!==null})()")
        reg("E2E-01a resultado vermelho com alternativa", ok and "vermelho" in (await js("document.querySelector('#saida').innerText")).lower())
        reg("E2E-01b 'Parar consulta' some ao terminar", parar_visivel is False, f"visível={parar_visivel}")
        await js("document.querySelector('input[name=cond][value=alternativa]').click(); document.querySelector('#form-registrar').requestSubmit()")
        ok = await esperar("location.hash.startsWith('#/confirmar') && document.querySelector('#confirmar')", 15)
        reg("E2E-01c revisão antes de gravar", ok, await js("location.hash"))
        url_conf = await js("location.hash")
        await js("document.querySelector('#confirmar').click()")
        ok = await esperar("document.querySelector('#desfazer')", 15)
        reg("E2E-01d confirmação grava e oferece desfazer", ok)
        await js("document.querySelector('#desfazer').click()")
        ok = await esperar("document.body.innerText.includes('Registro desfeito')", 15)
        reg("E2E-01e desfazer", ok)
        # E2E-02 voltar para a URL de confirmação já usada não grava de novo
        await ir("#/radar")
        await ir(url_conf)
        await asyncio.sleep(1)
        txt = await js("document.querySelector('main').innerText")
        reg("E2E-02 URL de confirmação reaproveitada não regrava", "Não há venda para revisar" in txt and not await js("!!document.querySelector('#confirmar')"),
            txt[:80].replace("\n", " "))

        # E2E-03 XSS: nomes, assunto e pergunta com HTML ativo
        payload = '<img src=x onerror="window.__xss=1">'
        csv = "Nome;CNPJ;Valor\\n" + payload.replace('"', '\\"') + ";00.000.110/0001-00;100\\n<script>window.__xss=2</script>;00.000.104/0001-00;50\\n"
        await js(f"""(async()=>{{const fd=new FormData();fd.append('arquivo',new Blob(["{csv}"],{{type:'text/csv'}}),'x.csv');
          const p=await (await fetch('/api/importacoes',{{method:'POST',body:fd}})).json();
          const mapa={{}};p.mapeamento.forEach(m=>mapa[m.coluna]=m.campo);
          await fetch('/api/importacoes/'+p.importacao_id+'/confirmar',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{token_confirmacao:p.token_confirmacao,mapeamento:mapa}})}});
          await fetch('/api/emails/simulacoes',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{para:'a@b.exemplo',assunto:'{payload.replace('"', '&quot;')}',corpo:'x'}})}});}})()""")
        for h in ("#/radar", "#/cliente/i1", "#/cliente/i2"):
            await ir(h)
            await asyncio.sleep(1)
        await ir("#/cliente/i1")
        await js("document.querySelector('#ask-q').value='Por que o risco <img src=x onerror=window.__xss=3>?'; document.querySelector('#ask-form').requestSubmit()")
        await asyncio.sleep(1.5)
        await ir("#/radar")
        await asyncio.sleep(1)
        xss = await js("window.__xss || 0")
        imgs = await js("document.querySelectorAll('img[src=\"x\"]').length")
        reg("E2E-03 XSS por planilha, e-mail e pergunta não executa", xss == 0 and imgs == 0 and not dialogs, f"__xss={xss} img={imgs}")
        await js("fetch('/api/demo/reiniciar',{method:'POST'})")

        # E2E-04 importar a planilha de exemplo pela interface
        await ir("#/importar", "!!document.querySelector('#exemplo')")
        await js("document.querySelector('#exemplo').click()")
        ok = await esperar("document.querySelector('#confirmar')", 15)
        await js("document.querySelector('#confirmar').click()")
        ok = ok and await esperar("document.body.innerText.includes('Carteira importada')", 30)
        reg("E2E-04 importação pela interface com confirmação", ok)

        # E2E-05 pergunta fora do escopo na tela do cliente
        await js("fetch('/api/demo/reiniciar',{method:'POST'})")
        await ir("#/cliente/c1", "!!document.querySelector('#ask-form')")
        await js("document.querySelector('#ask-q').value='Qual o telefone do sócio?'; document.querySelector('#ask-form').requestSubmit()")
        ok = await esperar("document.querySelector('#ask-a') && document.querySelector('#ask-a').innerText.includes('fora')", 10)
        reg("E2E-05 pergunta sobre dado pessoal é barrada", ok)
        await js("document.querySelector('#ask-q').value='Devo vender para ele?'; document.querySelector('#ask-form').requestSubmit()")
        await asyncio.sleep(1.5)
        reg("E2E-05b pergunta legítima respondida (R-06)", not (await js("document.querySelector('#ask-a').innerText")).lower().count("fora"),
            (await js("document.querySelector('#ask-a').innerText"))[:70].replace("\n", " "))

        # E2E-06 falha de API pelo painel de demonstração: sem sinal
        await ir("#/nova-venda?doc=00.000.104/0001-00&valor=1000&parcelas=3", "!!document.querySelector('#form-venda')")
        await js("var s=document.querySelector('#demo-estado'); s.value=[...s.options].find(o=>o.value==='erro-api').value; s.dispatchEvent(new Event('change'))")
        await js("document.querySelector('#form-venda').requestSubmit()")
        await asyncio.sleep(4)
        t = await js("document.querySelector('#saida').innerText")
        reg("E2E-06 erro de API não mostra sinal", "não respondeu" in t.lower() and "sinal verde:" not in t.lower(), t[-90:].replace("\n", " "))
        await js("var s=document.querySelector('#demo-estado'); s.value='normal'; s.dispatchEvent(new Event('change'))")

        # E2E-07 celular (390 x 844): sem rolagem horizontal nas telas
        await viewport(390, 844, True)
        for h, nome in (("#/radar", "m-radar"), ("#/importar", "m-importar"), ("#/cliente/c1", "m-cliente")):
            await ir(h)
            await asyncio.sleep(1)
            larg = await js("[document.documentElement.scrollWidth, window.innerWidth]")
            reg(f"E2E-07 {h} cabe em 390 px", larg[0] <= larg[1], f"scrollWidth={larg[0]} viewport={larg[1]}")
            await foto(nome)
        await ir("#/nova-venda?doc=00.000.103/0001-00&valor=3000&parcelas=6", "!!document.querySelector('#form-venda')")
        await js("document.querySelector('#form-venda').requestSubmit()")
        await esperar("document.querySelector('#form-registrar')", 30)
        larg = await js("[document.documentElement.scrollWidth, window.innerWidth]")
        reg("E2E-07 #/nova-venda (resultado) cabe em 390 px", larg[0] <= larg[1], f"scrollWidth={larg[0]}")
        await js("document.querySelector('#h-res') && document.querySelector('#h-res').scrollIntoView()")
        await foto("m-sinal")
        # E2E-08 erros de JS no console durante a sessão
        erros = await js("window.__errosQA || []")
        print(json.dumps(RES, ensure_ascii=False))


asyncio.run(main())
