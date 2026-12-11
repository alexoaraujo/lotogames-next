export type WebSession={role:'admin'|'auditor';csrf:string};
export function parseWebSession(v:unknown):WebSession{
 if(typeof v!=='object'||v===null||Array.isArray(v))throw Error('Sessão web inválida');
 const x=v as Record<string,unknown>;
 if(Object.keys(x).length!==2||(x.role!=='admin'&&x.role!=='auditor')||typeof x.csrf!=='string'||x.csrf.length<20||x.csrf.length>4096)throw Error('Sessão web inválida');
 return {role:x.role,csrf:x.csrf};
}
