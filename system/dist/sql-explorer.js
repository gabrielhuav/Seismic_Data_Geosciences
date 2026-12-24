(function(root,factory){'use strict';const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.SeismicSQL=api;})(typeof globalThis==='object'?globalThis:this,function(){
  'use strict';
  const version='1.13.0',defaultLimit=5000;
  const recordColumns=Object.freeze([
    ['row_no','INTEGER'],['record_key','TEXT'],['catalogue_id','TEXT'],['event_id','TEXT'],['time','TEXT'],['year','INTEGER'],
    ['latitude','REAL'],['longitude','REAL'],['mag','REAL'],['mag_type','TEXT'],['depth_km','REAL'],['country_id','TEXT'],['admin1_id','TEXT'],
    ['provider','TEXT'],['location_source','TEXT'],['mag_source','TEXT'],['place','TEXT'],['identifier_kind','TEXT'],['original_fields','TEXT'],
    ['exact_group_key','TEXT'],['source_record_count','INTEGER']
  ]);
  // Two more columns, only in selections with large catalogues: the kind of event and how it was detected, as the provider writes them.
  const kindColumns=Object.freeze([['event_type','TEXT'],['detection','TEXT']]);
  const catalogColumns=Object.freeze([['catalogue_id','TEXT'],['label','TEXT'],['provider','TEXT'],['snapshot','TEXT'],['source_hash','TEXT'],['manifest_hash','TEXT'],['identifier_kind','TEXT'],['depth_unit','TEXT']]);
  const memberColumns=Object.freeze(['group_key','representative_key','member_key','catalogue_id','source_event_id']);
  const PIECE=5000;   // rows that travel together to the worker as objects
  const NONE=-2147483648;   // a number that a large catalogue does not give, as in its store.js
  const error=(message,code)=>Object.assign(new Error(message),{code});
  const copy=value=>JSON.parse(JSON.stringify(value??null));

  // A scanner, rather than splitting on semicolons, preserves literal strings and
  // comments. SQLite query_only and the derived-table wrapper are additional guards.
  function validateSQL(input){
    if(typeof input!=='string'||!input.trim())throw error('Enter one SELECT query.','SQL_INVALID');
    if(input.length>20000)throw error('SQL is limited to 20,000 characters.','SQL_INVALID');
    let i=0,end=input.length,terminated=false;const words=[];
    while(i<input.length){
      const c=input[i],n=input[i+1];
      if(/\s/.test(c)){i++;continue;}
      if(c==='-'&&n==='-'){i=input.indexOf('\n',i+2);if(i<0)i=input.length;continue;}
      if(c==='/'&&n==='*'){const next=input.indexOf('*/',i+2);if(next<0)throw error('Unclosed SQL comment.','SQL_INVALID');i=next+2;continue;}
      if(terminated)throw error('Only one SQL statement is allowed.','SQL_INVALID');
      if(c===';'){end=i;terminated=true;i++;continue;}
      if(c==="'"||c==='"'||c==='`'||c==='['){
        const close=c==='['?']':c;i++;let closed=false;
        while(i<input.length){if(input[i]===close){if(input[i+1]===close){i+=2;continue;}i++;closed=true;break;}i++;}
        if(!closed)throw error('Unclosed SQL string or identifier.','SQL_INVALID');continue;
      }
      const word=input.slice(i).match(/^[A-Za-z_][A-Za-z_0-9]*/);
      if(word){words.push(word[0].toUpperCase());i+=word[0].length;}else i++;
    }
    if(!['SELECT','WITH'].includes(words[0]))throw error('Only SELECT or WITH queries are available.','SQL_READ_ONLY');
    const forbidden=new Set(['PRAGMA','ATTACH','DETACH','INSERT','UPDATE','DELETE','DROP','ALTER','CREATE','VACUUM','ANALYZE','REINDEX','LOAD_EXTENSION','WRITEFILE','READFILE']);
    if(words.some(word=>forbidden.has(word)))throw error('This explorer accepts read-only queries only.','SQL_READ_ONLY');
    return input.slice(0,end).trim();
  }
  function scalar(value,type){
    if(value===null||value===undefined)return null;
    if(type==='REAL'||type==='INTEGER'){
      if(typeof value!=='number'||!Number.isFinite(value)||(type==='INTEGER'&&!Number.isInteger(value)))throw error('Invalid numeric value in the query snapshot.','SQL_DATA');
      return value;
    }
    if(typeof value==='object')return JSON.stringify(value);
    return String(value);
  }
  function projectRecord(row,index,columns=recordColumns){
    const source={...row,row_no:index+1};
    source.catalogue_id=row.catalogue_id??row.catalog_id??row._catalog_id;
    source.record_key=row.record_key??row.id;
    source.event_id=row.event_id??row.source_event_id??row.id;
    source.source_record_count=row.source_record_count??1;
    if(!Number.isInteger(source.source_record_count)||source.source_record_count<1)throw error('Invalid source-member count.','SQL_DATA');
    if(!source.record_key||!source.catalogue_id)throw error('Records need catalogue and preserved row keys.','SQL_DATA');
    return columns.map(([name,type])=>scalar(source[name],type));
  }
  function projectCatalog(row){
    const source={...row,catalogue_id:row.catalogue_id??row.id};
    if(!source.catalogue_id)throw error('Catalogue identity is missing.','SQL_DATA');
    if(source.label&&typeof source.label==='object')source.label=source.label.en??source.label.es??source.catalogue_id;
    source.source_hash=row.source_hash??row.sha256;
    source.manifest_hash=row.manifest_hash??row.manifest_sha256;
    return catalogColumns.map(([name,type])=>scalar(source[name],type));
  }

  // The rows of a large catalogue are too many to travel as objects. `tablesOf` makes, on the page, one table for each catalogue of a selection:
  //   {records}: rows as objects, for the four catalogues that already are;
  //   {catalogue_id, size, columns}: for each column, a value that never changes or one of {values,scale,missing}, {codes,list}, {times} and {lines}.
  // `order` says which table each row of the selection comes from. The arrays are copies, listed in `transfer`: they move to the worker, and what moves leaves the page.
  async function tablesOf(rows,record,alive=()=>true){
    const transfer=[],tables=[],fresh=(Type,size)=>{const own=new Type(size);transfer.push(own.buffer);return own;};
    let since=Date.now();
    // The page answers between one piece of work and the next.
    const rest=async()=>{if(Date.now()-since>25){await new Promise(resolve=>setTimeout(resolve));since=Date.now();}if(!alive())throw error('The selection changed.','SQL_CANCELLED');};
    const pieces=async(size,work)=>{const done=[];for(let from=0;from<size;from+=20000){done.push(work(from,Math.min(size,from+20000)));await rest();}return done;};
    for(const {pack,index,catalog,rows:own} of rows.parts){
      if(!pack){tables.push({catalogue_id:catalog.id,records:(await pieces(own.length,(from,to)=>own.slice(from,to).map(record))).flat()});continue;}
      const {entry,texts}=pack,size=index.length;
      const pick=async source=>{const values=fresh(source.constructor,size);for(let j=0;j<size;j++)values[j]=source[index[j]];await rest();return values;};
      const text=async name=>texts[name]?{codes:await pick(texts[name].codes),list:texts[name].list}:null;
      const lines=async of=>({lines:(await pieces(size,(from,to)=>{let part='';for(let j=from;j<to;j++)part+=of(index[j])+'\n';return part;})).join('')});
      tables.push({catalogue_id:pack.catalog.id,size,columns:{
        event_id:await lines(i=>pack.events[i].source_event_id),time:{times:await pick(pack.time)},year:{values:await pick(pack.years)},
        latitude:{values:await pick(pack.latitude),scale:entry.position_scale},longitude:{values:await pick(pack.longitude),scale:entry.position_scale},
        mag:{values:await pick(pack.magnitude),scale:entry.magnitude_scale,missing:NONE},mag_type:await text('magType'),depth_km:{values:await pick(pack.depth),scale:1000},
        country_id:{codes:await pick(pack.country),list:pack.countryIds},admin1_id:{codes:await pick(pack.state),list:pack.stateIds},
        provider:pack.catalog.provider,location_source:await text('locationSource'),mag_source:await text('magSource'),
        // Only a place that the provider writes. The nearest town that the page shows for the others is its own calculation.
        place:pack.references?await lines(i=>pack.events[i].place):null,
        identifier_kind:pack.catalog.identifier_kind,original_fields:null,exact_group_key:null,source_record_count:1,event_type:await text('event_type'),detection:await text('detection')}});
    }
    if(tables.length<2)return {tables,transfer};
    const order=fresh(Uint8Array,rows.length),place=new Map(rows.parts.map((part,k)=>[part.pack||part.catalog.id,k]));
    await pieces(rows.length,(from,to)=>{for(let n=from;n<to;n++)order[n]=place.get(rows[n].pack||rows[n]._catalog_id);});
    return {tables,order,transfer};
  }
  const literal=value=>value===null||value===undefined?'NULL':typeof value==='number'?String(value):"'"+String(value).replace(/'/g,"''")+"'";
  // The value of a column in its row number j. The lines are read one after the other.
  function reader({values,scale=1,missing,codes,list,times,lines}){
    if(codes)return j=>list[codes[j]]??null;
    if(times)return j=>new Date(times[j]).toISOString();
    if(values)return j=>values[j]===missing?null:values[j]/scale;
    let at=0;
    return ()=>{const end=lines.indexOf('\n',at);if(end<0)throw error('A column of the query snapshot is incomplete.','SQL_DATA');const text=lines.slice(at,end);at=end+1;return text;};
  }
  // Each of these inserts the next row of its table as the row n of the selection.
  function recordInsert(db,records,columns){
    const statement=db.prepare('INSERT INTO records VALUES('+columns.map(()=>'?').join(',')+')');let j=0;
    return {row(n){statement.run(projectRecord(records[j++],n,columns));},free(){statement.free();}};
  }
  // What is the same in the whole catalogue is written in the statement, and only the rest is bound. The key of a record is its catalogue and its identifier.
  function columnInsert(db,{catalogue_id,columns:own},columns){
    const readers=[],numbered=new Map(),bound=name=>{if(!numbered.has(name)){readers.push(reader(own[name]));numbered.set(name,'?'+(readers.length+1));}return numbered.get(name);};
    const value=name=>name==='row_no'?'?1':name==='catalogue_id'?literal(catalogue_id):name==='record_key'?literal(catalogue_id+'~')+'||'+bound('event_id'):own[name]!==null&&typeof own[name]==='object'?bound(name):literal(own[name]);
    const statement=db.prepare('INSERT INTO records VALUES('+columns.map(([name])=>value(name)).join(',')+')'),row=new Array(readers.length+1);let j=0;
    return {row(n){row[0]=n+1;for(let k=0;k<readers.length;k++)row[k+1]=readers[k](j);j++;statement.run(row);},free(){statement.free();}};
  }
  async function createDatabase(SQL,payload,onProgress=()=>{}){
    const tables=payload?.tables??[{records:payload?.records}],order=payload?.order,columns=payload?.tables?[...recordColumns,...kindColumns]:recordColumns;
    if(!payload||!Array.isArray(tables)||tables.some(table=>!table.columns&&!Array.isArray(table.records))||!Array.isArray(payload.catalogs))throw error('The query snapshot is unavailable.','SQL_DATA');
    const total=tables.reduce((n,table)=>n+(table.columns?table.size:table.records.length),0);
    if(tables.length>1&&order?.length!==total)throw error('The order of the rows is incomplete.','SQL_DATA');
    const db=new SQL.Database(),started=Date.now();
    try{
      db.run('PRAGMA trusted_schema=OFF; PRAGMA foreign_keys=ON;');
      db.run('CREATE TABLE catalogs ('+catalogColumns.map(([name,type])=>name+' '+type+(name==='catalogue_id'?' PRIMARY KEY':'')).join(',')+');');
      db.run('CREATE TABLE records ('+columns.map(([name,type])=>name+' '+type+(name==='row_no'?' PRIMARY KEY':'')).join(',')+', FOREIGN KEY(catalogue_id) REFERENCES catalogs(catalogue_id));');
      db.run('CREATE TABLE exact_membership ('+memberColumns.map(name=>name+' TEXT NOT NULL'+(name==='member_key'?' PRIMARY KEY':'')).join(',')+', FOREIGN KEY(catalogue_id) REFERENCES catalogs(catalogue_id));');
      db.run('BEGIN');
      const catalog=db.prepare('INSERT INTO catalogs VALUES('+catalogColumns.map(()=>'?').join(',')+')');
      try{for(const row of payload.catalogs)catalog.run(projectCatalog(row));}finally{catalog.free();}
      const inserts=tables.map(table=>table.columns?columnInsert(db,table,columns):recordInsert(db,table.records,columns));
      try{
        for(let i=0;i<total;i++){
          inserts[order?order[i]:0].row(i);
          if(i%5000===0)onProgress({phase:'importing',loaded:i,total});
        }
      }finally{for(const insert of inserts)insert.free();}
      const members=payload.exact_membership??[];
      if(!Array.isArray(members))throw error('Invalid exact-copy membership.','SQL_DATA');
      const grouped=new Map((payload.records||[]).filter(r=>(r.source_record_count??1)>1).map(r=>[r.record_key??r.id,r]));
      const observed=new Map();const memberInsert=db.prepare('INSERT INTO exact_membership VALUES(?,?,?,?,?)');
      try{for(const member of members){
        const representative=grouped.get(member.representative_key);
        if(!representative||representative.exact_group_key!==member.group_key
            ||member.member_key!==member.catalogue_id+'~'+member.source_event_id
            ||memberColumns.some(k=>typeof member[k]!=='string'||!member[k]))throw error('Exact-copy membership does not match its representative.','SQL_DATA');
        memberInsert.run(memberColumns.map(k=>member[k]));
        if(!observed.has(member.representative_key))observed.set(member.representative_key,new Set());
        observed.get(member.representative_key).add(member.member_key);
      }}finally{memberInsert.free();}
      for(const [key,row] of grouped){
        if(observed.get(key)?.size!==row.source_record_count||!observed.get(key).has(key))throw error('Incomplete exact-copy membership.','SQL_DATA');
      }
      db.run('COMMIT');
      // With one large catalogue the first index would have a single value: it takes a second and memory, and the questions are slower with it.
      if(!payload.tables||tables.length>1)db.run('CREATE INDEX records_catalogue ON records(catalogue_id);');
      db.run('CREATE INDEX records_year ON records(year);');
      db.run('PRAGMA query_only=ON;');
      const metadata={recordCount:total,catalogueCount:payload.catalogs.length,selectionKey:String(payload.key??''),importMs:Date.now()-started,
        engine:'SQLite via sql.js '+version,countUnit:payload.evidence?.count_unit??'source_records',exactMembershipCount:members.length,
        exactMembershipScope:'Only groups with multiple source members; singleton records have source_record_count=1.',
        recordColumns:columns.map(([name,type])=>({name,type})),catalogColumns:catalogColumns.map(([name,type])=>({name,type})),memberColumns:memberColumns.map(name=>({name,type:'TEXT'})),evidence:copy(payload.evidence)};
      onProgress({phase:'ready',loaded:total,total});return {db,metadata};
    }catch(exc){db.close();throw exc;}
  }
  // The names of the catalogues in another language, which is the only thing of a prepared database that changes.
  function rename(database,catalogs){
    database.run('PRAGMA query_only=OFF;');
    try{for(const {catalogue_id,label} of catalogs)database.run('UPDATE catalogs SET label=? WHERE catalogue_id=?',[label??null,catalogue_id]);}finally{database.run('PRAGMA query_only=ON;');}
  }
  function execute(database,query,options={}){
    const sql=validateSQL(query),limit=Number.isInteger(options.limit)&&options.limit>0?Math.min(options.limit,defaultLimit):defaultLimit;
    const started=Date.now(),statement=database.prepare('SELECT * FROM (\n'+sql+'\n) AS explorer_result LIMIT '+(limit+1));
    const rows=[];let columns;
    try{
      columns=statement.getColumnNames();let bytes=0;
      while(statement.step()){
        const row=statement.get();bytes+=JSON.stringify(row).length;
        if(bytes>16000000)throw error('Query output exceeds the 16 MB result limit. Select fewer columns or use a smaller LIMIT.','SQL_RESULT_LIMIT');
        rows.push(row);if(rows.length>limit)break;
      }
    }finally{statement.free();}
    const truncated=rows.length>limit;if(truncated)rows.pop();
    return {sql,columns,rows,rowCount:rows.length,truncated,limit,elapsedMs:Date.now()-started};
  }
  // The worker is asked for with the version of this file. The key of the worker is kept here, so that this version changes with either of them.
  const ASSETS={"worker":"sql-worker.js?v=49c050c0221b"};
  const ownVersion=typeof document==='object'&&document.currentScript?.src?new URL(document.currentScript.src).search:'';
  function create(options={}){
    let worker=null,serial=0,pending=new Map(),ready=false,currentKey='',targetKey='',loading=null,disposed=false,generation=0,lastMetadata=null,stopped=null;
    // Selections with large catalogues take longer. Time to prepare the rows and time for one question, in milliseconds.
    let times=null;const timesFor=payload=>payload?.tables?[180000,60000]:[options.importTimeoutMs||60000,options.timeoutMs||10000];
    const late=(message,code,ms)=>Object.assign(error(message,code),{seconds:ms/1000});
    const status=event=>{if(options.onStatus)options.onStatus(event);};
    function stop(reason=error('SQL operation cancelled.','SQL_CANCELLED')){
      generation++;stopped=reason;if(worker)worker.terminate();worker=null;ready=false;currentKey='';targetKey='';loading=null;lastMetadata=null;
      for(const item of pending.values()){clearTimeout(item.timer);item.reject(reason);}pending.clear();
    }
    function ensureWorker(){
      if(disposed)throw error('SQL explorer is closed.','SQL_CLOSED');
      if(!worker){
        const factory=options.workerFactory||(url=>new Worker(url)),own=worker=factory((options.workerURL||ASSETS.worker.split('?')[0])+ownVersion);let answered=false;
        // What a worker that was stopped still had to say does not count.
        own.onmessage=event=>{
          if(own!==worker)return;
          answered=true;const message=event.data||{};if(message.type==='progress'){status(message.status);return;}
          const item=pending.get(message.id);if(!item)return;clearTimeout(item.timer);pending.delete(message.id);
          if(message.error)item.reject(error(message.error.message,message.error.code||'SQL_ERROR'));else item.resolve(message.result);
        };
        // A worker that never answered could not download its files.
        own.onerror=event=>{if(own!==worker)return;const code=answered?'SQL_WORKER':'SQL_ENGINE';stop(error(event.message||'The SQL worker failed.',code));status({phase:'error',code});};
      }
    }
    function request(type,data,timeout,reason,transfer=[]){
      ensureWorker();const id=++serial;
      return new Promise((resolve,reject)=>{
        const timer=setTimeout(()=>{stop(reason);status({phase:'timeout'});},timeout);
        pending.set(id,{resolve,reject,timer});worker.postMessage({id,type,...data},transfer);
      });
    }
    // Rows that travel as objects are copied by the browser at once. They go in pieces, so that the page answers between one and the next.
    async function deliver(data,own){
      const send=async(table,k)=>{
        if(!(table.records?.length>PIECE))return table;
        for(let from=0;from<table.records.length;from+=PIECE){
          ensureWorker();worker.postMessage({type:'rows',table:k,rows:table.records.slice(from,from+PIECE)});
          await new Promise(resolve=>setTimeout(resolve));if(own!==generation)throw stopped;
        }
        return {...table,records:null};
      };
      if(!data.tables)return send(data,0);
      const tables=[];for(const table of data.tables)tables.push(await send(table,tables.length));
      return {...data,tables};
    }
    async function setData(payload){
      const key=String(payload?.key??'');if(ready&&key&&key===currentKey)return {...lastMetadata,reused:true};
      if(loading&&key&&key===targetKey)return loading;
      stop();targetKey=key;status({phase:'initializing'});times=timesFor(payload);
      const ownGeneration=generation,{transfer,...data}=payload;
      const load=ready=>request('load',{payload:ready},times[0],late('Preparing the rows took longer than the time limit.','SQL_PREPARE_TIMEOUT',times[0]),transfer);
      const many=(data.tables??[data]).some(table=>table.records?.length>PIECE);
      loading=(many?deliver(data,ownGeneration).then(ready=>{if(ownGeneration!==generation)throw stopped;return load(ready);}):load(data)).then(result=>{if(ownGeneration!==generation)throw error('The query snapshot changed.','SQL_CANCELLED');ready=true;currentKey=key;loading=null;lastMetadata=result;return result;},exc=>{if(ownGeneration===generation){stop(exc);status({phase:'error',code:exc.code});}throw exc;});
      return loading;
    }
    async function query(sql,catalogs){
      validateSQL(sql);if(!ready)throw error('Build the SQL query snapshot first.','SQL_NOT_READY');
      const ownGeneration=generation;status({phase:'querying'});
      try{const result=await request('query',{sql,catalogs},times[1],late('SQL time limit reached. Rebuild the query snapshot before trying again.','SQL_TIMEOUT',times[1]));status({phase:'ready'});return result;}
      catch(exc){if(ownGeneration===generation&&exc.code!=='SQL_TIMEOUT')status({phase:'error',code:exc.code});throw exc;}
    }
    return Object.freeze({setData,query,cancel(){stop();status({phase:'cancelled'});},dispose(){stop();disposed=true;status({phase:'closed'});},isReady:()=>ready});
  }
  return Object.freeze({create,validateSQL,createDatabase,tablesOf,rename,execute,recordColumns,kindColumns,catalogColumns,memberColumns,version,defaultLimit});
});
