# Etapa 09 — aceite técnico e bloqueios
Baseline original: d994f92119cf7caa7dd91dc8c374771aeb25dbd2, árvore e8df9f41fdbb6ee100b9ad41a6ca5f872c6028bf. Branch local independente, baseada no ZIP da Etapa 08; não publicada.

| Nº | Atividade | Resultado verificável | Próxima condição de aceite |
|---|---|---|---|
| 1 | SWF | 55 novas leituras estruturais e 1 alias; 79 caminhos/78 blobs | Decompilar AVM1 completo e validar comportamento visual |
| 2 | IL | 98 métodos em 5 bibliotecas; contagens, tabelas, chamadas e nomes de procedures | Cobrir outros métodos e versões; recuperar T-SQL original |
| 3 | COM | BoletoWeb e contratos ASP preservados; árvore sem OCX/TLB/OLB/VBP/CLS/BAS/IDL/EXE adicionais | Obter binários e fontes autorizados do instalador/servidor histórico |
| 4 | ASP aliases | 26/26; 241 referências estáticas únicas por contexto: 184 ausentes, 15 destinos diferentes, 42 iguais | Confirmar mapeamentos IIS e referências dinâmicas; não alterar legado |
| 5 | Semântica | 66 entradas, 20 novas; 2.058 colunas físicas preservadas no catálogo anterior | Interpretar códigos com registros e fontes; não declarar completo |
| 6 | .NET | Build tentado, SDK ausente | Restaurar Npgsql e compilar em CI |
| 7 | React/TS | Módulo puro compilado; build React tentado, dependências ausentes | npm install e build completo em CI; gerar lockfile revisado |
| 8 | PostgreSQL | 001 preservada, 002 e 003 preparadas; psql e Docker ausentes | Executar em banco novo e conferir constraints, fixtures e rollback |
| 9 | Persistência | ILabStore, FixtureStore e PostgresLabStore implementados | Compilar e executar consultas HTTP e transações |
| 10 | Identidade e catálogo | Cadastro fictício idempotente e consultas; UI de laboratório | Testes HTTP; autenticação, autorização, perfil e recuperação não implementados |
| 11 | Integração/concorrência | 7 casos HTTP preparados; testes locais executados | Executar pipeline com PostgreSQL real |
| 12 | Equivalência | Regressão de fixtures e contratos V8 executada; sem dados históricos reais | Recuperar registros do banco e corpos T-SQL/COM |
| 13 | ADRs/requisitos | 12 ADRs e 32 requisitos preservados; aceite atualizado | Aprovação do responsável e evidências dos gates |
| 14 | Branch | modernizacao/etapa-09 local; bundle Git portátil | Revisar e publicar explicitamente em repositório escolhido |

## Evidências novas
- A extração SWF foi feita em bytes recuperados pelo conector GitHub. Para CWS, comprimento e Adler-32 conferidos; FWS, comprimento conferido. Tags e ações diretas DoAction/DoInitAction, incluindo sprites; funções aninhadas, eventos de botões/clipes e decompilação de alto nível não são integralmente cobertos. O hash Git informado pelo conector foi reconciliado com a árvore. Os dados anteriores foram consolidados, não reexecutados para todos os 23 caminhos; contagens anteriores podem ter método diferente.
- `luiz/BANNER1.swf` possui exatamente o hash de `banner/BANNER_02_1.swf`. A identidade binária não implica identidade de contexto. O loader `maquina02/Maquina2.swf` aponta para `Maquina2_Jogada.swf`, que não existe na árvore; `Maquina2_Tubo.swf` difere em caixa do arquivo `Maquina2_tubo.swf`. São observações estáticas, não falhas comprovadas de IIS.
- IL: 27+27+26 BD de CrazyBingo/SuperBingo/variante antiga; 4 BingoNet; 14 VideoBingoOp = 98. Contagens de instruções e chamadas selecionadas; não equivalem a decompilação de todos os métodos nem aos corpos T-SQL. Não se reproduzem caminhos de validação especiais do legado.
- COM: não foi possível obter implementações ausentes no Git. Recuperar cópia autorizada do ZIP original, instalador e arquivos de registro de componentes do servidor histórico; inventariar ProgID/CLSID/IID, hash, versão e dependências antes de usar VM isolada. Não registrar DLLs desconhecidas na máquina de trabalho. Os contratos públicos do BoletoWeb não fornecem algoritmo completo.
- ASP: referências deduplicadas por arquivo, analisadas em `#include`, `src`, `href`, `action`, `background` e `Response.Redirect` literais. Comparação case-insensitive conforme contexto Windows legado; URLs dinâmicas, aliases IIS, diretórios virtuais e JavaScript arbitrário não verificados. 14 variantes SEGURO possuem alvos ausentes no caminho relativo calculado. Não presumir exploração ou comportamento em execução.

## Gates de implementação
G0: somente dados sintéticos. G1: regras históricas confirmadas ou explicitamente substituídas por decisões de produto. G2: migrações e reconciliações executadas, sem discrepâncias não explicadas. G3: autenticação/autorização, privacidade, testes, concorrência, conformidade aplicável e avaliação independente. G4: aprovação explícita. Nenhum módulo financeiro operacional nesta etapa.

A API local utiliza Npgsql 10.0.3 (versão fixa disponível no NuGet, não declarada como a última). O cadastro permite exclusivamente apelidos com prefixo DEMO-, não é sistema de autenticação e não deve ser exposto fora do laboratório. O banco `loto_audit` é descartável e não deve conter dados pessoais reais. As migrações são para uma instalação nova e não são idempotentes; não reexecutar 001–003 sobre banco já inicializado. Antes de produção: revisão de dependências, lockfiles, permissões mínimas, migrations runner, autenticação, autorização e demais gates.
