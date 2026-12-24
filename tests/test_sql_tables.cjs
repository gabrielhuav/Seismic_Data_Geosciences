'use strict';
/* The SQL explorer with the nine catalogues. The tables that the page makes from columns are compared, row by row, with the same rows as objects and with a plain reading written here.
   They travel to the real worker, in a thread of its own. And the panel says what it does with many rows, with a change of selection and with a preparation that is cancelled.
   node tests/test_sql_tables.cjs [comcat-global scsn-hs2011 scsn-gc2025 scedc-qtm geonet-nz] [together | nine] [panel]      The word nine opens all of them, which takes a minute. */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), zlib = require('node:zlib'), {Worker} = require('node:worker_threads');
const site = path.join(__dirname, '../system/dist'), folder = site + '/large-catalogues', R = require(folder + '/rows.js'), G = require(folder + '/selection.js'), V = require(site + '/view-state.js'), M = require(site + '/catalog-composition.js');
const Q = require(site + '/sql-explorer.js'), P = require(site + '/sql-panel.js'), init = require(site + '/vendor/sqljs/sql-wasm.js');
const read = file => JSON.parse(fs.readFileSync(site + '/' + file, 'utf8')), manifest = read('large-catalogues/data/manifest.json'), unpack = file => new Uint8Array(zlib.gunzipSync(fs.readFileSync(folder + '/data/' + file.path)));
const regions = JSON.parse(Buffer.from(unpack(manifest.regions)).toString()), wanted = process.argv.slice(2), asked = name => !wanted.length || wanted.includes(name), pass = text => console.log('PASS ' + text);
const open = key => { const entry = manifest.catalogues.find(item => item.key === key); return R.open(entry, manifest, Object.fromEntries(Object.entries(entry.files).map(([name, file]) => [name, unpack(file)])), regions); };

/* ---------- the page ---------- */
/* What the page gives to the panel, with the code of app.js. Only what that code asks of the rest of the page is written here. */
const app = fs.readFileSync(site + '/app.js', 'utf8').replace(/\r\n/g, '\n'), line = name => app.match(new RegExp('^const ' + name + ' = .*$', 'm'))[0], whole = name => app.match(new RegExp('^function ' + name + '\\(\\)\\{[^]*?^\\}$', 'm'))[0];
function page(packs, rows, more = {}) {
  const active = packs.flatMap(pack => pack.large ? [pack] : pack.inputs), large = packs.some(pack => pack.large), state = {ready: true, formValid: true, filtered: rows, activePacks: active, selectionPacks: packs, applied: {}, proof: null, catalog: active.length > 1 ? {id: V.worldCatalog, large} : active[0].catalog, ...more};
  const scope = {state, G, window: {SeismicSQL: Q}, setTimeout, t: key => key, $: () => ({textContent: 'The selection'}), catalogLabel: c => c.label.en, geographyEvidence: () => ({}), groupingMembers: () => [], queryOf: () => ({schema: 'the query', rows: state.filtered.length}),
    selectionProof: async () => { const own = state.filtered; if (state.proof?.rows !== own) state.proof = {rows: own, parts: await G.proof(own)}; return state.proof.parts; }, summaryForSelection: () => G.summarize(state.filtered, {catalogs: [], filters: {yearFrom: 1900, yearTo: 2026}})};
  vm.createContext(scope);
  vm.runInContext('let sqlContextCache=null,sqlSelectionVersion=1;' + ['isLarge', 'partCounts', 'packFor', 'eventDepthKnown'].map(line).join('\n') + '\n' + whole('getSQLContext') + '\nglobalThis.change=rows=>{state.filtered=rows;sqlContextCache=null;sqlSelectionVersion++;};globalThis.context=getSQLContext;', scope);
  return scope;
}

/* ---------- every row, read here ---------- */
const names = [...Q.recordColumns, ...Q.kindColumns].map(([name]) => name);
function plain(row, n, inputs) {
  const {pack} = row, catalog = pack ? pack.catalog : inputs.find(input => input.catalog.id === row._catalog_id).catalog, own = row.source_event_id || row.id, km = catalog.provider === 'usgs' || catalog.depth_unit === 'km';
  const raw = pack ? {} : Object.fromEntries(Object.entries(row).filter(([name]) => name.startsWith('raw_') || name === 'source_record' || name === 'source_row_sha256')), derived = !pack && ['ssn', 'nrcan'].includes(catalog.provider);
  return [n + 1, catalog.id + '~' + own, catalog.id, derived ? null : own, row.time, row.year, row.latitude, row.longitude, row.mag, row.magType || null, km ? row.depth : null, row.country_id, row.admin1_id || null, catalog.provider, row.locationSource ?? null, row.magSource ?? null,
    pack && !pack.references ? null : row.place, derived ? 'derived_row_key' : 'source_event_id', Object.keys(raw).length ? JSON.stringify(raw) : null, null, 1, row.event_type || null, row.detection || null];
}
const every = (db, width) => { const statement = db.prepare('SELECT * FROM records ORDER BY row_no'), rows = []; while (statement.step()) rows.push(statement.get()); statement.free(); assert.ok(rows.every(row => row.length === width)); return rows; };
const same = (a, b, name) => { assert.equal(a.length, b.length, name); for (let n = 0; n < a.length; n++) for (let k = 0; k < a[n].length; k++) if (a[n][k] !== b[n][k]) assert.fail(`${name}: row ${n + 1}, ${names[k]}: ${a[n][k]} and ${b[n][k]}`); };

let SQL;
/* The tables of a selection in three ways: from columns, after a transfer like that of the browser; from objects; and the plain reading. */
async function compare(packs, rows, name) {
  const context = page(packs, rows).context(), inputs = packs.flatMap(pack => pack.inputs || []), sizes = packs.filter(pack => pack.large).map(pack => [pack, Object.values({...pack.texts, ...pack.numbers}).map(({codes, values}) => (codes || values).length).join()]);
  assert.equal(context.large, true); assert.equal(context.count, rows.length); assert.equal(context.records, undefined);
  const {transfer, ...data} = await context.build(), moved = structuredClone(data, {transfer}), expected = Array.from(rows, (row, n) => plain(row, n, inputs));
  assert.ok(transfer.every(buffer => buffer.byteLength === 0)); assert.equal(data.evidence.schema, 'the query');
  /* What travelled were copies: the page keeps its own arrays. */
  for (const [pack, before] of sizes) { for (const field of ['time', 'years', 'latitude', 'longitude', 'magnitude', 'depth', 'country', 'state']) assert.equal(pack[field].length, pack.size); assert.equal(Object.values({...pack.texts, ...pack.numbers}).map(({codes, values}) => (codes || values).length).join(), before); }
  const columns = await Q.createDatabase(SQL, {...moved, catalogs: context.catalogs, key: context.key}), records = expected.map(values => ({...Object.fromEntries(names.map((column, k) => [column, values[k]])), original_fields: values[18]}));
  const objects = await Q.createDatabase(SQL, {records, catalogs: context.catalogs, key: context.key}), from = every(columns.db, names.length);
  same(from, expected, name + ', from columns'); same(from.map(row => row.slice(0, 21)), every(objects.db, 21), name + ', from columns and from objects');
  assert.equal(columns.metadata.recordCount, rows.length); assert.deepEqual(columns.metadata.recordColumns.map(column => column.name), names); assert.deepEqual(objects.metadata.recordColumns, columns.metadata.recordColumns.slice(0, 21));
  for (const table of ['catalogs', 'exact_membership']) assert.deepEqual(columns.db.exec('SELECT * FROM ' + table), objects.db.exec('SELECT * FROM ' + table));
  /* The groups of the menu are those that a count of the rows gives. */
  assert.deepEqual(P.guidedGroups(context), P.guidedGroups({records}));
  for (const handle of [columns, objects]) handle.db.close();
  return rows.length;
}

/* ---------- the questions, against loops over the rows ---------- */
const close = (a, b) => assert.ok(a === b || Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b)), a + ' and ' + b);
function questions(db, rows, group) {
  const own = Array.from(rows).filter(row => row._catalog_id === group.catalogue_id && (row.magType || null) === group.mag_type), given = own.filter(row => row.mag !== null), ask = (question, level) => Q.execute(db, P.buildGuidedQuery(question, group, level));
  const summary = P.summaryFromResult(ask('summary'));
  assert.deepEqual([summary.count, summary.magnitude_n, summary.unknown_magnitudes, summary.depth_n], [own.length, given.length, own.length - given.length, own.length]);
  if (given.length) { close(summary.mean_magnitude, given.reduce((sum, row) => sum + row.mag, 0) / given.length); assert.deepEqual([summary.minimum, summary.maximum], given.reduce(([a, b], row) => [Math.min(a, row.mag), Math.max(b, row.mag)], [Infinity, -Infinity])); }
  close(summary.mean_depth_km, own.reduce((sum, row) => sum + row.depth, 0) / own.length);
  const count = value => { const counts = new Map(); for (const row of own) counts.set(value(row), (counts.get(value(row)) || 0) + 1); return counts; }, years = count(row => row.year), annual = ask('annual').rows;
  assert.equal(annual.length, Math.max(...years.keys()) - Math.min(...years.keys()) + 1); for (const [year, n] of annual) assert.equal(n, years.get(year) || 0);
  assert.deepEqual(new Map(ask('regions').rows.map(([id, n]) => [id, n])), count(row => row.country_id)); assert.deepEqual(new Map(ask('regions', 'admin1').rows.map(([, id, n]) => [id, n]).filter(([id]) => !id.startsWith('admin1-'))), new Map([...count(row => row.admin1_id)].filter(([id]) => !id.startsWith('admin1-'))));
  const last = ask('records'); assert.equal(last.rowCount, Math.min(5000, own.length)); assert.equal(last.truncated, own.length > 5000);
  assert.deepEqual(last.rows.slice(0, 50).map(row => row[2]), own.map(row => row.time).sort().reverse().slice(0, 50));
}

/* The worker of the page in a thread. What the browser has and a thread has not is written here; its files are asked for with their address. */
const thread = version => {
  const worker = new Worker(`const {parentPort, workerData} = require('node:worker_threads'), fs = require('node:fs'), vm = require('node:vm');
    globalThis.require = require; globalThis.self = globalThis; self.location = {search: workerData.version}; self.crypto ??= require('node:crypto').webcrypto; self.postMessage = (data, transfer) => parentPort.postMessage(data, transfer);
    self.importScripts = (...files) => { for (const file of files) { parentPort.postMessage({type: 'address', file}); vm.runInThisContext(fs.readFileSync(workerData.site + '/' + file.split('?')[0], 'utf8').replace("typeof module==='object'", 'false')); } };
    self.fetch = async file => { const bytes = fs.readFileSync(workerData.site + '/' + file); return {ok: true, arrayBuffer: async () => bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length)}; };
    vm.runInThisContext(fs.readFileSync(workerData.site + '/sql-worker.js', 'utf8')); parentPort.on('message', data => self.onmessage({data}));`, {eval: true, workerData: {site, version}});
  const own = {addresses: [], answers: [], postMessage: (data, transfer) => worker.postMessage(data, transfer), terminate: () => worker.terminate(),
    onmessage: null, onerror: null};
  worker.on('message', data => { if (data.type === 'address') own.addresses.push(data.file); else { own.answers.push(data); own.onmessage({data}); } }); worker.on('error', error => own.onerror({message: error.message}));
  return own;
};

const alone = {
  'comcat-global': [[{magMin: 6}, 'recent'], [{yearFrom: 2011, yearTo: 2011}, 'mag'], [{country: 'MEX'}, 'oldest']],
  'scsn-hs2011': [[{yearFrom: 2010, yearTo: 2010}, 'recent'], [{country: 'MEX', yearFrom: 1999, yearTo: 2001}, 'mag']],
  'scsn-gc2025': [[{dateFrom: '2019-07-04', dateTo: '2019-07-08'}, 'recent'], [{magMin: 4}, 'mag'], [{yearFrom: 1981, yearTo: 1981}, 'oldest']],
  'scedc-qtm': [[{dateFrom: '2010-04-04', dateTo: '2010-04-07'}, 'recent'], [{magMin: 3}, 'mag']],
  'geonet-nz': [[{yearFrom: 2003, yearTo: 2003, kindA: ''}, 'recent'], [{magMin: 5}, 'mag']]
};

async function main() {
  SQL = await init({wasmBinary: fs.readFileSync(site + '/vendor/sqljs/sql-wasm.wasm')});
  for (const [key, list] of Object.entries(alone).filter(([key]) => asked(key))) {
    const pack = open(key), usual = V.catalogDefaults(pack.catalog); let total = 0;
    for (const [change, sort] of list) total += await compare([pack], G.filter([pack], {...usual, ...change}, sort), key + ' ' + JSON.stringify(change));
    /* With the whole catalogue a column has the size of the package's own array: a copy must travel all the same. */
    { const mine = new Set([...['time', 'years', 'latitude', 'longitude', 'magnitude', 'depth', 'country', 'state'].map(field => pack[field]), ...Object.values({...pack.texts, ...pack.numbers}).map(({codes, values}) => codes || values)].map(array => array.buffer)), {tables: [{size}], transfer} = await Q.tablesOf(G.filter([pack], {...usual, kindA: ''})); assert.equal(size, pack.size); assert.ok(transfer.length > 7 && !transfer.some(buffer => mine.has(buffer))); }
    const f = {...usual, ...list[0][0]}, rows = G.filter([pack], f), client = Q.create({workerFactory: () => made = thread('?v=abc')}); let made;
    const context = page([pack], rows).context(); await client.setData({...await context.build(), catalogs: context.catalogs, key: context.key});
    /* The same questions through the worker, which must not send back the evidence. */
    for (const group of P.guidedGroups(context).slice(0, 3)) { const answer = await client.query(P.buildGuidedQuery('summary', group)); assert.equal(answer.rows[0][0], group.count); assert.equal(answer.evidence, undefined); assert.deepEqual([answer.selectionKey, answer.sourceRecordCount], [context.key, rows.length]); }
    assert.deepEqual(made.addresses, ['sql-explorer.js?v=abc', 'vendor/sqljs/sql-wasm.js?v=abc']);
    await assert.rejects(client.query('SELECT absent FROM records'), /no such column/); assert.equal(client.isReady(), true, 'a mistake in a query keeps the rows');
    await client.query('SELECT 1', [{catalogue_id: key, label: 'Another language'}]); assert.deepEqual((await client.query('SELECT label FROM catalogs')).rows, [['Another language']]);
    client.dispose();
    const handle = await Q.createDatabase(SQL, {...await context.build(), catalogs: context.catalogs, key: ''});
    for (const group of P.guidedGroups(context).slice(0, 4)) questions(handle.db, rows, group);
    assert.throws(() => handle.db.run('DELETE FROM records'), /readonly/); handle.db.close();
    pass(`${key}: ${total} rows are the same from columns, from objects and read one by one; the worker and the guided questions answer for them`);
  }
  if (asked('together') || wanted.includes('nine')) await together(wanted.includes('nine'));
  if (asked('panel')) await panel();
}

async function together(nine) {
  /* The four catalogues of North America as the page joins them, and the large ones. */
  const geography = read('data/country-index.json'), states = read('data/admin1-index.json'), inputs = read('data/catalogs.json').catalogs.map(catalog => {
    const {fields, rows} = read(catalog.events_url), countries = geography.catalogs[catalog.id].country_ids, own = states.catalogs[catalog.id].admin1_ids;
    return {catalog, manifest: read(catalog.manifest_url), hashes: {events: catalog.sha256, manifest: catalog.manifest_sha256}, fields: [...fields, 'country_id', 'admin1_id'],
      events: rows.map((row, n) => ({...Object.fromEntries(fields.map((field, k) => [field, row[k]])), year: Number(row[fields.indexOf('time')].slice(0, 4)), country_id: countries[n], admin1_id: own[n]}))};
  });
  const joined = M.combine(inputs), older = {catalog: joined.catalog, events: joined.events, fields: joined.fields, inputs}, larger = (nine ? manifest.catalogues.map(entry => entry.key) : ['comcat-global', 'scsn-hs2011', 'geonet-nz']).map(open), packs = [older, ...larger], usual = {...V.defaults, magMin: -2, kindA: '__usual__'};
  for (const pack of larger) pack.prefix = pack.catalog.id + '~';
  const sizes = [];
  for (const [change, sort] of [[{magMin: 5}, 'recent'], [{magMin: 6, kindA: ''}, 'mag'], [{magMin: 5.5, catalogs: 'usgs-mx-historical,ssn-mx-historical,geonet-nz'}, 'oldest'], [{country: 'CAN', magMin: 4.5}, 'recent']]) sizes.push(await compare(packs, G.filter(packs, {...usual, ...change}, sort), 'together ' + JSON.stringify(change)));
  if (nine) assert.equal(sizes[0], 83772);
  /* The table of catalogues has only those of the selection. */
  assert.deepEqual(page(packs, G.filter(packs, {...usual, magMin: 6, catalogs: 'comcat-global,ssn-mx-historical'})).context().catalogs.map(c => c.catalogue_id), ['ssn-mx-historical', 'comcat-global']);
  /* The four alone: the rows as objects, which is their way, and in the tables of the joint view with only these four. */
  const four = page([older], joined.events).context(), made = await four.build(), id = 'usgs-na-2020-2025,usgs-mx-historical,nrcan-ca-historical,ssn-mx-historical', order = V.filterEvents(joined.events, {...usual, magMin: 4.5}, 'recent'), chosen = page([older], order).context(), view = {...await chosen.build(), catalogs: chosen.catalogs, key: chosen.key}, rows = G.filter(packs, {...usual, magMin: 4.5, catalogs: id});
  assert.equal(made.records.length, 287936); assert.equal(four.count, 287936); assert.equal(four.large, undefined); assert.equal(four.records, undefined, 'the page does not keep the rows'); assert.deepEqual(P.guidedGroups(four), P.guidedGroups({records: made.records}));
  assert.equal(await page([older], joined.events).context().build(() => false), null, 'a change of selection stops the making of the rows');
  { /* The rows as objects travel in pieces, and the tables are the same as if they had travelled together. */
    let own; const client = Q.create({workerFactory: () => { own = thread('?v=abc'); const post = own.postMessage; own.sent = []; own.postMessage = (data, transfer) => { own.sent.push(data); post(data, transfer); }; return own; }});
    await client.setData({...view, key: 'pieces'}); const pieces = own.sent.filter(data => data.type === 'rows'), load = own.sent.find(data => data.type === 'load');
    assert.ok(pieces.length > 1 && pieces.every(data => data.table === 0 && data.rows.length <= 5000)); assert.equal(pieces.reduce((n, data) => n + data.rows.length, 0), view.records.length); assert.equal(load.payload.records, null);
    const all = 'SELECT COUNT(*), COUNT(DISTINCT record_key), MIN(row_no), MAX(row_no), SUM(row_no*mag), SUM(row_no*latitude), SUM(row_no*longitude), SUM(length(place)*row_no), COUNT(admin1_id) FROM records', whole = await Q.createDatabase(SQL, view);
    assert.deepEqual((await client.query(all)).rows, whole.db.exec(all)[0].values); whole.db.close(); client.dispose();
    /* A worker that cannot start while they travel gives its own reason. */
    let broken; const failing = Q.create({workerFactory: () => broken = {postMessage() { broken.onerror?.({message: 'gone'}); }, terminate() {}}}); await assert.rejects(failing.setData({...view, key: 'broken'}), {code: 'SQL_ENGINE'});
  }
  assert.deepEqual(Array.from(made.records.slice(0, 500), Object.values), joined.events.slice(0, 500).map((row, n) => plain(row, n, inputs).slice(0, 21)));
  const objects = await Q.createDatabase(SQL, view), built = await Q.createDatabase(SQL, {...await page(packs, rows).context().build(), catalogs: view.catalogs}), expected = Array.from(rows, (row, n) => plain(row, n, inputs)), key = row => row[1];
  assert.deepEqual(objects.metadata.recordColumns.map(column => column.name), names.slice(0, 21)); same(every(built.db, 23), expected, 'the four in tables');
  /* Rows of the same instant may change places between both views, so they are compared by their key. */
  const unnumbered = (list, width) => new Map(list.map(row => [key(row), JSON.stringify(row.slice(1, width))])); assert.deepEqual(unnumbered(every(built.db, 23), 21), unnumbered(every(objects.db, 21), 21)); assert.equal(new Set(order.map(row => row.id)).size, rows.length);
  objects.db.close(); built.db.close();
  pass(`${nine ? 'nine' : 'seven'} catalogues together: ${sizes.join(', ')} rows in the order of the page, and the four alone as before (${rows.length} rows in both ways)`);
}

/* ---------- the panel ---------- */
class Element {
  constructor() { Object.assign(this, {value: '', hidden: false, disabled: false, textContent: '', dataset: {}, listeners: {}, classList: {add() {}, toggle() {}}}); }
  setAttribute() {} removeAttribute() {} replaceChildren() {} matches() { return false; } focus() { this.focused = (this.focused || 0) + 1; } addEventListener(name, call) { this.listeners[name] = call; }
  set innerHTML(html) { this.html = html; } get innerHTML() { return this.html || ''; }
}
function surface(screen = null) {
  const nodes = new Map(), root = new Element(); root.ownerDocument = {defaultView: screen ? {screen, matchMedia: query => ({matches: query === '(pointer: coarse)'})} : {}, body: new Element()};
  root.querySelector = selector => { if (!nodes.has(selector)) nodes.set(selector, new Element()); return nodes.get(selector); }; root.querySelectorAll = () => [];
  const see = selector => nodes.get(selector), text = selector => see(selector).textContent;
  /* A click goes through the panel before its button. */
  return {root, see, text, press: selector => { root.listeners.click(); return see(selector).listeners.click(); }};
}
const moment = ms => new Promise(resolve => setTimeout(resolve, ms)), collect = (require('node:v8').setFlagsFromString('--expose_gc'), vm.runInNewContext('gc'));
/* Waits for something that must happen. What must not happen is looked at after a moment. */
const until = async condition => { for (const end = Date.now() + 5000; !condition();) { if (Date.now() > end) assert.fail('not in time: ' + condition); await moment(1); } };
async function panel() {
  let made = 0;
  const large = (count, key = 'a') => ({ready: true, large: true, key, count, selectionLabel: key, catalogs: [{catalogue_id: 'scedc-qtm', label: 'QTM'}], groups: () => [{catalogue_id: 'scedc-qtm', mag_type: null, count}],
    build: async alive => { made++; await moment(5); assert.equal(typeof alive, 'function'); return {tables: [], evidence: {schema: 'of ' + key}}; }});
  const engine = (calls, wait = 1) => ({create: ({onStatus}) => { let ready = false, stopped = () => {}; const step = value => new Promise((resolve, reject) => { stopped = reject; setTimeout(() => resolve(value), wait); });
    return {async setData(payload) { calls.push('data ' + payload.key); onStatus({phase: 'importing', loaded: 5000, total: 10000}); await step(); ready = true; }, async query(sql) { calls.push('query'); if (/mistake/.test(sql)) throw Object.assign(Error('no such column: mistake'), {code: 'SQL_ERROR'}); return step({columns: ['source_rows', 'magnitude_n', 'depths_with_km'], rows: [[7, 7, 7]]}); },
      cancel() { calls.push('cancel'); ready = false; stopped(Object.assign(Error('cancelled'), {code: 'SQL_CANCELLED'})); }, dispose() {}, isReady: () => ready}; }});
  const number = (n, language) => n.toLocaleString(language);
  /* How many rows load by themselves, how many wait for the button and how many are too many, in a computer and in a phone. Before the button nothing is made: the panel looks at the number, and at the groups that the page has already counted. */
  for (const [count, screen, expected] of [[300000, null, 'loads'], [300001, null, 'asks'], [2000000, null, 'asks'], [2000001, null, 'refuses'], [500000, {width: 844, height: 390}, 'asks'], [500001, {width: 390, height: 844}, 'refuses'], [500001, {width: 820, height: 1180}, 'asks'], [300000, {width: 390, height: 844}, 'loads']]) for (const language of ['es', 'en']) {
    made = 0; const calls = [], s = surface(screen), mounted = P.mount(s.root, {getContext: () => large(count), getLanguage: () => language, engine: engine(calls)}), n = number(count, language), limit = number(screen && screen.width !== 820 ? 500000 : 2000000, language);
    await mounted.activate(); assert.equal(s.text('.sql-row-count'), n);
    if (expected === 'loads') { assert.deepEqual(calls, ['data a', 'query']); assert.equal(mounted.getResult().input_evidence.schema, 'of a'); assert.equal(s.see('.sql-prepare').hidden, true); continue; }
    assert.equal(made, 0); assert.deepEqual(calls, []); assert.equal(s.see('.sql-prepare').hidden, false); assert.equal(s.see('.sql-question-grid').hidden, true); assert.equal(s.see('.sql-run').disabled, true); assert.equal(s.see('.sql-prepare-run').hidden, expected === 'refuses');
    assert.ok(s.see('.sql-examples').innerHTML.includes(language === 'es' ? 'Resumir magnitudes sin tipo' : 'Summarize magnitudes without a type'), 'the examples are those of the selection before the button too');
    if (expected === 'refuses') {
      assert.equal(s.text('.sql-prepare-text'), language === 'es' ? `SQL trabaja con selecciones de hasta ${limit} filas. Esta tiene ${n}. Acota el periodo, la magnitud o el país, o elige un solo catálogo.` : `SQL works with selections of up to ${limit} rows. This one has ${n}. Narrow the period, the magnitude or the country, or choose a single catalogue.`);
      await mounted.prepare(); await mounted.run(); await mounted.runGuided('annual'); assert.equal(made, 0); assert.deepEqual(calls, []); continue;
    }
    assert.equal(s.text('.sql-prepare-run'), language === 'es' ? `Preparar ${n} filas` : `Prepare ${n} rows`); assert.equal(s.text('.sql-query-status'), '');
    await mounted.runGuided('annual'); await mounted.run(); assert.equal(made, 0, 'nothing happens before the button');
    await s.press('.sql-prepare-run'); assert.deepEqual(calls, ['data a', 'query']); assert.equal(s.see('.sql-prepare').hidden, true); assert.equal(s.see('.sql-question-grid').hidden, false); assert.equal(mounted.getResult().selection_key, 'a');
    await mounted.runGuided('annual'); assert.deepEqual(calls, ['data a', 'query', 'query'], 'the prepared rows serve for the next question');
    /* A mistake in a query is not a reason to prepare the rows again. */
    s.see('.sql-editor').value = 'SELECT mistake FROM records'; await mounted.run(); assert.match(s.text('.sql-query-status'), /no such column: mistake/); assert.equal(s.see('.sql-prepare').hidden, true);
    await mounted.runGuided('summary'); assert.equal(calls.filter(call => call === 'data a').length, 1);
  }
  pass('300,000 rows load alone, up to 2,000,000 wait for the button (500,000 in a phone) and more are refused before anything is made, in both languages');

  /* Cancel in the middle, a change of selection while it prepares and one with the answer on view. */
  const calls = [], s = surface(), views = {a: large(900000, 'a'), b: large(800000, 'b'), c: large(200, 'c')}; let current = 'a', language = 'es';
  const mounted = P.mount(s.root, {getContext: () => views[current], getLanguage: () => language, isVisible: () => true, engine: engine(calls, 60)});
  await mounted.activate(); let working = s.press('.sql-prepare-run'); await until(() => /5000 de 10.000 filas preparadas/.test(s.text('.sql-query-status')));
  assert.equal(s.see('.sql-cancel').hidden, false); assert.equal(s.see('.sql-prepare').hidden, true); assert.equal(s.see('.sql-question-grid').hidden, true, 'the progress takes the place of the button');
  s.press('.sql-cancel'); await working; assert.equal(mounted.getResult(), null); assert.equal(s.text('.sql-query-status'), 'Cancelado. Para seguir, prepara las filas otra vez.'); assert.equal(s.see('.sql-prepare').hidden, false); assert.ok(!calls.includes('query'));
  /* Before the rows reach the worker too. */
  calls.length = 0; working = s.press('.sql-prepare-run'); mounted.cancel(); await working; await moment(20); assert.ok(!calls.some(call => /data|query/.test(call)));
  working = s.press('.sql-prepare-run'); await until(() => calls.includes('data a')); current = 'b'; mounted.invalidate(); await working; await moment(80);
  assert.equal(mounted.getResult(), null); assert.equal(s.text('.sql-query-status'), 'La selección cambió. Prepara sus filas para consultarla.'); assert.equal(s.text('.sql-prepare-run'), 'Preparar 800.000 filas'); assert.equal(s.text('.sql-selection-label'), 'b');
  await s.press('.sql-prepare-run'); assert.equal(mounted.getResult().input_evidence.schema, 'of b');
  current = 'c'; mounted.invalidate(); await until(() => !s.see('.sql-run').disabled); /* The open panel reads the new selection by itself. */ await moment(20); assert.equal(mounted.getResult(), null); assert.match(s.text('.sql-query-status'), /^La selección cambió. Ejecuta la consulta/);
  language = 'en'; mounted.refreshLanguage(); await moment(20); assert.match(s.text('.sql-query-status'), /^The selection changed. Run the query/); mounted.destroy();
  pass('a cancelled preparation can be repeated; a new selection drops the old one and says what to do');

  /* The page opened on this tab: data that arrive late change the selection, and the panel answers again alone while nobody has used it. */
  { const calls = [], s = surface(); let key = 'a'; const mounted = P.mount(s.root, {getContext: () => large(200, key), getLanguage: () => 'es', isVisible: () => true, engine: engine(calls, 10)});
    const first = mounted.activate(); await until(() => calls.includes('data a')); key = 'b'; mounted.invalidate(); await first; await until(() => mounted.getResult()); assert.deepEqual(calls.filter(call => call !== 'cancel'), ['data a', 'data b', 'query']); assert.equal(mounted.getResult().selection_key, 'b');
    s.root.listeners.click(); key = 'c'; mounted.invalidate(); await moment(40); assert.equal(mounted.getResult(), null); assert.match(s.text('.sql-query-status'), /^La selección cambió/); mounted.destroy(); }
  /* The states of the four are downloaded when somebody asks for them. The download can fail and be repeated, and Cancel forgets the question. */
  { const calls = [], s = surface(); let key = 'a', wanted = 0, answer; const mounted = P.mount(s.root, {getContext: () => ({...large(200, key), large: undefined}), getLanguage: () => 'es', engine: engine(calls), loadStates: () => { if (key === 'b') return null; wanted++; return new Promise((resolve, reject) => { answer = {arrive(times = 1) { key = 'b'; while (times--) mounted.invalidate(); resolve(); }, fail: () => reject(Error('404'))}; }); }}); await mounted.activate();
    const states = () => s.see('.sql-region-level').listeners.change({target: {value: 'admin1'}}), says = () => s.text('.sql-query-status'); calls.length = 0;
    states(); assert.equal(says(), 'Descargando los estados y provincias…'); assert.equal(s.see('.sql-cancel').hidden, false); answer.fail(); await until(() => /^No se pudieron descargar los estados y provincias/.test(says())); assert.equal(s.see('.sql-guided-run').disabled, false);
    states(); mounted.cancel(); assert.match(says(), /^Consulta cancelada/); answer.arrive(); await moment(20); assert.deepEqual(calls.filter(call => call !== 'cancel'), []); key = 'a'; await mounted.runGuided('summary'); calls.length = 0;
    states(); answer.arrive(); await until(() => mounted.getResult()); assert.deepEqual(calls.filter(call => call !== 'cancel'), ['data b', 'query']); assert.equal(mounted.getResult().guided_question.regionLevel, 'admin1'); assert.equal(wanted, 3);
    /* However many times the page says that the selection changed. */
    for (const times of [0, 2]) { key = 'a'; await mounted.runGuided('summary'); calls.length = 0; states(); answer.arrive(times); await until(() => mounted.getResult()?.guided_question.question === 'regions'); assert.deepEqual(calls.filter(call => call !== 'cancel'), ['data b', 'query']); assert.equal(says(), ''); }
    /* Another question, asked while they arrive, is the one that is answered. */
    key = 'a'; await mounted.runGuided('summary'); states(); mounted.invalidate(); await mounted.runGuided('annual'); calls.length = 0; answer.arrive(0); await moment(20); assert.deepEqual(calls.filter(call => call !== 'cancel'), []); mounted.destroy(); }
  /* The group that was chosen stays after Cancel. */
  { const calls = [], asked = [], s = surface(), view = {...large(900000), groups: () => [{catalogue_id: 'comcat-global', mag_type: 'mb', count: 800000}, {catalogue_id: 'comcat-global', mag_type: 'mww', count: 100000}]}, {create} = engine(calls);
    const mounted = P.mount(s.root, {getContext: () => view, getLanguage: () => 'es', engine: {create: options => { const client = create(options); return {...client, query: sql => { asked.push(sql); return client.query(sql); }}; }}}); await mounted.activate(); await s.press('.sql-prepare-run'); assert.match(asked.pop(), /mag_type = 'mb'/);
    s.see('.sql-group-select').listeners.change({target: {value: JSON.stringify(['comcat-global', 'mww'])}}); await until(() => mounted.getResult()); assert.match(asked.pop(), /mag_type = 'mww'/); mounted.cancel(); await s.press('.sql-prepare-run'); assert.match(asked.pop(), /mag_type = 'mww'/); mounted.destroy(); }
  /* Nothing of an old selection stays in a panel that nobody is looking at: its rows can be hundreds of thousands of objects. */
  { const s = surface(); let view = {ready: true, key: 'old', selectionLabel: 'old', catalogs: [], evidence: {schema: 'old'}, records: [{catalogue_id: 'ssn-mx-historical', mag_type: null}]}; const mounted = P.mount(s.root, {getContext: () => view, getLanguage: () => 'es', isVisible: () => false, engine: engine([])}), old = [new WeakRef(view), new WeakRef(view.evidence)]; await mounted.activate(); assert.ok(mounted.getResult());
    view = large(200, 'new'); mounted.invalidate(); await moment(20); collect(); assert.deepEqual(old.map(item => item.deref()), [undefined, undefined]); mounted.destroy(); }
  /* What was typed before the button stays in the editor. */
  { const calls = [], s = surface(), mounted = P.mount(s.root, {getContext: () => large(400000), getLanguage: () => 'en', engine: engine(calls)}); await mounted.activate(); s.see('.sql-editor').value = 'SELECT 1'; s.see('.sql-editor').listeners.input(); await s.press('.sql-prepare-run'); assert.equal(s.see('.sql-editor').value, 'SELECT 1'); assert.ok(mounted.getResult().sql.includes('COUNT(*)')); mounted.destroy(); }

  /* The errors say what happened and what to do. */
  for (const [code, seconds, message, es, en] of [['SQL_PREPARE_TIMEOUT', 180, 'x', /tardó más de 180 segundos y se detuvo/, /took longer than 180 seconds and was stopped/], ['SQL_ENGINE', 0, 'x', /No se pudo descargar el motor SQL. Revisa la conexión/, /could not be downloaded. Check the connection/], ['SQL_INTEGRITY', 0, 'x', /El motor SQL todavía no está disponible. Recarga/, /The SQL engine is not available yet. Reload/], ['SQL_ERROR', 0, 'out of memory', /No alcanzó la memoria/, /ran out of memory/], ['SQL_TIMEOUT', 60, 'x', /La consulta tardó más de 60 segundos/, /The query took longer than 60 seconds/]]) for (const language of ['es', 'en']) {
    const s = surface(), mounted = P.mount(s.root, {getContext: () => large(400000), getLanguage: () => language, engine: {create: () => ({async setData() { throw Object.assign(Error(message), {code, seconds}); }, cancel() {}, dispose() {}, isReady: () => false})}});
    await mounted.activate(); await s.press('.sql-prepare-run'); assert.match(s.text('.sql-query-status'), language === 'es' ? es : en); assert.equal(s.see('.sql-prepare-run').hidden, false, 'and it can be repeated'); assert.equal(s.see('.sql-prepare').hidden, false); mounted.destroy();
  }
  /* The time limits, and the address of the worker with the version of its own script. */
  const limits = [], addresses = [], ready = {postMessage(m) { setImmediate(() => this.onmessage({data: {id: m.id, result: {}}})); }, terminate() {}}, scope = {URL, setTimeout: (call, ms) => { limits.push(ms); }, clearTimeout() {}, document: {currentScript: {src: 'https://example.org/site/sql-explorer.js?v=0123456789ab'}}, Worker: function (url) { addresses.push(url); return ready; }};
  vm.createContext(scope); vm.runInContext(fs.readFileSync(site + '/sql-explorer.js', 'utf8'), scope);
  for (const data of [{key: '1', tables: [], catalogs: []}, {key: '2', records: [], catalogs: []}]) { const client = scope.SeismicSQL.create({timeoutMs: 10000}); await client.setData(data); await client.query('SELECT 1'); }
  assert.deepEqual(limits, [180000, 60000, 60000, 10000]); assert.deepEqual(addresses, ['sql-worker.js?v=0123456789ab', 'sql-worker.js?v=0123456789ab']);
  /* A worker whose files did not arrive never answers: that is the connection, not the query. */
  { const broken = {postMessage() { setImmediate(() => this.onerror({message: 'NetworkError'})); }, terminate() {}}, client = Q.create({workerFactory: () => broken}); await assert.rejects(client.setData({key: 'x', records: [], catalogs: []}), error => error.code === 'SQL_ENGINE'); }
  pass('the errors, the time limits and the version of the worker');

  /* The examples and the charts say names, not codes. */
  const chart = (question, columns, rows, level, name) => P.guidedChart(question, {columns, rows}, 'es', level, 'source_records', (column, id) => name[id] || '');
  const countries = chart('regions', ['country_id', 'source_rows', 'depths_with_km'], [['JPN', 1811362, 1], ['outside', 5, 1], ['MEX', 2, 1]], 'country', {JPN: 'Japón'}); for (const text of ['Japón', 'Fuera de polígonos terrestres', 'México', '1.811.362']) assert.ok(countries.includes(text), text); assert.ok(!countries.includes('JPN'));
  const own = chart('regions', ['country_id', 'admin1_id', 'source_rows', 'depths_with_km'], [['MEX', 'MEX-2706', 9, 1], ['USA', 'USA-3521', 8, 1], ['outside', 'admin1-outside', 5, 1]], 'admin1', {'MEX-2706': 'Baja California', 'USA-3521': 'California'}); for (const text of ['Baja California · México', 'California · Estados Unidos', 'Fuera de polígonos terrestres']) assert.ok(own.includes(text), text);
  /* A name that is too long has its country below: without it these two bars would read the same. */
  const long = chart('regions', ['country_id', 'admin1_id', 'source_rows', 'depths_with_km'], [['MEX', 'admin1-outside', 9, 1], ['USA', 'admin1-outside', 8, 1]], 'admin1', {'admin1-outside': 'Fuera de polígonos administrativos'}); assert.deepEqual([...long.matchAll(/<\/title>([^<]*)<tspan[^>]*>([^<]*)</g)].map(found => found.slice(1).join(' / ')), ['Fuera de polígonos adminis… / México', 'Fuera de polígonos adminis… / Estados Unidos']);
  pass('the charts write the names of countries and states');
}
main().catch(error => { console.error(error); process.exit(1); });
