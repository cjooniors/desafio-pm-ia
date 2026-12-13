"""R-08: tempo da importação com 200 CNPJs reais (fonte pública simulada com 0,5 s de latência, sem rede)."""
import asyncio, time, sys
sys.path.insert(0, ".")
from fastapi.testclient import TestClient
from app import main
from app.providers import publico
from app.util import agora_iso

def cnpj(base12):
    def dv(n):
        pesos = [5,4,3,2,9,8,7,6,5,4,3,2] if len(n) == 12 else [6,5,4,3,2,9,8,7,6,5,4,3,2]
        s = sum(int(a)*b for a, b in zip(n, pesos)); r = s % 11
        return "0" if r < 2 else str(11 - r)
    d1 = dv(base12); return base12 + d1 + dv(base12 + d1)

chamadas = 0
async def cadastro(c):
    global chamadas; chamadas += 1
    await asyncio.sleep(0.5)
    return {"ok": True, "fonte": "BrasilAPI", "consultado_em": agora_iso(),
            "dados": {"razao_social": "X", "situacao": "ATIVA", "idade_anos": 10.0, "abertura": "2016-01-01"}}
async def sanc(c): return {"ok": False, "pulado": True, "erro": "sem chave"}
async def taxa(t): return {"ok": True, "serie": 21083, "taxa": 3.32, "referencia": "10/2026", "consultado_em": agora_iso()}
publico.cadastro_cnpj, publico.sancoes, publico.taxa_inadimplencia = cadastro, sanc, taxa

linhas = ["Nome;CNPJ;Valor"] + [f"Empresa {i};{cnpj(f'{11222333+i:08d}0001')};100" for i in range(200)]
with TestClient(main.app) as c:
    p = c.post("/api/importacoes", files={"arquivo": ("c.csv", ("\n".join(linhas)).encode(), "text/csv")}).json()
    mapa = {m["coluna"]: m["campo"] for m in p["mapeamento"]}
    t0 = time.perf_counter()
    r = c.post(f"/api/importacoes/{p['importacao_id']}/confirmar", json={"token_confirmacao": p["token_confirmacao"], "mapeamento": mapa})
    print("status", r.status_code, "importados", r.json().get("importados"), "chamadas", chamadas, f"tempo {time.perf_counter()-t0:.1f}s")
