# Etapa 11 — checklist executivo e gates

| Nº | Atividade | Situação observada | Critério restante |
|---:|---|---|---|
| 1 | Runtime .NET/Node/PostgreSQL 18 | Node 22 verificado; Neon acessível, sem projeto dedicado | Selecionar organização; criar projeto/branch; SDK .NET |
| 2 | Pipeline real | Dois workflows preparados | Publicar em repositório autorizado e executar |
| 3 | Migrações e 20 HTTP | 001–004 preservadas; 005 e 24 testes HTTP preparados | Executar PostgreSQL e API |
| 4 | Lockfiles | npm offline falhou; NuGet indisponível | Restaurar, revisar, registrar lockfiles reais |
| 5 | OIDC e autorização | Adapter de resource server e filtro de sessão em código | Provedor, cliente PKCE, JWT e testes reais |
| 6 | Recuperação/perfil | Perfil de equipe preservado; fluxo de recuperação especificado | IdP, e-mail, logout e perfil de titular |
| 7 | Aprovação/publicação | Fluxo de publicação demonstrativa e revisão SQL/API | Compilar, executar e validar concorrência |
| 8 | Programação/sessões | Tabelas de consulta e detalhe React | Build UI, acessibilidade, paginação |
| 9 | Dashboard | Resumo agregado API e interface | Validar com dados e controle de acesso |
| 10 | OpenTelemetry | Instrumentação e exporter opcional no código | Coletor e spans/métricas reais |
| 11 | Mapa coluna a coluna | Matriz de 2.058 linhas revisada heurísticamente | Validar 135 regras explícitas e semântica restante |
| 12 | COM/SQL originais | Ausentes | Recuperar fontes autorizadas |
| 13 | ActionScript | 61 referências/17 loaders reconciliadas | Recuperação semântica dos eventos |
| 14 | Staging sintético | Gerador e fixture de três registros testados | Aplicar SQL em branch de laboratório |
| 15 | Testes | Python e TypeScript locais aprovados | 24 HTTP, assertions SQL, OIDC/OTLP e equivalência operacional |
| 16 | Homologação | Branch local, documentos e pipeline preparados | Revisão independente e gates |

## Decisões e requisitos

Preservar os 12 ADRs e 32 requisitos revisados na Etapa 10. Propostas adicionais: Neon como infraestrutura PostgreSQL sem troca do backend; publicação exclusivamente demonstrativa, IdP independente do banco até seleção/validação, autorização de sessão por grants e OpenTelemetry loopback opt-in. Não há decisão de ativar produção. Os 32 requisitos e os 12 ADRs não recebem aprovação automática a partir de testes estáticos. Revisão independente deve comparar contratos, executar migrações, revisar secrets/roles, executar testes HTTP, revisar lockfiles, validar isolamento e revisar requisitos regulatórios antes de qualquer avanço para dados reais. Nenhuma equivalência operacional com legado certificada.
