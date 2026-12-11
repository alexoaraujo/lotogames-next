from pathlib import Path
import csv, json
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/"legacy-evidence/previous"
prior='''controle/logar.asp
senha_lembreteemail.asp
maquinaValidar.asp
maquinaEncerrar.asp
jogarbgo/Pag_Reserva.asp
jogarbgo/JogarCartelaEfetiva.asp
saquebgo/sacarpremio_efetivar_princ.asp
saquevbgo/sacarpremio_efetivar_princ.asp
includes/objLogin.asp
includes/objLogin_v2.asp
default.asp
cadastro/cadastrar.asp
cadastro/alterar.asp
cadastro/def_altera_princ.asp
cadastro/minhaconta_princ.asp
comprabgo/compra2_princ.asp
compravbgo/compra2_princ.asp
comprabgo/compra3_princ.asp
compravbgo/compra3_princ.asp
jogarbgo/JogarCartela.asp
jogarbgo/Pag_PreReserva.asp
jogarbgo/Pag_Qt.asp
jogarbgo/jogo_hp.asp
jogarbgo/Jogo_Ganhador.asp
jogarbgo/Jogo_Resumo.asp
jogar/maquinaJogar.asp
maquinaCarregar.asp
comprabgo/pagBoletoNossaCx_princ.asp
comprabgo/pagTransfItau_princ.asp
comprabgo/pagTransferencia_princ.asp
compravbgo/pagBoletoNossaCx_princ.asp
compravbgo/pagTransfItau_princ.asp
compravbgo/pagTransferencia_princ.asp
saquebgo/sacarpremio_conf_princ.asp
saquevbgo/sacarpremio_conf_princ.asp
maquinaFinalizar.asp
maquinaCarregarMETA.asp
maquina01/default.asp
maquina02/default.asp
maquina03/default.asp
maquina01/principal.asp
maquina02/principal.asp
maquina03/principal.asp
extratobgo/principal.asp
extratovbgo/principal.asp
saquebgo/default_princ.asp
saquevbgo/default_princ.asp
programacao/programacao_main.asp
resultados/detalherodada.asp
resultados/ultimosresultados.asp
meusresultados/sessoes_jogo.asp
boleto/BoletoWeb.ASP
boleto/dll/BoletoWeb.ASP
boleto/modelo.asp
boleto/modelores.asp
cadastro/_cadastrar.asp
cadastro/_alterar.asp
cadastro/def_altera2.asp
cadastro/minhaconta2.asp
batepapo/CHAT.asp
batepapo/entrada.asp
batepapo/escolhenick.asp
batepapo/papo_GetMsg.asp
batepapo/papo_bottom.asp
batepapo/sair.asp
util/atuconfsite.asp
contato/contatoenvio.asp'''.splitlines()
rows={p:{'path':p,'status':'exame_direto_anterior','lines':'','sha':'','equivalent_to':'','evidence':'inventário das etapas 01–04'} for p in prior}
for f in ['v3_asp.csv','v4_asp.csv']:
 for r in csv.DictReader((base/f).open(encoding='utf-8-sig'),delimiter=';'):
  p=r['caminho']; rows[p]={'path':p,'status':'exame_direto_anterior','lines':r['linhas'],'sha':r.get('git_blob_sha',''),'equivalent_to':'','evidence':r['dependencias_selecionadas']}
assert len(rows)==123
for line in (ROOT/'legacy-evidence/asp_novos.tsv').read_text().splitlines():
 p,n,h,e=line.split('|',3); assert p not in rows; rows[p]={'path':p,'status':'exame_estrutural_etapa08','lines':n,'sha':h,'equivalent_to':'','evidence':e}
assert len(rows)==212,len(rows)
aliases={
 'comprabgo/SEGURO/compra2_princ.asp':'comprabgo/compra2_princ.asp',
 'comprabgo/SEGURO/default_principal.asp':'comprabgo/default_principal_RES.asp',
 'comprabgo/SEGURO/default_principal_MP168.asp':'comprabgo/default_principal_MP168.asp',
 'comprabgo/SEGURO/pagTransfItau_princ.asp':'comprabgo/pagTransfItau_princ.asp',
 'comprabgo/SEGURO/pagTransferencia_princ.asp':'comprabgo/pagTransferencia_princ.asp',
 'comprabgo/SEGURO/pagBoleto.asp':'comprabgo/pagBoleto_RESERVA.asp',
 'comprabgo/SEGURO/pagBoletoNossaCx.asp':'comprabgo/pagBoletoNossaCx.asp',
 'comprabgo/pagBoleto.asp':'comprabgo/pagBoletoNossaCx.asp',
}
for p in ['comprabgo/SEGURO','comprabgo','compravbgo','extratovbgo','jogarbgo','jogarvbgo','logado','meusresultados','programacao','resultados','saquebgo','saquevbgo']:
 aliases[p+'/default.asp']='extratobgo/default.asp'
for p in ['comocomprar.asp','compra2.asp','compra3.asp','default2.asp','pagTransfItau.asp','pagTransferencia.asp']:
 aliases['comprabgo/SEGURO/'+p]='comprabgo/'+p
assert len(aliases)==26
for p,q in aliases.items():
 assert p not in rows and q in rows,(p,q)
 rows[p]={'path':p,'status':'equivalente_hash','lines':rows[q]['lines'],'sha':rows[q]['sha'],'equivalent_to':q,'evidence':'conteúdo igual na árvore Git; contexto relativo pendente'}
assert len(rows)==238
with (ROOT/'legacy-evidence/inventario_asp.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['path','status','lines','sha','equivalent_to','evidence'],delimiter=';');w.writeheader();w.writerows(rows[k] for k in sorted(rows))
print('ASP:',len(rows),'212 diretos / 26 equivalentes; 205 blobs distintos conforme árvore Git')
