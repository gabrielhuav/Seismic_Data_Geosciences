/* Selections with events of the large catalogues: one of them alone, or all the catalogues of the site together.
   The results have the form that the rest of the site expects, but they are read from the columns, without going through a million rows. Pure functions, without the page.
   A package is one of `rows.js`, or {catalog, events, inputs} with the rows of the other catalogues together. */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./store.js'), require('./rows.js'), require('../view-state.js'), require('../analytics.js'), require('../research-charts.js'));
  else root.SeismicLargeSelection = factory(root.LargeCatalogueStore, root.SeismicLargeRows, root.SeismicViewState, root.SeismicAnalytics, root.SeismicResearchCharts);
})(typeof globalThis === 'object' ? globalThis : this, function (S, R, V, A, C) {
  'use strict';
  const {NONE} = S, KIND = ['kindA', 'kindB'];

  /* ---------- filters ---------- */
  /* Among several catalogues only the type of event has the same meaning, so the other category of each one is not limited. */
  const typeField = entry => entry.fields.findIndex(field => field.name === 'event_type');
  function ownFilters(pack, f) { const k = typeField(pack.entry); return {...f, kindA: k === 0 ? f.kindA : '', kindB: k === 1 ? f.kindA : ''}; }

  /* The rows of the other catalogues in order of time, once for each package. */
  function inTime(pack) {
    if (!pack.ordered) {
      const times = Float64Array.from(pack.events, row => Date.parse(row.time)), order = new Uint32Array(times.length).map((_, i) => i).sort((a, b) => times[a] - times[b] || a - b);
      pack.ordered = Array.from(order, i => pack.events[i]);
      pack.times = times.sort();
    }
    return pack;
  }
  function older(pack, f, sort, has) {
    const {ordered, times} = inTime(pack), passes = V.matcher(f), rows = [], ms = [];
    const take = i => { if (has(ordered[i]._catalog_id) && passes(ordered[i])) { rows.push(ordered[i]); ms.push(times[i]); } };
    if (sort === 'oldest') for (let i = 0; i < ordered.length; i++) take(i);
    else for (let i = ordered.length - 1; i >= 0; i--) take(i);
    if (sort !== 'mag') return {rows, ms};
    const order = rows.map((_, i) => i).sort((a, b) => rows[b].mag - rows[a].mag || a - b);
    return {rows: order.map(i => rows[i]), ms: order.map(i => ms[i])};
  }

  /* Which catalogues of the joint view a selection has: all of them, or those of the list `f.catalogs`. */
  const included = f => { const list = f.catalogs ? f.catalogs.split(',') : null; return id => !list || list.includes(id); };
  /* The same rows without their order: {pack, index} or {catalog, rows} for each catalogue. It is enough to count. */
  function partsOf(packs, f) {
    const has = included(f), alone = packs.length === 1 && packs[0].large;
    return packs.flatMap(pack => {
      if (pack.large) return has(pack.catalog.id) ? [{pack, index: R.select(pack, alone ? f : ownFilters(pack, f))}] : [];
      const passes = V.matcher(f), byCatalogue = new Map(pack.inputs.filter(input => has(input.catalog.id)).map(input => [input.catalog.id, []]));
      for (const row of pack.events) if (byCatalogue.has(row._catalog_id) && passes(row)) byCatalogue.get(row._catalog_id).push(row);
      return pack.inputs.filter(input => has(input.catalog.id)).map(({catalog}) => ({catalog, rows: byCatalogue.get(catalog.id)}));
    });
  }
  const sizeOf = part => part.pack ? part.index.length : part.rows.length;
  const count = (packs, f) => partsOf(packs, f).reduce((sum, part) => sum + sizeOf(part), 0);

  /* The rows of the packages that pass the filters, in the order asked for. `parts` says which rows of each catalogue they are: {pack, index} or {catalog, rows}. */
  function filter(packs, f, sort = 'recent') {
    if (packs.length === 1 && packs[0].large) return R.filter(packs[0], f, sort);
    const lists = [], parts = [], has = included(f);
    for (const pack of packs) {
      if (pack.large) {
        if (!has(pack.catalog.id)) continue;
        const index = R.ordered(pack, R.select(pack, ownFilters(pack, f)), sort), {time, magnitude, entry} = pack, own = R.rowsOf(pack, index);
        parts.push({pack, index});
        lists.push({length: index.length, time: j => time[index[j]], magnitude: j => magnitude[index[j]] === NONE ? -Infinity : magnitude[index[j]] / entry.magnitude_scale, row: j => own[j]});
      } else {
        const own = pack.inputs.filter(input => has(input.catalog.id)), byCatalogue = new Map(own.map(input => [input.catalog.id, []]));
        if (!own.length) continue;
        const {rows, ms} = older(pack, f, sort, has);
        for (const row of rows) byCatalogue.get(row._catalog_id).push(row);
        for (const {catalog} of own) parts.push({catalog, rows: byCatalogue.get(catalog.id)});
        lists.push({length: rows.length, time: j => ms[j], magnitude: j => rows[j].mag, row: j => rows[j]});
      }
    }
    const rows = merge(lists, sort);
    rows.parts = parts;
    return rows;
  }
  /* Several lists in the same order as one. When two rows are equal, the catalogues follow their order in the menus. */
  function merge(lists, sort) {
    const count = lists.length, at = new Uint32Array(count), first = new Float64Array(count), second = new Float64Array(count), byMagnitude = sort === 'mag', sign = sort === 'oldest' ? 1 : -1;
    const load = k => {
      const list = lists[k], j = at[k];
      if (j === list.length) { first[k] = Infinity; second[k] = Infinity; return; }
      first[k] = byMagnitude ? -list.magnitude(j) : sign * list.time(j);
      second[k] = byMagnitude ? -list.time(j) : 0;
    };
    const total = lists.reduce((sum, list) => sum + list.length, 0), rows = new Array(total);
    for (let k = 0; k < count; k++) load(k);
    for (let n = 0; n < total; n++) {
      let best = -1;
      for (let k = 0; k < count; k++) if (at[k] < lists[k].length && (best < 0 || first[k] < first[best] || first[k] === first[best] && second[k] < second[best])) best = k;
      rows[n] = lists[best].row(at[best]++);
      load(best);
    }
    return rows;
  }

  /* ---------- counts ---------- */
  const add = (counts, id, n) => n && counts.set(id, (counts.get(id) || 0) + n);
  const everything = pack => pack.large ? [{pack, index: pack.everyRow ||= new Uint32Array(pack.size).map((_, i) => i)}] : [{catalog: pack.catalog, rows: pack.events}];
  /* Rows in each country, or in each state, of some parts. */
  function placesOf(parts, kind) {
    const counts = new Map(), name = kind === 'country' ? 'country_id' : 'admin1_id';
    for (const part of parts) {
      if (part.pack) for (const [id, n] of kind === 'country' ? R.countries(part.pack, part.index) : R.states(part.pack, part.index)) add(counts, id, n);
      else for (const row of part.rows) add(counts, row[name], 1);
    }
    return counts;
  }
  const countries = packs => placesOf(packs.flatMap(everything), 'country');
  const countriesOf = parts => placesOf(parts, 'country');
  const states = parts => placesOf(parts, 'state');

  /* What the menus and an address can ask for, with the records that have each value in the whole catalogues. */
  function choices(packs) {
    const list = name => {
      const counts = new Map();
      for (const pack of packs) {
        const column = pack.texts?.[name];
        if (column) column.list.forEach((value, k) => add(counts, value || '__missing__', column.counts[k]));
        else if (pack.large) add(counts, '__missing__', pack.size);
        else for (const row of pack.events) counts.set(row[name] || '__missing__', (counts.get(row[name] || '__missing__') || 0) + 1);
      }
      return counts;
    };
    const types = list('magType'), sources = list('locationSource'), named = counts => [...counts.keys()].filter(value => value !== '__missing__');
    return {magTypes: [...named(types), '__missing__'], originSources: named(sources), counts: {magType: types, originSource: sources}, events: {includes: id => Boolean(rowOf(packs, id))}};
  }
  /* Whether a name is nearly always a whole word in the descriptions of the places: «India» is mostly in «Indian Ocean». */
  function ownWord(packs, name) {
    const text = name.toLowerCase(), word = new RegExp('(^|[^\\p{L}])' + text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '($|[^\\p{L}])', 'u'), found = [0, 0, 0];
    for (const {references, reference} of packs) if (references) {
      const kinds = Uint8Array.from(references, place => { const own = place.toLowerCase(); return own.includes(text) ? word.test(own) ? 1 : 2 : 0; });
      for (let i = 0; i < reference.length; i++) found[kinds[reference[i]]]++;
    }
    return found[1] > 0 && found[2] < .03 * found[1];
  }
  /* The row with an identifier, or null. */
  function rowOf(packs, id) {
    for (const pack of packs) {
      if (!pack.large) { const row = (pack.byId ||= new Map(pack.events.map(row => [row.id, row]))).get(id); if (row) return row; continue; }
      const i = R.find(pack, id);
      if (i >= 0) return R.rowsOf(pack, [i])[0];
    }
    return null;
  }
  /* The figures beside the table: rows attributed to UNM, rows without a horizontal error, and different types of magnitude. */
  function figures(rows) {
    let unm = 0, withoutError = 0;
    const types = new Set();
    for (const part of rows.parts) {
      if (!part.pack) { for (const row of part.rows) { if (V.isUnmAttributed(row)) unm++; if (row.horizontalError === null) withoutError++; if (row.magType) types.add(row.magType); } continue; }
      const {pack: {texts, numbers}, index} = part, error = numbers.horizontalError?.values, type = texts.magType, coded = name => { const column = texts[name]; return column && {codes: column.codes, own: column.list.map(text => V.unmSourceCodes.includes(text))}; };
      if (!error) withoutError += index.length; else for (let j = 0; j < index.length; j++) if (error[index[j]] === NONE) withoutError++;
      if (type) R.tally(index, type.codes, type.list.length).forEach((n, k) => { if (n && type.list[k]) types.add(type.list[k]); });
      const sources = ['locationSource', 'magSource'].map(coded).filter(column => column?.own.includes(true));
      if (sources.length) for (let j = 0; j < index.length; j++) if (sources.some(({codes, own}) => own[codes[index[j]]])) unm++;
    }
    return {unm, withoutError, types: types.size};
  }
  /* Rows of every year between two. */
  function annual(rows, from, to) {
    const counts = new Uint32Array(Math.max(0, to - from + 1));
    for (const part of rows.parts) {
      if (part.pack) { const {years} = part.pack, {index} = part; for (let j = 0; j < index.length; j++) counts[years[index[j]] - from]++; }
      else for (const row of part.rows) counts[row.year - from]++;
    }
    return Array.from(counts, (record_count, k) => ({year: from + k, record_count}));
  }

  /* ---------- statistics: the same as analytics.js ---------- */
  /* From how many times each whole value appears, starting at `first`. */
  function describe(counts, first, scale) {
    let n = 0, sum = 0, low = -1, high = -1;
    for (let k = 0; k < counts.length; k++) if (counts[k]) { if (low < 0) low = k; high = k; n += counts[k]; sum += counts[k] * (first + k); }
    if (!n) return {n: 0, mean: null, median: null, min: null, max: null, sample_sd: null};
    const mean = sum / n, a = Math.floor((n - 1) / 2), b = Math.floor(n / 2);
    let squares = 0, before = 0, left = null, right = null;
    for (let k = low; k <= high; k++) {
      if (!counts[k]) continue;
      squares += counts[k] * (first + k - mean) ** 2;
      before += counts[k];
      if (left === null && before > a) left = first + k;
      if (right === null && before > b) right = first + k;
    }
    return {n, mean: mean / scale, median: (left + right) / 2 / scale, min: (first + low) / scale, max: (first + high) / scale, sample_sd: n > 1 ? Math.sqrt(squares / (n - 1)) / scale : null};
  }
  /* The rows of each type of magnitude: {type, rows}. */
  function byType(pack, index) {
    const column = pack.texts.magType;
    if (!column) return index.length ? [{type: null, rows: index}] : [];
    const counts = R.tally(index, column.codes, column.list.length), starts = new Uint32Array(counts.length + 1), sorted = new Uint32Array(index.length);
    counts.forEach((n, k) => { starts[k + 1] = starts[k] + n; });
    const next = starts.slice();
    for (let j = 0; j < index.length; j++) sorted[next[column.codes[index[j]]]++] = index[j];
    return column.list.map((type, k) => ({type, rows: sorted.subarray(starts[k], starts[k + 1])})).filter(group => group.rows.length);
  }
  function groupsOf(pack, index) {
    const {magnitude, depth, entry} = pack, scale = entry.magnitude_scale, limits = ([low, high], by) => [Math.round(low * by), Math.round(high * by) - Math.round(low * by) + 1];
    const [m0, mn] = limits(entry.magnitude, scale), [d0, dn] = limits(entry.depth_km, 1000), magnitudes = new Uint32Array(mn), depths = new Uint32Array(dn);
    return byType(pack, index).map(({type, rows}) => {
      magnitudes.fill(0);
      depths.fill(0);
      let n = 0, meanM = 0, meanD = 0, mm = 0, dd = 0, md = 0;
      for (let j = 0; j < rows.length; j++) {
        const m = magnitude[rows[j]], d = depth[rows[j]];
        depths[d - d0]++;
        if (m === NONE) continue;
        magnitudes[m - m0]++;
        n++;
        const x = m - meanM, y = d - meanD;
        meanM += x / n; meanD += y / n;
        mm += x * (m - meanM); dd += y * (d - meanD); md += x * (d - meanD);
      }
      const reason = type === null ? 'unknown_magnitude_type' : n < 3 ? 'fewer_than_three_pairs' : !(mm > 0) || !(dd > 0) ? 'constant_variable' : null;
      return {catalog_id: pack.catalog.id, mag_type: type, n: rows.length, magnitude: describe(magnitudes, m0, scale), depth_km: describe(depths, d0, 1000), magnitude_depth: {n, pearson_r: reason ? null : Math.max(-1, Math.min(1, md / Math.sqrt(mm * dd))), reason}};
    });
  }
  function summarize(rows, options = {}) {
    const {yearFrom: from, yearTo: to} = options.filters, empty = A.summarize([], {...options, catalogs: []}), groups = [], per_catalog = [];
    for (const part of rows.parts) {
      const catalog = part.pack?.catalog || part.catalog, n = part.pack ? part.index.length : part.rows.length;
      per_catalog.push({catalog_id: catalog.id, data_provider: catalog.provider, record_count: n});
      groups.push(...part.pack ? groupsOf(part.pack, part.index) : A.summarize(part.rows, {...options, catalogs: [catalog]}).groups);
    }
    return {...empty, record_count: rows.length, per_catalog, annual_counts: annual(rows, from, to), groups};
  }

  /* ---------- charts: the same as distribution() of research-charts.js ---------- */
  function distribution(rows, options) {
    const part = rows.parts.find(({pack, catalog}) => (pack?.catalog || catalog).id === options.catalogId);
    if (!part?.pack) return C.distribution(part ? part.rows : [], options);
    const {pack, index} = part, wanted = options.magType || null, own = byType(pack, index).find(({type}) => type === wanted)?.rows || new Uint32Array(0);
    const {magnitude, depth, entry} = pack, scale = entry.magnitude_scale, width = scale / 5, given = own.filter(i => magnitude[i] !== NONE), n = given.length;
    let m0 = Infinity, m1 = -Infinity, d0 = Infinity, d1 = -Infinity;
    for (let j = 0; j < n; j++) { const m = magnitude[given[j]], d = depth[given[j]]; if (m < m0) m0 = m; if (m > m1) m1 = m; if (d < d0) d0 = d; if (d > d1) d1 = d; }
    const first = Math.floor(m0 / width), counts = new Uint32Array(n ? Math.floor(m1 / width) - first + 1 : 0), extents = n ? [[m0 / scale, m1 / scale], [d0 / 1000, d1 / 1000]] : [null, null];
    for (let j = 0; j < n; j++) counts[Math.floor(magnitude[given[j]] / width) - first]++;
    const {points, grid} = n > 3000 ? cells(pack, given, extents) : {points: Array.from(given, i => ({magnitude: magnitude[i] / scale, depth: depth[i] / 1000, count: 1})), grid: null};
    return {schema: 'seismic-chart-distribution/1', catalog_id: options.catalogId, mag_type: wanted, count_unit: 'source_records', record_count: own.length, magnitude_count: n, missing_magnitude_count: own.length - n, depth_pair_count: n, missing_depth_pair_count: own.length - n,
      bin_width: .2, bins: Array.from(counts, (count, k) => ({lower: (first + k) / 5, upper: (first + k + 1) / 5, count})), points, scatter_mode: grid ? 'density' : 'points', scatter_grid: grid, magnitude_extent: extents[0], paired_magnitude_extent: extents[0], depth_extent: extents[1]};
  }
  /* The cells of 48 by 28 of the chart of magnitude and depth, with the edges of research-charts.js. */
  function cells({magnitude, depth, entry}, rows, [[m0, m1], [d0, d1]]) {
    const axis = (low, high, count, single) => {
      const n = low === high ? 1 : count, step = n === 1 ? single : (high - low) / n, start = n === 1 ? low - single / 2 : low, edge = k => start + k * step;
      const of = value => { let k = Math.max(0, Math.min(n - 1, Math.floor((value - start) / step))); while (k > 0 && value < edge(k)) k--; while (k < n - 1 && value >= edge(k + 1)) k++; return k; };
      return {n, start, end: n === 1 ? start + step : high, edge, of, upper: k => k === n - 1 ? n === 1 ? start + step : high : edge(k + 1), middle: k => start + (k + .5) * step};
    };
    const x = axis(m0, m1, 48, .2), y = axis(d0, d1, 28, 1), counts = new Uint32Array(x.n * y.n), points = [];
    for (let j = 0; j < rows.length; j++) counts[y.of(depth[rows[j]] / 1000) * x.n + x.of(magnitude[rows[j]] / entry.magnitude_scale)]++;
    counts.forEach((count, k) => {
      if (!count) return;
      const i = k % x.n, j = (k - i) / x.n;
      points.push({magnitude: x.middle(i), depth: y.middle(j), x0: x.edge(i), x1: x.upper(i), y0: y.edge(j), y1: y.upper(j), x_upper_inclusive: i === x.n - 1, y_upper_inclusive: j === y.n - 1, count});
    });
    return {points, grid: {columns: x.n, rows: y.n, magnitude_extent: [x.start, x.end], depth_extent: [y.start, y.end]}};
  }

  /* ---------- exports ---------- */
  const quote = value => '"' + String(value === null || value === undefined ? '' : typeof value === 'object' ? JSON.stringify(value) : value).replace(/"/g, '""') + '"';
  /* The lines of a CSV file from a row to another, without the header. */
  const csv = (rows, fields, from, to) => { let text = ''; for (let j = from; j < Math.min(to, rows.length); j++) { const row = rows[j]; text += '\r\n' + fields.map(name => quote(row[name])).join(','); } return text; };
  /* The columns of several packages, without repeating. */
  const fieldsOf = packs => [...new Set([...packs.length > 1 ? ['id', 'catalog_id', 'source_event_id', 'data_provider'] : [], ...packs.flatMap(pack => pack.fields)])];

  const hex = buffer => Array.from(new Uint8Array(buffer), byte => byte.toString(16).padStart(2, '0')).join('');
  const digest = async (crypto, data) => hex(await crypto.subtle.digest('SHA-256', data));
  /* What identifies a selection: how many rows of each catalogue, and the SHA-256 of their numbers in the file of the catalogue, in the order of the selection. */
  const proof = (rows, crypto = globalThis.crypto) => Promise.all(rows.parts.map(async part => part.pack
    ? {catalogue: part.pack.catalog.id, records: part.index.length, row_numbers_sha256: await digest(crypto, Uint32Array.from(part.index))}
    : {catalogue: part.catalog.id, records: part.rows.length, identifiers_sha256: await digest(crypto, new TextEncoder().encode(part.rows.map(row => row.source_event_id || row.id).join('\n')))}));

  /* The query as a document: what was asked for, of which files, and what identifies the answer, which is the result of `proof`. */
  function queryDocument({view, catalog, packs, rows, proof: identified, manifest, manifestHash, pageURL, createdUTC}) {
    const inputs = packs.flatMap(pack => pack.large ? [pack] : pack.inputs).map(({large, catalog: c, manifest: m, hashes, entry}) => large
      ? {id: c.id, provider: c.provider, provider_name: c.provider_name, records: c.event_count, without_magnitude: c.without_magnitude, period: c.coverage_period, files: Object.fromEntries(Object.entries(entry.files).map(([name, file]) => [name, {path: 'large-catalogues/data/' + file.path, sha256: file.sha256}])), citation: entry.citation, terms: entry.terms, source_page: entry.source_page, source_files: m.files.map(file => file.path)}
      : {id: c.id, provider: c.provider, provider_name: c.provider_name, records: c.event_count, files: {events: {path: c.events_url, sha256: hashes.events}, manifest: {path: c.manifest_url, sha256: hashes.manifest}}});
    return {schema: 'seismic-large-query/1', created_utc: createdUTC, engine: 'Seismic Data Observatory browser-local filter of columns, version 1',
      catalog: {id: catalog.id, provider: catalog.provider, provider_name: catalog.provider_name, label: catalog.label, years: catalog.years, minimum_magnitude: catalog.minimum_magnitude}, inputs, manifest: {path: 'large-catalogues/data/manifest.json', sha256: manifestHash},
      geography: {regions_path: 'large-catalogues/data/' + manifest.regions.path, regions_sha256: manifest.regions.sha256, map: manifest.world.map, method: 'Land polygons of Natural Earth. Events at sea have the country "outside".'},
      selection: {...view.filters}, sort: view.sort,
      result: {row_count: rows.length, per_catalogue: identified},
      predicate_rules: {
        time: 'Origin time in UTC. The limits of years and of dates are included.', magnitude: 'Reported values with both limits included; no conversion between types. A record without magnitude is kept only when no limit is set on the magnitude.',
        depth: 'Kilometres, with both limits included.', magType: 'Exact match; __missing__ selects the records without a type.', originSource: 'Exact match of the agency of the location; not a country.',
        kinds: 'Categories of the provider. __usual__ leaves out quarry blasts and the other events that the provider does not label as earthquakes.', country: 'Exact match of the country of the land polygon; nothing is assigned by distance or by the text of the place.', admin1: 'Exact match of the state or province within the country.',
        search: 'Text of the identifier, of the place given by the provider or, without it, of the nearest town of the list, and of the names of the country and of the state in Spanish and in English. Accents and capitals do not matter.',
        sort_ties: 'The order by magnitude puts the most recent first among equal values. Records of several catalogues at the same time follow the order of the catalogues.', map: 'The area in view, the language, the selected record and the tab do not change the selection.'},
      view_url: pageURL,
      limits: ['Records of catalogues, not independent earthquakes: several catalogues can have the same earthquake, and nothing is joined between them.', 'The same identifier in two catalogues of southern California does not always mean the same earthquake.', 'The catalogues were downloaded once; the current answer of the provider can differ.', 'Counts and epicentres do not estimate the probability of an earthquake, its shaking or its damage.']};
  }

  /* ---------- the two pages of a catalogue ---------- */
  /* The dates, magnitudes, depths and categories of a selection, as the address of the other page that shows the same catalogue.
     The country, the text and the agency are only in one of them, and the drawn area in the other. Types that one page keeps together are not carried. */
  function studyAddress(f, definition) {
    const {entry, years: [first, last]} = definition, query = new URLSearchParams({workspace: 'large', catalogue: definition.id}), start = S.isoDay(entry.first_ms), end = S.isoDay(entry.last_ms);
    const from = [f.dateFrom, Number(f.yearFrom) > first && f.yearFrom + '-01-01'].filter(Boolean).sort().pop(), to = [f.dateTo, Number(f.yearTo) < last && f.yearTo + '-12-31'].filter(Boolean).sort()[0];
    if (from > start && from <= end) query.set('from', from);
    if (to < end && to >= start) query.set('to', to);
    if (f.magMin > definition.minimum_magnitude) query.set('mmin', f.magMin);
    if (f.magMax < 10) query.set('mmax', f.magMax);
    if ((query.has('mmin') || query.has('mmax')) && entry.without_magnitude) query.set('unknown', 0);
    if (Number.isFinite(f.depthMin)) query.set('dmin', f.depthMin);
    if (f.depthMax < 1000) query.set('dmax', f.depthMax);
    entry.fields.forEach((field, k) => {
      const code = (field.name === 'magnitude_type' ? f.magType : f[KIND[k]]) || '', codes = field.values.map(value => value.code);
      if (code === '__usual__') return;
      if (code) { const own = code === '__missing__' ? '' : code; if (codes.includes(own)) query.set(field.name, own); }
      else if (field.values.some(value => value.off)) query.set(field.name, codes);
    });
    return '?' + query.toString().replace(/%2C/g, ',');
  }
  function exploreAddress(view, definition, language) {
    const {entry, years: [first, last]} = definition, year = day => Number(day.slice(0, 4)), from = view.from ? year(view.from) : first, to = view.to ? year(view.to) : last;
    const query = new URLSearchParams({v: 6, lang: language, catalog: definition.id, from, to, min: view.mmin ?? definition.minimum_magnitude, max: view.mmax ?? 10, depth: view.dmax ?? 1000});
    if (view.from && !view.from.endsWith('-01-01')) query.set('dfrom', view.from);
    if (view.to && !view.to.endsWith('-12-31')) query.set('dto', view.to);
    if (view.dmin !== null) query.set('dmin', view.dmin);
    entry.fields.forEach((field, k) => {
      const shown = field.values.filter((_, i) => view.shown[k][i]), off = field.values.some(value => value.off), name = field.name === 'magnitude_type' ? 'mt' : ['ka', 'kb'][k];
      if (shown.length === field.values.length) { if (off) query.set(name, ''); }
      else if (shown.length === 1 && !(name === 'mt' && shown[0].code === 'other')) query.set(name, shown[0].code || '__missing__');
    });
    query.set('tab', 'catalog');
    return '?' + query;
  }

  return Object.freeze({studyAddress, exploreAddress, typeField, ownFilters, included, partsOf, sizeOf, count, filter, merge, countries, countriesOf, states, choices, ownWord, rowOf, figures, annual, summarize, distribution, csv, fieldsOf, quote, proof, queryDocument});
});
