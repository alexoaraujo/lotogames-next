import React,{useEffect,useState} from 'react';
import {parseCatalog,type Game} from './contracts';
import {parseWebSession,type WebSession} from './webSession';

export function OidcWebView(){
 const [session,setSession]=useState<WebSession|null>(null);
 const [catalog,setCatalog]=useState<Game[]>([]);
 const [state,setState]=useState<'loading'|'guest'|'ready'|'error'>('loading');
 const [error,setError]=useState('');
 useEffect(()=>{
  const c=new AbortController();
  async function load(){
   try{
    const r=await fetch('/auth/session',{credentials:'same-origin',cache:'no-store',signal:c.signal});
    if(r.status===401){setState('guest');return;}
    if(!r.ok)throw Error('Sessão indisponível');
    const s=parseWebSession(await r.json());
    const g=await fetch('/auth/catalog',{credentials:'same-origin',cache:'no-store',signal:c.signal});
    if(g.status===401){setState('guest');return;}
    if(!g.ok)throw Error('Catálogo indisponível');
    const items=parseCatalog(await g.json());
    if(!c.signal.aborted){setSession(s);setCatalog(items);setState('ready');}
   }catch(e){if(!c.signal.aborted){setError(e instanceof Error?e.message:'Solicitação indisponível');setState('error');}}
  }
  void load();
  const refresh=()=>{if(document.visibilityState==='visible'){setSession(null);setCatalog([]);setState('loading');void load();}};
  document.addEventListener('visibilitychange',refresh);
  return()=>{c.abort();document.removeEventListener('visibilitychange',refresh);};
 },[]);
 return <main style={{fontFamily:'system-ui',maxWidth:820,margin:'40px auto',padding:24}}>
  <h1>LotoGames — Development</h1><p>Laboratório de identidade. Catálogo sintético, somente leitura. Nenhuma operação monetária.</p>
  {state==='loading'&&<p role="status">Verificando sessão…</p>}
  {state==='error'&&<p role="alert">{error} <button onClick={()=>window.location.reload()}>Tentar novamente</button></p>}
  {state==='guest'&&<p><a href="/auth/login">Entrar com Auth0</a> · <a href="/auth/recover">Recuperar acesso</a></p>}
  {state==='ready'&&session&&<><p>Papel: {session.role==='admin'?'Administrador':'Auditor'}</p>
   <form method="post" action="/auth/logout"><input type="hidden" name="__RequestVerificationToken" value={session.csrf}/><button type="submit">Sair</button></form>
   <h2>Catálogo demonstrativo</h2><ul>{catalog.map(g=><li key={g.id}>{g.name}</li>)}</ul></>}
 </main>;
}
