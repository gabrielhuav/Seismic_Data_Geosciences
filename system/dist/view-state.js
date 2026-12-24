(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.SeismicViewState = api;
})(typeof globalThis === 'object' ? globalThis : this, function () {
  'use strict';
  const defaults = Object.freeze({search: '', yearFrom: 1900, yearTo: 2026, magMin: 3.5, magMax: 10,
    magType: '', originSource: '', depthMax: 1000, missingOnly: false, unmOnly: false, country: '', admin1: '', exactCopies: false});
  const keys = Object.keys(defaults);
  // Filters that came with version 6 of the addresses: exact dates, a minimum depth, the two
  // categories of a large catalogue and which catalogues are in the joint view of all of them. A
  // selection has them only when they are used, so the documents and the addresses of the other
  // selections do not change.
  const extras = Object.freeze({dateFrom: '', dateTo: '', depthMin: '', kindA: '', kindB: '', catalogs: ''});
  const extraKeys = {dateFrom: 'dfrom', dateTo: 'dto', depthMin: 'dmin', kindA: 'ka', kindB: 'kb', catalogs: 'in'};
  const worldCatalog = 'world-catalogs';
  const tabs = ['home', 'catalog', 'sources', 'analysis', 'comparison', 'revisions', 'sql', 'methods','quick','top','recurrence','help','sequences','figures','large'];
  const sorts = ['recent', 'oldest', 'mag'], languages = ['en', 'es', 'fr'];
  const defaultCatalog = 'usgs-na-2020-2025', legacyCatalog = 'usgs-mx-historical';
  const bases = ['local', 'osm', 'osm-hot', 'usgs-topo', 'nasa-blue-marble'];
  const unmSourceCodes = Object.freeze(['unm', 'us_unm']);
  const isUnmAttributed = event => unmSourceCodes.includes(event.locationSource) || unmSourceCodes.includes(event.magSource);
  const urlKeys = {search: 'q', yearFrom: 'from', yearTo: 'to', magMin: 'min', magMax: 'max',
    magType: 'mt', originSource: 'src', depthMax: 'depth', missingOnly: 'missing', unmOnly: 'unmOnly', country: 'country', admin1: 'adm', exactCopies: 'copies'};
  const countrySpecials = ['outside','boundary','invalid'];
  const admin1Specials = ['admin1-outside','admin1-boundary','admin1-invalid','admin1-unavailable'];
  const validHash = value => typeof value === 'string' && /^[a-f0-9]{64}$/.test(value);

  const validDate = value => /^\d{4}-\d\d-\d\d$/.test(value) && value >= '1900-01-01' && value <= '2026-12-31'
    && new Date(value + 'T00:00:00Z').toISOString().slice(0, 10) === value;
  const isDate = value => {try {return validDate(value);} catch (_) {return false;}};
  function validateExtras(f, options, errors) {
    const used = {};
    for (const key of ['dateFrom', 'dateTo']) {
      const value = String(f[key] ?? '').trim();
      if (value && !isDate(value)) errors.push(key);else if (value) used[key] = value;
    }
    if (used.dateFrom && used.dateTo && used.dateFrom > used.dateTo) errors.push('dateTo');
    const depth = String(f.depthMin ?? '').trim();
    if (depth !== '') {
      used.depthMin = Number(depth);
      if (!Number.isFinite(used.depthMin) || used.depthMin < -100 || used.depthMin > f.depthMax) errors.push('depthMin');
    }
    for (const key of ['kindA', 'kindB']) {
      const value = String(f[key] ?? '');
      if (!value) {if (options.catalog?.usual?.[key]) used[key] = '';continue;}
      used[key] = value;
      if (value.length > 80 || !options.catalog?.kinds?.[key]?.includes(value)) errors.push(key);
    }
    const members = String(f.catalogs ?? '').split(',').filter(Boolean), known = options.catalog?.members || [];
    if (members.some(id => !known.includes(id)) || new Set(members).size !== members.length) errors.push('catalogs');
    else if (members.length && members.length < known.length) used.catalogs = known.filter(id => members.includes(id)).join(',');
    return used;
  }

  function validateFilters(input, options = {}) {
    const f = {...defaults, ...input}, errors = [];
    for (const k of ['yearFrom', 'yearTo', 'magMin', 'magMax', 'depthMax']) {
      if (String(f[k] ?? '').trim() === '' || !Number.isFinite(Number(f[k]))) errors.push(k);
      f[k] = Number(f[k]);
    }
    if (!Number.isInteger(f.yearFrom) || f.yearFrom < 1900 || f.yearFrom > 2026) errors.push('yearFrom');
    if (!Number.isInteger(f.yearTo) || f.yearTo < 1900 || f.yearTo > 2026 || f.yearFrom > f.yearTo) errors.push('yearTo');
    if (f.magMin < -2 || f.magMin > 10) errors.push('magMin');
    if (f.magMax < -2 || f.magMax > 10 || f.magMin > f.magMax) errors.push('magMax');
    if (f.depthMax < -100 || f.depthMax > 1000) errors.push('depthMax');
    f.search = String(f.search ?? '').trim();
    f.magType = String(f.magType ?? ''); f.originSource = String(f.originSource ?? '');
    f.country = String(f.country ?? '');
    if (f.country && (!/^[A-Za-z0-9_-]{1,80}$/.test(f.country) || (options.countries && !options.countries.includes(f.country)))) errors.push('country');
    f.admin1 = String(f.admin1 ?? '');
    if (f.admin1) {
      if (!f.country || countrySpecials.includes(f.country) || !/^[A-Za-z0-9_-]{1,100}$/.test(f.admin1)) errors.push('admin1');
      if (options.admin1Regions && !admin1Specials.includes(f.admin1)
          && !options.admin1Regions.some(region => region.id === f.admin1 && region.country_id === f.country)) errors.push('admin1');
    }
    if (f.search.length > 200) errors.push('search');
    for (const [k, allowed] of [['magType', options.magTypes], ['originSource', options.originSources]]) {
      if (f[k].length > 80 || (allowed && f[k] && !allowed.includes(f[k]))) errors.push(k);
    }
    for (const key of ['missingOnly', 'unmOnly', 'exactCopies']) if (typeof f[key] !== 'boolean') errors.push(key);
    if (f.unmOnly && options.catalog && options.catalog.id !== legacyCatalog) errors.push('unmOnly');
    const used = validateExtras(f, options, errors);
    return {valid: !errors.length, filters: {...Object.fromEntries(keys.map(k => [k, f[k]])), ...used}, errors: [...new Set(errors)]};
  }

  // The map of the large catalogues goes around the world and closer than the regional one.
  function validMap(value, world = false) {
    if (!Array.isArray(value) || value.length !== 3 || !value.every(Number.isFinite)) return false;
    if (world) return Math.abs(value[0]) <= 85.06 && Math.abs(value[1]) <= 180 && value[2] >= 0 && value[2] <= 14;
    return value[0] >= -5 && value[0] <= 85 && value[1] >= -210 && value[1] <= -40 && value[2] >= 1.5 && value[2] <= 12;
  }

  function catalogDefaults(catalog) {
    return {...defaults, yearFrom: catalog?.years?.[0] ?? defaults.yearFrom,
      yearTo: catalog?.years?.[1] ?? defaults.yearTo, magMin: catalog?.minimum_magnitude ?? defaults.magMin, ...catalog?.usual};
  }

  function catalogFromURL(input, options = {}) {
    const p = new URL(input).searchParams;
    const fallback = p.get('v') === '1' ? legacyCatalog : options.defaultCatalog || defaultCatalog;
    const requested = p.get('v') === '1' ? legacyCatalog : p.get('catalog') || fallback;
    if (requested === 'all-catalogs' && ['4','5','6'].includes(p.get('v'))) return requested;
    return !options.catalogs || options.catalogs.some(c => (typeof c === 'string' ? c : c.id) === requested) ? requested : fallback;
  }

  function parseURL(input, options = {}) {
    const params = new URL(input).searchParams, invalid = [], catalog = catalogFromURL(input, options);
    const definition = options.catalogs?.find(c => c.id === catalog) || (catalog === 'all-catalogs' ? {years:[1900,2026],minimum_magnitude:3.5} : options.catalog);
    const filterOptions = {...options,catalog:{...definition,id:catalog}};
    const initial = catalogDefaults(definition), raw = {...initial};
    if (params.has('catalog') && params.get('catalog') !== catalog) invalid.push('catalog');
    const version = params.get('v'), world = Boolean(definition?.large);
    for (const k of keys) if (params.has(urlKeys[k])) raw[k] = params.get(urlKeys[k]);
    for (const [k, name] of Object.entries(extraKeys)) if (params.has(name)) {if (version === '6') raw[k] = params.get(name);else invalid.push(name);}
    if (params.has('missing')) {
      if (!['0', '1'].includes(params.get('missing'))) invalid.push('missing');
      raw.missingOnly = params.get('missing') === '1';
    }
    if (params.has('copies')) {
      if (!['0', '1'].includes(params.get('copies'))) invalid.push('copies');
      raw.exactCopies = params.get('copies') === '1';
    }
    if (params.has('unmOnly')) {
      if (!['3','4','5','6'].includes(version) || !['0', '1'].includes(params.get('unmOnly'))) invalid.push('unmOnly');
      raw.unmOnly = ['3','4','5','6'].includes(version) && params.get('unmOnly') === '1';
    }
    if (raw.exactCopies && world) {invalid.push('copies');raw.exactCopies = false;}
    if (params.has('country') && !['4','5','6'].includes(version)) {invalid.push('country');raw.country='';}
    if (params.has('adm') && !['5','6'].includes(version)) {invalid.push('adm');raw.admin1='';}
    if (version === '5' || version === '6' && !world && params.has('adm')) {
      if (!params.get('adm')) invalid.push('adm');
      if (!validHash(params.get('adh')) || params.get('adh') !== options.admin1Hash) {invalid.push('adh');raw.admin1='';}
      if (!params.get('geo') || params.get('geo') !== options.geographyHash) {invalid.push('geo');raw.admin1='';}
    } else if (params.has('adh')) invalid.push('adh');
    if (raw.unmOnly && catalog !== legacyCatalog) {invalid.push('unmOnly');raw.unmOnly = false;}
    if (validateFilters(raw,filterOptions).errors.includes('admin1')) {invalid.push('admin1');raw.admin1='';}
    const checked = validateFilters(raw, filterOptions);
    if (!checked.valid) invalid.push(...checked.errors);
    const view = {filters: checked.valid ? checked.filters : initial, lang: 'en', tab: 'catalog', sort: 'recent', revision: '', event: '', map: null, catalog, base: 'local'};
    if (!params.size) view.tab = 'home';
    for (const [key, allowed] of [['lang', languages], ['tab', tabs], ['sort', sorts]]) {
      if (params.has(key)) {
        if (allowed.includes(params.get(key))) view[key] = params.get(key); else invalid.push(key);
      }
    }
    if (params.get('workspace') === 'sequences') view.tab = 'sequences';
    else if (params.get('workspace') === 'figures') view.tab = 'figures';
    else if (params.get('workspace') === 'large') view.tab = 'large';
    else if (params.has('workspace')) invalid.push('workspace');
    for (const [key, allowed] of [['revision', options.revisions], ['event', options.events]]) {
      const value = params.get(key === 'revision' ? 'rev' : key);
      if (value !== null) {
        if (/^[A-Za-z0-9_~.-]{1,180}$/.test(value) && (!allowed || allowed.includes(value))) view[key] = value;
        else invalid.push(key);
      }
    }
    if (params.has('c')) {
      const pieces = params.get('c').split(',');
      const center = pieces.length === 3 && pieces.every(p => p.trim() !== '') ? pieces.map(Number) : [];
      if (validMap(center, world)) view.map = center; else invalid.push('c');
    }
    if (params.has('base')) {if (bases.includes(params.get('base'))) view.base = params.get('base');else invalid.push('base');}
    if (params.has('v') && !['1','2','3','4','5','6'].includes(params.get('v'))) invalid.push('v');
    if (params.has('snapshot') && params.get('snapshot') !== options.snapshot) invalid.push('snapshot');
    if (params.has('geo') && params.get('geo') !== (world ? options.regionsHash : options.geographyHash)) invalid.push('geo');
    return {view, invalid: [...new Set(invalid)]};
  }

  // `view.world` is a selection with events of the large catalogues, and `view.definition` the entry of its catalogue.
  function serialize(view, base) {
    const checked = validateFilters(view.filters, {catalog: view.definition || (view.filters.unmOnly ? null : {})}), {world = false} = view;
    if (!checked.valid || !tabs.includes(view.tab) || !sorts.includes(view.sort) || !languages.includes(view.lang)) throw Error('Invalid view');
    if (checked.filters.unmOnly && (view.catalog || legacyCatalog) !== legacyCatalog) throw Error('UNM attribution requires the Mexico catalogue');
    if (checked.filters.admin1 && !world && (!validHash(view.admin1Geography) || !validHash(view.geography))) throw Error('Admin-1 views require country and subdivision index hashes');
    const url = new URL(base); url.search = ''; url.hash = '';
    const extended = world || Object.keys(extras).some(k => k in checked.filters);
    const p = url.searchParams; p.set('v', extended ? '6' : checked.filters.admin1 ? '5' : checked.filters.country || view.catalog === 'all-catalogs' ? '4' : '3'); p.set('lang', view.lang);
    p.set('catalog', view.catalog || legacyCatalog);
    if (view.base && bases.includes(view.base) && view.base !== 'local') p.set('base', view.base);
    if (view.snapshot) p.set('snapshot', view.snapshot);
    if ((checked.filters.country || view.catalog==='all-catalogs') && view.geography) p.set('geo',view.geography);
    if (checked.filters.admin1 && !world) p.set('adh',view.admin1Geography);
    // Numeric bounds are explicit so a registry update cannot silently alter a saved selection.
    for (const k of keys) if (typeof defaults[k] === 'number' || checked.filters[k] !== defaults[k]) p.set(urlKeys[k], typeof defaults[k] === 'boolean' ? (checked.filters[k] ? '1' : '0') : String(checked.filters[k]));
    for (const [k, name] of Object.entries(extraKeys)) if (k in checked.filters && checked.filters[k] !== (view.definition?.usual?.[k] ?? '')) p.set(name, String(checked.filters[k]));
    if (view.tab !== 'catalog') p.set('tab', view.tab);
    if (view.sort !== 'recent') p.set('sort', view.sort);
    if (view.revision) p.set('rev', view.revision);
    if (view.event) p.set('event', view.event);
    if (validMap(view.map, world)) p.set('c', view.map.map((n, i) => Number(n.toFixed(i === 2 ? 2 : 5))).join(','));
    return url.href;
  }

  // Whether a record passes the filters.
  function matcher(f) {
    const searchText = text => String(text || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    const q = searchText(f.search), until = f.dateTo ? f.dateTo + '~' : '', least = f.depthMin ?? '';
    return e => e.year >= f.yearFrom && e.year <= f.yearTo && e.mag >= f.magMin && e.mag <= f.magMax
      && (e.depth === null ? f.depthMax === 1000 : e.depth <= f.depthMax)
      && (!f.magType || (f.magType === '__missing__' ? !e.magType : e.magType === f.magType))
      && (!f.originSource || e.locationSource === f.originSource)
      && (!f.missingOnly || e.horizontalError === null)
      && (!f.unmOnly || isUnmAttributed(e))
      && (!f.country || e.country_id === f.country)
      && (!f.admin1 || e.admin1_id === f.admin1)
      && (!q || searchText(e.id).includes(q) || searchText(e.source_event_id).includes(q) || searchText(e.place).includes(q)
        || (f.exactCopies && (e.exact_member_keys||[]).some(key=>searchText(key).includes(q))))
      && (!f.dateFrom || e.time >= f.dateFrom) && (!until || e.time <= until)
      && (least === '' || (e.depth !== null && e.depth >= least));
  }
  function filterEvents(events, f, sort = 'recent') {
    const rows = events.filter(matcher(f));
    rows.sort(sort === 'mag' ? (a,b) => b.mag-a.mag || b.time.localeCompare(a.time)
      : sort === 'oldest' ? (a,b) => a.time.localeCompare(b.time) : (a,b) => b.time.localeCompare(a.time));
    return rows;
  }

  function sourceQueryDocument({view, catalog, manifest, assetHashes, fields, rows, pageURL, createdUTC, inputs, geography}) {
    const activeAdmin1 = !!view.filters.admin1;
    if (activeAdmin1) {
      const a = geography?.admin1;
      if (!a || !validHash(a.index_sha256) || !validHash(a.geometry_sha256) || !a.index_path || !a.geometry_path
          || a.selected_admin1 !== view.filters.admin1 || geography.selected_country !== view.filters.country
          || (view.admin1Geography && view.admin1Geography !== a.index_sha256)) throw Error('Admin-1 queries require matching country and subdivision evidence');
    } else if (geography && Object.hasOwn(geography,'admin1')) {
      const {admin1: ignored, ...countryGeography} = geography; geography = countryGeography;
    }
    const extended = Object.keys(extras).filter(k => k in view.filters);
    const version = extended.length ? '6' : activeAdmin1 ? '5' : catalog?.id === 'all-catalogs' || view.filters.country ? '4' : '3';
    const extraRules = extended.length ? {dates:'Inclusive UTC calendar dates of the origin time (dateFrom, dateTo), in addition to the years.',
      depthMin:'Inclusive minimum; records without a documented depth in kilometres are left out when it is set.'} : {};
    const withoutAdmin1 = {...view,filters:{...view.filters,admin1:''}};
    if (catalog?.id === 'all-catalogs') {
      if (!inputs?.length || !geography) throw Error('Combined queries require all source and geography evidence');
      return {schema:'seismic-local-query/'+version, created_utc:createdUTC, engine:'Seismic Data Observatory browser-local filter, version '+version,
        catalog:{id:catalog.id,provider:'all',years:catalog.years,bounds:catalog.bounds},
        inputs:inputs.map(input=>queryDocument({view:{...withoutAdmin1,catalog:input.catalog.id},...input,assetHashes:{...input.hashes,registry:assetHashes.registry},rows:[],pageURL,createdUTC}).input),
        input_catalogs:inputs.map(input=>({id:input.catalog.id,provider:input.catalog.provider,snapshot:input.catalog.snapshot,events_sha256:input.hashes.events,manifest_sha256:input.hashes.manifest})),
        registry_sha256:assetHashes.registry, geography, selection:{...view.filters},sort:view.sort,view_url:pageURL,
        result:{row_count:rows.length,ordered_event_ids:rows.map(e=>e.id),ordered_source_keys:rows.map(e=>({catalog:e._catalog_id,id:e.source_event_id}))},
        predicate_rules:{...queryDocument({view:withoutAdmin1,catalog:inputs[0].catalog,manifest:inputs[0].manifest,assetHashes:inputs[0].hashes,rows:[],pageURL,createdUTC}).predicate_rules,
          composition:'All packaged rows retained in registry order. Composite key catalogId~packagedId. Exact USGS shared identifiers flagged; no cross-provider event reconciliation or deduplication.',
          country:'Exact match to the derived country_id in the hash-identified land-polygon index; offshore/outside, boundary/ambiguous and invalid remain separate.',
          ...extraRules,
          ...(activeAdmin1 ? {admin1:'Exact admin1_id match in the hash-identified subdivision index, conditional on the retained country_id. No nearest-subdivision or locality-text assignment.'} : {})},
        limits:['Counts are source records, not unique or independent earthquakes. Coverage windows and source semantics differ. Shared USGS IDs are flagged, not removed.',
          'Proximity across providers does not establish event identity. No cross-provider duplicate matching is inferred.',
          'Country/territory labels describe generalized land polygons, not nationality, maritime jurisdiction or authoritative coast/border membership.',
          'Map extent and presentation do not alter the exported selection. Magnitude scales remain unconverted; missing depths and uncertainties remain unknown.']};
    }
    // Preserve source-declared clocks and transformations without inventing a
    // server acquisition time or interpreting the provider's status vocabulary.
    const sourceEvidence = Object.fromEntries(['official_catalogue','rights','source_header','source_footer','query','time_basis','source_timing','raw_rows','packaged_records','selection','transformations','field_availability','field_semantics','identifier_derivation']
      .filter(key => Object.hasOwn(manifest,key)).map(key => [key,manifest[key]]));
    return {
      schema: 'seismic-local-query/'+version, created_utc: createdUTC,
      engine: 'Seismic Data Observatory browser-local filter, version '+version,
      catalog: {id: catalog?.id || view.catalog || legacyCatalog, provider: catalog?.provider || 'usgs',
        provider_name: catalog?.provider_name || 'U.S. Geological Survey', role: catalog?.role,
        bounds: catalog?.bounds, years: catalog?.years, minimum_magnitude: catalog?.minimum_magnitude,
        snapshot: catalog?.snapshot, provider_url: catalog?.provider_url},
      input: {events_path: catalog?.events_url || 'data/events.json', events_sha256: assetHashes.events,
        manifest_path: catalog?.manifest_url || 'data/manifest.json', manifest_sha256: assetHashes.manifest,
        registry_path: 'data/catalogs.json', registry_sha256: assetHashes.registry,
        snapshot_repository: manifest.snapshot_repository, snapshot_commit: manifest.snapshot_commit,
        source_files: manifest.files, packaged_event_type: catalog && catalog.provider !== 'usgs' ? null : 'earthquake',
        identifier_kind: catalog?.identifier_kind || manifest.identifier_kind || 'source_event_id',
        depth_unit: catalog?.depth_unit_status === 'not_documented_in_source' || manifest.depth_unit_status === 'not_documented_in_source' ? null
          : catalog?.depth_unit ?? manifest.depth_unit ?? (!catalog || catalog.provider === 'usgs' ? 'km' : null),
        raw_fields: (fields || Object.keys(rows[0] || {})).filter(key => key.startsWith('raw_')),
        ...sourceEvidence,
        coordinates: 'Original reported coordinates. Any antimeridian shift is display-only.'},
      ...(geography ? {geography} : {}), selection: {...view.filters}, sort: view.sort,
      predicate_rules: {
        year: 'Inclusive UTC origin-time year bounds.', magnitude: 'Inclusive reported values; exact magType match; no scale conversion.',
        depth: 'Inclusive maximum; null depth included only when depthMax is the default 1000.',
        missingOnly: 'When true require horizontalError === null; unknown is never zero.',
        unmOnly: {enabled: view.filters.unmOnly === true, fields: ['locationSource', 'magSource'],
          operator: 'OR', accepted_literal_codes: [...unmSourceCodes], comparison: 'Exact case-sensitive equality; no substring or inferred agency.',
          scope: 'SSN/UNAM attribution within the fixed Mexico ComCat catalogue. The distributor remains USGS; this is not an independent SSN catalogue.'},
        search: 'Trimmed case-insensitive substring of event ID or reported place; NFD combining accents removed for comparison only. Original text is retained.',
        originSource: 'Exact locationSource match; not a country assignment.',
        country:'Exact match to derived country_id from generalized Natural Earth land polygons. Offshore/outside and boundary/ambiguous remain separate; no nearest-country or place-name inference.',
        ...(activeAdmin1 ? {admin1:'Exact admin1_id match in the hash-identified subdivision index, conditional on the retained country_id. No nearest-subdivision or locality-text assignment.'} : {}),
        ...extraRules,
        missing_magnitude_type: 'The sentinel __missing__ selects absent magnitude types.',
        sort_ties: 'mag uses descending origin time as a tiebreaker; time ties preserve packaged row order.',
        map: 'Map bounds, zoom, language, selected event and tab do not alter the filter or CSV.'
      },
      result: {row_count: rows.length, ordered_event_ids: rows.map(e => e.id)},
      view_url: pageURL,
      limits: [
        catalog && catalog.provider !== 'usgs'
          ? 'This describes a local query over the identified packaged bytes, not an equivalent remote catalogue request.'
          : 'This describes a local query over the identified packaged bytes, not an equivalent live ComCat request.',
        'Only one catalog is selected. Different provider catalogs can share observations; their counts are not additive or independent validation.',
        'UNM attribution uses only the reported unm and us_unm field values; it does not import the historical SSN SQL, restore original SSN identifiers or provide the complete current SSN catalogue.',
        'A live ComCat response can change and cannot replace this snapshot when reproducing the result.',
        'The regional rectangle includes offshore and neighbouring areas; no event nationality is inferred.',
        'Reported magnitude types are not interchangeable; missing uncertainties remain unknown.',
        'Counts and epicenters do not estimate earthquake probability, shaking or damage.',
        'The separate USGS retained-revision pilot does not reconstruct complete past catalogue states or native SSN revision histories.',
        ...(catalog?.provider === 'ssn' ? [
          'SSN status values are source-reported literals; verified is not converted to ComCat reviewed, and no status transition or revision date is inferred.',
          'The SSN CSV supplies native UTC and local-time columns, not original event IDs, magnitude types, event types, uncertainty estimates or author fields. Absent fields remain unknown.',
          'A requested time window, the latest observed record, source header generation time and filesystem modification time are distinct. Coverage does not establish completeness; no local-time offset is imputed.'
        ] : [])
      ]
    };
  }
  function queryDocument(args) {
    if (!args.view.filters.exactCopies) return sourceQueryDocument(args);
    const grouping = args.grouping;
    if (!grouping || grouping.mode !== 'exact' || !validHash(grouping.evidence_sha256)
        || !Number.isInteger(grouping.result_source_records) || grouping.result_source_records < args.rows.length
        || grouping.result_groups !== args.rows.length
        || grouping.result_collapsed_copies !== grouping.result_source_records-args.rows.length
        || !Array.isArray(grouping.groups)) throw Error('Exact-copy queries require matching grouping evidence');
    const selected = new Map(args.rows.map(row=>[row.id,row])), memberKeys = new Set();
    let copies = 0;
    for (const group of grouping.groups) {
      const row=selected.get(group.representative_key);
      if (!row || !Array.isArray(group.member_keys) || group.member_keys.length<2
          || new Set(group.member_keys).size!==group.member_keys.length
          || group.member_keys.length!==group.exact_member_count
          || row.exact_member_count!==group.exact_member_count || row.exact_group_key!==group.group_key
          || !group.member_keys.includes(group.representative_key)
          || group.member_keys.some(key=>memberKeys.has(key))) throw Error('Exact-copy queries require matching grouping evidence');
      group.member_keys.forEach(key=>memberKeys.add(key));
      copies+=group.member_keys.length-1;
    }
    if (copies!==grouping.result_collapsed_copies) throw Error('Exact-copy queries require matching grouping evidence');
    const rawView = {...args.view, filters:{...args.view.filters, exactCopies:false}};
    const query = sourceQueryDocument({...args, view:rawView});
    query.selection = {...args.view.filters};
    query.count_unit = 'exact_source_record_groups';
    query.grouping = JSON.parse(JSON.stringify(grouping));
    query.result.count_unit = query.count_unit;
    query.result.source_record_count = grouping.result_source_records;
    query.predicate_rules.exact_copies = 'Before filtering, group only raw-cell-identical copies proved by the hash-bound evidence. Keep revisions and cross-provider candidates separate. Choose one fixed representative per group; retain every source member.';
    query.predicate_rules.search = 'Case/accent-insensitive substring over representative ID, preserved source ID, place and every exact-copy member key.';
    query.predicate_rules.sort_ties = 'Time ties retain the stable catalogue-qualified representative-key order established before filtering.';
    if (query.predicate_rules.composition) query.predicate_rules.composition = 'Catalogue-qualified source rows grouped only by the supplied exact-copy proof; no cross-provider earthquake identity is inferred.';
    query.limits = [
      'Counts describe exact source-record groups, not independently validated physical earthquakes.',
      'Per-catalogue aggregates describe the fixed representative catalogue; group membership retains all contributing catalogues.',
      'Different revisions and uncertain cross-provider associations remain separate.',
      ...query.limits.filter(text => !text.startsWith('Counts are source records,') && !text.includes('Shared USGS IDs are flagged, not removed.'))
    ];
    return query;
  }
  return {defaults, extras, tabs, defaultCatalog, legacyCatalog, worldCatalog, matcher, unmSourceCodes, isUnmAttributed, catalogDefaults, catalogFromURL, validateFilters, validMap, parseURL, serialize, filterEvents, queryDocument};
});
