# Etapa 11 — identidade, autorização e observabilidade

## Identidade

O modo padrão preserva o laboratório da Etapa 10. O adaptador `OidcLab.cs` configura o resource server ASP.NET Core com JWT Bearer quando `LOTO_OIDC_AUTHORITY` é fornecida. Exige emissor HTTPS, issuer exato, audience da API, assinatura, expiração, tipo access token `at+jwt` ou `application/at+jwt` e mapeamento explícito de dois subjects distintos aos papéis fixos `admin` e `auditor`. Não concede papel por claim externo. Não aceita token de identidade como token de acesso. Configuração incompleta falha na inicialização; login local desabilitado no modo OIDC. Nenhum provedor OIDC foi provisionado. A escolha Neon para o banco não implica habilitar Neon Auth automaticamente. O provedor escolhido precisa demonstrar compatibilidade com essas exigências (inclusive algoritmo e formato de token) e aprovação das políticas de identidade. Os endpoints existentes de perfil continuam sendo de equipe sintética.

Variáveis, sem valores: `LOTO_OIDC_AUTHORITY`, `LOTO_OIDC_ISSUER`, `LOTO_OIDC_AUDIENCE`, `LOTO_OIDC_ADMIN_SUB`, `LOTO_OIDC_AUDITOR_SUB`. Não incluir token ou secret no frontend ou em Git. O cliente OIDC com Authorization Code + PKCE e logout no IdP ainda precisam ser configurados. O frontend existente usa login local; não constitui cliente OIDC completo.

## Recuperação de conta

Delegar ao provedor de identidade aprovado, incluindo verificação do contato, resposta uniforme, link de uso único com prazo limitado, revogação de sessões e registro sem segredo. MFA e recuperação real ainda não implementados nem verificados. A aplicação não envia e-mail, não armazena tokens de reset e não importa credenciais antigas. Perfil próprio com revisão preservado; perfis de jogadores reais pendentes.

## Autorização por recurso

A migration 005 cria `identity.lab_session_grant`; consultas PostgreSQL de sessões, jogadas e detalhe filtram por subject autorizado (administrador global de laboratório; auditor somente sessões concedidas). Há duas sessões sintéticas, uma sem grant de auditor, para teste negativo de recurso existente. O modo JSON contém somente fixtures públicas do laboratório. Não é isolamento multitenant completo; extratos e catálogo permanecem escopados ao papel de equipe, não ao titular real.

## Catálogo

`catalog.lab_review_transition` usa estado/revisão esperados, submissão por administrador, revisão por auditor distinto e publicação demonstrativa posterior por administrador. Auditoria na mesma transação. `catalog.config_version.status` permanece draft: nenhum mecanismo de ativação comercial, cálculo de prêmio ou jogo real é implementado. O SQL depende de identidade autenticada pela API; revogação de EXECUTE de PUBLIC não substitui segregação de papéis de banco.

## Telemetria

`LabTelemetry` adiciona ActivitySource e Meter OpenTelemetry; registra template de rota, método, status, quantidade de chamadas e duração. Exportação OTLP desabilitada por padrão; `LOTO_OTLP_ENDPOINT` aceita somente coletor loopback. Sem headers, credenciais, query string ou corpo. O coletor, os traces reais e a exportação ainda precisam de teste. Log de auditoria de negócio separado da telemetria técnica.
