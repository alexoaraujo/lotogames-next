# LotoGames Next — Etapa 09
Protótipo local exclusivamente sintético. Não executar contra bancos históricos nem expor na internet. Não inclui jogos operacionais, apostas, pagamentos, autenticação real ou lógica financeira.

## Conteúdo
- `legacy-evidence/`: inventário ASP, 79 SWFs, 98 métodos IL, 66 entradas semânticas, contratos SOAP/COM e evidências anteriores.
- `src/LotoGames.Api`: ASP.NET Core .NET 10, Npgsql, persistência configurável e identidade/catálogo sintéticos.
- `apps/web`: React/TypeScript; módulo de contrato puro testado.
- `db/migrations`: 001 (baseline), 002 (chave de registro), 003 (fixtures). Instalação nova descartável apenas.
- `contracts/openapi.json`: 7 caminhos e 8 operações.
- `tests`: unitários/estáticos, regressão de contratos V8, testes TypeScript e integração HTTP.
- `docs/etapa09_aceite.md`: checklist, limitações e gates.
- `logs/`: saídas reais das tentativas de build e testes locais.

## Executar com ferramentas instaladas
Em um ambiente de desenvolvimento com .NET 10 SDK, Node 22, Docker Compose e acesso aos repositórios de pacotes:

```bash
# Use uma senha local de laboratório e um projeto Compose novo.
read -rs LOTO_LAB_DB_PASSWORD; export LOTO_LAB_DB_PASSWORD; echo
docker compose -p loto-etapa09 up -d postgres
# Os arquivos 001–003 são aplicados pelo container APENAS em volume novo.
docker compose -p loto-etapa09 logs postgres
export LOTO_LAB_DB="Host=127.0.0.1;Port=55432;Database=loto_audit;Username=loto_lab;Password=$LOTO_LAB_DB_PASSWORD"
dotnet build src/LotoGames.Api/LotoGames.Api.csproj
dotnet run --no-build --project src/LotoGames.Api --urls http://127.0.0.1:5080
```
Em outro terminal, execute `python -m unittest discover -s tests/integration -v`. Para frontend: `cd apps/web && npm install && npm run build && npm run dev`. Para modo fixture somente leitura, inicie a API com `LOTO_LAB_DB` ausente. O serviço deve responder no loopback, e o health indica `synthetic` ou `postgres-lab`.

## Validação local
```bash
python -m pip install jsonschema
python -m unittest discover -s tests -v
tsc apps/web/src/contracts.ts --target ES2022 --module commonjs --strict --outDir /tmp/loto-ts
LOTO_TS_OUTPUT=/tmp/loto-ts node --test tests/test_ts_contracts.cjs
```
O workflow CI usa PostgreSQL descartável e roda build .NET, migrações, sete testes HTTP, build React e testes TS. Não foi executado nesta sessão. Os testes de regressão locais não demonstram equivalência real com o legado.

## Verificar árvore original localmente
```bash
python tools/verify_legacy_tree.py /caminho/loto/lotogames
python tools/inspect_swf.py /caminho/loto/lotogames > swf_local.json
```
O repositório local deste pacote deriva do ZIP V8, não de checkout do GitHub original; o bundle Git separado inclui a branch `modernizacao/etapa-09`. Não houve push nem alterações no sistema original.
