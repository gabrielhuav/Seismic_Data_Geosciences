(function (root, factory) {
  'use strict';
  const api = factory(root);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.SeismicSQLPanel = api;
})(typeof globalThis === 'object' ? globalThis : this, function (host) {
  'use strict';
  // The texts of a table {en, es} in the language of the page, which can be another one of i18n.js.
  const words = (table, language) => host.SeismicI18n?.words?.(table, language) ?? (table[language] || table.en);
  const PAGE_SIZE = 50;
  const copy = value => value === undefined ? null : JSON.parse(JSON.stringify(value));
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const messages = {
    es: {
      eyebrow:'DEL REGISTRO A LA RESPUESTA', title:'¿Qué nos dice esta selección?',
      intro:'Elige una pregunta. Convierte las filas verificadas de tu selección del mapa en una respuesta que puedes leer, explorar y conservar.', runtime:'SQLite en el navegador',
      local:'Consulta local · sin servidor ni Docker', selection:'Selección activa', records:'filas de origen', catalogues:'catálogos', recordsOne:'fila de origen',
      cataloguesOne:'catálogo',
      scope:'El editor trabaja sobre la selección actual, incluidos sus filtros. Las filas no representan necesariamente terremotos únicos o independientes. Cambiar el mapa de fondo o desplazarlo no modifica esta selección.',
      schema:'Explorar el esquema de datos', schemaHelp:'Nombres, tipos y significado de los campos que puedes consultar.', columns:'Columnas', type:'Tipo', meaning:'Significado',
      editorTitle:'Una pregunta, un resultado', editorLabel:'Consulta SQL',
      editorHelp:'Una sola consulta SELECT o WITH. Ctrl + Enter para ejecutar. La sesión se mantiene en memoria y no modifica los catálogos originales.',
      exampleLabel:'Ejemplos para empezar', useExample:'Usar ejemplo', run:'Ejecutar consulta', cancel:'Cancelar', idle:'Listo para consultar tu selección.',
      unavailable:'Espera a que terminen de cargar y verificarse los datos o corrige los filtros.', importing:'Preparando las tablas de la selección…',
      initializing:'Iniciando el motor local…', querying:'Ejecutando tu consulta…', cancelled:'Consulta cancelada. Puedes ejecutar otra vez.',
      stale:'La selección cambió. Ejecuta la consulta para obtener un resultado actualizado.', error:'No se pudo ejecutar la consulta.',
      timeout:'La consulta superó el tiempo disponible. Reduce el alcance o simplifica las combinaciones y vuelve a ejecutarla.',
      engineMissing:'El motor SQL todavía no está disponible. Recarga el sistema e inténtalo de nuevo.', result:'Tu respuesta', returned:'filas devueltas', returnedOne:'fila devuelta',
      execution:'Tiempo de consulta', exportCsv:'Descargar CSV', exportJson:'Descargar JSON y evidencia', none:'Empieza con una pregunta',
      noneHelp:'Obtén un resumen, sigue la serie anual o explora las regiones. El editor SQL avanzado sigue disponible abajo.',
      empty:'La consulta terminó sin filas. Ese resultado no establece ausencia física de sismos.', previous:'← Anterior', next:'Siguiente →', page:'Página {page} de {pages}',
      range:'Filas {from}–{to} de {count}',
      truncated:'Se alcanzó el límite de {limit} filas. Hay más resultados; la tabla y las descargas contienen únicamente las primeras {limit}. Usa filtros, agregaciones o un ORDER BY explícito.',
      resultScope:'Las agregaciones consultan toda la selección. La tabla se pagina de 50 en 50; la paginación no cambia los archivos descargados.',
      nullHelp:'NULL significa desconocido o no suministrado; no equivale a cero. El CSV usa un campo vacío para NULL; el JSON conserva null y los tipos de valor.',
      evidence:'Consulta y procedencia del resultado',
      evidenceHelp:'La descarga JSON conserva el SQL ejecutado, los filtros, hashes de entrada, claves de la selección y límites del resultado.',
      saved:'Archivo generado con el resultado visible y su alcance.', rowsLoaded:'{loaded} de {total} filas preparadas',
      notes:'Los descriptivos de la selección no establecen completitud, homogeneidad de escalas, amenaza o probabilidad.', exInspect:'Inspeccionar registros',
      exCatalogues:'Contar por catálogo', exYears:'Contar por año', exMagnitude:'Resumir magnitudes {type}', exCountry:'Consultar países y profundidad',
      recordTable:'Filas de la selección · conserva una fila por registro de origen', catalogTable:'Procedencia de cada catálogo seleccionado',
      fieldRow:'Orden de la fila en la selección', fieldKey:'Clave de registro cualificada por catálogo', fieldCatalogue:'Identificador del catálogo; relación con catalogs',
      fieldEvent:'ID conservado de la fuente; NULL para claves derivadas SSN/NRCan', fieldTime:'Hora de origen UTC conservada', fieldYear:'Año UTC de origen',
      fieldLatitude:'Latitud reportada, grados', fieldLongitude:'Longitud reportada, grados', fieldMagnitude:'Magnitud reportada; sin conversión. NULL si no se suministró, nunca cero',
      fieldMagnitudeType:'Tipo literal; NULL si no se suministró', fieldDepth:'Sólo profundidad documentada en km; resto NULL',
      fieldCountry:'Clase terrestre de Natural Earth; outside/boundary explícitas', fieldProvider:'Distribuidor de los datos', fieldOrigin:'Agencia del origen cuando se suministró',
      fieldMagSource:'Agencia de magnitud cuando se suministró', fieldPlace:'Lugar según el proveedor; NULL si no lo da, como en el sur de California y GeoNet',
      fieldIdentifier:'Tipo de identificador conservado o derivado', fieldOriginal:'Campos raw_* y referencia/hash de fila disponibles, como JSON; resto en el paquete original',
      fieldLabel:'Nombre visible del catálogo', fieldSnapshot:'Versión o instantánea conservada', fieldSourceHash:'SHA-256 del paquete de registros',
      fieldManifestHash:'SHA-256 del manifiesto', fieldDepthUnit:'Unidad documentada de profundidad o NULL',
      exampleScope:'Los ejemplos se aplican a las filas que ya seleccionaste; no recuperan filas excluidas por los filtros.',
      evidencePreview:'Vista resumida; descarga el JSON para conservar la evidencia completa.',
      fieldAdmin:'Estado/provincia según polígono documentado; categorías admin1-* explícitas; NULL si no se cargó la capa', loadingBar:'Preparación de la selección SQL',
      tableLabel:'Filas devueltas por la consulta SQL', metadataLabel:'Evidencia del resultado SQL', group:'Grupo de análisis',
      groupHelp:'Un catálogo y un tipo literal de magnitud por respuesta. Los filtros del mapa siguen vigentes.', qSummary:'Resume mi selección',
      hSummary:'Filas, magnitudes y profundidades documentadas.', qAnnual:'Observa su evolución', hAnnual:'Conteos de filas por año UTC.', qRegions:'Explora las regiones',
      hRegions:'País o estado, conservando lo desconocido.', qRecords:'Consulta los registros', hRecords:'Las filas reales detrás de esta selección.', ask:'Obtener respuesta',
      advanced:'Editor SQL avanzado', advancedHelp:'Escribe tu propia consulta SELECT usando el mismo motor local.', typeUnknown:'Tipo no suministrado · NULL',
      emptyLiteral:'Cadena vacía literal', noGroup:'Sin filas seleccionadas', meanM:'Media de M reportada', rangeM:'Rango observado de M', meanDepth:'Profundidad media',
      sourceRows:'filas de origen', validM:'magnitudes válidas', validDepth:'profundidades en km documentadas', unknown:'desconocidos / NULL',
      summarySentence:'{count} filas de origen describen este grupo de catálogo y tipo exactos. No se fusionan en terremotos únicos.', summarySentenceOne:'Una fila de origen describe este grupo de catálogo y tipo exactos. No se fusiona con las filas de otros catálogos.', rangeTitle:'La magnitud, de menor a mayor',
      rangeHelp:'La banda muestra el mínimo y máximo observados. El marcador señala la media.', minimum:'Mínimo', maximum:'Máximo', meanMarker:'Media',
      depthTitle:'¿Cuántas profundidades se conocen?', depthHelp:'Sólo entran en la media los valores documentados en kilómetros. NULL conserva lo desconocido.', known:'Con unidad km',
      missing:'Sin dato en km', exactTable:'Ver la tabla exacta del resultado', annualTitle:'Cómo cambian los conteos de la selección',
      annualHelp:'Años entre la primera y la última fila de este grupo. Cero significa cero filas seleccionadas, no ausencia física de sismos.', yearAxis:'Año UTC',
      rowsAxis:'Filas de origen', regionTitle:'Dónde se agrupan las filas de origen',
      regionHelp:'Contención terrestre aproximada; mar, límites y categorías ausentes permanecen explícitos.', regionLevel:'Agrupar por', byCountry:'País / territorio',
      byAdmin:'Estado / provincia', regionTop:'Se muestran {shown} de {total} grupos. La tabla y las descargas conservan todos los grupos devueltos.',
      outside:'Fuera de polígonos terrestres', boundary:'Límite / superposición', invalid:'Coordenadas no válidas', notLoaded:'NULL · capa no cargada / no suministrada',
      emptySummary:'No hay filas para este grupo. Las medias y los rangos quedan en NULL; no se infiere ausencia física de sismos.',
      exMembership:'Inspeccionar miembros de copias exactas', membershipTable:'Miembros de grupos con más de una copia; los grupos de un miembro no aparecen',
      fieldExactGroup:'Clave del grupo de copias exactas; NULL si no se agrupó',
      fieldSourceCount:'Filas de origen seleccionadas representadas; 1 para registros sin agrupar o grupos de un miembro',
      fieldRepresentative:'Clave de la fila representante de records', fieldMember:'Clave cualificada de cada fila miembro conservada',
      fieldMemberIdentifier:'ID de registro usado en la clave miembro; puede ser local o derivado y no acredita un ID oficial de evento', representedRows:'filas de origen representadas',
      prepare:'Preparar {n} filas', prepareHelp:'Son muchas filas. Prepararlas en este navegador tarda unos segundos y ocupa memoria. Puedes cancelar cuando quieras.',
      tooMany:'SQL trabaja con selecciones de hasta {limit} filas. Esta tiene {n}. Acota el periodo, la magnitud o el país, o elige un solo catálogo.', idleAsk:'',
      staleAsk:'La selección cambió. Prepara sus filas para consultarla.', cancelledAsk:'Cancelado. Para seguir, prepara las filas otra vez.',
      timeoutAsk:'La consulta tardó más de {s} segundos y se detuvo. Simplifícala y prepara las filas otra vez.',
      prepareTimeout:'Preparar las filas tardó más de {s} segundos y se detuvo. Acota la selección o cierra otras pestañas, y vuelve a intentarlo.',
      engineFailed:'No se pudo descargar el motor SQL. Revisa la conexión y vuelve a intentarlo.', CAN:'Canadá', MEX:'México', USA:'Estados Unidos',
      states:'Descargando los estados y provincias…', statesFailed:'No se pudieron descargar los estados y provincias. Revisa la conexión y vuelve a intentarlo.',
      noMemory:'No alcanzó la memoria de este navegador. Acota la selección o cierra otras pestañas, y vuelve a intentarlo.', exMagnitudeNone:'Resumir magnitudes sin tipo',
      fieldEventType:'Tipo de evento literal del proveedor; NULL si no lo indica o si esta copia no lo guarda, como en USGS Mundo, donde todos son earthquake. GeoNet: earthquake, quarry blast (voladura de cantera) y otros. Sur de California: le (local), re (regional), ts (telesísmico), ex (explosión), e (el proveedor no lo explica)',
      fieldDetection:'Sólo en el catálogo QTM: network (catalogado por la red) o template (hallado por comparación con plantillas)'
    },
    en: {
      eyebrow:'FROM RECORDS TO ANSWERS', title:'What does this selection tell us?',
      intro:'Choose a question. Turn the verified rows in your map selection into an answer you can read, explore and retain.', runtime:'SQLite in the browser',
      local:'Local query · no server or Docker', selection:'Active selection', records:'source rows', catalogues:'catalogues', recordsOne:'source row', cataloguesOne:'catalogue',
      scope:'The editor uses the current selection, including its filters. Rows are not necessarily unique or independent earthquakes. Changing the map background or panning does not change this selection.',
      schema:'Explore the data schema', schemaHelp:'Names, types and meanings of the fields you can query.', columns:'Columns', type:'Type', meaning:'Meaning',
      editorTitle:'One question, one result', editorLabel:'SQL query',
      editorHelp:'One SELECT or WITH query. Press Ctrl + Enter to run. The session stays in memory and does not modify the original catalogues.', exampleLabel:'Examples to start with',
      useExample:'Use example', run:'Run query', cancel:'Cancel', idle:'Ready to query your selection.',
      unavailable:'Wait for data loading and verification to finish, or correct the filters.', importing:'Preparing the selection tables…', initializing:'Starting the local engine…',
      querying:'Running your query…', cancelled:'Query cancelled. You can run it again.', stale:'The selection changed. Run the query for an updated result.',
      error:'The query could not be completed.', timeout:'The query exceeded the time limit. Narrow its scope or simplify joins, then run it again.',
      engineMissing:'The SQL engine is not available yet. Reload the system and try again.', result:'Your answer', returned:'returned rows', returnedOne:'returned row',
      execution:'Query time', exportCsv:'Download CSV', exportJson:'Download JSON and evidence', none:'Start with a question',
      noneHelp:'Get a summary, follow annual counts or explore regions. Advanced SQL remains available below.',
      empty:'The query returned no rows. This does not establish physical absence of earthquakes.', previous:'← Previous', next:'Next →', page:'Page {page} of {pages}',
      range:'Rows {from}–{to} of {count}',
      truncated:'The {limit}-row limit was reached. More results exist; the table and downloads contain only the first {limit}. Use filters, aggregations or an explicit ORDER BY.',
      resultScope:'Aggregations query the entire selection. The table shows 50 rows per page; pagination does not change downloaded files.',
      nullHelp:'NULL means unknown or not supplied; it is not zero. CSV represents NULL as an empty field; JSON preserves null and value types.', evidence:'Query and result provenance',
      evidenceHelp:'The JSON download preserves executed SQL, filters, input hashes, selection keys and result limits.', saved:'File generated with this result and its stated scope.',
      rowsLoaded:'{loaded} of {total} rows prepared', notes:'Selection descriptives do not establish completeness, magnitude-scale homogeneity, hazard or probability.',
      exInspect:'Inspect source records', exCatalogues:'Count by catalogue', exYears:'Count by year', exMagnitude:'Summarize {type} magnitudes', exCountry:'Inspect country and depth',
      recordTable:'Selection rows · one row per retained source record', catalogTable:'Provenance of each selected catalogue', fieldRow:'Row order within the selection',
      fieldKey:'Catalogue-qualified record key', fieldCatalogue:'Catalogue identifier; relationship to catalogs', fieldEvent:'Retained source ID; NULL for derived SSN/NRCan keys',
      fieldTime:'Retained UTC origin time', fieldYear:'UTC origin year', fieldLatitude:'Reported latitude, degrees', fieldLongitude:'Reported longitude, degrees',
      fieldMagnitude:'Reported magnitude; no conversion. NULL when not supplied, never zero', fieldMagnitudeType:'Literal type; NULL when not supplied',
      fieldDepth:'Documented kilometre depth only; otherwise NULL', fieldCountry:'Natural Earth land class; explicit outside/boundary', fieldProvider:'Data distributor',
      fieldOrigin:'Origin agency when supplied', fieldMagSource:'Magnitude agency when supplied',
      fieldPlace:'Place as the provider writes it; NULL when it gives none, as in southern California and GeoNet', fieldIdentifier:'Retained or derived identifier kind',
      fieldOriginal:'Available raw_* fields and row reference/hash as JSON; other fields remain in the original package', fieldLabel:'Display name of the catalogue',
      fieldSnapshot:'Preserved version or snapshot', fieldSourceHash:'SHA-256 of the records package', fieldManifestHash:'SHA-256 of the manifest',
      fieldDepthUnit:'Documented depth unit or NULL', exampleScope:'Examples use the rows you have already selected; they do not recover rows excluded by filters.',
      evidencePreview:'Abbreviated preview; download JSON to retain the complete evidence.',
      fieldAdmin:'State/province from documented polygons; explicit admin1-* categories; NULL if the layer is not loaded', loadingBar:'Preparing the SQL selection',
      tableLabel:'Rows returned by the SQL query', metadataLabel:'SQL result evidence', group:'Analysis group',
      groupHelp:'One catalogue and one literal magnitude type per answer. Map filters still apply.', qSummary:'Summarize my selection',
      hSummary:'Rows, magnitudes and documented depths.', qAnnual:'Follow its evolution', hAnnual:'Source-row counts by UTC year.', qRegions:'Explore the regions',
      hRegions:'Country or state, with unknowns retained.', qRecords:'Inspect source records', hRecords:'The actual rows behind this selection.', ask:'Get answer',
      advanced:'Advanced SQL editor', advancedHelp:'Write your own SELECT query using the same local engine.', typeUnknown:'Type not supplied · NULL',
      emptyLiteral:'Literal empty string', noGroup:'No selected rows', meanM:'Mean reported M', rangeM:'Observed M range', meanDepth:'Mean depth', sourceRows:'source rows',
      validM:'valid magnitudes', validDepth:'documented km depths', unknown:'unknown / NULL',
      summarySentence:'{count} source rows describe this exact catalogue/type group. They are not merged into unique earthquakes.', summarySentenceOne:'One source row describes this exact catalogue/type group. It is not merged with the rows of other catalogues.', rangeTitle:'Magnitude, from lowest to highest',
      rangeHelp:'The band spans the observed minimum and maximum. The marker shows the mean.', minimum:'Minimum', maximum:'Maximum', meanMarker:'Mean',
      depthTitle:'How many depths are known?', depthHelp:'Only documented kilometre values enter the mean. NULL retains what is unknown.', known:'Documented km', missing:'No km value',
      exactTable:'View the exact result table', annualTitle:'How the selected counts change',
      annualHelp:'Years between the first and last row in this group. Zero means zero selected rows, not physical absence of earthquakes.', yearAxis:'UTC year', rowsAxis:'Source rows',
      regionTitle:'Where the source rows are grouped', regionHelp:'Approximate land containment; offshore, boundary and missing categories remain explicit.', regionLevel:'Group by',
      byCountry:'Country / territory', byAdmin:'State / province', regionTop:'Showing {shown} of {total} groups. The table and downloads retain every returned group.',
      outside:'Outside land polygons', boundary:'Boundary / overlap', invalid:'Invalid coordinates', notLoaded:'NULL · layer not loaded / not supplied',
      emptySummary:'No rows match this group. Means and ranges remain NULL; physical absence of earthquakes is not inferred.', exMembership:'Inspect exact-copy members',
      membershipTable:'Members of groups containing multiple copies; singleton groups are absent', fieldExactGroup:'Exact-copy group key; NULL when not grouped',
      fieldSourceCount:'Selected source rows represented; 1 for ungrouped records or singleton groups', fieldRepresentative:'Representative row key in records',
      fieldMember:'Qualified key of each preserved member row', fieldMemberIdentifier:'Record ID used in the member key; may be local or derived and need not be an official event ID',
      representedRows:'represented source rows', prepare:'Prepare {n} rows',
      prepareHelp:'These are many rows. Preparing them in this browser takes some seconds and uses memory. You can cancel at any time.',
      tooMany:'SQL works with selections of up to {limit} rows. This one has {n}. Narrow the period, the magnitude or the country, or choose a single catalogue.', idleAsk:'',
      staleAsk:'The selection changed. Prepare its rows to query it.', cancelledAsk:'Cancelled. To go on, prepare the rows again.',
      timeoutAsk:'The query took longer than {s} seconds and was stopped. Simplify it and prepare the rows again.',
      prepareTimeout:'Preparing the rows took longer than {s} seconds and was stopped. Narrow the selection or close other tabs, and try again.',
      engineFailed:'The SQL engine could not be downloaded. Check the connection and try again.', CAN:'Canada', MEX:'Mexico', USA:'United States',
      states:'Downloading the states and provinces…', statesFailed:'The states and provinces could not be downloaded. Check the connection and try again.',
      noMemory:'This browser ran out of memory. Narrow the selection or close other tabs, and try again.', exMagnitudeNone:'Summarize magnitudes without a type',
      fieldEventType:'Literal event type of the provider; NULL when it is not stated or this copy does not keep it, as in USGS World, where all are earthquake. GeoNet: earthquake, quarry blast and others. Southern California: le (local), re (regional), ts (teleseismic), ex (explosion), e (not explained by the provider)',
      fieldDetection:'Only in the QTM catalogue: network (catalogued by the network) or template (found by template matching)'
    }
  };
  const fields = [
    ['row_no','INTEGER','fieldRow'],['record_key','TEXT','fieldKey'],['catalogue_id','TEXT','fieldCatalogue'],['event_id','TEXT / NULL','fieldEvent'],
    ['time','TEXT','fieldTime'],['year','INTEGER','fieldYear'],['latitude','REAL','fieldLatitude'],['longitude','REAL','fieldLongitude'],
    ['mag','REAL / NULL','fieldMagnitude'],['mag_type','TEXT / NULL','fieldMagnitudeType'],['depth_km','REAL / NULL','fieldDepth'],['country_id','TEXT','fieldCountry'],['admin1_id','TEXT / NULL','fieldAdmin'],
    ['provider','TEXT','fieldProvider'],['location_source','TEXT / NULL','fieldOrigin'],['mag_source','TEXT / NULL','fieldMagSource'],['place','TEXT / NULL','fieldPlace'],
    ['identifier_kind','TEXT','fieldIdentifier'],['original_fields','TEXT / NULL','fieldOriginal'],
    ['exact_group_key','TEXT / NULL','fieldExactGroup'],['source_record_count','INTEGER','fieldSourceCount']
  ];
  // Only in selections with large catalogues.
  const kindFields = [['event_type','TEXT / NULL','fieldEventType'],['detection','TEXT / NULL','fieldDetection']];
  const catalogFields = [['catalogue_id','TEXT','fieldCatalogue'],['label','TEXT','fieldLabel'],['provider','TEXT','fieldProvider'],['snapshot','TEXT','fieldSnapshot'],['source_hash','TEXT','fieldSourceHash'],['manifest_hash','TEXT','fieldManifestHash'],['identifier_kind','TEXT','fieldIdentifier'],['depth_unit','TEXT / NULL','fieldDepthUnit']];
  const membershipFields = [['group_key','TEXT','fieldExactGroup'],['representative_key','TEXT','fieldRepresentative'],['member_key','TEXT','fieldMember'],['catalogue_id','TEXT','fieldCatalogue'],['source_event_id','TEXT','fieldMemberIdentifier']];
  const examples = [
    {label:'exInspect', sql:'SELECT catalogue_id, event_id, time, mag, mag_type,\n       depth_km, country_id, place, exact_group_key, source_record_count\nFROM records\nORDER BY time DESC\nLIMIT 100;'},
    {label:'exCatalogues', sql:'SELECT c.label, r.catalogue_id, COUNT(*) AS selected_rows,\n       SUM(r.source_record_count) AS represented_source_rows\nFROM records AS r\nLEFT JOIN catalogs AS c USING (catalogue_id)\nGROUP BY r.catalogue_id, c.label\nORDER BY selected_rows DESC;'},
    {label:'exYears', sql:'SELECT year, COUNT(*) AS selected_rows,\n       SUM(source_record_count) AS represented_source_rows\nFROM records\nGROUP BY year\nORDER BY year;'},
    {label:'exMagnitude', sql:"SELECT catalogue_id, mag_type, COUNT(*) AS selected_rows,\n       SUM(source_record_count) AS represented_source_rows,\n       AVG(mag) AS mean_magnitude,\n       MIN(mag) AS min_magnitude, MAX(mag) AS max_magnitude,\n       COUNT(depth_km) AS depths_with_km,\n       AVG(depth_km) AS mean_depth_km\nFROM records\nWHERE mag_type = 'mww'\nGROUP BY catalogue_id, mag_type;"},
    {label:'exCountry', sql:'SELECT catalogue_id, country_id, admin1_id,\n       COUNT(*) AS selected_rows, SUM(source_record_count) AS represented_source_rows,\n       COUNT(depth_km) AS depths_with_km\nFROM records\nGROUP BY catalogue_id, country_id, admin1_id\nORDER BY catalogue_id, selected_rows DESC;'},
    {label:'exMembership', sql:'SELECT r.exact_group_key, r.record_key AS representative_key,\n       r.source_record_count, m.member_key, m.catalogue_id, m.source_event_id\nFROM records AS r JOIN exact_membership AS m\n  ON m.group_key = r.exact_group_key AND m.representative_key = r.record_key\nWHERE r.source_record_count > 1\nORDER BY r.exact_group_key, m.member_key;'}
  ];
  function toCsv(columns, rows) {
    const cell = value => value === null || value === undefined ? '' : '"' + String(typeof value === 'object' ? JSON.stringify(value) : value).replace(/"/g,'""') + '"';
    return [columns,...rows].map(row => row.map(cell).join(',')).join('\r\n')+'\r\n';
  }
  function evidencePreview(value, depth = 0) {
    if (depth > 7) return '[nested evidence retained in JSON download]';
    if (typeof value === 'string') return value.length > 350 ? value.slice(0,347)+'…' : value;
    if (Array.isArray(value)) return value.length > 6 ? [...value.slice(0,3).map(v=>evidencePreview(v,depth+1)),{additional_items:value.length-3}] : value.map(v=>evidencePreview(v,depth+1));
    if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([k,v])=>[k,evidencePreview(v,depth+1)]));
    return value;
  }
  // What the explorer answers to a query that it does not accept, by its English words. SQLite's own messages exist only in English.
  const errors=[{en:'Enter one SELECT query.',es:'Escribe una consulta SELECT.'},{en:'SQL is limited to 20,000 characters.',es:'La consulta puede tener hasta 20,000 caracteres.'},{en:'Unclosed SQL comment.',es:'Falta cerrar un comentario.'},{en:'Unclosed SQL string or identifier.',es:'Falta cerrar unas comillas o un corchete.'},{en:'Only one SQL statement is allowed.',es:'Escribe una sola consulta.'},{en:'Only SELECT or WITH queries are available.',es:'La consulta debe empezar con SELECT o WITH.'},{en:'This explorer accepts read-only queries only.',es:'Aquí sólo se consulta: los datos no se pueden cambiar.'},{en:'Query output exceeds the 16 MB result limit. Select fewer columns or use a smaller LIMIT.',es:'El resultado pasa de 16 MB. Pide menos columnas o usa un LIMIT menor.'}];
  // Rows that load by themselves, and the most that the panel works with; fewer on a phone.
  const LIMITS=Object.freeze({auto:300000,most:2000000,phone:500000});
  const EXACT_UNIT='exact_source_record_groups';
  const offLand=['outside','boundary','invalid'];
  const countUnit=value=>typeof value==='string'?value:value?.evidence?.count_unit??'source_records';
  const exactMessages={
    es:{intro:'Elige una pregunta sobre los grupos de copias exactas de tu selección y conserva sus miembros y evidencia.',records:'grupos de copias exactas',recordsOne:'grupo de copias exactas',sourceRows:'grupos de copias exactas',rowsAxis:'Grupos de copias exactas',scope:'Cada fila representa un grupo de copias exactas, incluidos los grupos de un miembro. No identifica terremotos físicos únicos entre agencias. Los filtros actuales siguen vigentes.',recordTable:'Una fila representante por grupo de copias exactas, incluidos los de un miembro',fieldKey:'Clave cualificada del registro representante',groupHelp:'Un catálogo representante y un tipo literal de magnitud por respuesta. Los filtros siguen vigentes.',hSummary:'Grupos de copias exactas, magnitudes y profundidades documentadas.',hAnnual:'Conteos de grupos de copias exactas por año UTC.',hRecords:'Representantes de los grupos; los miembros se consultan en el ejemplo SQL.',summarySentence:'{count} grupos de copias exactas describen este grupo de catálogo representante y tipo literal. No son eventos físicos únicos entre agencias.',summarySentenceOne:'Un grupo de copias exactas describe este grupo de catálogo representante y tipo literal. No es un evento físico único entre agencias.',annualHelp:'Años entre el primer y el último grupo seleccionado. Cero significa cero grupos seleccionados, no ausencia física de sismos.',regionTitle:'Dónde se agrupan las copias exactas',rowsLoaded:'{loaded} de {total} grupos preparados'},
    en:{intro:'Choose a question about the exact-copy groups in your selection and retain their members and evidence.',records:'exact-copy groups',recordsOne:'exact-copy group',sourceRows:'exact-copy groups',rowsAxis:'Exact-copy groups',scope:'Each row represents an exact-copy group, including singleton groups. It does not identify unique physical earthquakes across agencies. Current filters still apply.',recordTable:'One representative row per exact-copy group, including singletons',fieldKey:'Qualified key of the representative record',groupHelp:'One representative catalogue and one literal magnitude type per answer. Map filters still apply.',hSummary:'Exact-copy groups, magnitudes and documented depths.',hAnnual:'Exact-copy group counts by UTC year.',hRecords:'Group representatives; inspect their members with the SQL example.',summarySentence:'{count} exact-copy groups describe this representative-catalogue and literal-type group. They are not unique physical events across agencies.',summarySentenceOne:'One exact-copy group describes this representative-catalogue and literal-type group. It is not a unique physical event across agencies.',annualHelp:'Years between the first and last selected group. Zero means zero selected groups, not physical absence of earthquakes.',regionTitle:'Where exact-copy groups are located',rowsLoaded:'{loaded} of {total} groups prepared'}
  };
  const scopedMessages=(language,unit)=>countUnit(unit)===EXACT_UNIT?{...words(messages,language),...words(exactMessages,language)}:words(messages,language);
  const finite = value => typeof value==='number' && Number.isFinite(value);
  const questions=[['summary','qSummary','hSummary','M4 25V15h5v10m5 0V5h5v20m5 0V10h5v15'],['annual','qAnnual','hAnnual','M4 4v23h25M7 21l7-10 7 5 8-11'],['regions','qRegions','hRegions','M3 7l8-4 10 5 8-4v21l-8 4-10-5-8 4ZM11 3v21m10-16v21'],['records','qRecords','hRecords','M5 3h22v26H5ZM10 10h12m-12 6h12m-12 6h9']];
  const questionIcon=q=>`<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="${q[3]}"/></svg>`;
  function guidedGroups(context){
    // A selection with large catalogues already knows how many rows each group has.
    const groups=new Map();for(const row of context?.groups?.()||context?.records||[]){const type=row.mag_type===undefined?null:row.mag_type,key=JSON.stringify([row.catalogue_id,type]);if(!groups.has(key))groups.set(key,{key,catalogue_id:row.catalogue_id,mag_type:type,count:0});groups.get(key).count+=row.count??1;}
    return [...groups.values()].sort((a,b)=>b.count-a.count||a.key.localeCompare(b.key));
  }
  function groupPredicate(group,alias=''){
    if(!group||group.catalogue_id==null)return '0';const p=alias?alias+'.':'',quote=v=>"'"+String(v).replace(/'/g,"''")+"'";
    return p+'catalogue_id = '+quote(group.catalogue_id)+' AND '+p+'mag_type '+(group.mag_type===null?'IS NULL':'= '+quote(group.mag_type));
  }
  function buildGuidedQuery(question,group,level='country',unit='source_records'){
    const where=groupPredicate(group),grouped=countUnit(unit)===EXACT_UNIT,label=grouped?'selected_rows':'source_rows';
    if(question==='summary')return 'SELECT COUNT(*) AS '+label+', '+(grouped?'COALESCE(SUM(source_record_count),0) AS represented_source_rows,\n       ':'')+'COUNT(mag) AS magnitude_n,\n       AVG(mag) AS mean_magnitude, MIN(mag) AS min_magnitude,\n       MAX(mag) AS max_magnitude, COUNT(depth_km) AS depths_with_km,\n       AVG(depth_km) AS mean_depth_km\nFROM records\nWHERE '+where+';';
    if(question==='annual')return 'WITH RECURSIVE years(year) AS (\n  SELECT MIN(year) FROM records WHERE '+where+'\n  UNION ALL SELECT year + 1 FROM years\n  WHERE year < (SELECT MAX(year) FROM records WHERE '+where+')\n)\nSELECT years.year, COUNT(r.row_no) AS '+label+(grouped?', COALESCE(SUM(r.source_record_count),0) AS represented_source_rows':'')+'\nFROM years LEFT JOIN records AS r ON r.year = years.year\n AND '+groupPredicate(group,'r')+'\nWHERE years.year IS NOT NULL\nGROUP BY years.year ORDER BY years.year;';
    if(question==='regions'){const field=level==='admin1'?', admin1_id':'';return 'SELECT country_id'+field+', COUNT(*) AS '+label+',\n       '+(grouped?'SUM(source_record_count) AS represented_source_rows,\n       ':'')+'COUNT(depth_km) AS depths_with_km\nFROM records WHERE '+where+'\nGROUP BY country_id'+field+'\nORDER BY '+label+' DESC, country_id'+field+';';}
    if(question==='records')return 'SELECT row_no, event_id, time, mag, mag_type, depth_km,\n       country_id, admin1_id, place'+(grouped?', exact_group_key, source_record_count':'')+'\nFROM records WHERE '+where+'\nORDER BY time DESC, row_no;';
    throw Error('Unknown guided question');
  }
  const resultObjects=result=>result.rows.map(row=>Object.fromEntries(result.columns.map((name,i)=>[name,row[i]])));
  function summaryFromResult(result){
    const r=resultObjects(result)[0];if(!r)return null;const n=r.selected_rows??r.source_rows,m=r.magnitude_n,d=r.depths_with_km;
    if(![n,m,d].every(v=>Number.isInteger(v)&&v>=0)||m>n||d>n)throw Error('Inconsistent guided count result');
    const summary={count:n,magnitude_n:m,mean_magnitude:finite(r.mean_magnitude)?r.mean_magnitude:null,minimum:finite(r.min_magnitude)?r.min_magnitude:null,maximum:finite(r.max_magnitude)?r.max_magnitude:null,depth_n:d,mean_depth_km:finite(r.mean_depth_km)?r.mean_depth_km:null,unknown_magnitudes:n-m,unknown_depths:n-d};
    if(Object.hasOwn(r,'represented_source_rows'))summary.represented_source_rows=r.represented_source_rows;
    return summary;
  }
  // The width of a number in the charts, whose letters are Arial.
  const numberWidth=(text,size)=>[...text].reduce((sum,c)=>sum+(/\d/.test(c)?.556:.278)*size,0);
  // The approximate width of a name, in times the size of its letters.
  const nameWidth=text=>[...text].length*.53;
  const shortened=(text,limit)=>{if(nameWidth(text)<=limit)return text;let kept='';for(const c of text){if(nameWidth(kept+c)>limit-1.6)break;kept+=c;}return kept+'…';};
  // The page has each chart in three widths and shows the one that leaves its letters readable. In the narrowest the names go above the bars.
  const CHART_WIDTHS=[440,700,980];
  function guidedChart(question,result,language='en',level='country',unit='source_records',nameOf=()=>'',width=980){
    const m=scopedMessages(language,unit),rows=resultObjects(result).map(r=>({...r,source_rows:r.selected_rows??r.source_rows})),num=n=>finite(n)?n.toLocaleString(language,{maximumFractionDigits:3}):'NULL';if(!rows.length)return '';
    if(question==='annual'){
      const max=Math.max(1,...rows.map(r=>r.source_rows)),left=Math.max(width<700?42:66,16+numberWidth(num(max),18)),right=width-(width<700?26:40),top=40,bottom=275,step=(right-left)/rows.length;
      let s=`<svg viewBox="0 0 ${width} 340" role="img" aria-label="${esc(m.annualTitle)}"><title>${esc(m.annualTitle)}</title><desc>${esc(m.annualHelp)}</desc><g fill="currentColor" font-family="Arial,sans-serif">`;
      for(const v of new Set([0,1,2,3,4].map(k=>Math.round(max*k/4)))){const y=bottom-(bottom-top)*v/max;s+=`<path d="M${left} ${y}H${right}" stroke="currentColor" opacity=".12"/><text x="${left-12}" y="${y+6}" text-anchor="end" font-size="18">${num(v)}</text>`;}
      // The last year is always written, and another one only where it leaves it free.
      const stride=Math.max(1,Math.ceil(rows.length/Math.min(10,Math.floor((right-left)/66))));rows.forEach((r,i)=>{const x=left+step*(i+.5),h=(bottom-top)*r.source_rows/max,w=Math.min(72,step*.6);s+=`<rect x="${x-w/2}" y="${bottom-h}" width="${w}" height="${h}" rx="4" fill="var(--sql-accent,#1b7392)"><title>${r.year}: ${r.source_rows} ${esc(m.sourceRows)}</title></rect>`;if(i===rows.length-1||i%stride===0&&(rows.length-1-i)*step>50)s+=`<text x="${x}" y="306" text-anchor="middle" font-size="18">${r.year}</text>`;});
      return s+`<text x="${left}" y="22" font-size="17">${esc(m.rowsAxis)}</text><text x="${(left+right)/2}" y="335" text-anchor="middle" font-size="18">${esc(m.yearAxis)}</text></g></svg>`;
    }
    if(question==='regions'){
      const shown=rows.slice(0,8),max=Math.max(1,...shown.map(r=>r.source_rows)),beside=width>=700,from=beside?310:0,widest=Math.min(width-from-(beside?80:0),width-from-20-numberWidth(num(max),19)),limit=beside?15.4:(width-4)/17;
      const country=id=>m[id]||nameOf('country_id',id)||String(id);
      // A state says its country when there are several.
      const several=new Set(rows.map(r=>r.country_id).filter(id=>!offLand.includes(id))).size>1,state=r=>offLand.includes(r.country_id)?country(r.country_id):(nameOf('admin1_id',r.admin1_id)||String(r.admin1_id))+(several&&r.country_id?' · '+country(r.country_id):'');
      // When both do not fit in a line, the country goes below: it can be all that tells two bars from each other.
      const lines=label=>{const at=nameWidth(label)>limit?label.lastIndexOf(' · '):-1;return at<0?[shortened(label,limit)]:[shortened(label.slice(0,at),limit),label.slice(at+3)];};
      let y=10,bars='';
      for(const r of shown){
        const id=level==='admin1'?r.admin1_id:r.country_id,label=id===null?m.notLoaded:level==='admin1'?state(r):country(id),[name,below]=lines(label),w=widest*r.source_rows/max,x=beside?6:2,bar=beside?y:y+(below?40:23);
        bars+=`<text x="${x}" y="${y+(beside?20:15)}" font-size="${beside?18:17}"><title>${esc(label)}</title>${esc(name)}${below?`<tspan x="${x}" dy="17" font-size="14">${esc(below)}</tspan>`:''}</text><rect x="${from}" y="${bar}" width="${w}" height="${beside?31:22}" rx="${beside?6:4}" fill="var(--sql-accent,#1b7392)"/><text x="${from+w+(beside?16:10)}" y="${bar+(beside?22:18)}" font-size="19" font-weight="700">${num(r.source_rows)}</text>`;
        y+=beside?55:below?77:60;
      }
      return `<svg viewBox="0 0 ${width} ${y+10}" role="img" aria-label="${esc(m.regionTitle)}"><title>${esc(m.regionTitle)}</title><desc>${esc(m.regionHelp)}</desc><g fill="currentColor" font-family="Arial,sans-serif">${bars}</g></svg>`;
    }return '';
  }
  function mount(element, options = {}) {
    if (!element || typeof options.getContext !== 'function') throw new Error('SQL panel requires an element and getContext()');
    const doc = element.ownerDocument, win = doc.defaultView || host;
    const state = {context:null, result:null, page:0, busy:false, phase:'idle', token:0, loadedKey:null, client:null, invalidated:false, destroyed:false, progress:null, groups:[], grouped:null, groupKey:null, question:'summary', regionLevel:'country', agreed:null, evidence:null, named:'', focus:'', detail:'', seconds:0, timer:0, typed:false, untouched:false, waiting:null};
    let language = options.getLanguage?.() || 'es';
    const t = (key, values = {}) => Object.entries(values).reduce((s,[k,v])=>s.replaceAll('{'+k+'}',String(v)),scopedMessages(language,state.context)[key] ?? key);
    const fmt = n => Number(n || 0).toLocaleString(language);
    element.classList.add('sql-workspace');
    element.innerHTML = `<header class="sql-heading"><div><p class="sql-eyebrow" data-sql-text="eyebrow"></p><h2 data-sql-text="title"></h2><p data-sql-text="intro"></p></div><div class="sql-runtime"><span class="sql-runtime-dot" aria-hidden="true"></span><strong data-sql-text="runtime"></strong><small data-sql-text="local"></small></div></header>
<section class="sql-selection"><div><span data-sql-text="selection"></span><p class="sql-selection-label"></p></div><div class="sql-selection-count"><strong class="sql-row-count">—</strong><span data-sql-text="records"></span></div><div class="sql-selection-count"><strong class="sql-catalog-count">—</strong><span data-sql-text="catalogues"></span></div></section>
<section class="sql-prepare" hidden><p class="sql-prepare-text" role="status"></p><button type="button" class="sql-prepare-run primary"></button></section>
<section class="sql-guided-controls"><div class="sql-question-grid"></div><div class="sql-group-row"><label class="sql-group-label"><span data-sql-text="group"></span><select class="sql-group-select"></select></label><p data-sql-text="groupHelp"></p><label class="sql-region-label" hidden><span data-sql-text="regionLevel"></span><select class="sql-region-level"><option value="country" data-sql-text="byCountry"></option><option value="admin1" data-sql-text="byAdmin"></option></select></label><button type="button" class="sql-guided-run primary" data-sql-text="ask"></button></div><div class="sql-live-row" tabindex="-1"><span class="sql-query-status" role="status" aria-live="polite"></span><button type="button" class="sql-cancel" data-sql-text="cancel" disabled></button><progress class="sql-import-progress" max="1" value="0" hidden></progress></div></section>
<section class="sql-result-card"><div class="sql-answer-heading"><p class="sql-eyebrow" data-sql-text="result"></p><div class="sql-result-summary" hidden></div></div><div class="sql-result-visual"></div><p class="sql-truncation" role="status" hidden></p><details class="sql-exact-table"><summary data-sql-text="exactTable"></summary><div class="sql-result-content"></div><div class="sql-pagination" hidden><button type="button" class="sql-prev" data-sql-text="previous"></button><span class="sql-page-status" aria-live="polite"></span><button type="button" class="sql-next" data-sql-text="next"></button></div></details><div class="sql-downloads"><button type="button" class="sql-export-csv" data-sql-text="exportCsv" disabled></button><button type="button" class="sql-export-json" data-sql-text="exportJson" disabled></button></div><p class="sql-null-note" data-sql-text="nullHelp"></p><details class="sql-evidence" hidden><summary data-sql-text="evidence"></summary><p data-sql-text="evidenceHelp"></p><pre class="sql-evidence-json"></pre></details></section>
<div class="sql-advanced-area"><details class="sql-advanced"><summary><strong data-sql-text="advanced"></strong><small data-sql-text="advancedHelp"></small></summary><div class="sql-query-card"><label class="sql-example-label"><span data-sql-text="exampleLabel"></span><select class="sql-examples"></select></label><button type="button" class="sql-use-example" data-sql-text="useExample"></button><form class="sql-query-form"><label class="sql-editor-label"><span data-sql-text="editorLabel"></span><textarea class="sql-editor" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" rows="8" aria-describedby="seismicSqlEditorHelp"></textarea></label><p id="seismicSqlEditorHelp" class="sql-editor-help" data-sql-text="editorHelp"></p><button type="submit" class="sql-run primary" data-sql-text="run"></button></form></div></details><details class="sql-schema"><summary><strong data-sql-text="schema"></strong><small data-sql-text="schemaHelp"></small></summary><div class="sql-schema-tables"></div></details></div><p class="sql-scope" data-sql-text="scope"></p><p class="sql-limits" data-sql-text="notes"></p>`;
    const $ = selector => element.querySelector(selector);
    const editor = $('.sql-editor'), status = $('.sql-query-status');
    editor.value = examples[0].sql;
    const metricValue=(n,places=3)=>finite(n)?n.toLocaleString(language,{maximumFractionDigits:places}):'NULL';
    const activeGroup=()=>state.groups.find(g=>g.key===state.groupKey)||null;
    // The rows of a selection, and what it needs before its questions: nothing, the button (`ask`) or fewer rows (`over`).
    const rowsOf=context=>context?.count??context?.records?.length??0;
    const mostRows=()=>win.matchMedia?.('(pointer: coarse)').matches&&Math.min(win.screen.width,win.screen.height)<768?LIMITS.phone:LIMITS.most;
    function gate(){
      const context=state.context,n=rowsOf(context);
      if(!context||context.ready===false||context.key===state.loadedKey)return '';
      return n>mostRows()?'over':n>LIMITS.auto&&context.key!==state.agreed?'ask':'';
    }
    // The name of a code of the tables, in the language of the page.
    const codeName=(column,id)=>{
      if(id===null||id===undefined||!['catalogue_id','provider','country_id','admin1_id'].includes(column))return '';
      const name=column==='catalogue_id'?catalogName({catalogue_id:id}):column==='country_id'&&words(messages,language)[id]||options.getName?.(column,id);
      return name&&name!==id?name:'';
    };
    function catalogName(group){const names={'usgs-na-2020-2025':{es:'USGS · Norteamérica',en:'USGS · North America'},'usgs-mx-historical':{es:'USGS · región de México',en:'USGS · Mexico region'},'ssn-mx-historical':{es:'SSN / UNAM · México',en:'SSN / UNAM · Mexico'},'nrcan-ca-historical':{es:'NRCan / GSC · Canadá',en:'NRCan / GSC · Canada'},'comcat-global':{es:'USGS · Mundo',en:'USGS · World'},'scsn-hs2011':{es:'SCEDC · Sur de California 1981–2011',en:'SCEDC · Southern California 1981–2011'},'scsn-gc2025':{es:'SCEDC · Sur de California 1981–2025',en:'SCEDC · Southern California 1981–2025'},'scedc-qtm':{es:'SCEDC · QTM, sur de California',en:'SCEDC · QTM, southern California'},'geonet-nz':{es:'GeoNet · Nueva Zelanda',en:'GeoNet · New Zealand'}};if(names[group?.catalogue_id])return words(names[group.catalogue_id],language);const c=state.context?.catalogs?.find(c=>(c.catalogue_id??c.id)===group?.catalogue_id),label=c?.label;return typeof label==='object'?(words(label,language)||group.catalogue_id):(label||group?.catalogue_id||t('noGroup'));}
    const typeName=group=>group?.mag_type===null?t('typeUnknown'):group?.mag_type===''?t('emptyLiteral'):String(group?.mag_type??'NULL');
    function showQuestions(){
      $('.sql-question-grid').innerHTML=questions.map(q=>`<button type="button" class="sql-question${state.question===q[0]?' is-active':''}" data-question="${q[0]}" aria-pressed="${state.question===q[0]}"><span>${questionIcon(q)}</span><strong>${esc(t(q[1]))}</strong><small>${esc(t(q[2]))}</small></button>`).join('');
      for(const button of element.querySelectorAll('[data-question]'))button.addEventListener('click',()=>{state.focus=`[data-question="${button.dataset.question}"]`;runGuided(button.dataset.question);});
      // The page has already counted them, so this prepares nothing. Before the button the examples need them, and after Cancel the chosen one stays.
      if(state.grouped!==state.context){state.grouped=state.context;state.groups=guidedGroups(state.context);}
      if(!state.groups.some(g=>g.key===state.groupKey))state.groupKey=state.groups[0]?.key||null;
      $('.sql-group-select').innerHTML=state.groups.length?state.groups.map(g=>`<option value="${esc(g.key)}"${g.key===state.groupKey?' selected':''}>${esc(catalogName(g))} · ${esc(typeName(g))} · n=${fmt(g.count)}</option>`).join(''):`<option value="">${esc(t('noGroup'))}</option>`;
      $('.sql-region-label').hidden=state.question!=='regions';
      const list=ownExamples(),chosen=Math.min(Number($('.sql-examples').value)||0,list.length-1);
      $('.sql-examples').innerHTML=list.map((example,i)=>`<option value="${i}">${esc(example.name)}</option>`).join('');$('.sql-examples').value=String(chosen);
    }
    // The examples that have an answer in this selection. The one of magnitudes takes the most frequent type when there is no mww, and only grouped selections have exact copies.
    function ownExamples(){
      const counts=new Map();for(const g of state.groups)counts.set(g.mag_type,(counts.get(g.mag_type)||0)+g.count);
      const type=counts.has('mww')||!counts.size?'mww':[...counts].sort((a,b)=>(b[0]!==null)-(a[0]!==null)||b[1]-a[1])[0][0];
      return examples.filter(example=>!(state.context?.large&&example.label==='exMembership')).map(example=>example.label!=='exMagnitude'?{...example,name:t(example.label)}
        :{sql:type==='mww'?example.sql:example.sql.replace("mag_type = 'mww'",'mag_type '+(type===null?'IS NULL':"= '"+type.replace(/'/g,"''")+"'")),name:type===null?t('exMagnitudeNone'):t('exMagnitude',{type})});
    }
    function summaryVisual(result){
      const m=summaryFromResult(result),g=result.guided.group;
      const metric=(label,value,detail,cls='')=>`<article class="sql-metric ${cls}"><span>${esc(label)}</span><strong>${esc(value)}</strong><small>${esc(detail)}</small></article>`;
      let html=`<div class="sql-answer-context"><span>${esc(catalogName(g))}</span><strong>${esc(typeName(g))}</strong></div><p class="sql-answer-sentence">${esc(t(m.count===1?'summarySentenceOne':'summarySentence',{count:fmt(m.count)}))}</p><div class="sql-metrics">`+
        metric(t('rowsAxis'),fmt(m.count),t('sourceRows'),'sql-metric-primary')+
        (m.represented_source_rows!==undefined?metric(t('representedRows'),fmt(m.represented_source_rows),t('fieldSourceCount')):'')+
        metric(t('meanM'),metricValue(m.mean_magnitude),`${fmt(m.magnitude_n)} ${t('validM')} · ${fmt(m.unknown_magnitudes)} ${t('unknown')}`)+
        metric(t('rangeM'),m.minimum===null?'NULL':metricValue(m.minimum,2)+' — '+metricValue(m.maximum,2),t('minimum')+' → '+t('maximum'))+
        metric(t('meanDepth'),m.mean_depth_km===null?'NULL':metricValue(m.mean_depth_km,2)+' km',`${fmt(m.depth_n)} ${t('validDepth')} · ${fmt(m.unknown_depths)} ${t('unknown')}`)+'</div>';
      if(!m.count)return html+`<p class="sql-zero-note">${esc(t('emptySummary'))}</p>`;
      let range=`<p class="sql-zero-note">NULL</p>`;
      if(m.minimum!==null&&m.minimum===m.maximum){
        range=`<svg viewBox="0 0 420 118" role="img" aria-label="${esc(t('rangeTitle'))}"><title>${esc(t('rangeTitle'))}</title><path d="M35 60H385" stroke="var(--line,#ccd9df)" stroke-width="7" stroke-linecap="round"/><circle cx="210" cy="60" r="11" fill="var(--sql-accent,#1b7392)"/><g fill="currentColor" font-family="Arial,sans-serif" text-anchor="middle"><text x="210" y="34" font-size="19" font-weight="700">${esc(metricValue(m.minimum))}</text><text x="210" y="98" font-size="14">${esc(t('minimum'))} = ${esc(t('meanMarker'))} = ${esc(t('maximum'))}</text></g></svg>`;
      }else if(m.minimum!==null&&m.maximum!==null&&m.mean_magnitude!==null){
        const span=Math.max(.5,m.maximum-m.minimum),lo=m.minimum-span*.15,hi=m.maximum+span*.15,at=v=>35+(v-lo)/(hi-lo)*350;
        range=`<svg viewBox="0 0 420 118" role="img" aria-label="${esc(t('rangeTitle'))}"><title>${esc(t('rangeTitle'))}</title><desc>${esc(t('rangeHelp'))}</desc><path d="M35 60H385" stroke="var(--line,#ccd9df)" stroke-width="8" stroke-linecap="round"/><path d="M${at(m.minimum)} 60H${at(m.maximum)}" stroke="var(--sql-accent,#1b7392)" stroke-width="8" stroke-linecap="round"/><circle cx="${at(m.mean_magnitude)}" cy="60" r="10" fill="var(--sql-highlight,#b85c31)" stroke="var(--paper,#fff)" stroke-width="3"/><g fill="currentColor" font-family="Arial,sans-serif" text-anchor="middle"><text x="${at(m.mean_magnitude)}" y="21" font-size="18" font-weight="700">${esc(metricValue(m.mean_magnitude))}</text><text x="${at(m.mean_magnitude)}" y="39" font-size="14">${esc(t('meanMarker'))}</text><text x="${at(m.minimum)}" y="91" font-size="17" font-weight="700">${esc(metricValue(m.minimum,2))}</text><text x="${at(m.minimum)}" y="109" font-size="14">${esc(t('minimum'))}</text><text x="${at(m.maximum)}" y="91" font-size="17" font-weight="700">${esc(metricValue(m.maximum,2))}</text><text x="${at(m.maximum)}" y="109" font-size="14">${esc(t('maximum'))}</text></g></svg>`;
      }
      const known=m.depth_n/m.count,percent=(known*100).toLocaleString(language,{maximumFractionDigits:1});
      return html+`<div class="sql-summary-visuals"><article><h4>${esc(t('rangeTitle'))}</h4>${range}<p>${esc(t('rangeHelp'))}</p></article><article><h4>${esc(t('depthTitle'))}</h4><div class="sql-depth-visual"><svg viewBox="0 0 160 160" role="img" aria-label="${esc(fmt(m.depth_n)+' '+t('validDepth')+'; '+fmt(m.unknown_depths)+' '+t('unknown'))}"><circle cx="80" cy="80" r="61" fill="none" stroke="var(--line,#ccd9df)" stroke-width="14"/><circle cx="80" cy="80" r="61" fill="none" stroke="var(--sql-accent,#1b7392)" stroke-width="14" pathLength="100" stroke-dasharray="${known*100} 100" transform="rotate(-90 80 80)"/><text x="80" y="83" text-anchor="middle" fill="currentColor" font-size="27" font-family="Arial,sans-serif" font-weight="700">${esc(percent)}%</text><text x="80" y="105" text-anchor="middle" fill="currentColor" font-size="12" font-family="Arial,sans-serif">${esc(t('known'))}</text></svg><dl><div><dt>${esc(t('known'))}</dt><dd>${fmt(m.depth_n)}</dd></div><div><dt>${esc(t('missing'))}</dt><dd>${fmt(m.unknown_depths)} <span>NULL</span></dd></div></dl></div><p>${esc(t('depthHelp'))}</p></article></div>`;
    }
    function showVisualResult(result){
      const visual=$('.sql-result-visual');$('.sql-exact-table').hidden=!result;$('.sql-downloads').hidden=!result;$('.sql-null-note').hidden=!result;
      if(!result){visual.innerHTML=`<div class="sql-empty">${questionIcon(questions[0])}<h4>${esc(t('none'))}</h4><p>${esc(t('noneHelp'))}</p></div>`;return;}
      const question=result.guided?.question;
      if(question==='summary'){visual.innerHTML=summaryVisual(result);return;}
      if(question==='annual'||question==='regions'){
        const title=question==='annual'?'annualTitle':'regionTitle',help=question==='annual'?'annualHelp':'regionHelp';
        visual.innerHTML=`<div class="sql-answer-context"><span>${esc(catalogName(result.guided.group))}</span><strong>${esc(typeName(result.guided.group))}</strong></div><article class="sql-guided-chart"><h4>${esc(t(title))}</h4>${result.rows.length?CHART_WIDTHS.map(width=>`<div class="sql-chart-${width}">${guidedChart(question,result,language,result.guided.regionLevel,countUnit(result.evidence?{evidence:result.evidence}:state.context),codeName,width)}</div>`).join(''):`<p class="sql-zero-note">${esc(t('empty'))}</p>`}<p>${esc(t(help))}</p>${question==='regions'?`<p>${esc(t('regionTop',{shown:Math.min(8,result.rows.length),total:result.rows.length}))}</p>`:''}</article>`;
      }else visual.innerHTML=`<p class="sql-answer-sentence">${fmt(result.rows.length)} ${esc(t(result.rows.length===1?'returnedOne':'returned'))}</p><p class="sql-result-scope">${esc(t('resultScope'))}</p>`;
    }
    // A text that is read aloud is written only when it changes.
    const say = (node, text) => {if (node.textContent !== text) node.textContent = text;};
    function setStatus(phase, detail = '') {
      state.phase = phase;state.detail = phase === 'error' ? detail : '';
      const known = ['idle','unavailable','importing','initializing','querying','cancelled','stale','timeout','prepareTimeout','engineMissing','engineFailed','noMemory','states','statesFailed','saved'].includes(phase) ? phase : 'error', wait = gate();
      // Before the rows are prepared, what the reader can do next is another thing. With too many rows, the box above says it.
      const key = wait && Object.hasOwn(messages.es,known+'Ask') ? known+'Ask' : known;
      say(status, wait==='over' || key==='idle'&&state.result ? '' : t(key,{s:state.seconds})+(detail ? ' '+words(errors.find(error=>error.en===detail)||{en:detail},language) : ''));
      status.classList.toggle('sql-status-error', ['error','timeout','prepareTimeout','engineMissing','engineFailed','noMemory','statesFailed'].includes(known));
    }
    function showGate() {
      const wait = gate(), rows = rowsOf(state.context), n = fmt(rows);
      // While the button's rows are being prepared, the progress and Cancel take its place: the questions come with the first answer.
      const preparing = state.busy && rows > LIMITS.auto && state.context.key !== state.loadedKey;
      $('.sql-prepare').hidden = !wait;$('.sql-prepare-run').hidden = wait !== 'ask';
      for (const part of ['.sql-question-grid','.sql-group-row','.sql-result-card']) $(part).hidden = Boolean(wait) || preparing;
      say($('.sql-prepare-text'), !wait ? '' : wait === 'ask' ? t('prepareHelp') : t('tooMany',{limit:fmt(mostRows()),n}));
      $('.sql-prepare-run').textContent = t('prepare',{n});
      return wait;
    }
    // The control in use is disabled or drawn again while the panel works. When it ends, the focus returns there.
    function returnFocus() {
      const active = doc.activeElement;
      if (state.focus && (!active || active === doc.body || active.matches?.('.sql-cancel,.sql-live-row'))) element.querySelector(gate()==='ask' ? '.sql-prepare-run' : state.focus)?.focus({preventScroll:true});
      state.focus = '';
    }
    function setBusy(busy) {
      state.busy = busy; const wait = showGate(); $('.sql-run').disabled = busy || !!wait || state.context?.ready === false || !state.context;
      for(const control of element.querySelectorAll('.sql-question,.sql-guided-run,.sql-group-select,.sql-region-level'))control.disabled=busy||state.context?.ready===false||!state.context;
      $('.sql-cancel').disabled = !busy; editor.readOnly = busy; $('.sql-use-example').disabled = busy; $('.sql-examples').disabled = busy;
      $('.sql-cancel').hidden=!busy;
      $('.sql-export-csv').disabled = busy || !state.result; $('.sql-export-json').disabled = busy || !state.result;
      element.setAttribute('aria-busy', String(busy));
      if (!busy) $('.sql-import-progress').hidden = true;
    }
    function showSchema() {
      const schema = (name,desc,list,open) => `<details ${open?'open':''}><summary><code>${name}</code><small>${esc(t(desc))}</small></summary><div class="sql-schema-scroll"><table><thead><tr><th>${esc(t('columns'))}</th><th>${esc(t('type'))}</th><th>${esc(t('meaning'))}</th></tr></thead><tbody>${list.map(([name,type,label])=>`<tr><td><code>${name}</code></td><td><code>${type}</code></td><td>${esc(t(label))}</td></tr>`).join('')}</tbody></table></div></details>`;
      $('.sql-schema-tables').innerHTML = schema('records','recordTable',state.context?.large?[...fields,...kindFields]:fields,true)+schema('catalogs','catalogTable',catalogFields,false)+schema('exact_membership','membershipTable',membershipFields,false);
    }
    function showSelection() {
      const context = state.context, known = Boolean(context) && context.ready !== false;
      const show = (count,label,n) => {$(count).textContent = known ? fmt(n) : '—';$(`[data-sql-text="${label}"]`).textContent = t(known && n === 1 ? label+'One' : label);};
      $('.sql-selection-label').textContent = context?.selectionLabel || '—';
      show('.sql-row-count','records',known && rowsOf(context)); show('.sql-catalog-count','catalogues',context?.catalogs?.length);
    }
    function resultEvidence() {
      if (!state.result) return null;
      const result = state.result,unit=countUnit({evidence:result.evidence});
      return {schema:'seismic-sql-result/1',created_utc:result.created_utc,engine:'SQLite in browser memory',count_unit:unit,sql:result.sql,guided_question:copy(result.guided),selection_key:result.selectionKey,selection_label:result.selectionLabel,input_evidence:copy(result.evidence),result:{columns:[...result.columns],rows:result.rows.map(row=>[...row]),returned_rows:result.rows.length,truncated:!!result.truncated,row_limit:result.limit,elapsed_ms:result.elapsedMs},limits:[unit===EXACT_UNIT?'Current filtered exact-copy groups, including singletons; source_record_count retains the represented source-row count. Groups are not unique physical events across agencies.':'Current filtered source rows only; not an independent earthquake population.','SQL results do not change the source selection or original catalogue packages.','Guided answers keep one representative catalogue and literal magnitude type; matching types do not prove scale homogeneity.','NULL retains unknown/not-supplied meaning.','CSV represents NULL with an empty field; JSON preserves null and types.','A truncated result and its downloads contain only the returned rows.']};
    }
    function renderResult() {
      const result = state.result, content = $('.sql-result-content');
      showVisualResult(result);
      $('.sql-result-summary').hidden = !result; $('.sql-evidence').hidden = !result;
      $('.sql-truncation').hidden = !result?.truncated;
      $('.sql-pagination').hidden = !result || !result.rows.length;
      $('.sql-export-csv').disabled = !result || state.busy; $('.sql-export-json').disabled = !result || state.busy;
      if (!result) {content.innerHTML = `<div class="sql-empty"><span aria-hidden="true">⌕</span><h4>${esc(t('none'))}</h4><p>${esc(t('noneHelp'))}</p></div>`; return;}
      const rows = result.rows, pages = Math.max(1, Math.ceil(rows.length/PAGE_SIZE)); state.page = Math.min(state.page,pages-1);
      const from = state.page*PAGE_SIZE, to = Math.min(from+PAGE_SIZE,rows.length);
      $('.sql-result-summary').innerHTML = `<div><strong>${fmt(rows.length)}</strong><span>${esc(t(rows.length===1?'returnedOne':'returned'))}</span></div><div><strong>${Number(result.elapsedMs||0).toLocaleString(language,{maximumFractionDigits:1})} ms</strong><span>${esc(t('execution'))}</span></div><p>${esc(t('resultScope'))}</p>`;
      $('.sql-truncation').textContent = result.truncated ? t('truncated',{limit:fmt(result.limit || 5000)}) : '';
      if (!rows.length) content.innerHTML = `<p class="sql-empty-result">${esc(t('empty'))}</p>`;
      else content.innerHTML = `<div class="sql-result-scroll" role="region" aria-label="${esc(t('tableLabel'))}" tabindex="0"><table><thead><tr>${result.columns.map((name,k)=>`<th scope="col"${rows.some(row=>typeof row[k]==='number')?' class="sql-number"':''}><code>${esc(name)}</code></th>`).join('')}</tr></thead><tbody>${rows.slice(from,to).map(row=>`<tr>${row.map((value,k)=>{
        if (value === null || value === undefined) return '<td><span class="sql-null">NULL</span></td>';
        const text = typeof value === 'object' ? JSON.stringify(value) : String(value), shortened = text.length>160 ? text.slice(0,157)+'…' : text, name = codeName(result.columns[k],value);
        return `<td${typeof value==='number'?' class="sql-number"':''}${text.length<=2000?' title="'+esc(text)+'"':''}>${esc(shortened)}${name?`<small class="sql-code-name">${esc(name)}</small>`:''}</td>`;
      }).join('')}</tr>`).join('')}</tbody></table></div>`;
      $('.sql-page-status').textContent = t('page',{page:state.page+1,pages})+' · '+t('range',{from:rows.length?fmt(from+1):'0',to:fmt(to),count:fmt(rows.length)});
      $('.sql-prev').disabled = state.page===0; $('.sql-next').disabled = state.page>=pages-1;
      const evidence = {preview_note:t('evidencePreview'),sql:result.sql,selection_key:result.selectionKey,selection_label:result.selectionLabel,input_evidence:evidencePreview(result.evidence),returned_rows:rows.length,truncated:!!result.truncated,row_limit:result.limit};
      $('.sql-evidence-json').textContent = JSON.stringify(evidence,null,2);
    }
    function updateLanguage() {
      language = options.getLanguage?.() || 'es';
      element.lang = language;
      element.querySelectorAll('[data-sql-text]').forEach(e=>e.textContent=t(e.dataset.sqlText));
      $('.sql-import-progress').setAttribute('aria-label',t('loadingBar'));
      $('.sql-evidence-json').setAttribute('aria-label',t('metadataLabel'));
      showQuestions();showSchema(); showSelection(); renderResult(); setStatus(state.phase,state.detail);setBusy(state.busy);
    }
    // As when the tab opens: the first question is asked alone.
    function activate() {
      refresh();if (state.result || state.busy) return;
      state.untouched = true;if (state.context.ready !== false && options.autoRun !== false) return runGuided();
    }
    // The page is still drawing its new selection, or its new language, when it calls the panel. If the panel is open, it reads them when the page ends.
    // Data that arrive late change the selection too: while nobody has used the panel, it answers again alone.
    function readLater() {clearTimeout(state.timer);if (options.isVisible?.()) state.timer = setTimeout(() => state.untouched ? activate() : refresh());}
    function invalidate() {
      state.invalidated ||= Boolean(state.context) && state.context.ready !== false;
      state.token++; state.client?.cancel(); state.loadedKey = null; state.agreed = null; state.result = null; state.page = 0;
      // The old selection can be hundreds of thousands of rows: nothing of it stays here.
      state.context = state.grouped = state.evidence = null; state.groups = [];
      setBusy(false);showSelection();renderResult();setStatus('stale');readLater();
    }
    function refresh() {
      if (state.destroyed) return;
      const context = options.getContext();
      if (state.context && context?.key !== state.context.key) invalidate();
      state.context = context || {ready:false,records:[],catalogs:[]};
      showSelection();
      if (state.context.ready === false) {state.result = null;renderResult();setStatus('unavailable');}
      // What went wrong stays on view until the next question.
      else if (!state.busy && !state.result && ['idle','stale','unavailable'].includes(state.phase)) setStatus(state.invalidated ? 'stale' : 'idle');
      updateLanguage();
    }
    function progress(event) {
      if (!state.busy || state.destroyed) return;
      const phase = event?.phase || 'initializing';
      if (phase === 'importing') {
        const loaded = Number(event.loaded)||0,total = Number(event.total)||0, bar=$('.sql-import-progress');
        bar.hidden = false;
        if(total){bar.max=total;bar.value=loaded;}else bar.removeAttribute('value');
        // The bar moves always; the text, which is read aloud, twice in a second at most.
        const now = Date.now();
        if (now-(state.progress||0)>500 || state.phase!=='importing') {state.progress = now;setStatus('importing',total ? t('rowsLoaded',{loaded:fmt(loaded),total:fmt(total)}) : '');}
      } else if (phase==='querying') setStatus('querying');
      else if (phase==='initializing') setStatus('initializing');
    }
    async function run(guided=null, sql=editor.value.trim()) {
      if (state.busy || state.destroyed) return;
      refresh();const context = state.context;
      if (!context || context.ready===false) return;
      if (gate()) {$('.sql-prepare-run').focus();return;}
      if(!sql){editor.focus();return;}
      const api = options.engine || host.SeismicSQL;
      if (!api?.create) {setStatus('engineMissing');return;}
      const token = ++state.token;
      state.result=null;state.page=0;state.waiting=null;renderResult();setBusy(true);setStatus('initializing');
      try {
        if (!state.client) state.client=api.create({onStatus:progress,timeoutMs:10000});
        if (state.loadedKey !== context.key) {
          // The rows of large catalogues are gathered now, as columns that move to the worker.
          const data=context.build?await context.build(()=>token===state.token&&!state.destroyed):{records:context.records,exact_membership:context.exact_membership,evidence:context.evidence};
          if(token!==state.token||state.destroyed)return;
          if(!data){invalidate();return;}
          state.named=language;await state.client.setData({...data,catalogs:labelled(context),key:context.key});
          if(token!==state.token)return;
          state.loadedKey=context.key;state.evidence=data.evidence;
        }
        // After a change of language the names in the table of catalogues change too, without preparing the rows again.
        const labels=state.named===language?undefined:labelled(context);state.named=language;
        setStatus('querying');const result=await state.client.query(sql,labels);
        if(token!==state.token||state.destroyed)return;
        const latest=options.getContext();
        if(latest?.key!==context.key || latest?.ready===false){invalidate();return;}
        state.result={...result,sql:result.sql||sql,guided:copy(guided),evidence:copy(result.evidence||state.evidence),selectionKey:result.selectionKey||context.key,selectionLabel:context.selectionLabel||'',created_utc:new Date().toISOString()};
        $('.sql-exact-table').open=!guided||guided.question==='records';
        state.invalidated=false;setBusy(false);renderResult();setStatus('idle');
        options.onResult?.(resultEvidence());
      } catch(error) {
        if(token!==state.token||state.destroyed)return;
        // A mistake in the text of a query does not spoil the rows that are prepared.
        if(!state.client?.isReady?.())state.loadedKey=state.agreed=null;
        state.seconds=error?.seconds||0;setBusy(false);
        const message=String(error?.message||error||''),code=error?.code;
        const known={SQL_PREPARE_TIMEOUT:'prepareTimeout',SQL_TIMEOUT:'timeout',SQL_CANCELLED:'cancelled',SQL_ENGINE:'engineFailed',SQL_INTEGRITY:'engineMissing'}[code]
          ||(/out of memory\.?$|memory\.grow|maximum memory|allocation failed/i.test(message)?'noMemory':code?'':/timeout|time limit|timed out/i.test(message)?'timeout':/cancel/i.test(message)?'cancelled':'');
        if(known)setStatus(known);else setStatus('error',message);
        // The answer begins above the editor: its message has to be in view.
        status.scrollIntoView?.({block:'nearest'});
      } finally {if(token===state.token&&!state.destroyed){setBusy(false);returnFocus();}}
    }
    const labelled = context => context.catalogs.map(c => ({...c,label:options.getName?.('catalogue_id',c.catalogue_id)||c.label}));
    function cancel() {
      state.token++;state.client?.cancel();state.loadedKey=null;state.agreed=null;state.result=null;state.waiting=null;
      setBusy(false);renderResult();setStatus('cancelled');returnFocus();
    }
    function prepare() {
      refresh();if (state.busy || gate() !== 'ask') return;
      state.agreed = state.context.key;setBusy(false);$('.sql-live-row').focus({preventScroll:true});state.focus = '.sql-question.is-active';
      return runGuided(state.question,state.typed);
    }
    // The states of the four older catalogues are in a file of their own, which is asked for with the first question about them.
    // When it arrives, the page drops the rows without states, and the question goes on, unless the reader cancelled it or asked another.
    async function askStates(states) {
      const waiting = state.waiting = {};let failed = false;setBusy(true);setStatus('states');
      await states.catch(() => {failed = true;});
      if (state.destroyed || state.waiting !== waiting) return;
      setBusy(false);if (!failed) return runGuided();
      setStatus('statesFailed');returnFocus();
    }
    // The text of the question goes to the editor, unless somebody was writing there before the rows were prepared.
    function runGuided(question=state.question,keep=false){
      if(state.busy||state.destroyed)return;refresh();if(gate())return;state.question=questions.some(q=>q[0]===question)?question:'summary';showQuestions();
      const states=state.question==='regions'&&state.regionLevel==='admin1'&&state.context.ready!==false&&options.loadStates?.();if(states)return askStates(states);
      const group=activeGroup(),unit=countUnit(state.context),sql=buildGuidedQuery(state.question,group,state.regionLevel,unit);if(!keep){editor.value=sql;state.typed=false;}setBusy(false);
      return run({question:state.question,group:copy(group),regionLevel:state.regionLevel,count_unit:unit,scope:unit===EXACT_UNIT?'One representative catalogue and literal magnitude type within the exact-copy-group selection.':'One exact catalogue and literal magnitude type within the current map selection.'},sql);
    }
    function download(kind) {
      if (!state.result || state.busy) return;
      const current=options.getContext();if(current?.ready===false||current?.key!==state.result.selectionKey){invalidate();return;}
      const json=kind==='json', data=json ? JSON.stringify(resultEvidence(),null,2) : toCsv(state.result.columns,state.result.rows);
      const blob=new win.Blob([data],{type:json?'application/json;charset=utf-8':'text/csv;charset=utf-8'});
      const url=win.URL.createObjectURL(blob),a=doc.createElement('a');
      a.href=url;a.download='seismic-sql-'+new Date().toISOString().replace(/[:.]/g,'-')+'.'+kind;
      doc.body.append(a);a.click();a.remove();win.setTimeout(()=>win.URL.revokeObjectURL(url),1000);setStatus('saved');
    }
    for(const type of ['click','input','change'])element.addEventListener(type,()=>{state.untouched=false;},true);
    $('.sql-query-form').addEventListener('submit',event=>{event.preventDefault();run();});
    editor.addEventListener('input',()=>{state.typed=true;});
    editor.addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&event.key==='Enter'){event.preventDefault();run();}});
    $('.sql-prepare-run').addEventListener('click',prepare);
    $('.sql-cancel').addEventListener('click',cancel);
    $('.sql-guided-run').addEventListener('click',()=>{state.focus='.sql-guided-run';runGuided();});
    $('.sql-group-select').addEventListener('change',event=>{state.focus='.sql-group-select';state.groupKey=event.target.value;runGuided();});
    $('.sql-region-level').addEventListener('change',event=>{state.focus='.sql-region-level';state.regionLevel=event.target.value;runGuided('regions');});
    $('.sql-use-example').addEventListener('click',()=>{editor.value=ownExamples()[Number($('.sql-examples').value)||0].sql;state.typed=true;editor.focus();});
    $('.sql-prev').addEventListener('click',()=>{if(state.page){state.page--;renderResult();}});
    $('.sql-next').addEventListener('click',()=>{if(state.result&&state.page<Math.ceil(state.result.rows.length/PAGE_SIZE)-1){state.page++;renderResult();}});
    $('.sql-export-csv').addEventListener('click',()=>download('csv'));$('.sql-export-json').addEventListener('click',()=>download('json'));
    updateLanguage();setStatus('unavailable');setBusy(false);
    return Object.freeze({activate,refresh,refreshLanguage(){updateLanguage();readLater();},invalidate,prepare,run,runGuided,cancel,getResult:resultEvidence,destroy(){state.destroyed=true;state.token++;clearTimeout(state.timer);state.client?.dispose();element.replaceChildren();}});
  }
  return Object.freeze({mount,toCsv,guidedGroups,buildGuidedQuery,summaryFromResult,guidedChart,questions:questions.map(q=>Object.freeze([...q])),examples:examples.map(e=>Object.freeze({...e})),limits:LIMITS,fields:fields.map(f=>Object.freeze([...f])),kindFields:kindFields.map(f=>Object.freeze([...f])),catalogFields:catalogFields.map(f=>Object.freeze([...f])),membershipFields:membershipFields.map(f=>Object.freeze([...f]))});
});
