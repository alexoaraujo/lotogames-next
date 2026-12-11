# Requisitos do novo LotoGames — minuta de projeto

Baseline: d994f92119cf7caa7dd91dc8c374771aeb25dbd2. Classificação: E = evidência histórica; P = proposta moderna; B = regra de negócio bloqueada. As propostas não são certificação do legado. Escopo inicial: protótipo sem dinheiro real, usando dados sintéticos; produção condicionada à aprovação das regras e requisitos regulatórios aplicáveis.

| ID | Requisito | Origem | Aceite |
|---|---|---|---|
| RF-001 | Cadastro e autenticação de jogador | E: Bingo.Cadastro, Bingo.Login | criação e acesso com identidade isolada; não reutilizar senhas antigas |
| RF-002 | Consultar e atualizar perfil | E: cadastro/alterar.asp | autorização por titular e trilha de alterações |
| RF-003 | Recuperação de conta | E: senha_esqueceu.asp, senha_lembrete.asp; P: token moderno | token de uso único com expiração; nunca revelar senha |
| RF-004 | Catálogo de jogos e máquinas | E: VideoBingo.Maquina, Maquina | exibir versão de configuração e disponibilidade |
| RF-005 | Consulta de programação | E: programacao/programacao_main.asp | filtrar datas e devolver estado da programação |
| RF-006 | Consulta de rodadas e resultados | E: BingoNetOp.cs:35,53 | resultado versionado e rastreável |
| RF-007 | Consulta de cartelas | E: GetCartela, AbreSerie, FechaCartela | acesso apenas ao contexto autorizado; dados sintéticos no protótipo |
| RF-008 | Pré-reserva e reserva de cartelas | E: JogarCartela_princ.asp:42–45; B: regras completas | estados e critérios aprovados antes de habilitar operação |
| RF-009 | Abrir, recuperar e encerrar sessão | E: VideoBingo.SessaoJogo | transições explícitas, titularidade e recuperação de interrupções |
| RF-010 | Consultar resultado registrado e confirmar leitura | E: EfetivarJogada, ConfirmarJogada | contrato novo separa consulta, confirmação e gravação; nenhuma aposta real na fase inicial |
| RF-011 | Histórico de bônus e bolas extras | E: clsJogada, JogoBolaExtra, MaquinaBolaExtra; B: cálculo | demonstrar histórico sem recalcular premiações ausentes |
| RF-012 | Consultar extratos e saldos | E: ContaCorrente, ContaCorrenteSaldo, ContaPremiacao | reconciliar valores por titular, conta e unidade |
| RF-013 | Consultar transações e comprovantes | E: TransFinan, BoletoWeb | referência externa e status explícitos; sem integração financeira ativa no protótipo |
| RF-014 | Consultar registros de saque | E: ContaPremiacaoSaque; B: política | acesso por titular e status reconciliado |
| RF-015 | Histórico de afiliados | E: Associado_LogAcao, Associado_Comissao | eventos e comissões registrados sem inventar códigos ou taxas |
| RF-016 | Administração do catálogo | P: controle de configuração | autorização por função, vigência, aprovação e auditoria |
| RF-017 | Importação de dados históricos | P: rastreabilidade | lote, origem, hash, mapeamento, exceções e reprocessamento idempotente |
| RF-018 | Comunicação de eventos de interface | E: gateway AMF, Flash; P: API | atualização de tela com recuperação por consulta ao servidor |
| RF-019 | Diagnóstico de inconsistências | E: LOG_Inconsistencia, ChamadaInsereJogo; P: relatório | identificação de registros divergentes sem correção automática |
| RF-020 | Exportação de evidências de auditoria | P | artefatos versionados, minimização de dados pessoais e registro da origem |

## Requisitos não funcionais propostos

| ID | Requisito | Aceite inicial |
|---|---|---|
| RNF-001 | Isolamento de ambientes | produção, testes, replay e legado sem credenciais compartilhadas |
| RNF-002 | Autorização por recurso | testes de titularidade e papéis para todas as rotas privadas |
| RNF-003 | Consistência contábil | unidades explícitas, reversões rastreáveis; nenhuma divergência inexplicada nos testes de reconciliação |
| RNF-004 | Idempotência | repetir solicitação não duplica efeito; teste concorrente |
| RNF-005 | Integridade relacional | PK, FK e constraints novas após mapear ambiguidades históricas |
| RNF-006 | Observabilidade | correlation ID, métricas, logs estruturados sem dados sensíveis |
| RNF-007 | Privacidade | minimização, segregação de dados, retenção aprovada e trilha de acesso |
| RNF-008 | Continuidade operacional | recuperação de backup testada; RPO e RTO ainda a definir |
| RNF-009 | Desempenho | medir p95 e carga concorrente; metas serão definidas após dimensionamento |
| RNF-010 | Acessibilidade | WCAG 2.2 AA como meta proposta, testar teclado e leitores de tela |
| RNF-011 | Qualidade e implantação | testes unitários, integração, contratos, E2E, CI e rollback |
| RNF-012 | Equivalência | comparar casos históricos quando houver fonte confiável; divergências aprovadas e documentadas |

## Gates

G0: somente dados sintéticos. G1: regras e contratos completos ou decisões de produto explícitas. G2: migração e reconciliacao verificadas. G3: testes de segurança, concorrência, conformidade e avaliação independente. G4: aprovação de implantação; nenhuma ativação de operação monetária antes dos gates aplicáveis.

## Revisão Etapa 09
RF-001 parcialmente implementado: registro sintético idempotente, sem login real. RF-004 parcialmente implementado: catálogo persistido somente leitura. RF-006, RF-010 e RF-012: consultas a registros sintéticos (não operações). RF-017/RF-019/RF-020: ferramentas e evidências de auditoria. RNF-004: constraint e transação implementadas para cadastro; concorrência HTTP preparada, não executada. RNF-005: DDL preparado, não aplicado. RNF-011/RNF-012: regressões locais de contratos e fixtures executadas, integração e equivalência real pendentes. Demais requisitos mantidos sem aceite funcional. Critérios detalhados em `etapa09_aceite.md`.

## Revisão Etapa 10
Ver `etapa10_aceite.md`: revisão individual de RF-001–020 e RNF-001–012. Login de equipe, perfil próprio com revisão, catálogo de rascunhos e consultas de laboratório foram codificados; integração real e autenticação/autorização de jogadores seguem pendentes. O aceite não é automático.
