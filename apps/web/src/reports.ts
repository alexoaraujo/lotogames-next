export type ReportRow=Record<string,unknown>;
export function reportRows(value:unknown):ReportRow[]{
 const isRow=(v:unknown):v is ReportRow=>typeof v==='object'&&v!==null&&!Array.isArray(v);
 if(Array.isArray(value)){if(!value.every(isRow))throw Error('Relatório inválido');return value;}
 if(isRow(value))return [value];throw Error('Relatório inválido');
}
export function formatCell(v:unknown):string{
 if(v===null||v===undefined)return '—';
 if(typeof v==='string')return v;
 if(typeof v==='boolean')return v?'Sim':'Não';
 if(typeof v==='number')return String(v);
 return JSON.stringify(v);
}
export function sessionPath(id:string):string{
 if(!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id))throw Error('ID de sessão inválido');
 return '/api/v1/sessions/'+id;
}
