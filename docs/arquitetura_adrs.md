# ADRs — proposta inicial de arquitetura

Status de todas as decisões: PROPOSTA, não aprovada. Contexto: legado ASP clássico, COM, SOAP, AMF, Flash e SQL Server. Não há necessidade de preservar essas tecnologias no novo runtime; preservar contratos e evidências em arquivo separado. Escopo inicial somente protótipo sintético e consultas de auditoria.

| ADR | Decisão proposta | Motivo | Alternativa / condição de revisão |
|---|---|---|---|
| 001 | Monólito modular com interfaces entre domínios | transações locais e menor complexidade operacional | microserviços apenas com necessidade medida de isolamento/escala |
| 002 | C# e ASP.NET Core .NET 10 LTS | plataforma mantida, tipagem e proximidade com contratos .NET recuperados | NestJS/TypeScript se equipe e requisitos favorecerem stack única |
| 003 | PostgreSQL 18, versões de patch mantidas | integridade relacional e precisão decimal; separar SQL Server histórico | SQL Server moderno se compatibilidade ou operação justificar custo |
| 004 | React + TypeScript, HTML/CSS/SVG/Canvas quando necessários | substituição de Flash sem plugin | framework full-stack se requisitos de renderização pública justificarem |
| 005 | REST/OpenAPI para comandos e consultas; SSE/SignalR para eventos | contratos explícitos e desacoplamento do protocolo AMF | WebSocket quando bidirecionalidade demonstrada |
| 006 | Camadas domínio, aplicação, infraestrutura e apresentação | isolar regras de negócio de frameworks | estrutura mais simples para módulos de consulta |
| 007 | Identidades técnicas UUID e identificadores históricos mapeados | evitar colisão entre origens | chave numérica gerada no banco quando requisitos medidos justificarem |
| 008 | Ledger separado por unidade e correções por reversão | rastreabilidade e reconciliação | manter histórico somente leitura até aprovação contábil |
| 009 | Transações locais e outbox transacional | publicar eventos após commit sem perder causalidade | broker dedicado quando houver escala e SLO aprovados |
| 010 | Adaptadores externos por contrato | independência de COM, bancos e fornecedores | sem adaptador real até homologação e requisitos aprovados |
| 011 | Migração em lotes, staging e quarentena | distinguir dados inválidos de dados aprovados | migração incremental após profiling e regras de reconciliação |
| 012 | Infraestrutura containerizada e CI; observabilidade OpenTelemetry | reprodutibilidade e diagnóstico | provedor/cloud definidos após orçamento e requisitos |

## Referências de versões

Consultadas em 11/12/2026: .NET 10 LTS com suporte até 14/11/2028 (https://dotnet.microsoft.com/en-us/platform/support/policy); PostgreSQL 18 com suporte até 14/11/2030 (https://www.postgresql.org/support/versioning/). .NET 11 e PostgreSQL 19 não são escolhidos automaticamente por serem mais recentes. Verificar compatibilidade de dependências e atualizar patches antes de fixar lockfiles. Sem benchmark, avaliação de equipe, custos ou infraestrutura; decisões propostas.

## Estrutura de repositório proposta (não gerada como aplicação)

```text
lotogames-next/
  apps/web/
  apps/admin/
  src/LotoGames.Api/
  src/LotoGames.Worker/
  src/Modules/{Identity,Catalog,Sessions,Games,Accounting,Payments,Affiliates,Migration}/
  src/BuildingBlocks/
  contracts/openapi/
  db/migrations/
  tests/{Unit,Integration,Contract,Equivalence,Concurrency,E2E}/
  infra/{containers,ci,observability}/
  docs/{adr,requirements,model,runbooks}/
  legacy-evidence/  # manifestos e referências, não DLLs em runtime
```

Dependências: UI -> API -> Application -> Domain; Infrastructure implementa interfaces da Application. Módulos não acessam tabelas de outros módulos diretamente fora de integrações e consultas de leitura aprovadas. SQL Server histórico permanece isolado; replay somente leitura em clone. Nenhum pacote instalado ou projeto inicializado nesta etapa.

## Revisão Etapa 08 (consistência documental, não aprovação)
ADRs 001–012 permanecem propostos. 001–007 e 011 são coerentes com o scaffold de leitura e o DDL inicial. 008: contas separadas por unidade, diário observado e view de divergências; postagem de partidas dobradas, proteção de imutabilidade e enforcement de fechamento ainda não implementados. 009: apenas tabela outbox, sem publicador. 010: somente contrato estático, sem adaptador COM/bancário. 012: compose e workflow preparados, execução CI e observabilidade ainda pendentes. API usa fixture JSON, não banco. Não há teste de carga, avaliação de equipe, benchmark ou homologação. Dependências frontend ainda sem lockfile e resolução de versões. O scaffold não é arquitetura produtiva aprovada.

## Revisão Etapa 09
ADR 003/006: camada de acesso direto Npgsql, isolada por ILabStore; escolha de laboratório, não ORM definitivo. ADR 007: UUIDs e chave de registro de demonstração única. ADR 005: sete caminhos, oito operações (GET de consultas + POST sintético), atualização OpenAPI. ADR 008/009: sem lançamento financeiro ou outbox operacional. ADR 012: CI com banco descartável e testes HTTP preparada; execução CI ainda não comprovada. Os 12 ADRs continuam propostos. Ver critérios em `etapa09_aceite.md`.

## Revisão Etapa 10
Os 12 ADRs permanecem propostas. Ver matriz em `etapa10_aceite.md`. A autenticação opaca local é uma implementação transitória de laboratório, não a escolha definitiva de identidade de produção; OIDC/MFA e autorização por titular permanecem critérios de gate. LabQueries é uma camada inicial de consultas, não a decomposição final. O pipeline não realiza deploy automático.
