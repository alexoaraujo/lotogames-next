# LotoGames — Etapa 08 / laboratório de modernização

Baseline histórica: `d994f92119cf7caa7dd91dc8c374771aeb25dbd2`. Esta entrega é independente, não altera o GitHub nem os bancos. Somente fixtures sintéticas, API de leitura e modelo de importação observada. Não é um jogo operacional nem plataforma financeira.

## Entregas
- `legacy-evidence/inventario_asp.csv`: 238 caminhos, 212 examinados diretamente (acumulado) e 26 equivalentes por hash; 205 conteúdos distintos na árvore Git. Os 89 novos registros incluem hashes; os primeiros 67 caminhos históricos foram reconstruídos das evidências anteriores e não têm hashes individuais registrados neste arquivo.
- `legacy-evidence/flash_loaders_v5.json`: 11 novos loaders com hash Git validado e tags interpretadas; total acumulado 23/79, 56 pendentes. `tools/inspect_swf.py` pode ser usado sobre clone local para completar os restantes. Nenhum SWF executado.
- `docs/contratos_com_bd.md`: contratos COM observados e novas diferenças nas variantes .NET; implementações COM ausentes continuam bloqueadas.
- `legacy-evidence/dicionario_semantico.csv`: 46 entradas; `contratos_soap.csv`: 31 operações; `soap_openapi_mapping.csv`: correspondência preliminar.
- `db/migrations/001_initial.sql`: modelo PostgreSQL 18, 8 esquemas, 26 tabelas, view de reconciliação. Não executado. Somente instalação vazia de laboratório.
- `src/LotoGames.Api`: scaffold ASP.NET Core .NET 10 de seis consultas a fixture JSON; não conecta ao banco. `apps/web`: React/TypeScript, catálogo sintético. Nenhum endpoint de escrita/financeiro.
- `contracts/openapi.json`: OpenAPI 3.1.0 de seis GETs, validado contra exemplos JSON Schema e rotas do código; não passou por validador integral da especificação OpenAPI.
- `docs/plano_migracao.md`: fases de migração, critérios de aceite e conversões. `docs/arquitetura_adrs.md`, `requisitos.md` e `aceite.md`: revisão documental.
- `tests/test_lab.py`, `test_results.txt`, `validacao.json`: resultados reais de 23 testes Python locais. Não são testes SQL Server/PostgreSQL ou .NET, nem regressão histórica.

## Executar localmente (pré-requisitos não instalados neste ambiente)
Em ambiente de desenvolvimento com Python 3.13, .NET SDK 10, Node 22 e Docker:

```sh
python -m pip install jsonschema
python -m unittest discover -s tests -v
dotnet run --project src/LotoGames.Api --urls http://127.0.0.1:5080
# em outro terminal:
cd apps/web && npm install && npm run dev
```

O frontend utiliza o proxy local Vite. O banco é opcional para a API de fixtures; para experimentar o DDL, defina uma senha local forte em `LOTO_LAB_DB_PASSWORD` e execute `docker compose up -d postgres` em laboratório isolado. A migration é aplicada apenas na primeira inicialização de volume vazio. Não usar volume existente nem dados reais. O ambiente desta entrega não possuía Docker, PostgreSQL, SQL Server ou .NET SDK, nem acesso npm para instalar dependências. CI preparada, não executada. Fixar lockfiles e versões antes de homologar.

A auditoria Flash offline pode ser executada com `python tools/inspect_swf.py /caminho/clone/lotogames > flash_inventario.json`. A análise percorre tags e ações diretas AVM1 e sprites; não é um descompilador completo. O código registra erros por arquivo. Revisar dependências relativas dos ASP duplicados antes de migrar rotas.
