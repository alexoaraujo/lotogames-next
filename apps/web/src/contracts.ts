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
