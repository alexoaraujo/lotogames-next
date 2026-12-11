# Etapa 12 — integração Neon e separação dos ambientes de teste

## Evidências verificadas em 11/12/2026

Projeto `lotogames-next` (`late-sound-66925376`), organização `alexoaraujo`, plano Free confirmado após os testes. PostgreSQL 18.7. Banco `loto_audit`, branch `etapa-11` (`br-shiny-credit-b67vws0h`), endpoint direto `ep-morning-feather-b6tdnerz.c-2.sa-east-1.aws.neon.tech`. Branch `main` permanece sem os oito esquemas de domínio. Nenhum outro projeto alterado.

A Etapa 11 já instalou as migrações 001–005; os cinco hashes locais coincidem com o relatório daquela execução. Na Etapa 12 não se reaplicaram migrações. A consulta ao catálogo retornou 31 tabelas, uma view, 31 PK, 31 FK, 22 UNIQUE e 40 CHECK. O inventário `legacy-evidence/neon_etapa12_columns.txt` preserva os 32 objetos e a ordem de suas colunas, sem certificar igualdade de tipos, defaults e definições de todas as constraints. A execução das consultas foi feita pelo conector Neon, com valores sintéticos concretos no lugar dos parâmetros Npgsql; não houve execução do backend.

16 consultas de leitura/preflight foram executadas e revisadas. Seis verificações de gravação foram executadas em subtransação revertida, conforme `db/tests/etapa12_persistence_assertions.sql`. O registro de identidade temporário não permaneceu, a revisão do perfil do auditor continuou 1, e o total de lançamentos permaneceu 2. Os testes sequenciais não demonstram concorrência real nem autenticação HTTP. Não houve alteração persistente na branch.

## Correção do workflow

O script anterior `tools/neon_homologacao.sh` continua destinado exclusivamente à instalação nova. Ele rejeita banco não vazio. O workflow de homologação Neon agora usa `tools/neon_verify_existing.sh`, que valida o hostname exato, o banco, PostgreSQL 18, TLS verify-full e o inventário de objetos/colunas; em seguida, executa assertions SQL com rollback. Ele não reaplica as migrações. O parâmetro de confirmação é `verify-lotogames-etapa11`.

O mesmo workflow compila .NET, executa nove cenários HTTP de consulta na branch existente (login de laboratório em memória) e tenta compilar React. O workflow `ci.yml` usa PostgreSQL 18 descartável, aplica 001–005 e roda os 24 testes HTTP, inclusive gravação e concorrência, sem poluir a branch Neon. Ambos são apenas preparados, não publicados nem disparados. Em uma nova rodada de integração Neon com testes mutáveis, usar uma branch descartável dedicada e confirmação de destino própria, não alterar o banco de referência.

## Configuração dos secrets do runner

Environment GitHub Actions `neon-lotogames-lab`, com aprovação manual:

- `LOTO_NEON_DIRECT_HOST`: endpoint direto informado acima.
- `LOTO_NEON_MIGRATION_ROLE`: papel de homologação autorizado para as assertions com rollback.
- `LOTO_NEON_MIGRATION_PASSWORD`: credencial desse papel.
- `LOTO_NEON_LAB_DB`: string Npgsql com Host igual ao endpoint direto, Database=loto_audit, Username e Password de papel autorizado, SSL Mode=VerifyFull. Usar CA confiável.

O código agora valida `LOTO_LAB_DB_EXPECTED_HOST` e `SslMode.VerifyFull` quando configurado. Nenhum secret foi criado ou armazenado em código, pacote ou log. O conector SQL operou como `loto_audit_owner`. Separar o papel da aplicação (SELECT estritamente necessário e direitos de gravação sintética mínimos quando aplicável) do proprietário antes de homologar externamente. A autorização por recurso ainda deve ser validada pela API com credenciais reais de teste; os filtros SQL isoladamente não comprovam o fluxo de autenticação. Não habilitar OIDC de produção nem acesso público neste ambiente.

## Critérios de aceite

| Critério | Estado |
|---|---|
| 130 hashes da baseline Etapa 11 | Conferidos, sem divergências |
| Migrações 001–005 preservadas | 5 hashes conferidos |
| Banco instalado e consultas | 16 consultas executadas no Neon |
| Verificações transacionais novas | 6 aprovadas, rollback conferido |
| Testes locais | 81 Python, 17 TypeScript |
| Build C# / restore NuGet | Bloqueado: SDK indisponível |
| Build React / lockfile npm | Bloqueado: dependências ausentes |
| Testes HTTP | 9 smoke preparados para Neon, 24 completos para CI; nenhum executado |
| Publicação GitHub | Não realizada; destino remoto dedicado ainda não escolhido |
| OIDC e contas | Não provisionados |
| Legado COM/SQL e equivalência integral | Pendente |

Próximo gate: escolher repositório remoto dedicado (não alterar `alexoaraujo/loto`), importar a branch portátil, configurar secrets no environment protegido, executar primeiro CI descartável e em seguida homologação Neon de consulta. Revisar os logs e lockfiles reais antes de homologar.
