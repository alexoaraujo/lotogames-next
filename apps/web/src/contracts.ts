export type Game={id:string;name:string;mode:string};
export type Player={id:string;publicAlias:string;synthetic:true};
function isObject(v:unknown):v is Record<string,unknown>{return typeof v==='object'&&v!==null&&!Array.isArray(v)}
export function parseCatalog(v:unknown):Game[]{
 if(!Array.isArray(v)||!v.every(x=>isObject(x)&&typeof x.id==='string'&&typeof x.name==='string'&&x.mode==='synthetic'))throw Error('Contrato de catálogo inválido');
 return v.map(x=>({id:x.id,name:x.name,mode:x.mode}));
}
export function parsePlayers(v:unknown):Player[]{
 if(!Array.isArray(v)||!v.every(x=>isObject(x)&&typeof x.id==='string'&&typeof x.publicAlias==='string'&&x.synthetic===true))throw Error('Contrato de jogadores inválido');
 return v.map(x=>({id:x.id,publicAlias:x.publicAlias,synthetic:true}));
}
export function validDemoAlias(v:string):boolean{return /^DEMO-[A-Za-z0-9_-]{1,40}$/.test(v)&&!/[\r\n]/.test(v)}
export type LabToken={accessToken:string;tokenType:'Bearer';expiresIn:number;role:'admin'|'auditor'};
export type LabProfile={subject:'admin'|'auditor';displayAlias:string;revision:number};
export function parseToken(v:unknown):LabToken{
 if(!isObject(v)||typeof v.accessToken!=='string'||!(/^[A-Fa-f0-9]{64}$/.test(v.accessToken))||v.tokenType!=='Bearer'||v.expiresIn!==900||(v.role!=='admin'&&v.role!=='auditor'))throw Error('Contrato de sessão inválido');
 return {accessToken:v.accessToken,tokenType:v.tokenType,expiresIn:v.expiresIn,role:v.role};
}
export function parseProfile(v:unknown):LabProfile{
 if(!isObject(v)||(v.subject!=='admin'&&v.subject!=='auditor')||typeof v.displayAlias!=='string'||!validDemoAlias(v.displayAlias)||typeof v.revision!=='number'||!Number.isSafeInteger(v.revision)||v.revision<1)throw Error('Contrato de perfil inválido');
 return {subject:v.subject,displayAlias:v.displayAlias,revision:v.revision};
}
