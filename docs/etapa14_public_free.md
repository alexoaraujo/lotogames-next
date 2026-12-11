# Etapa 14 — adequação Public Free (candidata)

A execução histórica 48810369956 no SHA 21fdacd60d4ff16a5aa3e606248b3ae131cfee05 registrou 24 testes HTTP e concorrência, sete testes OIDC e seis cenários negativos aprovados, além dos builds C# e React. Não é certificação deste novo SHA.

Os lockfiles são os blobs originais do artefato 16535748653. A CI descartável exige execução manual, SHA exato e confirmação de orçamento; não utiliza secrets nem environment. A homologação Neon exige branch preview, environment Neon-Homologacao, aprovação administrativa e opt-in explícito LOTO_NEON_HOMOLOGATION_ENABLED=true. Não habilitar esse opt-in até conferir proteção de branch, revisão independente, bloqueio de bypass e secrets exclusivamente de environment. Nunca utilizar credenciais de proprietário nem disparar workflows de forks com secrets.

Esta alteração não certifica produção. Preservar a PR em Draft até aprovação da CI no SHA exato. Não reescrever o histórico. A revisão de confidencialidade por padrões não substitui a classificação manual do material legado.
