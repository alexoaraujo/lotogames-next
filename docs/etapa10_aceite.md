# Etapa 10 — revisão de requisitos, ADRs e critérios de aceite

Baseline 09: 24240062e8dc69df4eb65b2bcb4f65e7eb71d4e5. Escopo: laboratório local, contas de equipe sintéticas, nenhum usuário real, aposta, sorteio ativo, pagamento ou saque. P = código/proposta parcial (não certificado); B = bloqueado; D = documentação/diagnóstico; os gates de implantação permanecem fechados.

| Requisito | Status | Critério de aceite restante |
|---|---|---|
| RF-001 | P | cadastro fictício e login de equipe; contas reais/OIDC e testes de integração pendentes |
| RF-002 | P | próprio perfil de equipe com revisão; auditoria imutável e perfil de jogador pendentes |
| RF-003 | B | recuperação de conta real de uso único e expiração |
| RF-004 | P | catálogo e versões em rascunho; validar esquema, publicação e vigência |
| RF-005 | P | consulta de programação; filtros e paginação pendentes |
| RF-006 | P | resultados registrados; equivalência histórica com dados reais pendente |
| RF-007 | B | consultas por titular, autorização por recurso e origem das cartelas |
| RF-008 | B | regras de reserva e pré-reserva completas, sem operação real |
| RF-009 | P | consulta de sessão e eventos; transições e recuperação pendentes |
| RF-010 | P | consulta de jogadas; confirmação operacional bloqueada |
| RF-011 | D | catálogo de evidências de bônus e bola extra; unidade/cálculo não certificados |
| RF-012 | P | extratos observados e reconciliação por unidade; titularidade real e equivalência pendentes |
| RF-013 | B | consulta de transações e comprovantes homologados |
| RF-014 | B | consulta de saques por titular e política reconciliada |
| RF-015 | D | contratos de afiliados, eventos e comissões ainda sem serviço |
| RF-016 | P | criação de rascunho por administrador; aprovação e auditoria pendentes |
| RF-017 | D | mapa de 282 tabelas e campos selecionados; nenhuma carga autorizada |
| RF-018 | D | funções AVM1 inventariadas; comunicação em tempo real pendente |
| RF-019 | P | consultas diagnósticas; regras de exceção e profiling em dados recuperados |
| RF-020 | D | manifestos e logs versionados; exportação por API ainda pendente |
| RNF-001 | P | laboratório loopback e DB nomeado; validar isolamento de infraestrutura |
| RNF-002 | P | políticas admin/auditor e perfil próprio; testes reais e autorização por jogador pendentes |
| RNF-003 | P | separação de unidade e consulta decimal; enforcement e reconciliação real pendentes |
| RNF-004 | P | chave única e revision check; testes de concorrência preparados |
| RNF-005 | P | DDL 001–004; executar e validar constraints |
| RNF-006 | B | correlação, métricas, logs estruturados, proteção de dados |
| RNF-007 | P | exclusão explícita de credenciais e PII na proposta; política de retenção pendente |
| RNF-008 | B | backup/restore e RPO/RTO definidos e testados |
| RNF-009 | B | dimensionamento, paginação, p95 e carga |
| RNF-010 | P | formulários rotulados; revisão WCAG e testes de teclado pendentes |
| RNF-011 | P | testes locais e CI preparados; build e integração reais pendentes |
| RNF-012 | P | regressão de contratos e fixtures; não é equivalência operacional |

## Revisão dos 12 ADRs (todos seguem PROPOSTOS)
| ADR | Revisão | Evidência / próxima validação |
|---|---|---|
| ADR-001 | manter | monólito modular inicial; limites e carga a medir |
| ADR-002 | manter | SDK net10 escolhido; build e testes não certificados |
| ADR-003 | manter | PostgreSQL 18 e Npgsql; migrações não executadas |
| ADR-004 | manter | React + TypeScript; módulo puro validável; build completo bloqueado |
| ADR-005 | manter | REST/OpenAPI atualizado; bearer de laboratório; SSE pendente |
| ADR-006 | revisar | separar módulos e persistência; LabQueries ainda concentrada, divisão futura |
| ADR-007 | manter | UUID, id_map, chaves separadas; perfil de equipe separado de jogador |
| ADR-008 | manter | consulta decimal por unidade; sem postagem ou correção monetária |
| ADR-009 | manter | outbox sem publicador; nenhuma promessa de entrega de eventos |
| ADR-010 | manter | sem adaptadores COM/bancários operacionais |
| ADR-011 | manter | todos os objetos catalogados; staging e reconciliação real pendentes |
| ADR-012 | revisar | workflow com PostgreSQL descartável e segredos efêmeros; sem deploy automático |

## Gates obrigatórios antes de homologação
- G0: dados sintéticos e loopback. Nenhuma credencial real. Mantido.
- G1: regras de negócio documentadas e aprovadas, COM/procedures recuperados ou substituições explicitamente aprovadas. Aberto.
- G2: builds, lockfile revisado, 004 e demais migrações compiladas, 20 testes HTTP em banco descartável e replay de dados conhecidos. Aberto.
- G3: revisão de segurança, proteção de dados, OIDC ou provedor de identidade, autorização por recurso, testes independentes de concorrência e integridade. Aberto.
- G4: aprovação operacional, jurídica/regulatória e financeira independente. Aberto.
