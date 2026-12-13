# Scripts de homologação do revisor

Não fazem parte do `pytest` (precisam de servidor e navegador). Ver `docs/3-desenvolvimento/03-revisao.md`.

- `carga_importacao.py` (R-08): `cd backend && uv run python qa/carga_importacao.py`. Sem rede; mede a confirmação de 200 CNPJs reais com a fonte pública simulada (0,5 s).
- `e2e_navegador.py`: com o servidor em `localhost:8765` e o Edge aberto com `--headless=new --remote-debugging-port=9333`, rode `cd backend && uv run python qa/e2e_navegador.py <pasta_das_capturas>`. Imprime PASSOU/FALHOU por cenário e salva capturas do celular.
