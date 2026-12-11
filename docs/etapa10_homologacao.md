# Homologação e publicação — laboratório

O pacote é uma extensão do Git local da Etapa 09. Não houve push. O workflow `.github/workflows/ci.yml` é preparado para branch `modernizacao/**`, pull request e execução manual; não publica aplicação nem conecta ao legado.

## Em ambiente autorizado com .NET 10, Node 22, PostgreSQL 18 e rede
1. Criar banco descartável `loto_audit` e usuário isolado. Não reutilizar banco de produção.
2. Aplicar em ordem 001–004 uma única vez, com `psql -v ON_ERROR_STOP=1 -f <arquivo>`; usar fresh DB para repetir.
3. `dotnet restore src/LotoGames.Api/LotoGames.Api.csproj` e `dotnet build src/LotoGames.Api/LotoGames.Api.csproj --no-restore`.
4. Definir `LOTO_LAB_DB`, `LOTO_LAB_ADMIN_PASSWORD` e `LOTO_LAB_AUDITOR_PASSWORD` (distintas, aleatórias, 24–256 caracteres) no ambiente, nunca em arquivos versionados. Sem senha definida a conta não existe. Login usa PasswordHasher do ASP.NET Core e token opaco de 256 bits, armazenado como digest, 15 min, revogação local. Reiniciar encerra sessões. Limite global 10 logins/min. HTTP somente loopback para laboratório. Não é autenticação de produção, não tem MFA/OIDC ou autorização de jogadores reais.
5. Iniciar API em `http://127.0.0.1:5080`. Executar `python -m unittest discover -s tests/integration -v` em outra sessão com as mesmas variáveis de senha. São 20 testes (7 anteriores adaptados + 13 novos).
6. Em `apps/web`, `npm install` para resolver e gerar lockfile autêntico, revisar alterações e licenças; depois `npm ci && npm run build`. Registrar lockfile no Git após revisão.
7. Executar `npm run dev` somente no localhost; o proxy Vite é para desenvolvimento. Token fica na memória do frontend, sem localStorage. Não expor proxy ou API em rede pública.
8. Conferir logs e artefatos CI. Para publicar, criar repositório remoto independente autorizado; adicionar remote e enviar `modernizacao/etapa-10`. Não sobrescrever main do legado. Fazer PR e revisão obrigatória. Nenhum deploy automático.

## Testes de equivalência
Comparar respostas de consulta e fixtures v08/v09 com os contratos v10; mudança intencional: autorização obrigatória. Antes de qualquer equivalência funcional: obter fonte SQL/COM e dados anonimizados aprovados, comparar snapshots com unidade explícita, estados e ordenação, registrar diferenças e exigir aceite. Não recalcular prêmio nem lançar créditos.

## Bloqueios locais
SDK .NET e PostgreSQL/Docker ausentes, cache npm incompleto e DNS externo indisponível. Não existe lockfile válido gerado. Não foram executadas migrações, API ou 20 testes HTTP. Logs de falha ficam em `logs/etapa10`. 
