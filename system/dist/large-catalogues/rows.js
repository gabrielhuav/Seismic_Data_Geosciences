/* The large catalogues as the rest of the site reads a catalogue: an entry for the menus, rows with named values, and selections.
   A row only holds its package and its number; its values are read from the columns when they are asked for. Pure functions, without the page. */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./store.js'));
  else root.SeismicLargeRows = factory(root.LargeCatalogueStore);
})(typeof globalThis === 'object' ? globalThis : this, function (S) {
  'use strict';
  const {NONE} = S, RADIANS = Math.PI / 180, EARTH = 6371;
  const plain = text => String(text ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const range = n => new Uint32Array(n).map((_, i) => i);

  /* ---------- the entry of a catalogue in the menus, with the names of data/catalogs.json ---------- */
  function definition(entry, manifest) {
    const [south, west, north, east] = entry.box, year = ms => new Date(ms).getUTCFullYear(), folder = 'large-catalogues/data/';
    /* The two categories of the catalogue, and those that leave out quarry blasts and other events, which is the usual selection. The magnitude types have a menu of their own in the page. */
    const names = ['kindA', 'kindB'], kinds = Object.fromEntries(entry.fields.map((field, k) => [field, names[k]]).filter(([field]) => field.name !== 'magnitude_type')
      .map(([field, name]) => [name, [...field.values.some(value => value.off) ? ['__usual__'] : [], ...field.values.map(value => value.code || '__missing__')]]));
    const usual = Object.fromEntries(Object.entries(kinds).filter(([, values]) => values[0] === '__usual__').map(([name]) => [name, '__usual__']));
    return {id: entry.key, large: true, kinds, usual, provider: entry.provider_id, provider_name: entry.provider, label: entry.label, years: [year(entry.first_ms), year(entry.last_ms)],
      /* One decimal, downwards: the fields of the page go in steps of 0.1. */
      minimum_magnitude: Math.floor(entry.magnitude[0] * 10) / 10, bounds: [[south, west], [north, east]], wrap: entry.wrap,
      events_url: folder + entry.files.columns.path, manifest_url: folder + 'manifest.json', sha256: entry.files.columns.sha256, snapshot: 'sha256:' + entry.files.columns.sha256,
      bytes: ['columns', 'more', 'ids', 'places'].reduce((sum, name) => sum + (entry.files[name]?.bytes || 0), 0),
      event_count: entry.events, record_count: entry.events, without_magnitude: entry.without_magnitude, count_unit: 'records', depth_unit: 'km', identifier_kind: 'source_event_id',
      ...[...entry.fields, ...entry.more].some(({name}) => name === 'magnitude_type') ? {} : {magnitude_type_status: 'not_provided_in_source'},
      coverage_period: {start_utc: new Date(entry.first_ms).toISOString(), end_inclusive_utc: new Date(entry.last_ms).toISOString()}, role: 'exploration', schema: manifest.schema, entry};
  }

  /* ---------- columns ---------- */
  function planes(bytes, at, n, Type) {
    const values = new Type(n), size = values.BYTES_PER_ELEMENT;
    if (size === 1) values.set(bytes.subarray(at, at + n));
    else if (size === 2) for (let i = 0; i < n; i++) values[i] = bytes[at + i] | bytes[at + n + i] << 8;
    else for (let i = 0; i < n; i++) values[i] = bytes[at + i] | bytes[at + n + i] << 8 | bytes[at + 2 * n + i] << 16 | bytes[at + 3 * n + i] << 24;
    return values;
  }

  /* Names that the site uses for the columns of the providers. The two categories of each catalogue keep theirs. */
  const TEXTS = {magnitude_type: 'magType', network: 'net', location_source: 'locationSource', magnitude_source: 'magSource', source_event_type: 'event_type'};
  const ERRORS = {horizontal_error: 'horizontalError', depth_error: 'depthError', magnitude_error: 'magError'};

  /* `files` has the unpacked bytes of the catalogue: columns (or `data`, when they are already decoded), more, ids (or their result) and, in ComCat, places. `regions` is the content of regions.json.gz. */
  function open(entry, manifest, files, regions, hashes = {}) {
    const n = entry.events, data = files.data || S.decode(files.columns, entry), texts = {}, numbers = {}, codes = {}, more = files.more;
    let at = 0;
    for (const column of entry.more) {
      const Type = column.name === 'state' ? Uint16Array : column.scale ? Int32Array : Uint8Array, values = planes(more, at, n, Type);
      at += n * Type.BYTES_PER_ELEMENT;
      if (column.scale) numbers[ERRORS[column.name]] = {values, scale: column.scale, given: column.given};
      else if (column.name === 'country' || column.name === 'state') codes[column.name] = values;
      else {
        const list = column.values.map(value => typeof value === 'string' ? value : value[0]);
        texts[TEXTS[column.name] || column.name] = {codes: values, list: list.map(text => text || null), counts: column.name === 'file' ? null : column.values.map(value => value[1])};
      }
    }
    entry.fields.forEach((field, k) => {
      const name = field.name === 'review_status' ? 'status' : field.name;
      if (!texts[TEXTS[field.name] || name]) texts[name] = {codes: data.codes[k], list: field.values.map(value => value.code || null), counts: field.values.map(value => value.events)};
    });
    const years = new Uint16Array(n), first = new Date(data.time[0]).getUTCFullYear(), last = new Date(data.time[n - 1]).getUTCFullYear();
    for (let year = first, i = 0; year <= last; year++) for (const end = year === last ? n : firstAt(data.time, Date.UTC(year + 1, 0, 1)); i < end; i++) years[i] = year;
    const countries = [...regions.countries.map(country => country.id), 'boundary', 'outside'], states = [...regions.states.map(state => state.id), 'admin1-boundary', 'admin1-outside', 'admin1-unavailable'];
    const pack = {large: true, entry, catalog: definition(entry, manifest), size: n, ...data, years, codes: data.codes, country: codes.country, state: codes.state, countryIds: countries, stateIds: states, texts, numbers, regions};
    Object.assign(pack, files.ids.starts ? files.ids : identifiers(files.ids, n), files.places ? references(files.places, entry.place_text, n) : {});
    /* The names of the columns that this catalogue has, in the order of the other catalogues. */
    const given = name => texts[name] || numbers[name];
    pack.fields = ['id', 'time', 'latitude', 'longitude', 'depth', 'mag', ...['magType', 'net', 'locationSource', 'magSource', 'horizontalError', 'depthError', 'magError'].filter(given), ...(files.places ? ['place'] : []),
      ...Object.keys(texts).filter(name => !['magType', 'net', 'locationSource', 'magSource', 'file'].includes(name)), 'file', 'country_id', 'admin1_id'];
    pack.manifest = {schema: manifest.schema, provider: entry.provider, files: texts.file.list.map(path => ({path})), citation: entry.citation, terms: entry.terms, source_page: entry.source_page, identifier_kind: 'source_event_id', snapshot_commit: pack.catalog.snapshot};
    pack.hashes = {events: entry.files.columns.sha256, manifest: hashes.manifest || null, more: entry.files.more.sha256, ids: entry.files.ids.sha256, ...(files.places ? {places: entry.files.places.sha256} : {})};
    pack.timeExtent = {first: new Date(data.time[0]).toISOString(), last: new Date(data.time[n - 1]).toISOString()};
    pack.kept = new Array(n);
    pack.rowOf = id => find(pack, id);
    pack.events = rowsOf(pack, range(n));
    return pack;
  }
  function firstAt(time, t) {
    let low = 0, high = time.length;
    while (low < high) { const middle = low + high >> 1; if (time[middle] < t) low = middle + 1; else high = middle; }
    return low;
  }

  /* The identifiers stay as one text, and `starts` says where each line begins. */
  function identifiers(bytes, n) {
    const starts = new Uint32Array(n + 1);
    for (let at = 0, line = 1; line <= n; at++) if (bytes[at] === 10) starts[line++] = at + 1;
    return {idText: new TextDecoder().decode(bytes), starts, prefix: ''};
  }
  const idOf = (pack, i) => pack.idText.slice(pack.starts[i], pack.starts[i + 1] - 1);
  /* The number of the row with an identifier, or -1. */
  function find(pack, id) {
    const text = id.startsWith(pack.prefix) ? id.slice(pack.prefix.length) : '', {idText, starts} = pack;
    if (!text || text.includes('\n')) return -1;
    const at = idText.startsWith(text + '\n') ? 0 : idText.indexOf('\n' + text + '\n') + 1;
    return at || idText.startsWith(text + '\n') ? lineAt(starts, at) : -1;
  }
  /* The line of a position of the text. */
  function lineAt(starts, at) {
    let low = 0, high = starts.length - 1;
    while (low < high) { const middle = low + high + 1 >> 1; if (starts[middle] <= at) low = middle; else high = middle - 1; }
    return low;
  }

  /* ComCat describes the place as "24 km S of Adak, Alaska": number of the reference, distance and direction of every row. */
  function references(bytes, {names_bytes: size, directions}, n) {
    return {references: new TextDecoder().decode(bytes.subarray(0, size)).split('\n').slice(0, -1), reference: planes(bytes, size, n, Uint16Array), distance: planes(bytes, size + 2 * n, n, Uint16Array), direction: planes(bytes, size + 4 * n, n, Uint8Array), directions};
  }

  /* The other catalogues have no description. The page gives the nearest of the towns that the manifest lists for the region. */
  const POINTS = {en: ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], es: ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'], fr: ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO']};
  const FROM = {en: (km, point, town) => `${km} km ${point} of ${town}`, es: (km, point, town) => `${km} km al ${point} de ${town}`, 
    fr: (km, point, town) => `${km} km ${/^[EO]$/.test(point) ? 'à l’' : 'au '}${point} ${/^[AEIOU]/.test(town) ? 'd’' : 'de '}${town}`};
  function towns(pack) {
    pack.towns ||= pack.entry.places.map(({name, latitude, longitude}) => {
      const a = latitude * RADIANS, b = longitude * RADIANS;
      return {name, a, b, x: Math.cos(a) * Math.cos(b), y: Math.cos(a) * Math.sin(b), z: Math.sin(a)};
    });
    return pack.towns;
  }
  function nearest(pack, i) {
    const scale = pack.entry.position_scale, a = pack.latitude[i] / scale * RADIANS, b = pack.longitude[i] / scale * RADIANS, x = Math.cos(a) * Math.cos(b), y = Math.cos(a) * Math.sin(b), z = Math.sin(a), list = towns(pack);
    let best = 0, most = -2;
    for (let k = 0; k < list.length; k++) { const cosine = x * list[k].x + y * list[k].y + z * list[k].z; if (cosine > most) { most = cosine; best = k; } }
    return best;
  }
  function near(pack, i, language) {
    const scale = pack.entry.position_scale, town = towns(pack)[nearest(pack, i)], a = pack.latitude[i] / scale * RADIANS, b = pack.longitude[i] / scale * RADIANS;
    const chord = Math.hypot(Math.cos(a) * Math.cos(b) - town.x, Math.cos(a) * Math.sin(b) - town.y, Math.sin(a) - town.z), km = Math.round(2 * EARTH * Math.asin(Math.min(1, chord / 2)));
    const bearing = Math.atan2(Math.sin(b - town.b) * Math.cos(a), Math.cos(town.a) * Math.sin(a) - Math.sin(town.a) * Math.cos(a) * Math.cos(b - town.b)) / RADIANS;
    const own = FROM[language] ? language : 'en', point = POINTS[own][Math.round((bearing + 360) % 360 / 45) % 8];
    return km ? FROM[own](km, point, town.name) : town.name;
  }
  function placeOf(pack, i, language) {
    if (!pack.references) return near(pack, i, language);
    const direction = pack.directions[pack.direction[i]], reference = pack.references[pack.reference[i]];
    return direction ? `${pack.distance[i]} km ${direction} of ${reference}` : reference;
  }

  /* ---------- rows ---------- */
  const settings = {language: 'es'};   // of the names that the page gives to the places
  const text = name => ({get() { const column = this.pack.texts[name]; return column ? column.list[column.codes[this.i]] : null; }, enumerable: true});
  const error = name => ({get() { const column = this.pack.numbers[name], value = column ? column.values[this.i] : NONE; return value === NONE ? null : value / column.scale; }, enumerable: true});
  class Row {
    constructor(pack, i) { this.pack = pack; this.i = i; }
    get id() { return this.pack.prefix + idOf(this.pack, this.i); }
    get source_event_id() { return idOf(this.pack, this.i); }
    get _catalog_id() { return this.pack.catalog.id; }
    get catalog_id() { return this.pack.catalog.id; }
    get data_provider() { return this.pack.catalog.provider; }
    get ms() { return this.pack.time[this.i]; }
    get time() { return new Date(this.pack.time[this.i]).toISOString(); }
    get year() { return this.pack.years[this.i]; }
    get latitude() { return this.pack.latitude[this.i] / this.pack.entry.position_scale; }
    get longitude() { return this.pack.longitude[this.i] / this.pack.entry.position_scale; }
    get depth() { return this.pack.depth[this.i] / 1000; }
    get depth_unit() { return 'km'; }
    get mag() { const m = this.pack.magnitude[this.i]; return m === NONE ? null : m / this.pack.entry.magnitude_scale; }
    get country_id() { return this.pack.countryIds[this.pack.country[this.i]]; }
    get admin1_id() { return this.pack.stateIds[this.pack.state[this.i]]; }
    get place() { return placeOf(this.pack, this.i, settings.language); }
    get event_url() { const page = this.pack.entry.event_page; return page ? page.replace('{id}', encodeURIComponent(idOf(this.pack, this.i))) : null; }
    toJSON() { return Object.fromEntries(this.pack.fields.map(name => [name, this[name]])); }
  }
  for (const name of [...Object.values(TEXTS), 'status', 'file', 'location_method', 'relocated', 'detection', 'evaluation_mode', 'depth_type', 'evaluation_method', 'evaluation_status']) Object.defineProperty(Row.prototype, name, text(name));
  for (const name of Object.values(ERRORS)) Object.defineProperty(Row.prototype, name, error(name));

  /* The rows of some numbers, always the same object for the same number. `parts` lets the map and the charts read the columns. */
  function rowsOf(pack, index) {
    const {kept} = pack, rows = new Array(index.length);
    for (let j = 0; j < index.length; j++) { const i = index[j]; rows[j] = kept[i] ||= new Row(pack, i); }
    rows.parts = [{pack, index}];
    return rows;
  }

  /* ---------- filters ---------- */
  const keep = (index, codes, wanted) => {
    let count = 0;
    for (let j = 0; j < index.length; j++) if (wanted[codes[index[j]]]) index[count++] = index[j];
    return index.subarray(0, count);
  };
  const wanted = (list, test) => Uint8Array.from(list, value => test(value) ? 1 : 0);
  /* An event without magnitude, or without depth in the other catalogues, only passes when nothing limits that value. */
  const withoutLimit = (pack, f) => f.magMin <= pack.catalog.minimum_magnitude && f.magMax >= 10;

  /* Numbers of the rows that pass the filters of the site, in order of time. */
  function select(pack, f) {
    const {time, magnitude, depth, entry} = pack, s = entry.magnitude_scale, unknown = withoutLimit(pack, f);
    const m0 = Math.ceil(f.magMin * s - 1e-6), m1 = Math.floor(f.magMax * s + 1e-6), d0 = f.depthMin === undefined || f.depthMin === null ? -Infinity : Math.ceil(f.depthMin * 1000 - 1e-6), d1 = Math.floor(f.depthMax * 1000 + 1e-6);
    const from = Math.max(Date.UTC(f.yearFrom, 0, 1), f.dateFrom ? Date.parse(f.dateFrom) : -Infinity), end = Math.min(Date.UTC(f.yearTo + 1, 0, 1), f.dateTo ? Date.parse(f.dateTo) + S.DAY : Infinity);
    const last = firstAt(time, end);
    let i = firstAt(time, from), count = 0, index = new Uint32Array(Math.max(0, last - i));
    for (; i < last; i++) {
      const m = magnitude[i];
      if (m === NONE ? !unknown : m < m0 || m > m1) continue;
      if (depth[i] < d0 || depth[i] > d1) continue;
      index[count++] = i;
    }
    index = index.subarray(0, count);
    const chosen = (name, value) => {
      if (!value) return;
      const column = pack.texts[name];
      if (!column) { if (value !== '__missing__') index = index.subarray(0, 0); return; }
      index = keep(index, column.codes, wanted(column.list, item => value === '__missing__' ? item === null : item === value));
    };
    chosen('magType', f.magType);
    chosen('locationSource', f.originSource);
    if (f.country) index = keep(index, pack.country, wanted(pack.countryIds, id => id === f.country));
    if (f.admin1) index = keep(index, pack.state, wanted(pack.stateIds, id => id === f.admin1));
    if (f.missingOnly && pack.numbers.horizontalError) { const {values} = pack.numbers.horizontalError; index = index.filter(i => values[i] === NONE); }
    if (f.unmOnly || f.exactCopies) index = index.subarray(0, 0);
    [f.kindA, f.kindB].forEach((value, k) => {
      const field = entry.fields[k];
      if (value && field) index = keep(index, pack.codes[k], wanted(field.values, item => value === '__usual__' ? !item.off : (item.code || '__missing__') === value));
    });
    const words = plain(f.search).replace(/\s+/g, ' ').trim();
    if (words) { const matches = matcher(pack, words); index = index.filter(matches); }
    return index;
  }

  /* A row answers a search with its identifier, with its place, or with the name of its country or state in either language. */
  function matcher(pack, words) {
    const {starts, regions} = pack, byId = new Set(), ids = pack.plainIds ||= pack.idText.toLowerCase();
    for (let at = ids.indexOf(words); at >= 0; ) {
      const line = lineAt(starts, at);
      byId.add(line);
      at = ids.indexOf(words, starts[line + 1]);
    }
    const named = list => Uint8Array.from(list, ({en, es}) => plain(en).includes(words) || plain(es).includes(words) ? 1 : 0), countries = named(regions.countries), states = named(regions.states);
    const inRegion = i => countries[pack.country[i]] || states[pack.state[i]];
    if (!pack.references) {
      const list = wanted(pack.entry.places, town => plain(town.name).includes(words));
      if (!list.includes(1)) return i => Boolean(byId.has(i) || inRegion(i));
      pack.nearestTown ||= new Uint8Array(pack.size).map((_, i) => nearest(pack, i));
      return i => Boolean(byId.has(i) || inRegion(i) || list[pack.nearestTown[i]]);
    }
    /* The descriptions are in English: a country named in Spanish is also looked for with its English name. */
    const searches = [words, ...regions.countries.filter(country => words.length > 3 && plain(country.es).includes(words) && !plain(country.en).includes(words)).map(country => plain(country.en))];
    const tests = searches.map(search => described(pack, search));
    return i => Boolean(byId.has(i) || inRegion(i) || tests.some(test => test(i)));
  }

  /* Whether a description contains some words. They can be in the reference, in the distance and direction before it, or across both. */
  function described(pack, words) {
    pack.plainReferences ||= pack.references.map(plain);
    const {plainReferences, reference, distance, direction, directions} = pack, inside = wanted(plainReferences, name => name.includes(words)), before = new Map();
    const start = {};
    return i => {
      if (inside[reference[i]]) return true;
      const way = directions[direction[i]];
      if (!way) return false;
      const key = distance[i] * 256 + direction[i];
      let found = before.get(key);
      if (found === undefined) {
        const head = plain(`${distance[i]} km ${way} of `);
        found = head.includes(words) ? true : Array.from(words.slice(1), (_, k) => k + 1).filter(length => head.endsWith(words.slice(0, length)));
        before.set(key, found);
      }
      return found === true || found.some(length => (start[length] ||= wanted(plainReferences, name => name.startsWith(words.slice(length))))[reference[i]]);
    };
  }

  /* ---------- order ---------- */
  /* `recent` and `oldest` follow the time; `mag` puts the largest first, then the most recent, and the events without magnitude at the end. */
  function ordered(pack, index, sort) {
    if (sort === 'oldest') return index;
    const reversed = Uint32Array.from(index).reverse();
    if (sort !== 'mag') return reversed;
    const {magnitude, entry} = pack, low = Math.round(entry.magnitude[0] * entry.magnitude_scale), size = Math.round(entry.magnitude[1] * entry.magnitude_scale) - low + 2, starts = new Uint32Array(size + 1);
    const place = i => magnitude[i] === NONE ? size - 1 : size - 2 - (magnitude[i] - low);
    for (let j = 0; j < reversed.length; j++) starts[place(reversed[j]) + 1]++;
    for (let k = 0; k < size; k++) starts[k + 1] += starts[k];
    const result = new Uint32Array(reversed.length);
    for (let j = 0; j < reversed.length; j++) result[starts[place(reversed[j])]++] = reversed[j];
    return result;
  }

  /* The rows of a package that pass the filters, in the order asked for. */
  const filter = (pack, f, sort = 'recent') => rowsOf(pack, ordered(pack, select(pack, f), sort));

  /* How many of the rows have each value of a column of codes. */
  function tally(index, codes, size) {
    const counts = new Uint32Array(size);
    for (let j = 0; j < index.length; j++) counts[codes[index[j]]]++;
    return counts;
  }
  const named = (ids, counts) => new Map(ids.map((id, k) => [id, counts[k]]).filter(([, count]) => count));
  const countries = (pack, index) => named(pack.countryIds, tally(index, pack.country, pack.countryIds.length));
  const states = (pack, index) => named(pack.stateIds, tally(index, pack.state, pack.stateIds.length));

  return Object.freeze({definition, open, identifiers, find, idOf, placeOf, near, rowsOf, select, ordered, filter, tally, countries, states, matcher, withoutLimit, plain, settings, Row});
});
