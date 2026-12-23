'use strict';
/* The large catalogues as rows of the site: every value and every selection is compared with a plain reading written here. */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
const folder = path.join(__dirname, '../system/dist/large-catalogues'), S = require(folder + '/store.js'), R = require(folder + '/rows.js'), V = require('../system/dist/view-state.js');
const manifest = JSON.parse(fs.readFileSync(folder + '/data/manifest.json', 'utf8')), unpack = file => new Uint8Array(zlib.gunzipSync(fs.readFileSync(folder + '/data/' + file.path)));
const regions = JSON.parse(Buffer.from(unpack(manifest.regions)).toString()), wanted = process.argv.slice(2);
const pass = text => console.log('PASS ' + text);
let seed = 20261223;
const random = n => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor(seed / 2147483648 * n); };
const plain = text => String(text ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const names = list => new Map(list.map(({id, en, es}) => [id, plain(en) + '\n' + plain(es)])), landNames = names(regions.countries), stateNames = names(regions.states);

for (const entry of manifest.catalogues.filter(({key}) => !wanted.length || wanted.includes(key))) {
  const n = entry.events, files = Object.fromEntries(Object.entries(entry.files).map(([name, file]) => [name, unpack(file)]));
  const pack = R.open(entry, manifest, files, regions), {events} = pack, scale = entry.position_scale;
  assert.equal(events.length, n); assert.equal(pack.size, n); assert.equal(events.parts[0].index.length, n);

  /* ---------- the values of a row, read here from the bytes ---------- */
  const at = {}, sizes = {country: 1, state: 2, file: 1};
  let place = 0;
  for (const column of entry.more) { at[column.name] = place; place += n * (column.scale ? 4 : sizes[column.name] || 1); }
  assert.equal(place, files.more.length);
  const byte = (name, i) => files.more[at[name] + i], wide = i => byte('state', i) + 256 * files.more[at.state + n + i];
  const whole = (name, i) => new DataView(Uint8Array.from([0, 1, 2, 3], k => files.more[at[name] + k * n + i]).buffer).getInt32(0, true);
  const ids = Buffer.from(files.ids).toString().split('\n'), references = files.places && Buffer.from(files.places.subarray(0, entry.place_text.names_bytes)).toString().split('\n');
  const described = i => {
    const from = entry.place_text.names_bytes, value = (k, j) => files.places[from + k * n + j], name = references[value(0, i) + 256 * value(1, i)], km = value(2, i) + 256 * value(3, i), way = entry.place_text.directions[value(4, i)];
    return way ? `${km} km ${way} of ${name}` : name;
  };
  const same = {magType: 'magnitude_type', net: 'network', locationSource: 'location_source', magSource: 'magnitude_source'}, column = name => entry.more.find(item => item.name === name);
  for (let k = 0; k < 3000; k++) {
    const i = k < 2 ? k * (n - 1) : random(n), row = events[i], text = name => column(name) ? column(name).values[byte(name, i)][0] || null : null;
    assert.equal(row.i, i); assert.equal(row.id, ids[i]); assert.equal(row.source_event_id, ids[i]); assert.equal(row._catalog_id, entry.key); assert.equal(R.find(pack, ids[i]), i);
    assert.equal(row.time, new Date(row.ms).toISOString()); assert.equal(row.year, Number(row.time.slice(0, 4))); assert.equal(row.ms, pack.time[i]);
    assert.deepEqual([row.latitude, row.longitude, row.depth, row.mag], [pack.latitude[i] / scale, pack.longitude[i] / scale, pack.depth[i] / 1000, pack.magnitude[i] === S.NONE ? null : pack.magnitude[i] / entry.magnitude_scale]);
    assert.equal(row.country_id, [...regions.countries.map(({id}) => id), 'boundary', 'outside'][byte('country', i)]);
    assert.equal(row.admin1_id, [...regions.states.map(({id}) => id), 'admin1-boundary', 'admin1-outside', 'admin1-unavailable'][wide(i)]);
    assert.equal(row.file, column('file').values[byte('file', i)]);
    for (const [name, source] of Object.entries(same)) if (name !== 'magType' || column(source)) assert.equal(row[name], text(source), name);
    for (const [name, source] of Object.entries({horizontalError: 'horizontal_error', depthError: 'depth_error', magError: 'magnitude_error'})) {
      const value = column(source) ? whole(source, i) : S.NONE;
      assert.equal(row[name], value === S.NONE ? null : value / 1000, name);
    }
    entry.fields.forEach((field, f) => {
      const code = field.values[pack.codes[f][i]].code || null, name = {magnitude_type: 'magType', review_status: 'status'}[field.name] || field.name;
      if (name === 'magType') assert.ok(code === 'other' || code === row.magType.toLowerCase()); else if (name === 'event_type' && column('source_event_type')) assert.ok(code === 'other' || code === row.event_type); else assert.equal(row[name], code, name);
    });
    if (references) assert.equal(row.place, described(i));
    const written = JSON.parse(JSON.stringify(row));
    assert.deepEqual(Object.keys(written), pack.fields); assert.equal(written.id, ids[i]); assert.equal(written.mag, row.mag);
  }
  for (const missing of ['', 'zz-not-here', ids[5] + '0123', ids[3] + '\n' + ids[4], ids[2].slice(0, -1)]) assert.equal(R.find(pack, missing), ids.indexOf(missing) < n && missing ? ids.indexOf(missing) : -1);
  for (const [name, item] of Object.entries(pack.numbers)) assert.equal(item.values.reduce((sum, value) => sum + (value !== S.NONE), 0), item.given, name);
  for (const [name, item] of Object.entries(pack.texts)) if (item.counts) assert.deepEqual(Array.from(R.tally(R.select(pack, {...V.catalogDefaults(pack.catalog), kindA: '', kindB: ''}), item.codes, item.list.length)), item.counts, name);

  /* ---------- the entry of the menus ---------- */
  const {catalog} = pack, usual = {...V.catalogDefaults(catalog), kindA: '', kindB: ''};
  assert.deepEqual([catalog.id, catalog.event_count, catalog.years], [entry.key, n, [events[0].year, events[n - 1].year]]);
  assert.ok(catalog.minimum_magnitude <= entry.magnitude[0] && catalog.minimum_magnitude > entry.magnitude[0] - .1 && Math.abs(catalog.minimum_magnitude * 10 % 1) < 1e-9);
  assert.equal(V.validateFilters(usual, {catalog}).valid, true); assert.equal(R.select(pack, usual).length, n, 'without a category, the first filters of a catalogue leave nothing out');
  const other = entry.fields.flatMap(field => field.values.filter(value => value.off)).reduce((sum, value) => sum + value.events, 0);
  assert.equal(R.select(pack, V.catalogDefaults(catalog)).length, n - other, 'the first selection leaves out quarry blasts and other events'); assert.equal(Object.keys(catalog.usual).length, other ? 1 : 0);

  /* ---------- filters and order, against the same questions asked to the rows ---------- */
  const answers = (row, f) => {
    const words = plain(f.search).trim(), day = row.time.slice(0, 10), unlimited = f.magMin <= catalog.minimum_magnitude && f.magMax >= 10;
    return row.year >= f.yearFrom && row.year <= f.yearTo && (row.mag === null ? unlimited : row.mag >= f.magMin && row.mag <= f.magMax) && row.depth <= f.depthMax && row.depth >= (f.depthMin ?? -Infinity)
      && (!f.dateFrom || day >= f.dateFrom) && (!f.dateTo || day <= f.dateTo) && (!f.magType || (f.magType === '__missing__' ? row.magType === null : row.magType === f.magType)) && (!f.originSource || row.locationSource === f.originSource)
      && (!f.country || row.country_id === f.country) && (!f.admin1 || row.admin1_id === f.admin1) && (!f.missingOnly || row.horizontalError === null)
      && (!words || [plain(row.id), plain(row.place), landNames.get(row.country_id), stateNames.get(row.admin1_id)].some(text => text?.includes(words)));
  };
  const some = Array.from({length: 15000}, () => random(n)).sort((a, b) => a - b).filter((i, k, list) => i !== list[k - 1]), trials = [], value = (list, i) => list[random(list.length)];
  const landed = pack.country.reduce((set, code) => set.add(code), new Set()), countryIds = Array.from(landed, code => pack.countryIds[code]);
  for (let k = 0; k < 24; k++) {
    const [a, b] = [events[random(n)], events[random(n)]].sort((p, q) => p.i - q.i), f = {...usual};
    if (k % 3) Object.assign(f, {yearFrom: a.year, yearTo: b.year});
    if (k % 4 === 1) Object.assign(f, {magMin: Math.min(a.mag ?? 2, b.mag ?? 3), magMax: Math.max(a.mag ?? 2, b.mag ?? 3)});
    if (k % 5 === 2) f.depthMax = a.depth;
    if (k % 5 === 3) f.depthMin = b.depth;
    if (k % 6 === 4) Object.assign(f, {dateFrom: a.time.slice(0, 10), dateTo: b.time.slice(0, 10)});
    if (k % 4 === 2) f.country = value(countryIds);
    if (k % 8 === 3) { const row = events[random(n)]; if (row.admin1_id && !row.admin1_id.startsWith('admin1-')) Object.assign(f, {country: row.country_id, admin1: row.admin1_id}); }
    if (k % 7 === 1) f.magType = a.magType || '__missing__';
    if (k % 7 === 2 && a.locationSource) f.originSource = a.locationSource;
    if (k % 9 === 5) f.missingOnly = true;
    trials.push(f);
  }
  const {language} = R.settings;
  for (const words of ['California', 'japon', 'México', '10 km S', ids[7], ids[9].slice(0, 6), 'xyzzy', 'Ridge', 'Wellington']) trials.push({...usual, search: words});
  let found = 0;
  for (const f of trials) {
    const chosen = R.select(pack, f), inside = new Set(chosen);
    assert.ok(chosen.every((i, j) => !j || i > chosen[j - 1]), 'in order of time');
    if (f.search && !references) {
      /* These catalogues have no description of the place: a town is found when it is the nearest one of the list. */
      const words = plain(f.search);
      for (const i of some) { const town = entry.places.some(({name}) => plain(name).includes(words) && events[i].place.endsWith(name)); assert.equal(inside.has(i), town || answers(Object.create(events[i], {place: {value: ''}}), f), `${entry.key} ${f.search} ${i}`); }
    } else {
      /* A country named in Spanish is also found by its English name in the description. */
      const words = plain(f.search), english = words.length > 3 ? regions.countries.filter(({en, es}) => plain(es).includes(words) && !plain(en).includes(words)).map(({en}) => plain(en)) : [];
      for (const i of some) assert.equal(inside.has(i), answers(events[i], f) || english.some(name => plain(events[i].place).includes(name)), `${entry.key} ${JSON.stringify(f)} ${i}`);
    }
    found += chosen.length;
    if (chosen.length > 60000) continue;
    const rows = Array.from(chosen, i => events[i]), order = sort => Array.from(R.ordered(pack, chosen, sort), i => events[i]);
    assert.deepEqual(order('oldest').map(row => row.i), rows.map(row => row.i)); assert.deepEqual(order('recent').map(row => row.i), rows.map(row => row.i).reverse());
    assert.deepEqual(order('mag').map(row => row.i), [...rows].sort((p, q) => (q.mag ?? -99) - (p.mag ?? -99) || q.i - p.i).map(row => row.i));
    const list = R.filter(pack, f, 'mag');
    assert.equal(list[0], order('mag')[0], 'a row is always the same object'); assert.equal(list.parts[0].index.length, list.length);
    const counts = new Map(); for (const row of rows) counts.set(row.country_id, (counts.get(row.country_id) || 0) + 1);
    assert.deepEqual(new Map([...R.countries(pack, chosen)].sort()), new Map([...counts].sort()));
  }
  assert.ok(found); assert.equal(R.settings.language, language);
  assert.deepEqual(Object.entries(R.settings), [['language', 'es']]);
  if (!references) for (const [name, i] of [['es', 11], ['en', 11]]) { R.settings.language = name; assert.match(events[i].place, name === 'es' ? /^\d+ km al (N|NE|E|SE|S|SO|O|NO) de \S/ : /^\d+ km (N|NE|E|SE|S|SW|W|NW) of \S/); }
  R.settings.language = 'es';
  pass(`${entry.key}: ${n} rows; values of 3000 of them, ${trials.length} selections with their order, and the counts of every category`);
}
