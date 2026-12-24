'use strict';
// Dedicated, disposable worker: SQL never changes the map's verified arrays.
// Its files are asked for with the version of its own address, so that a page never works with older ones that the browser kept.
importScripts('sql-explorer.js'+self.location.search,'vendor/sqljs/sql-wasm.js'+self.location.search);
let engine=null,database=null,metadata=null,arrived=[];   // rows that came in pieces, for each table
const WASM_HASH='0734155c83e493983d1f2ff5b09a4fab6e35a32e9449c7e4e545756439f62d73';
async function getEngine(){
  if(!engine)engine=(async()=>{
    const response=await fetch('vendor/sqljs/sql-wasm.wasm').catch(()=>null);
    if(!response?.ok)throw Object.assign(new Error('SQLite engine download: '+(response?'HTTP '+response.status:'no connection')),{code:'SQL_ENGINE'});
    const bytes=await response.arrayBuffer(),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');
    if(hash!==WASM_HASH)throw Object.assign(new Error('SQLite engine integrity mismatch.'),{code:'SQL_INTEGRITY'});
    return initSqlJs({wasmBinary:new Uint8Array(bytes),locateFile:file=>'vendor/sqljs/'+file});
  })();return engine;
}
self.onmessage=async event=>{
  const {id,type,payload,sql,catalogs,table,rows}=event.data||{};
  if(type==='rows'){(arrived[table]??=[]).push(rows);return;}
  try{
    if(type==='load'){
      if(database){database.close();database=null;}metadata=null;
      (payload.tables??[payload]).forEach((own,k)=>{if(arrived[k])own.records=arrived[k].flat();});arrived=[];
      const result=await SeismicSQL.createDatabase(await getEngine(),payload,status=>postMessage({type:'progress',status}));
      database=result.db;metadata=result.metadata;postMessage({id,result:metadata});
    }else if(type==='query'){
      if(!database||!metadata)throw Object.assign(new Error('Build the SQL query snapshot first.'),{code:'SQL_NOT_READY'});
      if(catalogs)SeismicSQL.rename(database,catalogs);
      const result=SeismicSQL.execute(database,sql);
      // Not the evidence of the selection: the page has it, and with many rows it is large.
      Object.assign(result,{selectionKey:metadata.selectionKey,sourceRecordCount:metadata.recordCount,engine:metadata.engine});
      postMessage({id,result});
    }else throw new Error('Unknown SQL worker command.');
  }catch(exc){postMessage({id,error:{message:exc.message||String(exc),code:exc.code||'SQL_ERROR'}});}
};
