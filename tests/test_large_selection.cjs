'use strict';
/* Selections of the large catalogues: counts, statistics, charts, files and the order of several catalogues together, against the same questions asked row by row with the modules of the rest of the site. */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
const site = path.join(__dirname, '../system/dist'), folder = site + '/large-catalogues', S = require(folder + '/store.js'), R = require(folder + '/rows.js'), Q = require(folder + '/selection.js');
const V = require(site + '/view-state.js'), A = require(site + '/analytics.js'), C = require(site + '/research-charts.js'), M = require(site + '/catalog-composition.js');
const read = file => JSON.parse(fs.readFileSync(site + '/' + file, 'utf8')), manifest = read('large-catalogues/data/manifest.json'), unpack = file => new Uint8Array(zlib.gunzipSync(fs.readFileSync(folder + '/data/' + file.path)));
const regions = JSON.parse(Buffer.from(unpack(manifest.regions)).toString()), wanted = process.argv.slice(2), pass = text => console.log('PASS ' + text);
const open = key => { const entry = manifest.catalogues.find(item => item.key === key); return R.open(entry, manifest, Object.fromEntries(Object.entries(entry.files).map(([name, file]) => [name, unpack(file)])), regions); };
let seed = 7;
const random = n => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor(seed / 2147483648 * n); };

/* Equal, but for the last digits of the means, which are added in another order. */
function close(a, b, where = '') {
  if (typeof a === 'number' && typeof b === 'number') return assert.ok(a === b || Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a)), `${where}: ${a} and ${b}`);
  if (!a || typeof a !== 'object') return assert.equal(a, b, where);
  assert.deepEqual(Object.keys(a).sort(), Object.keys(b).sort(), where);
  for (const key of Object.keys(a)) close(a[key], b[key], where + '.' + key);
}
const byName = list => [...list].sort((a, b) => String(a.catalog_id + a.mag_type).localeCompare(String(b.catalog_id + b.mag_type)));
const inOrder = model => ({...model, points: [...model.points].sort((a, b) => a.magnitude - b.magnitude || a.depth - b.depth)});

/* Everything that the pages show of a selection. */
function check(rows, packs, catalogs, filters, name) {
  const objects = Array.from(rows), summary = Q.summarize(rows, {catalogs, filters, createdUTC: 'now'}), plain = A.summarize(objects, {catalogs, filters, createdUTC: 'now'});
  close({...summary, groups: byName(summary.groups), per_catalog: null}, {...plain, groups: byName(plain.groups), per_catalog: null}, name);
  assert.deepEqual(new Map(summary.per_catalog.map(item => [item.catalog_id, item.record_count])), new Map(plain.per_catalog.map(item => [item.catalog_id, item.record_count])), name);
  assert.deepEqual(Q.figures(rows), {unm: objects.filter(V.isUnmAttributed).length, withoutError: objects.filter(row => row.horizontalError === null).length, types: new Set(objects.map(row => row.magType).filter(Boolean)).size}, name);
  const counts = new Map();
  for (const row of objects) counts.set(row.admin1_id, (counts.get(row.admin1_id) || 0) + 1);
  assert.deepEqual(new Map([...Q.states(rows.parts)].sort()), new Map([...counts].sort()), name);
  assert.equal(Q.count(packs, filters), rows.length, name);
  for (const {catalog_id: catalogId, mag_type: magType} of summary.groups) close(inOrder(Q.distribution(rows, {catalogId, magType, catalogs})), inOrder(C.distribution(objects, {catalogId, magType, catalogs})), name + ' ' + catalogId + ' ' + magType);
  const fields = Q.fieldsOf(packs), from = random(Math.max(1, objects.length - 20)), text = Q.csv(rows, fields, from, from + 20);
  assert.equal(text, objects.slice(from, from + 20).map(row => '\r\n' + fields.map(field => '"' + String(row[field] ?? '').replace(/"/g, '""') + '"').join(',')).join(''));
}

for (const entry of manifest.catalogues.filter(({key}) => !wanted.length || wanted.includes(key))) {
  const pack = open(entry.key), {catalog} = pack, usual = V.catalogDefaults(catalog), n = entry.events;
  assert.deepEqual(new Map([...Q.countries([pack])].sort()), new Map([...R.countries(pack, new Uint32Array(n).map((_, i) => i))].sort()));
  const choices = Q.choices([pack]), many = name => { const counts = new Map(); for (const row of pack.events) counts.set(row[name] || '__missing__', (counts.get(row[name] || '__missing__') || 0) + 1); return counts; };
  for (const [name, counts] of Object.entries(choices.counts)) assert.deepEqual(new Map([...counts].filter(([, count]) => count).sort()), new Map([...many(name === 'originSource' ? 'locationSource' : name)].sort()), entry.key + ' ' + name);
  assert.equal(choices.events.includes(pack.events[n >> 1].id), true); assert.equal(choices.events.includes('not-here'), false); assert.equal(Q.rowOf([pack], pack.events[7].id), pack.events[7]);
  const options = {catalog, ...choices, countries: [...regions.countries.map(({id}) => id), 'outside', 'boundary'], admin1Regions: regions.states.map(({id, country}) => ({id, country_id: country}))};
  for (let k = 0; k < 7; k++) {
    const row = pack.events[random(n)], year = row.year, f = {...usual, ...k ? {yearFrom: year, yearTo: Math.min(usual.yearTo, year + (n > 1e6 ? 0 : 2))} : {magMin: 4}};
    if (k === 2) f.magMin = 2;
    if (k === 3) f.country = row.country_id;
    if (k === 4) Object.assign(f, {dateFrom: year + '-02-10', dateTo: year + '-05-20', depthMin: 5});
    if (k === 5) Object.assign(f, {kindA: '', kindB: ''});
    if (k === 6 && row.magType) f.magType = row.magType;
    const checked = V.validateFilters(f, options);
    assert.deepEqual(checked.errors, [], entry.key + ' ' + JSON.stringify(f));
    const rows = Q.filter([pack], checked.filters, ['recent', 'oldest', 'mag'][k % 3]);
    check(rows, [pack], [catalog], checked.filters, entry.key + ' ' + k);
  }
  /* The same selection through the address of the other page, and back. */
  const data = S.decode(unpack(entry.files.columns), entry), middle = pack.events[random(n)], bases = ['local'], one = name => catalog.kinds[name]?.at(-1);
  for (const change of [{}, {magMin: 3.2}, {yearFrom: middle.year, magMin: 2.5, magMax: 5}, {dateFrom: middle.year + '-01-20', dateTo: middle.year + '-11-03'}, {yearTo: middle.year, depthMin: 4, depthMax: 40}, {kindA: '', kindB: ''}, {kindA: one('kindA') || ''}, {kindB: one('kindB') || ''}]) {
    const checked = V.validateFilters({...usual, ...change}, options), name = entry.key + ' ' + JSON.stringify(change), there = S.parse(Q.studyAddress(checked.filters, catalog), manifest.catalogues, bases);
    assert.deepEqual([checked.errors, there.invalid], [[], []], name);
    const expected = Q.count([pack], checked.filters);
    assert.equal(S.select(data, entry, there.view).length, expected, name);
    const back = V.parseURL('https://example.org/' + Q.exploreAddress(there.view, catalog, 'es'), {...options, catalogs: [catalog], defaultCatalog: entry.key});
    assert.deepEqual([back.invalid, back.view.catalog, Q.count([pack], back.view.filters)], [[], entry.key, expected], name + ' back');
  }
  pass(entry.key + ': counts, statistics, charts and files equal to those of the rows, and the same selection in both pages');
}

if (!wanted.length || wanted.includes('together') || wanted.includes('nine')) {
  /* The four catalogues of North America as the page joins them, and the large ones: all of them with the word `nine`, which takes a minute, and three of them otherwise. */
  const geography = read('data/country-index.json'), states = read('data/admin1-index.json'), inputs = read('data/catalogs.json').catalogs.map(catalog => {
    const {fields, rows} = read(catalog.events_url), countries = geography.catalogs[catalog.id].country_ids, own = states.catalogs[catalog.id].admin1_ids;
    const events = rows.map((row, n) => ({...Object.fromEntries(fields.map((field, k) => [field, row[k]])), year: Number(row[fields.indexOf('time')].slice(0, 4)), country_id: countries[n], admin1_id: own[n]}));
    return {catalog, events, fields: [...fields, 'country_id', 'admin1_id'], manifest: read(catalog.manifest_url), hashes: {events: catalog.sha256, manifest: catalog.manifest_sha256}};
  });
  const joined = M.combine(inputs), older = {catalog: joined.catalog, events: joined.events, fields: joined.fields, inputs}, nine = wanted.includes('nine'), larger = (nine ? manifest.catalogues.map(entry => entry.key) : ['comcat-global', 'scsn-hs2011', 'geonet-nz']).map(open), packs = [older, ...larger], catalogs = [...inputs, ...larger].map(pack => pack.catalog);
  for (const pack of larger) pack.prefix = pack.catalog.id + '~';
  const usual = {...V.defaults, magMin: -2, kindA: '__usual__'}, value = {recent: row => -Date.parse(row.time), oldest: row => Date.parse(row.time), mag: row => row.mag === null ? Infinity : -row.mag};
  for (const [change, sort] of [[{magMin: 6}, 'recent'], [{magMin: 5.5, yearFrom: 2000}, 'mag'], [{yearFrom: 2010, yearTo: 2010}, 'oldest'], [{yearFrom: 2009, yearTo: 2009}, 'mag'], [{country: 'MEX', magMin: 5}, 'recent'], [{search: 'oaxaca', magMin: 4.5}, 'recent'], [{dateFrom: '2010-04-01', dateTo: '2010-04-09', depthMin: 3}, 'oldest'], [{kindA: '', yearFrom: 2003, yearTo: 2003}, 'recent']]) {
    const f = {...usual, ...change}, rows = Q.filter(packs, f, sort), objects = Array.from(rows);
    const alone = larger.map(pack => { const k = Q.typeField(pack.entry); return Array.from(R.select(pack, {...f, kindA: k === 0 ? f.kindA : '', kindB: k === 1 ? f.kindA : ''}), i => pack.events[i]); }), expected = [...V.filterEvents(joined.events, f, sort), ...alone.flat()];
    assert.equal(objects.length, expected.length); assert.ok(objects.length > 20, JSON.stringify(change));
    assert.deepEqual(objects.map(row => row.id).sort(), expected.map(row => row.id).sort()); assert.equal(new Set(objects.map(row => row.id)).size, objects.length, 'identifiers do not repeat');
    for (let j = 1; j < objects.length; j++) {
      const a = value[sort](objects[j - 1]), b = value[sort](objects[j]);
      assert.ok(a < b || a === b && (sort !== 'mag' || Date.parse(objects[j - 1].time) >= Date.parse(objects[j].time)), sort + ' ' + j);
    }
    check(rows, packs, catalogs, f, 'together ' + JSON.stringify(change));
    for (const row of [objects[0], objects.at(-1), objects[objects.length >> 1]]) assert.equal(Q.rowOf(packs, row.id), row);
  }
  /* The joint view with some of its catalogues. */
  for (const list of [['geonet-nz'], ['comcat-global', 'ssn-mx-historical'], ['nrcan-ca-historical', 'usgs-na-2020-2025']]) {
    const f = {...usual, magMin: 5, catalogs: list.join(',')}, rows = Q.filter(packs, f, 'recent'), all = Array.from(Q.filter(packs, {...usual, magMin: 5}, 'recent'));
    assert.deepEqual(Array.from(rows, row => row.id), all.filter(row => list.includes(row._catalog_id)).map(row => row.id)); assert.ok(rows.length > 20);
    assert.deepEqual(rows.parts.map(part => (part.pack?.catalog || part.catalog).id).sort(), [...list].sort()); assert.equal(Q.count(packs, f), rows.length);
  }
  const counts = new Map();
  for (const pack of [{events: joined.events}, ...larger]) for (const row of pack.events) counts.set(row.country_id, (counts.get(row.country_id) || 0) + 1);
  assert.deepEqual(new Map([...Q.countries(packs)].sort()), new Map([...counts].sort()));
  pass((nine ? 'nine' : 'seven') + ' catalogues together: selection, order, counts, statistics and charts');

  const strongest = Q.filter(packs, {...usual, magMin: 7});
  Q.proof(strongest, require('node:crypto').webcrypto).then(proof => {
    const document = Q.queryDocument({view: {filters: usual, sort: 'recent'}, catalog: {id: V.worldCatalog, provider: 'all'}, packs, rows: strongest, proof, manifest, manifestHash: 'm', pageURL: 'https://example.org/', createdUTC: 'now'});
    assert.equal(document.schema, 'seismic-large-query/1'); assert.equal(document.inputs.length, 4 + larger.length); assert.equal(document.result.per_catalogue.reduce((sum, item) => sum + item.records, 0), document.result.row_count);
    assert.ok(document.result.per_catalogue.every(item => /^[a-f0-9]{64}$/.test(item.row_numbers_sha256 || item.identifiers_sha256)));
    assert.ok(document.inputs.slice(4).every(input => input.citation && input.terms && input.files.columns.sha256.length === 64));
    pass('the document of a query says its files, its credits and what identifies the answer');
  }).catch(error => { console.error(error); process.exitCode = 1; });
}
