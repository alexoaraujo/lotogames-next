import React from 'react';
import {reportRows,formatCell} from './reports';
export function ReportView({value,onSession}:{value:unknown,onSession?:(id:string)=>void}){
 let rows;try{rows=reportRows(value);}catch{return <p role="alert">Formato de relatório inválido.</p>;}
 if(!rows.length)return <p>Nenhum registro.</p>;
 const keys=[...new Set(rows.flatMap(r=>Object.keys(r)))];
 return <div style={{overflowX:'auto',marginTop:16}}><table style={{borderCollapse:'collapse',width:'100%',fontSize:14}}><thead><tr>{keys.map(k=><th key={k} scope="col" style={{textAlign:'left',padding:8,borderBottom:'1px solid #888'}}>{k}</th>)}{onSession&&<th scope="col">Detalhes</th>}</tr></thead><tbody>{rows.map((r,i)=><tr key={i}>{keys.map(k=><td key={k} style={{padding:8,borderBottom:'1px solid #ddd',overflowWrap:'anywhere'}}>{formatCell(r[k])}</td>)}{onSession&&<td>{typeof r.id==='string'&&<button onClick={()=>onSession(r.id as string)}>Abrir sessão</button>}</td>}</tr>)}</tbody></table></div>;
}
