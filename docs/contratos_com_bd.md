# COM e BD: evidências adicionais (Etapa 08)
Baseline d994f92119cf7caa7dd91dc8c374771aeb25dbd2. Leitura estática; sem registro ou execução de COM.

## COM
A árvore Git contém 14 DLLs: 12 gerenciadas e duas BoletoWeb nativas. Não contém OCX, TLB, OLB, VBP, CLS, BAS ou IDL. As duas bibliotecas BoletoWeb foram interpretadas na etapa 07. Os servidores COM Bingo/VideoBingo citados pelo ASP não foram identificados como implementações na árvore; não confundir serviços SOAP com servidores COM. A recuperação depende do instalador/backup original, exportação da biblioteca de tipos ou máquina histórica isolada. Contratos de chamada observados, tipos e semântica interna não certificados:

| ProgID | Membros observados | Referência |
|---|---|---|
| Bingo.Associado | Cd_Associado, Complemento, IP, IncluirAcao | divulgacao.asp:8–11 |
| Bingo.Cadastro | Cd_Jogador, DadosCadastro, Nome, Email, Apelido, Dt_Nasc, Efetivar, Atualizar | contato/default.asp:6–9,110,116; cadastro/_cadastro_home.asp; cadastro/cadastrar.asp; cadastro/alterar.asp |
| Bingo.Login / VideoBingo.Login | Creditos, AtualizaCreditos, Cd_Jogador, Apelido | global.asa; jogar/maquinaJogar.asp |
| VideoBingo.SessaoJogo | Cd_SessaoJogo, Cd_Maquina, Cd_Jogador, Creditos, RecuperaSessao, Inicializar, GeraValidacao, SaldoSessao, Finalizar, BonusPendentes, Situacao | maquinaCarregar.asp; maquinaEncerrar.asp; maquinaFinalizar.asp; jogar/maquinaJogar.asp |
| VideoBingo.Maquina | Cd_Maquina, Descricao, Vl_Acumulado, Vl_AcumuladoMin | includes/chamadas_home.asp:43–48; jogar/vbingo.asp |
| Bingo.Premiacao / VideoBingo.Premiacao | SaldoPremiacao | cadastro/minhaconta_princ.asp; saque*/sacarpremio_conf_princ.asp |
| VideoBingo.TransFinan | Cd_Jogador, Valor, Cd_CanalGerador, Gerar, Cd_Transacao, DadosTransacao | compravbgo/compra3_princ.asp; pagTransferencia_princ.asp |
| ConfSite.clsConfSite | ID_Site, Versao, NomeCampo | util/atuconfsite.asp |
| prjJavaJogo.JavaJogo | invocação WebClass, contrato interno desconhecido | jogarbgo/JavaJogo.ASP:13 |
| prjBoletoWeb.BoletoWeb | BarCodeItf, Modulo10 | typelib MSFT, ver contratos_com.json |
| SoftArtisans.SMTPMail, ADODB.*, MSWC.BrowserType, WebClassRuntime.WebClassManager | dependências externas | global.asa; rotinas/sendmail.inc; wrappers |

## Variantes BD: nova extração do heap #US
- bin/res/crazybingo.dll (9f386ae6f11ff52c95501bff7f49a08bbcfe4a5f): dez nomes sp_, sem sp_UltimaJogada. Literal de leitura TOP 1 de Jogo por sessão e ordem decrescente de cd_Jogo. A relação com o método chamador precisa de confirmação IL; a recuperação da sessão pendente nessa variante já foi observada como corpo reduzido.
- bin/new/VideoBingo.dll (2ef633761716269468e4bed332e15e4062cac4ff) e bin/res/VideoBingo.dll (39fcfa3722dc769e46c1ab16f1664087c022ce8a): seis nomes sp_, sem sp_VerPremiosObtidos. Ambas contêm consulta direta agrupada por cartela usando JogoCartela e MaquinaPadrao, comparação por máscara e maior prêmio por cartela. Isto comprova a existência de um caminho de consulta de configuração, não o algoritmo total de premiação ou pagamento. O nome e a assinatura do serviço não garantem equivalência entre versões.
- As versões principais continuam com 12 nomes históricos consolidados. Preservar versões separadas no replay. Não substituir as oito rotinas operacionais bloqueadas sem recuperar dados e regras faltantes.

## Regras adicionais
Os termos de regras.asp:122–124 e regras2.asp:99–101 restringem resgate de bônus promocionais. Evidência documental histórica, não demonstra execução, valores ou vigência legal. Modelo novo separa CREDIT, PROMO_CREDIT e BRL; não contém conversão automática ou pagamento.
