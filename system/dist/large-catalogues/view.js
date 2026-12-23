/* Page of the large catalogues: cards, filters, map, charts, largest events and export. */
(function (root) {
  'use strict';
  const S = root.LargeCatalogueStore, L = root.L;
  const {isoDay, colours, EDGE} = S;
  const CELL = 2, MANY = 20000, STEPS = 32, WORLD = [-90, -180, 90, 180];   // density cell in pixels; events in view up to which circles are drawn; colours of the time scale
  const LEFT = 52, RIGHT = 14;   // margins of the charts
  const LAND = '<a href="https://www.naturalearthdata.com/about/terms-of-use/">Made with Natural Earth</a>', PLATES = 'PB2002: <a href="https://doi.org/10.1029/2001GC000252">Bird (2003)</a>, GeoJSON: Hugo Ahlenius / Nordpil / csterling, ODC-BY 1.0';
  const COPY = {
    en: {
      eyebrow: 'PUBLIC CATALOGUES', title: 'Large catalogues',
      lead: 'Five public earthquake catalogues with {least} to {most} events each. Choose one and filter it: the map, the charts, the table and the export follow the selection. They are records of past events, not predictions.',
      choose: 'Catalogue', events: 'events', smallest: 'Smallest magnitude {m}', invalid: 'These values of the address are not valid and were left out: {names}.',
      filters: 'Filters', see: 'See the map', selection: 'SELECTION', of: 'of {n} events', reset: 'Reset filters', known: 'Known sequences', from: 'From', to: 'To',
      period: 'Period (UTC, both days included)', magnitude: 'Magnitude', unknown: 'Include the {n} events without magnitude', depth: 'Depth (km)', area: 'Area (degrees)',
      south: 'South', north: 'North', west: 'West', east: 'East', visible: 'Use the visible area', draw: 'Draw on the map', everywhere: 'Remove the area',
      find: 'Open an event', identifier: 'Identifier', open: 'Open', searching: 'Downloading the identifiers ({size} MB)…', missing: 'This catalogue has no event with that identifier.',
      incomplete: 'This value is not complete.', periodWrong: 'The first day is after the last one.', magnitudeWrong: 'The first magnitude is greater than the second one.', depthWrong: 'The first depth is greater than the second one.',
      areaWrong: 'South must be less than north, latitudes between -90 and 90 and longitudes between -180 and 180.', periodOutside: 'This catalogue goes from {a} to {b}.',
      magnitudeOutside: 'The magnitudes of this catalogue go from {a} to {b}.', depthOutside: 'The depths of this catalogue go from {a} to {b} km.', kept: 'The last valid selection is kept.',
      map: 'Map', display: 'Display', auto: 'Automatic', density: 'Density', epicentres: 'Epicentres', colour: 'Colour', byDepth: 'Depth', byTime: 'Time', byMagnitude: 'Magnitude', base: 'Base map', plates: 'Plate boundaries', onlyCircles: 'Colour applies to epicentres', outlines: 'generalised outlines, 1:50 million',
      fit: 'Fit to the selection', expand: 'Expand map', close: 'Close', drawing: 'Drag across the map to draw the area.', cancel: 'Cancel',
      downloading: 'Downloading {name}: {done}\u00a0of\u00a0{size}\u00a0MB', failed: 'The download failed: {reason}', changed: 'the file differs from its manifest (SHA-256)', offline: 'no connection with the server', retry: 'Retry',
      perCell: 'Events per cell, about {km} km wide at the centre', narrower: ', narrower towards the poles', counts: 'Counts of records, not a measure of hazard',
      inView: 'Events in view: {n}', beyond: 'Selected events beyond {limit}° of latitude, outside this map: {n}',
      none: 'none', withMagnitude: 'only events with magnitude', orNone: 'or without magnitude', allLongitudes: 'all longitudes', selected: 'Selection', catalogue: 'Whole catalogue', scale: 'Logarithmic scale. Click a bar or drag across a chart to filter.',
      charts: 'Charts', timeChart: 'Events through time', magnitudeChart: 'Magnitude', depthChart: 'Depth (km)', perTen: 'events per {step} units', perKm: 'events per km', perDepth: 'events per {km} km', notShown: 'not in the chart: {n} without magnitude',
      minutes: 'events per 10 minutes', hour: 'events per hour', hours: 'events per 6 hours', day: 'events per day', week: 'events per 7 days', month: 'events per month', quarter: 'events per quarter', year: 'events per year', part: '{has} of {all} days',
      clear: 'Clear filter', table: 'Values as a table', interval: 'Interval', until: '{a} to {b}', below: '{a} to less than {b}',
      largest: 'Largest events of the selection', empty: 'No event passes these filters.', timeUtc: 'Time (UTC)', latitude: 'Latitude', longitude: 'Longitude', show: 'Show on map',
      position: 'Position', noMagnitude: 'without magnitude', noIdentifiers: 'the identifiers could not be downloaded: {reason}', page: 'Page of the event at the provider, if it has one', polar: 'This event is beyond {limit}° of latitude, outside this map: the card is at the edge.', outside: 'This event is not in the current selection.', shared: 'One of {n} selected events at this position.',
      take: 'Export and share', csv: 'Download the selection (CSV)', preparing: 'Preparing: {percent} %', contents: 'The file has the numbers of the provider, the identifiers and the categories. Its first lines give the source, the citation, the terms, the filters and the meaning of the codes.',
      address: 'Address of this view', copy: 'Copy the address of this view', copied: 'Address copied',
      source: 'Source and terms', cite: 'Cite as', sourcePage: 'Page of the catalogue at the provider', values: 'The numbers are those of the provider. Magnitudes of different types are not converted.', joined: 'Rare types are joined under “other types”.',
      csvSource: 'Source', csvTerms: 'Terms', csvFilters: 'Filters', csvEvents: '{n} of {total} events. Times are UTC. An empty magnitude means that the provider gives no usable value.', csvEmpty: '(empty)'
    },
    es: {
      eyebrow: 'CATÁLOGOS PÚBLICOS', title: 'Catálogos grandes',
      lead: 'Cinco catálogos sísmicos públicos con entre {least} y {most} eventos cada uno. Elige uno y fíltralo: el mapa, las gráficas, la tabla y la exportación siguen la selección. Son registros de eventos pasados, no predicciones.',
      choose: 'Catálogo', events: 'eventos', smallest: 'Magnitud mínima {m}', invalid: 'Estos valores de la dirección no son válidos y se omitieron: {names}.',
      filters: 'Filtros', see: 'Ver el mapa', selection: 'SELECCIÓN', of: 'de {n} eventos', reset: 'Quitar filtros', known: 'Secuencias conocidas', from: 'Desde', to: 'Hasta',
      period: 'Periodo (UTC, ambos días incluidos)', magnitude: 'Magnitud', unknown: 'Incluir los {n} eventos sin magnitud', depth: 'Profundidad (km)', area: 'Área (grados)',
      south: 'Sur', north: 'Norte', west: 'Oeste', east: 'Este', visible: 'Usar el área visible', draw: 'Dibujar en el mapa', everywhere: 'Quitar el área',
      find: 'Abrir un evento', identifier: 'Identificador', open: 'Abrir', searching: 'Descargando los identificadores ({size} MB)…', missing: 'Este catálogo no tiene ningún evento con ese identificador.',
      incomplete: 'Este valor no está completo.', periodWrong: 'El primer día es posterior al último.', magnitudeWrong: 'La primera magnitud es mayor que la segunda.', depthWrong: 'La primera profundidad es mayor que la segunda.',
      areaWrong: 'El sur debe ser menor que el norte, las latitudes deben estar entre -90 y 90 y las longitudes entre -180 y 180.', periodOutside: 'Este catálogo va de {a} a {b}.',
      magnitudeOutside: 'Las magnitudes de este catálogo van de {a} a {b}.', depthOutside: 'Las profundidades de este catálogo van de {a} a {b} km.', kept: 'Se conserva la última selección válida.',
      map: 'Mapa', display: 'Vista', auto: 'Automática', density: 'Densidad', epicentres: 'Epicentros', colour: 'Color', byDepth: 'Profundidad', byTime: 'Tiempo', byMagnitude: 'Magnitud', base: 'Mapa base', plates: 'Límites de placas', onlyCircles: 'El color se aplica a los epicentros', outlines: 'contornos generalizados, 1:50 millones',
      fit: 'Ajustar a la selección', expand: 'Ampliar mapa', close: 'Cerrar', drawing: 'Arrastra sobre el mapa para dibujar el área.', cancel: 'Cancelar',
      downloading: 'Descargando {name}: {done}\u00a0de\u00a0{size}\u00a0MB', failed: 'La descarga falló: {reason}', changed: 'el archivo difiere de su manifiesto (SHA-256)', offline: 'no hay conexión con el servidor', retry: 'Reintentar',
      perCell: 'Eventos por celda, de unos {km} km de ancho en el centro', narrower: ', más estrecha hacia los polos', counts: 'Conteos de registros, no una medida de la amenaza sísmica',
      inView: 'Eventos a la vista: {n}', beyond: 'Eventos seleccionados a más de {limit}° de latitud, fuera de este mapa: {n}',
      none: 'ninguno', withMagnitude: 'solo eventos con magnitud', orNone: 'o sin magnitud', allLongitudes: 'todas las longitudes', selected: 'Selección', catalogue: 'Catálogo completo', scale: 'Escala logarítmica. Haz clic en una barra o arrastra sobre una gráfica para filtrar.',
      charts: 'Gráficas', timeChart: 'Eventos en el tiempo', magnitudeChart: 'Magnitud', depthChart: 'Profundidad (km)', perTen: 'eventos por cada {step} unidades', perKm: 'eventos por km', perDepth: 'eventos por cada {km} km', notShown: 'fuera de la gráfica: {n} sin magnitud',
      minutes: 'eventos por cada 10 minutos', hour: 'eventos por hora', hours: 'eventos por cada 6 horas', day: 'eventos por día', week: 'eventos por cada 7 días', month: 'eventos por mes', quarter: 'eventos por trimestre', year: 'eventos por año', part: '{has} de {all} días',
      clear: 'Quitar filtro', table: 'Valores en una tabla', interval: 'Intervalo', until: '{a} a {b}', below: '{a} a menos de {b}',
      largest: 'Eventos mayores de la selección', empty: 'Ningún evento cumple estos filtros.', timeUtc: 'Tiempo (UTC)', latitude: 'Latitud', longitude: 'Longitud', show: 'Ver en el mapa',
      position: 'Posición', noMagnitude: 'sin magnitud', noIdentifiers: 'no se pudieron descargar los identificadores: {reason}', page: 'Página del evento en el proveedor, si la tiene', polar: 'Este evento está a más de {limit}° de latitud, fuera de este mapa: la ficha está en el borde.', outside: 'Este evento no está en la selección actual.', shared: 'Uno de los {n} eventos seleccionados en esta posición.',
      take: 'Exportar y compartir', csv: 'Descargar la selección (CSV)', preparing: 'Preparando: {percent} %', contents: 'El archivo tiene los números del proveedor, los identificadores y las categorías. Sus primeras líneas dan la fuente, la cita, las condiciones, los filtros y el significado de los códigos.',
      address: 'Dirección de esta vista', copy: 'Copiar la dirección de esta vista', copied: 'Dirección copiada',
      source: 'Fuente y condiciones', cite: 'Citar como', sourcePage: 'Página del catálogo en el proveedor', values: 'Los números son los del proveedor. Las magnitudes de distintos tipos no se convierten.', joined: 'Los tipos poco frecuentes se reúnen en «otros tipos».',
      csvSource: 'Fuente', csvTerms: 'Condiciones', csvFilters: 'Filtros', csvEvents: '{n} de {total} eventos. Los tiempos son UTC. Una magnitud vacía significa que el proveedor no da un valor utilizable.', csvEmpty: '(vacío)'
    }
  };

  const escape = text => String(text).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
  const linked = text => escape(text).replace(/https?:\/\/[^\s]*[^\s.;,)]/g, address => `<a href="${address}">${address}</a>`);
  const shade = (stops, p) => { const at = p * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(at)); return stops[k].map((v, c) => Math.round(v + (stops[k + 1][c] - v) * (at - k))); };
  const pixel = ([r, g, b]) => (255 << 24 | b << 16 | g << 8 | r) >>> 0;
  const rgb = colour => `rgb(${colour})`;
  const roundUp = value => { const ten = 10 ** Math.floor(Math.log10(value)); return [1, 2, 5, 10].find(k => k * ten >= value) * ten; };

  function mount(host, {manifest, folder, query, getLanguage, onStateChange}) {
    const catalogues = manifest.catalogues, bases = Object.keys(root.SeismicBasemaps), cache = new Map(), charts = {};
    const box = document.createElement('div');
    box.className = 'large-catalogues';
    host.replaceChildren(box);
    const $ = name => box.querySelector('#lc-' + name);
    let {view, invalid} = S.parse(query, catalogues, bases), catalogue = catalogues.find(c => c.key === view.catalogue);
    let data = null, rows = new Uint32Array(0), land = [], coasts = [], plates = [];
    let beyond = 0, strongest = 0, deep = [], chosen = -1, pressed = null, drawing = null, loading = null, offered = null, opening = 0, asked = 0, exporting = false, moving = false, lastControl = '', language = '', queued = 0, tiles = null, credits = '';

    /* ---------- words and numbers ---------- */
    const t = (key, values = {}) => COPY[language][key].replace(/\{(\w+)\}/g, (_, name) => values[name]);
    /* As in the other workspaces, the language gives the format: 1.811.362 and 7,20 in Spanish. */
    const plain = (value, most = 4, least = 0) => value.toLocaleString(language, {minimumFractionDigits: least, maximumFractionDigits: most});
    const number = (value, digits = 0) => plain(value, digits, digits);
    const megabytes = bytes => number(bytes / 1e6, 1);
    const magnitudeOf = row => data.magnitude[row] === S.NONE ? '—' : number(data.magnitude[row] / catalogue.magnitude_scale, catalogue.magnitude_decimals);
    const degrees = (value, negative, positive) => plain(Math.abs(value)) + '°' + (value % 180 ? ' ' + (value < 0 ? negative : positive) : '');
    const latitudeText = value => degrees(value, 'S', 'N'), longitudeText = value => degrees(value, language === 'es' ? 'O' : 'W', 'E');
    const css = name => getComputedStyle(box).getPropertyValue(name).trim();
    /* Limits in words. An upper limit taken from a chart ends just before the next bar, and is written as less than the start of that bar. */
    const interval = (low, high, scale, step) => {
      if (high === null) return '≥ ' + plain(low);
      const [sign, limit] = S.upTo(high, scale, step);
      return low === null ? sign + ' ' + plain(limit) : t('until', {a: plain(low), b: (sign === '<' ? '< ' : '') + plain(limit)});
    };

    /* The filters in words, for the caption of the map and the heading of the CSV. */
    function description() {
      const [a, b] = [view.from || isoDay(catalogue.first_ms), view.to || isoDay(catalogue.last_ms)], list = [a === b ? a : t('until', {a, b})];
      const unknown = catalogue.without_magnitude && view.unknown, scale = catalogue.magnitude_scale;
      if (view.mmin !== null || view.mmax !== null) list.push('M ' + interval(view.mmin, view.mmax, scale, scale / 10) + (unknown ? ' ' + t('orNone') : ''));
      else if (catalogue.without_magnitude && !unknown) list.push(t('withMagnitude'));
      if (view.dmin !== null || view.dmax !== null) list.push(`${t('byDepth')} ${interval(view.dmin, view.dmax, 1000, 1000)} km`);
      if (view.area) { const [south, west, north, east] = view.area; list.push(`${latitudeText(south)} – ${latitudeText(north)}, ${east - west === 360 ? t('allLongitudes') : longitudeText(west) + ' – ' + longitudeText(east)}`); }
      catalogue.fields.forEach((field, k) => {
        if (view.shown[k].includes(false)) list.push(field.label[language] + ': ' + (field.values.filter((_, i) => view.shown[k][i]).map(value => value.label[language]).join('; ') || t('none')));
      });
      return list;
    }

    /* ---------- files ---------- */
    /* Each file is asked for once; after a failure it can be asked for again. */
    const once = (key, make) => { if (!cache.has(key)) cache.set(key, make().catch(error => { cache.delete(key); throw error; })); return cache.get(key); };
    const unpack = async packed => new Uint8Array(await new Response(packed.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());

    /* A lost connection is said in the words of the page, because those of the browser are in its own language. */
    async function download(address, signal, progress) {
      const online = promise => promise.catch(() => { throw new Error(t('offline')); }), response = await online(fetch(new URL(address, folder), {signal})), chunks = [];
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const reader = response.body.getReader();
      for (let done = 0, chunk; !(chunk = await online(reader.read())).done;) { chunks.push(chunk.value); progress?.(done += chunk.value.length); }
      return new Blob(chunks);
    }
    /* Bytes of a file of the manifest: its SHA-256 is checked before it is decoded. */
    async function fetchFile(file, signal, progress) {
      const packed = await download('data/' + file.path + '?v=' + file.sha256.slice(0, 12), signal, progress), digest = new Uint8Array(await crypto.subtle.digest('SHA-256', await packed.arrayBuffer()));
      if (Array.from(digest, byte => byte.toString(16).padStart(2, '0')).join('') !== file.sha256) throw new Error(t('changed'));
      return unpack(packed);
    }
    /* Lines on the plane at zoom 0, as numbers x, y, x, y..., with their limits. */
    function shape(points) {
      const xy = new Float32Array(points.length * 2), limits = [Infinity, Infinity, -Infinity, -Infinity];
      points.forEach(([longitude, latitude], i) => {
        const x = xy[2 * i] = S.worldX(longitude, -360), y = xy[2 * i + 1] = S.worldY(Math.max(-89, latitude));
        limits[0] = Math.min(limits[0], x); limits[1] = Math.min(limits[1], y); limits[2] = Math.max(limits[2], x); limits[3] = Math.max(limits[3], y);
      });
      return {xy, limits};
    }
    /* The outlines are cut at the antimeridian, where the source closes them with straight lines that are not coast. */
    function coastsOf(rings) {
      const list = [];
      for (const ring of rings) {
        let line = [ring[0]];
        for (let i = 1; i < ring.length; i++) {
          if (Math.abs(ring[i][0]) === 180 && Math.abs(ring[i - 1][0]) === 180 || ring[i][1] === -90) { list.push(line); line = []; }
          line.push(ring[i]);
        }
        list.push(line);
      }
      return list.filter(line => line.length > 1).map(shape);
    }
    async function readLand() {
      const rings = JSON.parse(new TextDecoder().decode(await fetchFile(manifest.world))).countries.flatMap(country => country.rings);
      return {land: rings.map(shape), coasts: coastsOf(rings)};
    }
    async function readPlates() {
      return JSON.parse(new TextDecoder().decode(await unpack(await download('../data/tectonic-plates.geojson.gz')))).features.filter(feature => feature.properties.kind === 'boundary')
        .flatMap(({geometry}) => geometry.type === 'LineString' ? [geometry.coordinates] : geometry.coordinates).map(shape);
    }
    const identifiers = () => once(catalogue.key + ' ids', async () => new TextDecoder().decode(await fetchFile(catalogue.files.ids)).split('\n'));

    async function readColumns(wanted) {
      const file = wanted.files.columns, progress = done => notice(t('downloading', {name: wanted.name[language], done: megabytes(done), size: megabytes(file.bytes)}), done / file.bytes);
      loading = new AbortController();
      progress(0);
      return S.decode(await fetchFile(file, loading.signal, progress), wanted);
    }

    /* Loads what the view needs and is not here yet, and shows it. Only the last call counts. */
    async function open() {
      const now = ++opening;
      let columns;
      readLines().catch(() => {});   // at the same time as the events; `drawLines` says whether it failed
      try { columns = await once(catalogue.key, () => readColumns(catalogue)); } catch (error) { if (now === opening) failed(error, open); return; }
      if (now !== opening) return;
      data = columns;
      notice('');
      refresh();
      drawLines();
      if (view.event) openWanted();
    }
    /* The outlines and, when they are wanted, the plate boundaries. The events are shown without them too. The message of a failure goes away when nothing is missing. */
    const readLines = () => Promise.all([once('world', readLand).then(world => { ({land, coasts} = world); paint(); }), view.plates && once('plates', readPlates).then(lines => { plates = lines; paint(); })]);
    const drawLines = () => readLines().then(() => { if (offered === drawLines) notice(''); }, error => failed(error, drawLines));
    /* The event of the address. */
    async function openWanted() {
      try {
        const row = await find(view.event);
        if (row >= 0) openEvent(row);
        if (row < 0) { view.event = ''; invalid.push('event'); sayInvalid(); }
      } catch (error) { failed(error, openWanted); }
    }
    /* Message over the map: the progress of a download or, with `again`, a failure and a button to try once more. A screen reader hears the start and not every step. */
    function notice(text, share, again) {
      const place = $('notice');
      offered = again;
      place.hidden = !text;
      box.classList.toggle('is-loading', !data);
      place.setAttribute('role', again ? 'alert' : share ? 'none' : 'status');
      place.innerHTML = `<p id="lc-said">${escape(text)}</p>` + (again ? `<button type="button" id="lc-retry" class="primary">${t('retry')}</button>` : `<progress aria-labelledby="lc-said" max="1" value="${share}"></progress>`);
      if (again) $('retry').addEventListener('click', () => { notice(''); again(); });
    }
    const failed = (error, again) => notice(t('failed', {reason: error.message}), 0, again);
    /* A message in its own place, which is hidden while there is none. */
    function tell(name, text) { const place = $(name); place.hidden = !text; place.textContent = text; }

    /* ---------- state ---------- */
    /* A new control adds an entry to the history; the next changes of the same control replace it, and so do the moves of the map. The old address and its wrong values are gone. */
    function emit(control) {
      onStateChange(S.serialise(view, catalogue), {push: Boolean(control) && control !== lastControl});
      $('by-hand').hidden = true;
      if (control) { lastControl = control; invalid = []; sayInvalid(); }
    }
    function change(patch, control) {
      view = {...view, ...patch};
      writeFilters(control);
      refresh();
      emit(control);
      if (chosen >= 0) restate();
    }
    function refresh() {
      if (!data) return;
      rows = S.select(data, catalogue, view);
      beyond = Math.max(-catalogue.box[0], catalogue.box[2]) > EDGE ? rows.reduce((n, i) => n + polar(i), 0) : 0;
      box.querySelectorAll('.lc-selected').forEach(node => { node.textContent = number(rows.length); });
      box.querySelectorAll('[data-example]').forEach((button, k) => button.setAttribute('aria-pressed', String(sameFilters(view, exampleView(catalogue.examples[k])))));
      $('caption').textContent = description().join('\u00a0· ');
      $('fit').disabled = rows.length === beyond;
      $('csv').disabled = exporting || !rows.length;
      const top = S.largest(rows, data.magnitude, 10);
      strongest = Math.max(5.5, top.length && data.magnitude[top[0]] / catalogue.magnitude_scale);
      drawCharts();
      drawLargest(top);
      paint();
    }
    const polar = row => !Number.isFinite(data.y[row]);   // beyond the edge of the map
    const sameFilters = (a, b) => ['from', 'to', 'mmin', 'mmax', 'dmin', 'dmax', 'unknown', 'area', 'shown'].every(name => String(a[name]) === String(b[name]));
    const keepDisplay = () => ({display: view.display, colour: view.colour, plates: view.plates, base: view.base});
    const exampleView = example => ({...S.initial(catalogue), ...keepDisplay(), from: example.from, to: example.to, area: example.box, mmin: example.magnitude, unknown: false});
    /* A whole new selection closes the event and moves the map. */
    function start(next, control) { closeEvent(); change(next, control); locate(); }
    const reset = () => start({...S.initial(catalogue), ...keepDisplay()}, 'reset');

    function setState(next) {
      const before = catalogue;
      ({view, invalid} = S.parse(next, catalogues, bases));
      catalogue = catalogues.find(c => c.key === view.catalogue);
      lastControl = '';
      if (before !== catalogue) loading?.abort();
      if (language !== getLanguage()) return render();
      show(before !== catalogue);
    }
    function show(other) {
      if (other) { data = null; rows = new Uint32Array(0); drawCatalogue(); }
      sayInvalid();
      $('by-hand').hidden = true;
      closeEvent();
      stopDrawing();
      writeFilters();
      locate();
      writeDisplay();
      open();
    }

    function sayInvalid() { tell('invalid', invalid.length ? t('invalid', {names: invalid.join(', ')}) : ''); }

    /* ---------- filters ---------- */
    const ranges = {period: ['from', 'to'], magnitude: ['mmin', 'mmax'], depth: ['dmin', 'dmax'], area: ['south', 'west', 'north', 'east']};
    /* Writes the state in the controls, except in the field that is being typed. */
    function writeFilters(typed) {
      for (const name of ['from', 'to', 'mmin', 'mmax', 'dmin', 'dmax']) if (name !== typed) $(name).value = view[name] ?? '';
      ranges.area.forEach((name, k) => { if (name !== typed) $(name).value = view.area ? view.area[k] : ''; });
      if ($('unknown')) $('unknown').checked = view.unknown;
      box.querySelectorAll('[data-value]').forEach(input => { input.checked = view.shown[input.dataset.field][input.dataset.value]; });
      for (const name of Object.keys(ranges)) wrong(name, '');
    }
    function wrong(name, text) {
      tell(name + '-wrong', text);
      for (const input of ranges[name]) $(input).setAttribute('aria-invalid', String(Boolean(text)));
      if (text) $(name + '-wrong').scrollIntoView({block: 'nearest'});
    }
    /* First and last value of the catalogue, in words. */
    const extent = name => name === 'period' ? [catalogue.first_ms, catalogue.last_ms].map(isoDay) : (name === 'depth' ? catalogue.depth_km : catalogue.magnitude).map(value => plain(value));
    const limited = limits => limits.mmin !== null || limits.mmax !== null;
    /* Reads one range. A blank limit is no limit; a value that cannot be is said and changes nothing. */
    function readRange(name, control) {
      const inputs = ranges[name].map(input => $(input)), values = inputs.map(input => input.value === '' ? null : name === 'period' ? input.value : Number(input.value));
      const patch = name === 'area' ? {area: values.every(value => value === null) ? null : values.map((value, k) => value ?? WORLD[k])}
        : {[ranges[name][0]]: values[0] ?? (name === 'period' ? '' : null), [ranges[name][1]]: values[1] ?? (name === 'period' ? '' : null)};
      const next = {...S.initial(catalogue), ...patch};
      const reason = inputs.some(input => input.validity.badInput) ? 'incomplete' : S.outside(next, catalogue).length ? name + 'Outside' : S.problems(next).length ? name + 'Wrong' : '';
      if (reason) { const [a, b] = extent(name); return wrong(name, t(reason, {a, b}) + ' ' + t('kept')); }
      /* The first limit of magnitude leaves out the events without one, as the chart does, and the last one brings them back. */
      if (name === 'magnitude' && limited(patch) !== limited(view)) patch.unknown = !limited(patch);
      change(patch, control);
    }
    const normal = longitude => ((longitude + 180) % 360 + 360) % 360 - 180;
    /* Four limits from two corners of the map, whose longitudes can go beyond 180 and, with a card open, its latitudes beyond the edge. */
    function areaBetween(a, b) {
      const [south, north] = [a.lat, b.lat].sort((p, q) => p - q), [west, east] = [a.lng, b.lng].sort((p, q) => p - q);
      return [Math.max(-EDGE, south), ...(east - west >= 359.9 ? [-180] : [normal(west)]), Math.min(EDGE, north), ...(east - west >= 359.9 ? [180] : [normal(east)])].map(value => Number(value.toFixed(3)));
    }
    /* Below 1000 pixels the filters are over the map, and the button of the bar opens and closes them. */
    function showFilters(shown) {
      $('filters').classList.toggle('is-open', shown);
      $('toggle').setAttribute('aria-expanded', String(shown));
      $('toggle').textContent = t(shown ? 'see' : 'filters');
    }
    function seeMap() { showFilters(false); node.scrollIntoView({block: 'center'}); node.focus({preventScroll: true}); }
    function drawArea() { drawing = {}; $('hint').hidden = false; map.dragging.disable(); node.classList.add('lc-drawing'); seeMap(); }
    function stopDrawing() { drawing = null; $('hint').hidden = true; map.dragging.enable(); node.classList.remove('lc-drawing'); paint(); }

    /* ---------- map ---------- */
    const node = document.createElement('div'), canvas = document.createElement('canvas'), small = document.createElement('canvas');
    node.className = 'lc-map';
    const map = L.map(node, {zoomSnap: 0, zoomAnimation: false, fadeAnimation: false, trackResize: false, maxZoom: 14, maxBoundsViscosity: 1});
    const popup = L.popup({autoPanPaddingBottomRight: [14, 14]});
    map.attributionControl.setPrefix('<a href="https://leafletjs.com/">Leaflet</a>');
    node.setAttribute('role', 'region');
    L.control.scale({imperial: false, maxWidth: 120}).addTo(map);
    canvas.setAttribute('aria-hidden', 'true');

    const west = () => Math.max(-180, catalogue.wrap);
    const programmatic = action => { moving = true; action(); moving = false; };
    /* Shows a part of the plane at zoom 0: left, top, right and bottom. */
    function fit([x0, y0, x1, y1]) {
      const size = map.getSize(), zoom = Math.log2(Math.min((size.x - 48) / (x1 - x0), (size.y - 48) / (y1 - y0)));
      map.setView(map.unproject([(x0 + x1) / 2, (y0 + y1) / 2], 0), Math.min(12, Math.max(map.getMinZoom(), zoom)), {reset: true});
    }
    /* An area on the plane at zoom 0: two pieces when it crosses the edge of the map. */
    function pieces([south, left, north, right]) {
      const first = S.worldX(west(), -360), x0 = right - left === 360 ? first : S.worldX(left, catalogue.wrap), x1 = right - left === 360 ? first + 256 : S.worldX(right, catalogue.wrap);
      const [y0, y1] = [north, south].map(latitude => S.worldY(Math.max(-EDGE, Math.min(EDGE, latitude))));
      return x0 <= x1 ? [[x0, y0, x1, y1]] : [[x0, y0, first + 256, y1], [first, y0, x1, y1]];
    }
    const edges = () => [[-EDGE, west()], [EDGE, west() + 360]];
    const cardSeen = () => chosen >= 0 && map.getBounds().contains(popup.getLatLng());
    function locate() {
      if (!node.clientWidth) return;
      const seen = cardSeen();
      /* The card fits in the map, beside the zoom buttons, which a phone hides. A longer one scrolls. */
      Object.assign(popup.options, {maxWidth: Math.min(290, node.clientWidth - 76), maxHeight: node.clientHeight - 76, autoPanPaddingTopLeft: [matchMedia('(max-width:600px)').matches ? 14 : 58, 14]});
      programmatic(() => {
        map.invalidateSize({pan: false});
        map.setMinZoom(0).setMaxBounds(null);
        const zoom = Math.log2(Math.max(node.clientWidth, node.clientHeight) / 256), area = view.area && pieces(view.area);
        map.options.minZoom = zoom;
        if (view.map) map.setView([view.map[0], view.map[1]], Math.max(zoom, view.map[2]), {reset: true});
        else if (area?.length === 1) fit(area[0]);
        else fit([S.worldX(catalogue.box[1], -360), S.worldY(catalogue.box[2]), S.worldX(catalogue.box[3], -360), S.worldY(catalogue.box[0])]);
        if (chosen < 0) map.panInsideBounds(edges(), {animate: false}).setMaxBounds(edges());
      });
      if (seen) popup.update();   // the whole card stays in view
      paint();
    }
    function moved() {
      if (moving) return;
      const centre = map.getCenter();
      view.map = [Number(centre.lat.toFixed(4)), Number(centre.lng.toFixed(4)), Number(map.getZoom().toFixed(2))];
      emit('');
    }
    map.on('move zoomend', paint).on('moveend', moved);
    map.on('popupclose', () => { chosen = -1; if (!moving) { view.event = ''; emit(''); } map.setMaxBounds(edges()); paint(); });
    map.on('click', event => {
      if (drawing || !data || event.containerPoint.distanceTo(pressed) > 4) return;   // the end of a drag is no click
      const row = S.pick(rows, data, frame(), event.containerPoint.x, event.containerPoint.y, 14, circles ? radius : () => 0);
      if (row >= 0) openEvent(row);
    });
    node.addEventListener('pointerdown', event => {
      pressed = map.mouseEventToContainerPoint(event);
      if (drawing && !event.target.closest('.leaflet-control')) { node.setPointerCapture(event.pointerId); drawing.start = map.mouseEventToLatLng(event); }
    });
    node.addEventListener('pointermove', event => { if (drawing?.start && event.buttons) { drawing.end = map.mouseEventToLatLng(event); paint(); } });
    node.addEventListener('pointerup', () => {
      if (!drawing?.end) return;
      const area = areaBetween(drawing.start, drawing.end);
      stopDrawing();
      if (!S.problems({...S.initial(catalogue), area}).length) change({area}, 'drawn area');
    });
    node.addEventListener('dragstart', event => event.preventDefault());   // of the browser, when the text around is selected
    document.addEventListener('keydown', event => { if (event.key === 'Escape' && drawing) stopDrawing(); });
    new ResizeObserver(() => { if (node.clientWidth) { locate(); if (data) drawCharts(); } }).observe(node);
    root.SeismicPreferences.subscribe(paint);

    function writeDisplay() {
      for (const name of ['display', 'colour', 'base']) $(name).value = view[name];
      $('plates').checked = view.plates;
      $('fallback').hidden = true;
      const base = root.SeismicBasemaps[view.base];
      if (tiles?.source !== base) {
        let failed = 0;
        tiles?.remove();
        tiles = view.base === 'local' ? null : L.tileLayer(base.url, {attribution: base.attribution, maxNativeZoom: base.maxNativeZoom ?? 12, maxZoom: 14, ...(base.subdomains ? {subdomains: base.subdomains} : {}), updateWhenIdle: true, keepBuffer: 0})
          .on('tileerror', () => { if (++failed === 3) leaveBase(); }).addTo(map);
        if (tiles) tiles.source = base;
      }
      map.attributionControl.removeAttribution(credits);
      credits = [view.base === 'local' && `${LAND} (${t('outlines')})`, view.plates && PLATES, escape(catalogue.provider)].filter(Boolean).join(' · ');
      map.attributionControl.addAttribution(credits);
      paint();
    }

    /* An online background that does not answer gives way to the local one, as in the other maps of the site. */
    function leaveBase() {
      view.base = 'local';
      writeDisplay();
      emit('');
      $('fallback').hidden = false;
      $('fallback').textContent = root.SeismicI18n.t('baseFallback');
    }

    const frame = () => { const corner = map.getPixelBounds().min, size = map.getSize(); return {scale: 2 ** map.getZoom(), left: corner.x, top: corner.y, width: size.x, height: size.y}; };
    function paint() { if (!queued) queued = requestAnimationFrame(() => { queued = 0; if (node.clientWidth) draw(); }); }

    /* Adds lines to the path of the canvas, without the points that would fall on the same pixel. */
    function trace(ctx, shapes, {scale, left, top, width, height}) {
      for (const {xy, limits} of shapes) for (const turn of [0, 256]) {
        if ((limits[2] + turn) * scale < left || (limits[0] + turn) * scale > left + width || limits[3] * scale < top || limits[1] * scale > top + height) continue;
        let px = (xy[0] + turn) * scale - left, py = xy[1] * scale - top;
        ctx.moveTo(px, py);
        for (let i = 2; i < xy.length; i += 2) {
          const x = (xy[i] + turn) * scale - left, y = xy[i + 1] * scale - top;
          if (Math.abs(x - px) + Math.abs(y - py) < .7 && i < xy.length - 2) continue;
          ctx.lineTo(px = x, py = y);
        }
      }
    }

    let circles = false, key = '', order = {};
    /* Radius of a circle in pixels: its area grows 2.56 times for each unit of magnitude, up to 24 pixels for the largest event of the selection, or for 5.5 if all are smaller. */
    const radius = magnitude => Math.min(24, Math.max(.8, 24 * 1.6 ** (magnitude / catalogue.magnitude_scale - strongest)));
    /* Number of every event in the order of drawing: 0 without magnitude, and the others by their bar of magnitude and then by their colour. Only another colour or period changes it. */
    function arrange() {
      const byTime = view.colour === 'time', [first, end] = S.period(view, catalogue), made = [catalogue.key, view.colour, byTime ? [first, end] : deep].join(' ');
      if (made === order.made) return;
      /* Limits of the colours: depths in km, or the last five whole magnitudes. */
      const limits = view.colour === 'magnitude' ? [5, 4, 3, 2, 1].map(k => Math.floor(catalogue.magnitude[1]) - k) : deep;
      const bins = S.magnitudeBins(catalogue), shades = byTime ? STEPS : 6, values = data[view.colour], scale = view.colour === 'depth' ? 1000 : catalogue.magnitude_scale, kindOf = new Uint16Array(values.length);
      for (let i = 0; i < kindOf.length; i++) {
        const m = data.magnitude[i];
        if (m === S.NONE) continue;
        let shade = 0;
        if (byTime) shade = Math.floor((values[i] - first) / (end - first) * STEPS);
        else while (shade < 5 && values[i] >= limits[shade] * scale) shade++;
        kindOf[i] = 1 + Math.floor((m - bins.first) / bins.width) * shades + shade;
      }
      order = {made, first, end, limits, bins, shades, kindOf};
    }

    function draw() {
      const at = frame(), ratio = devicePixelRatio, ctx = canvas.getContext('2d'), ink = css('--map-boundary');
      canvas.width = Math.round(at.width * ratio);
      canvas.height = Math.round(at.height * ratio);
      canvas.style.width = at.width + 'px';
      canvas.style.height = at.height + 'px';
      L.DomUtil.setPosition(canvas, map.containerPointToLayerPoint([0, 0]));
      ctx.scale(ratio, ratio);
      if (view.base === 'local') {
        ctx.beginPath(); trace(ctx, land, at); ctx.fillStyle = css('--map-land'); ctx.fill('evenodd');
        ctx.beginPath(); trace(ctx, coasts, at); ctx.strokeStyle = ink; ctx.lineWidth = .7; ctx.stroke();
      }
      const boundaries = () => { if (!view.plates) return; ctx.beginPath(); trace(ctx, plates, at); ctx.strokeStyle = css('--lc-plates'); ctx.lineWidth = 1.1; ctx.setLineDash([5, 3]); ctx.stroke(); ctx.setLineDash([]); };
      if (data) {
        const grid = view.display !== 'epicentres' && S.density(rows, data, at, CELL);
        circles = !grid || view.display === 'auto' && grid.inView <= MANY;
        if (circles) { boundaries(); const {stops, hollow, inView} = drawCircles(ctx, at); drawKey(circleKey(stops), inView, hollow); }
        else { drawKey(densityKey(drawDensity(ctx, grid)), grid.inView, false); boundaries(); }
        $('colour').disabled = !circles;
        $('colour').title = circles ? '' : t('onlyCircles');
        $('none').hidden = rows.length > 0;
      } else boundaries();
      if (view.area) drawBox(ctx, at, pieces(view.area));
      if (drawing?.end) { const a = map.project(drawing.start, 0), b = map.project(drawing.end, 0); drawBox(ctx, at, [[a.x, a.y, b.x, b.y]]); }
      ctx.font = '600 11px Inter, "Segoe UI", Arial, sans-serif';
      ctx.lineJoin = 'round';
      drawPlaces(ctx, at);
      drawDegrees(ctx, at);
      if (chosen >= 0) {
        const r = Math.max(6, radius(data.magnitude[chosen])) + 3;
        ctx.beginPath(); ctx.arc(data.x[chosen] * at.scale - at.left, data.y[chosen] * at.scale - at.top, r, 0, 7);
        ctx.lineWidth = 5; ctx.strokeStyle = css('--selection-halo'); ctx.stroke(); ctx.lineWidth = 2.5; ctx.strokeStyle = css('--point-selected'); ctx.stroke();
      }
    }
    function drawDensity(ctx, grid) {
      const top = roundUp(Math.max(10, grid.most)), stops = colours(css('--lc-density')), shades = Array.from({length: 256}, (_, k) => pixel(shade(stops, k / 255)));
      const image = new ImageData(grid.columns, grid.lines), pixels = new Uint32Array(image.data.buffer), k = 255 / Math.log(top);
      for (let i = 0; i < pixels.length; i++) if (grid.counts[i]) pixels[i] = shades[Math.round(Math.log(grid.counts[i]) * k)];
      small.width = grid.columns;
      small.height = grid.lines;
      small.getContext('2d').putImageData(image, 0, 0);
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(small, grid.x0, grid.y0, grid.columns * CELL, grid.lines * CELL);
      return top;
    }

    /* Circles from the smallest to the largest magnitude, above the small rings of the events without it. Up to MANY they are drawn as shapes; more are written pixel by pixel, which is much faster, and with twice the pixels, for smooth edges. */
    function drawCircles(ctx, at) {
      arrange();
      const {bins, shades, kindOf} = order, stops = colours(css(view.colour === 'depth' ? '--lc-depth' : '--lc-scale')), fills = Array.from({length: shades}, (_, k) => shade(stops, k / (shades - 1)));
      const {rows: shown, starts, inView} = S.drawingOrder(rows, data, at, 26, kindOf, 1 + bins.bars * shades), [paper, muted] = colours(css('--paper') + ',' + css('--muted'));
      /* Radius, colour inside and colour of the edge. The first kind is a ring. */
      const look = k => k ? [radius(bins.first + Math.floor((k - 1) / shades) * bins.width), fills[(k - 1) % shades], paper] : [2.4, null, muted];
      const drawn = {stops, hollow: starts[1] > 0, inView};
      if (shown.length <= MANY) {
        for (let k = 0; k < starts.length - 1; k++) {
          if (starts[k] === starts[k + 1]) continue;
          const [r, inside, edge] = look(k);
          ctx.beginPath();
          for (let j = starts[k]; j < starts[k + 1]; j++) { const px = data.x[shown[j]] * at.scale - at.left, py = data.y[shown[j]] * at.scale - at.top; ctx.moveTo(px + r, py); ctx.arc(px, py, r, 0, 7); }
          if (inside) { ctx.fillStyle = rgb(inside); ctx.fill(); }
          if (r > 1.6) { ctx.strokeStyle = rgb(edge); ctx.lineWidth = inside ? Math.min(1, r / 5) : 1; ctx.stroke(); }
        }
        return drawn;
      }
      const fine = 2, margin = 26 * fine, width = at.width * fine + 2 * margin, image = new ImageData(width, at.height * fine + 2 * margin), pixels = new Uint32Array(image.data.buffer);
      for (let k = 0; k < starts.length - 1; k++) {
        if (starts[k] === starts[k + 1]) continue;
        const [size, inside, edge] = look(k), r = size * fine, start = r - (inside ? size > 3 ? .8 : 0 : 1) * fine, inner = [], outer = [], fill = inside && pixel(inside), ring = pixel(edge);
        for (let y = -Math.floor(r); y <= r; y++) for (let x = -Math.floor(r); x <= r; x++) if (x * x + y * y <= r * r) (x * x + y * y <= start * start ? inner : outer).push(y * width + x);
        for (let j = starts[k]; j < starts[k + 1]; j++) {
          const centre = (Math.floor((data.y[shown[j]] * at.scale - at.top) * fine) + margin) * width + Math.floor((data.x[shown[j]] * at.scale - at.left) * fine) + margin;
          if (inside) for (let q = 0; q < inner.length; q++) pixels[centre + inner[q]] = fill;
          for (let q = 0; q < outer.length; q++) pixels[centre + outer[q]] = ring;
        }
      }
      small.width = width;
      small.height = image.height;
      small.getContext('2d').putImageData(image, 0, 0);
      ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(small, -margin / fine, -margin / fine, width / fine, image.height / fine);
      return drawn;
    }
    /* Text on the map, with a halo of the colour of the ground. */
    function label(ctx, text, x, y) {
      ctx.strokeStyle = css('--map-label-halo'); ctx.lineWidth = 3.5; ctx.strokeText(text, x, y);
      ctx.fillStyle = css('--map-label'); ctx.fillText(text, x, y);
    }
    function drawPlaces(ctx, at) {
      const taken = [];
      for (const place of catalogue.places) {
        const x = S.worldX(place.longitude, catalogue.wrap) * at.scale - at.left, y = S.worldY(place.latitude) * at.scale - at.top, width = ctx.measureText(place.name).width;
        if (x < 4 || x + width + 10 > at.width || y < 10 || y > at.height - 30 || taken.some(other => x < other[0] + other[2] + 12 && other[0] < x + width + 12 && Math.abs(y - other[1]) < 13)) continue;
        taken.push([x, y, width]);
        label(ctx, place.name, x + 6, y + 4);
        ctx.beginPath(); ctx.arc(x, y, 2.4, 0, 7); ctx.lineWidth = 2; ctx.stroke(); ctx.fill();
      }
    }
    /* Degrees along the top and the right edge, at least 90 pixels apart. */
    function drawDegrees(ctx, at) {
      const degree = at.scale * 256 / 360, step = [.01, .02, .05, .1, .2, .5, 1, 2, 5, 10, 20, 30].find(value => value * degree >= 90) || 60, bounds = map.getBounds();
      ctx.beginPath();
      ctx.textAlign = 'center';
      for (let k = Math.ceil(bounds.getWest() / step); k * step < bounds.getEast(); k++) {
        const x = S.worldX(k * step, -360) * at.scale - at.left;
        if (x > 75 && x < at.width - 75) { ctx.moveTo(x, 0); ctx.lineTo(x, 5); label(ctx, longitudeText(normal(k * step)), x, 17); }
      }
      ctx.textAlign = 'right';
      for (let k = Math.ceil(bounds.getSouth() / step); k * step < bounds.getNorth(); k++) {
        const y = S.worldY(k * step) * at.scale - at.top;
        if (y > 30 && y < at.height - 30) { ctx.moveTo(at.width, y); ctx.lineTo(at.width - 5, y); label(ctx, latitudeText(k * step), at.width - 9, y + 4); }
      }
      ctx.textAlign = 'left';
      ctx.strokeStyle = css('--map-label'); ctx.lineWidth = 1; ctx.stroke();
    }
    function drawBox(ctx, at, boxes) {
      ctx.beginPath();
      for (const [x0, y0, x1, y1] of boxes) ctx.rect(x0 * at.scale - at.left, y0 * at.scale - at.top, (x1 - x0) * at.scale, (y1 - y0) * at.scale);
      ctx.strokeStyle = css('--selection-halo'); ctx.lineWidth = 3.5; ctx.stroke();
      ctx.strokeStyle = css('--green'); ctx.lineWidth = 1.5; ctx.stroke();
    }

    /* ---------- key of the map ---------- */
    const sign = shape => `<svg width="24" height="10" aria-hidden="true">${shape}</svg>`;
    /* The colours and sizes, unless the selection is empty, and a list with the rest. */
    function drawKey(main, inView, hollow) {
      const list = [t('inView', {n: number(inView)})];
      if (beyond) list.push(t('beyond', {n: number(beyond), limit: number(EDGE, 2)}));
      if (hollow) list.push(sign('<circle cx="12" cy="5" r="2.4"/>') + t('noMagnitude'));
      if (view.plates && plates.length) list.push(sign('<path d="M0 5H24"/>') + t('plates'));
      if (!circles) list.push(t('counts'));
      const next = (rows.length ? main : '') + `<ul class="lc-view">${list.map(item => `<li>${item}</li>`).join('')}</ul>`;
      if (next !== key) $('key').innerHTML = key = next;
    }
    const ramp = (title, background, ticks) => `<div class="lc-ramp"><p>${title}</p><div style="background:${background}"></div><ol>${ticks.map(([p, text]) => `<li style="left:${(p * 100).toFixed(2)}%">${text}</li>`).join('')}</ol></div>`;
    function densityKey(top) {
      const cosine = latitude => Math.cos(latitude * Math.PI / 180), bounds = map.getBounds(), centre = cosine(map.getCenter().lat), narrower = Math.min(cosine(bounds.getSouth()), cosine(bounds.getNorth())) < .8 * centre;
      const km = CELL * 40075 * centre / (256 * 2 ** map.getZoom()), stops = colours(css('--lc-density')).map(rgb), ticks = [];
      for (let v = 1; v < top; v *= 10) { const p = Math.log(v) / Math.log(top); ticks.push([p, p * 300 + number(v).length * 3 + 8 < 300 - number(top).length * 6 ? number(v) : '']); }
      ticks.push([1, number(top)]);
      return ramp(t('perCell', {km: plain(Number(km.toPrecision(2)))}) + (narrower ? t('narrower') : ''), `linear-gradient(to right, ${stops})`, ticks);
    }
    function circleKey(stops) {
      const {first, end, limits} = order, six = Array.from({length: 6}, (_, k) => rgb(shade(stops, k / 5))), sixth = 100 / 6;
      const colour = view.colour === 'time' ? ramp(t('timeUtc'), `linear-gradient(to right, ${stops.map(rgb)})`, [[0, isoDay(first)], [1, isoDay(end - 1)]])
        : ramp(t(view.colour), `linear-gradient(to right, ${six.flatMap((c, k) => [`${c} ${k * sixth}%`, `${c} ${(k + 1) * sixth}%`])})`, limits.map((v, k) => [(k + 1) / 6, number(v)]));
      /* The whole magnitudes of the selection, at most the last six. */
      const {counts, edges} = charts.magnitude, top = Math.floor(edges[counts.findLastIndex(Boolean)]), least = Math.max(top - 5, Math.min(top, Math.ceil(edges[counts.findIndex(Boolean)])));
      const sizes = Array.from({length: top - least + 1 || 0}, (_, k) => least + k);
      let x = 0;
      const marks = sizes.map(m => { const r = radius(m * catalogue.magnitude_scale), at = x += Math.max(r, 7) + 5; x += Math.max(r, 7); return `<circle cx="${at}" cy="24" r="${r}"/><text x="${at}" y="60">${m}</text>`; });
      return colour + (sizes.length ? `<div class="lc-sizes"><p>${t('magnitude')}</p><svg width="${Math.ceil(x + 5)}" height="64" aria-hidden="true">${marks.join('')}</svg></div>` : '');
    }

    /* ---------- one event ---------- */
    /* What the map and the selection have to do with the event of the card: it is beyond the edge, it is not selected, or there are others at the same position. */
    function standing(row) {
      const n = rows.includes(row) && S.together(rows, data, row);
      return [polar(row) && t('polar', {limit: number(EDGE, 2)}), !n && t('outside'), n > 1 && t('shared', {n: number(n)})].filter(Boolean).join(' ');
    }
    function eventText(row, id) {
      const list = [[t('position'), latitudeText(data.latitude[row] / catalogue.position_scale) + ', ' + longitudeText(data.longitude[row] / catalogue.position_scale)],
        [t('depth'), plain(data.depth[row] / 1000)], ...catalogue.fields.map((field, k) => [field.label[language], field.values[data.codes[k][row]].label[language]]), [t('identifier'), id]];
      const magnitude = data.magnitude[row] === S.NONE ? t('noMagnitude') : 'M ' + magnitudeOf(row), page = catalogue.event_page && /^[\w.-]+$/.test(id);
      return `<div class="lc-event"><strong>${magnitude}</strong><p>${new Date(data.time[row]).toISOString().replace('T', ' ').replace('Z', ' UTC')}</p><dl>${list.map(([name, value]) => `<dt>${escape(name)}</dt><dd>${escape(value)}</dd>`).join('')}</dl>`
        + `<p class="lc-standing">${standing(row)}</p>` + (page ? `<a href="${catalogue.event_page.replace('{id}', encodeURIComponent(id))}" target="_blank" rel="noopener">${t('page')} ↗</a>` : '') + '</div>';
    }
    /* The sentence of the card follows the selection. A new one can make the card higher, and it stays whole in view. */
    function restate() {
      const place = popup.getElement().querySelector('.lc-standing'), text = standing(chosen);
      if (place.textContent === text) return;
      place.textContent = text;
      if (cardSeen()) popup.update();
    }
    /* Only the last event asked for is shown, although the identifiers arrive later. */
    function ask() { tell('found', ''); return ++asked; }
    /* The values appear at once; the identifier, when its file arrives. */
    async function openEvent(row) {
      const now = ask(), at = map.unproject([data.x[row], Math.min(256, Math.max(0, data.y[row]))], 0);
      chosen = row;
      map.setMaxBounds(null);   // an event near the edge needs room for its card
      if (!map.getBounds().contains(at)) map.setView(at, Math.max(map.getZoom(), 5), {reset: true});
      popup.setLatLng(at).setContent(() => eventText(row, '…')).openOn(map);
      paint();
      const id = await identifiers().then(list => list[row], error => t('noIdentifiers', {reason: error.message}));
      if (now !== asked || chosen !== row) return;
      popup.setContent(() => eventText(row, id));
      if (view.event !== id && /^[\w.-]+$/.test(id)) { view.event = id; emit('event ' + id); }
    }
    function closeEvent() { ask(); programmatic(() => map.closePopup()); }
    /* Row of an identifier, or -1; nothing when another event was asked for meanwhile. */
    async function find(id) {
      const now = ask(), list = await identifiers().catch(error => { if (now === asked) throw error; });
      return now === asked ? list.indexOf(id) : undefined;
    }

    /* ---------- charts ---------- */
    const room = id => $(id).querySelector('.lc-plot').clientWidth - LEFT - RIGHT;   // width of the bars
    function drawCharts() {
      const period = S.period(view, catalogue), {edges, full, step} = S.timeEdges(period), digits = step === 'minutes' || step.startsWith('hour') ? 16 : 10;
      const stamp = ms => new Date(ms).toISOString().slice(0, digits).replace('T', ' '), days = (list, k) => (list[k + 1] - list[k]) / S.DAY, day = k => Math.floor(edges[k] / S.DAY);
      const partial = k => days(edges, k) < days(full, k);
      drawChart('time', {edges, partial, unit: t(step), whole: S.countAllTimes(data.time, edges), counts: S.countTimes(rows, data.time, edges), ticks: S.timeTicks(period, room('time') / 72), narrowed: view.from || view.to,
        name(a, b) {
          const from = stamp(edges[a]), to = stamp(edges[b + 1] - 1);
          return (from === to ? from : t('until', {a: from, b: to})) + (a === b && partial(a) ? ` (${t('part', {has: days(edges, a), all: days(full, a)})})` : '');
        },
        /* The filter takes whole days: a range of shorter bars grows to theirs. */
        span(a, b) { while (a && day(a - 1) === day(a)) a--; while (b < edges.length - 2 && day(b + 1) === day(b)) b++; return [a, b]; },
        take: (a, b) => ({from: isoDay(edges[a]), to: isoDay(edges[b + 1] - 1)}), clear: {from: '', to: ''}});
      const bins = S.depthBins(catalogue), km = bins.width / 1000;
      drawValues('magnitude', ['mmin', 'mmax'], S.magnitudeBins(catalogue), catalogue.magnitude_scale, 1, 1, t('perTen', {step: number(.1, 1)}));
      drawValues('depth', ['dmin', 'dmax'], bins, 1000, 0, 10 * km, t(km === 1 ? 'perKm' : 'perDepth', {km}));
      deep = S.depthLimits(charts.depth.counts, bins);
    }
    /* Chart of a column whose stored numbers are `scale` times the value. */
    function drawValues(id, [low, high], bins, scale, digits, every, unit) {
      const edges = Array.from({length: bins.bars + 1}, (_, k) => (bins.first + k * bins.width) / scale), unknown = value => id === 'magnitude' ? {unknown: value} : {};
      const counts = S.countValues(rows, data[id], bins), absent = rows.length - counts.reduce((sum, count) => sum + count, 0);
      drawChart(id, {edges, partial: () => false, span: (a, b) => [a, b], unit: unit + (absent ? ' · ' + t('notShown', {n: number(absent)}) : ''), whole: data.whole[id], counts, ticks: S.valueTicks(edges, every, room(id)).map(value => [value, number(value)]),
        narrowed: view[low] !== null || view[high] !== null, name: (a, b) => t('below', {a: number(edges[a], digits), b: number(edges[b + 1], digits)}),
        take(a, b) { const [from, to] = S.barLimits(bins, scale, a, b); return {[low]: from, [high]: to, ...unknown(false)}; }, clear: {[low]: null, [high]: null, ...unknown(true)}});
    }
    /* Bars of the whole catalogue with those of the selection before them, on a logarithmic scale. A veil covers the ones that have only a part of their days. */
    function drawChart(id, spec) {
      const figure = $(id), plot = figure.querySelector('.lc-plot'), width = plot.clientWidth, {edges, whole, counts, ticks} = spec, height = 158, floor = height - 22;
      const X = value => LEFT + (value - edges[0]) / (edges.at(-1) - edges[0]) * (width - LEFT - RIGHT), most = Math.max(1, ...whole), Y = count => floor - Math.log1p(count) / Math.log1p(most) * (floor - 10);
      const gap = (width - LEFT - RIGHT) / whole.length > 6 ? 1 : 0;
      const path = values => values.reduce((d, count, k) => { if (!count) return d; const x = Math.round(X(edges[k])); return d + `M${x} ${floor}V${Y(count).toFixed(1)}H${Math.max(x + 1, Math.round(X(edges[k + 1])) - gap)}V${floor}Z`; }, '');
      let grid = '';
      for (let v = 1; v <= most; v *= 10) grid += `<path class="lc-grid" d="M${LEFT} ${Y(v).toFixed(1)}H${width - RIGHT}"/><text class="lc-count-label" x="${LEFT - 7}" y="${(Y(v) + 3.5).toFixed(1)}">${number(v)}</text>`;
      plot.innerHTML = `<svg width="${width}" height="${height}" role="img" aria-label="${escape(figure.querySelector('strong').textContent + ', ' + spec.unit + '. ' + t('table') + '.')}">${grid}<path class="lc-whole" d="${path(whole)}"/><path class="lc-chosen" d="${path(counts)}"/>${edges.slice(1).map((edge, k) => spec.partial(k) ? `<path class="lc-part" d="M${X(edges[k]).toFixed(1)} 0H${X(edge).toFixed(1)}V${floor}H${X(edges[k]).toFixed(1)}Z"/>` : '').join('')}`
        + `<path class="lc-axis" d="M${LEFT} ${floor}.5H${width - RIGHT}"/>${ticks.map(([value, text]) => `<path class="lc-axis" d="M${X(value).toFixed(1)} ${floor}v4"/><text x="${X(value).toFixed(1)}" y="${floor + 16}">${text}</text>`).join('')}<rect class="lc-band" y="4" height="${floor - 4}" width="0"/></svg><div class="lc-tip" hidden></div>`;
      figure.querySelector('.lc-unit').textContent = spec.unit;
      figure.querySelector('.text-button').hidden = !spec.narrowed;
      charts[id] = {...spec, X, bar(x) { let k = 0; while (k < whole.length - 1 && X(edges[k + 1]) <= x) k++; return k; }};
      if (figure.querySelector('details').open) drawTable(id);
    }
    function drawTable(id) {
      const {whole, counts, name} = charts[id];
      $(id).querySelector('.table-scroll').innerHTML = `<table><thead><tr><th scope="col">${t('interval')}</th><th scope="col">${t('selected')}</th><th scope="col">${t('catalogue')}</th></tr></thead><tbody>`
        + Array.from(whole, (count, k) => `<tr><td>${name(k, k)}</td><td>${number(counts[k])}</td><td>${number(count)}</td></tr>`).join('') + '</tbody></table>';
    }
    function listenChart(id) {
      const figure = $(id), plot = figure.querySelector('.lc-plot');
      let start = null;   // where the press began
      /* Bars that a release here would take, or the one under the pointer without a press; none in the margins. */
      const bars = event => {
        const {X, edges, bar, span} = charts[id], x = event.clientX - plot.getBoundingClientRect().left, from = start ?? x;
        const low = Math.max(X(edges[0]), Math.min(from, x)), high = Math.min(X(edges.at(-1)), Math.max(from, x));
        if (low > high) return null;
        return start === null ? [bar(x), bar(x)] : span(bar(low), bar(high));
      };
      const clear = () => { plot.querySelector('.lc-tip').hidden = true; plot.querySelector('.lc-band').setAttribute('width', 0); };
      const point = event => {
        const range = bars(event), {name, counts, whole, X, edges} = charts[id], tip = plot.querySelector('.lc-tip'), band = plot.querySelector('.lc-band');
        if (!range) return clear();
        const [a, b] = range, sum = list => number(list.subarray(a, b + 1).reduce((total, v) => total + v, 0));
        band.setAttribute('x', X(edges[a]));
        band.setAttribute('width', X(edges[b + 1]) - X(edges[a]));
        tip.hidden = false;
        tip.innerHTML = `<strong>${name(a, b)}</strong><span><i class="lc-chosen"></i>${t('selected')} <b>${sum(counts)}</b></span><span><i class="lc-whole"></i>${t('catalogue')} <b>${sum(whole)}</b></span>`;
        const centre = (X(edges[a]) + X(edges[b + 1])) / 2;
        tip.style.left = Math.min(Math.max(0, centre - tip.offsetWidth / 2), plot.clientWidth - tip.offsetWidth) + 'px';
      };
      const leave = () => { start = null; clear(); };
      plot.addEventListener('pointerdown', event => { if (event.button) return; start = event.clientX - plot.getBoundingClientRect().left; plot.setPointerCapture(event.pointerId); point(event); });
      plot.addEventListener('dragstart', event => event.preventDefault());   // of the browser, when the text around is selected
      plot.addEventListener('pointermove', point);
      plot.addEventListener('pointerleave', leave);
      plot.addEventListener('pointercancel', leave);
      plot.addEventListener('pointerup', event => {
        if (start === null) return;   // the press began outside this chart
        const range = bars(event);
        leave();
        if (range) change(charts[id].take(...range), 'chart ' + id + range);
      });
      figure.querySelector('.text-button').addEventListener('click', () => change(charts[id].clear, 'whole ' + id));
      figure.querySelector('details').addEventListener('toggle', event => { if (event.target.open) drawTable(id); });
    }

    function drawLargest(top) {
      const field = catalogue.fields[0];
      $('largest').innerHTML = rows.length ? `<table><thead><tr>${[t('magnitude'), t('timeUtc'), t('latitude'), t('longitude'), t('depth'), field.label[language], t('map')].map(name => `<th scope="col">${escape(name)}</th>`).join('')}</tr></thead><tbody>`
        + top.map(i => `<tr><td><strong>${magnitudeOf(i)}</strong></td><td>${new Date(data.time[i]).toISOString().slice(0, 19).replace('T', ' ')}</td><td>${number(data.latitude[i] / catalogue.position_scale, 3)}</td><td>${number(data.longitude[i] / catalogue.position_scale, 3)}</td><td>${number(data.depth[i] / 1000, 1)}</td><td>${escape(field.values[data.codes[0][i]].label[language])}</td><td><button type="button" data-row="${i}">${t('show')}</button></td></tr>`).join('') + '</tbody></table>' : `<p class="lc-empty">${t('empty')}</p>`;
    }

    /* ---------- export ---------- */
    async function exportCsv() {
      const taken = rows, from = data, of = catalogue, comment = text => '# ' + text + '\r\n', SLICE = 50000;
      const codes = of.fields.map(field => comment(`${field.name}: ${field.values.map(({code, label}) => label[language] === code ? code : `${code || t('csvEmpty')} = ${label[language]}`).join('; ')}`));
      const chunks = [comment(`${of.name[language]} (${of.region[language]})`), comment(of.note[language]), comment(`${t('csvSource')}: ${of.provider}, ${of.source_page}`), ...of.citation.map(text => comment(`${t('cite')}: ${text}`)), comment(`${t('csvTerms')}: ${of.terms[language]}`),
        comment(`${t('csvFilters')}: ${description().join(' · ')}`), comment(`${t('address')}: ${location.href}`), comment(t('csvEvents', {n: number(taken.length), total: number(of.events)})), ...codes, S.csvHeader(of)];
      exporting = $('csv').disabled = true;
      $('csv').textContent = t('preparing', {percent: 0});
      tell('csv-wrong', '');
      try {
        const ids = await identifiers();
        for (let k = 0; k < taken.length; k += SLICE) {
          chunks.push(S.csv(taken, k, Math.min(taken.length, k + SLICE), from, ids, of));
          $('csv').textContent = t('preparing', {percent: Math.round(100 * k / taken.length)});
          await new Promise(resolve => setTimeout(resolve));
        }
        const link = document.createElement('a');
        link.href = URL.createObjectURL(new Blob(chunks, {type: 'text/csv;charset=utf-8'}));
        link.download = of.key + '_selection.csv';
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 60000);
      } catch (error) { tell('csv-wrong', t('failed', {reason: error.message})); }
      exporting = false;
      $('csv').disabled = !rows.length;
      $('csv').textContent = t('csv');
    }

    /* ---------- page ---------- */
    const option = (value, text) => `<option value="${value}">${escape(text)}</option>`;
    const field = (id, text, attributes) => `<label>${text}<input id="lc-${id}" aria-describedby="lc-${Object.keys(ranges).find(name => ranges[name].includes(id))}-wrong" ${attributes}></label>`;
    const numeric = (id, text, limit) => field(id, text, `type="number" step="any" inputmode="decimal" placeholder="${limit}"`);   // with a point: a browser in Mexican Spanish drops a typed comma
    const group = (name, title, body) => `<fieldset><legend>${title}</legend>${body}<p id="lc-${name}-wrong" class="lc-wrong" role="alert" hidden></p></fieldset>`;
    const figure = (id, title) => `<figure id="lc-${id}" class="lc-chart"><figcaption><strong>${title}</strong><span class="lc-unit"></span><button type="button" class="text-button" aria-label="${t('clear')}: ${title}">${t('clear')}</button></figcaption><div class="lc-plot"></div><details><summary>${t('table')}</summary><div class="table-scroll"></div></details></figure>`;

    /* Everything that depends on the catalogue and not on the filters. */
    function drawCatalogue() {
      const {magnitude, depth_km: depth, first_ms: first, last_ms: last} = catalogue, days = `min="${isoDay(first)}" max="${isoDay(last)}"`;
      box.querySelectorAll('[data-catalogue]').forEach(card => card.setAttribute('aria-pressed', String(card.dataset.catalogue === catalogue.key)));
      box.querySelectorAll('.lc-total').forEach(place => { place.textContent = t('of', {n: number(catalogue.events)}); });
      box.querySelectorAll('.lc-selected').forEach(place => { place.textContent = '…'; });
      $('map-title').textContent = `${catalogue.name[language]}\u00a0· ${catalogue.region[language]}`;
      $('caption').textContent = '';
      for (const name of ['fit', 'csv']) $(name).disabled = true;
      $('none').hidden = true;
      $('note').textContent = catalogue.note[language];
      $('key').innerHTML = key = '';
      $('fields').innerHTML = `<fieldset><legend>${t('known')}</legend><div class="lc-examples">${catalogue.examples.map((example, k) => `<button type="button" data-example="${k}"><span>${escape(example.name[language])}</span><small>M ${number(example.largest, catalogue.magnitude_decimals)}</small></button>`).join('')}</div></fieldset>`
        + group('period', t('period'), `<div class="lc-pair">${field('from', t('from'), 'type="date" ' + days)}${field('to', t('to'), 'type="date" ' + days)}</div>`)
        + group('magnitude', t('magnitude'), `<div class="lc-pair">${numeric('mmin', t('from'), magnitude[0])}${numeric('mmax', t('to'), magnitude[1])}</div>` + (catalogue.without_magnitude ? `<label class="lc-check"><input id="lc-unknown" type="checkbox"><span>${t('unknown', {n: number(catalogue.without_magnitude)})}</span></label>` : ''))
        + group('depth', t('depth'), `<div class="lc-pair">${numeric('dmin', t('from'), depth[0])}${numeric('dmax', t('to'), depth[1])}</div>`)
        + group('area', t('area'), `<div class="lc-pair">${numeric('south', t('south'), -90)}${numeric('north', t('north'), 90)}${numeric('west', t('west'), -180)}${numeric('east', t('east'), 180)}</div><div class="lc-buttons"><button type="button" id="lc-visible">${t('visible')}</button><button type="button" id="lc-draw">${t('draw')}</button><button type="button" id="lc-everywhere">${t('everywhere')}</button></div>`)
        + catalogue.fields.map((item, k) => `<fieldset><legend>${escape(item.label[language])}</legend><div class="${item.values.every(value => (value.label[language] + number(value.events)).length < 15) ? 'lc-short' : ''}">${item.values.map((value, i) => `<label class="lc-check"><input type="checkbox" data-field="${k}" data-value="${i}"><span>${escape(value.label[language])}</span><small>${number(value.events)}</small></label>`).join('')}</div></fieldset>`).join('');
      $('source').innerHTML = `<h3>${t('source')}</h3><p><strong>${escape(catalogue.provider)}</strong> · <a href="${catalogue.source_page}">${t('sourcePage')}</a></p><h4>${t('cite')}</h4><ul>${catalogue.citation.map(text => `<li>${linked(text)}</li>`).join('')}</ul><p>${linked(catalogue.terms[language])}</p><p>${t('values')}${catalogue.fields.some(item => item.values.some(value => value.code === 'other')) ? ' ' + t('joined') : ''}</p>`;
    }

    function render() {
      language = getLanguage();
      const counts = catalogues.map(item => item.events), year = ms => new Date(ms).getUTCFullYear();
      box.innerHTML = `<div class="panel-heading"><div><p class="eyebrow">${t('eyebrow')}</p><h2>${t('title')}</h2></div><p>${t('lead', {least: number(Math.min(...counts)), most: number(Math.max(...counts))})}</p></div>
<p id="lc-invalid" class="link-warning" role="status" hidden></p>
<div class="lc-cards" role="group" aria-label="${t('choose')}">${catalogues.map(item => `<button type="button" data-catalogue="${item.key}"><span class="lc-region">${escape(item.region[language])}</span><strong>${escape(item.name[language])}</strong><span class="lc-events"><b>${number(item.events)}</b> ${t('events')}</span><small>${year(item.first_ms)}–${year(item.last_ms)} · ${megabytes(item.files.columns.bytes)} MB<span>${t('smallest', {m: plain(item.magnitude[0])})}</span></small></button>`).join('')}</div>
<div class="lc-columns">
<aside id="lc-filters" class="lc-filters" aria-label="${t('filters')}">
<div class="lc-count"><p class="eyebrow">${t('selection')}</p><p role="status"><strong class="lc-selected"></strong> <span class="lc-total"></span></p><button type="button" id="lc-reset">${t('reset')}</button></div>
<div id="lc-fields"></div>
<form id="lc-find"><fieldset><legend>${t('find')}</legend><div class="lc-find"><input id="lc-identifier" aria-label="${t('identifier')}" placeholder="${t('identifier')}" autocomplete="off" spellcheck="false"><button>${t('open')}</button></div><p id="lc-found" class="lc-wrong" role="status" hidden></p></fieldset></form>
</aside>
<div class="lc-results">
<div id="lc-map-place"><section id="lc-map-card" class="map-card" aria-labelledby="lc-map-title">
<div class="lc-map-head"><h3 id="lc-map-title"></h3><p id="lc-caption"></p><p id="lc-note"></p></div>
<div class="lc-tools"><label>${t('display')}<select id="lc-display">${['auto', 'density', 'epicentres'].map(name => option(name, t(name))).join('')}</select></label><label>${t('colour')}<select id="lc-colour">${option('depth', t('byDepth'))}${option('time', t('byTime'))}${option('magnitude', t('byMagnitude'))}</select></label><label>${t('base')}<select id="lc-base">${bases.map(name => option(name, root.SeismicI18n.t(root.SeismicBasemaps[name].labelKey))).join('')}</select></label><label class="lc-check"><input id="lc-plates" type="checkbox"><span>${t('plates')}</span></label><span class="lc-actions"><button type="button" id="lc-fit">${t('fit')}</button><button type="button" id="lc-expand">${t('expand')}</button></span><p id="lc-fallback" class="lc-wrong" role="status" hidden></p></div>
<div id="lc-map-slot" class="lc-map-slot"><div id="lc-hint" class="lc-hint" role="status" hidden><span>${t('drawing')}</span><button type="button" id="lc-cancel">${t('cancel')}</button></div><div id="lc-none" class="lc-notice" hidden><p>${t('empty')}</p><button type="button" id="lc-again" class="primary">${t('reset')}</button></div><div id="lc-notice" class="lc-notice" hidden></div></div>
<div id="lc-key" class="lc-key"></div></section></div>
<section class="lc-charts" aria-label="${t('charts')}"><p class="lc-legend"><span><i class="lc-chosen"></i>${t('selected')}</span><span><i class="lc-whole"></i>${t('catalogue')}</span><span>${t('scale')}</span></p>${figure('time', t('timeChart'))}${figure('magnitude', t('magnitudeChart'))}${figure('depth', t('depthChart'))}</section>
<section class="table-card lc-largest"><h3>${t('largest')}</h3><div id="lc-largest" class="table-scroll"></div></section>
<section class="lc-foot"><div><h3>${t('take')}</h3><button type="button" id="lc-csv" class="primary">${t('csv')}</button><p id="lc-csv-wrong" class="lc-wrong" role="alert" hidden></p><p>${t('contents')}</p><button type="button" id="lc-copy">${t('copy')}</button><label id="lc-by-hand" hidden>${root.SeismicI18n.t('copyFallback')}<input id="lc-link" readonly></label></div><div id="lc-source" class="lc-source"></div></section>
</div></div>
<div class="lc-bar"><p><strong class="lc-selected"></strong> <span class="lc-total"></span></p><button type="button" id="lc-toggle" class="primary" aria-expanded="false" aria-controls="lc-filters">${t('filters')}</button></div>
<dialog id="lc-dialog" class="lc-dialog" aria-label="${t('map')}"></dialog>`;
      $('map-slot').prepend(node);
      node.setAttribute('aria-label', t('map'));
      for (const [name, word] of [['in', 'zoomIn'], ['out', 'zoomOut']]) { const button = node.querySelector('.leaflet-control-zoom-' + name); button.title = root.SeismicI18n.t(word); button.setAttribute('aria-label', button.title); }
      ['time', 'magnitude', 'depth'].forEach(listenChart);
      $('dialog').addEventListener('close', () => { $('map-place').append($('map-card')); $('expand').textContent = t('expand'); $('expand').focus(); });
      show(true);
    }

    box.addEventListener('input', event => {
      const input = event.target, name = Object.keys(ranges).find(key => ranges[key].includes(input.id.slice(3)));
      if (name) readRange(name, input.id.slice(3));
      if (input.id === 'lc-unknown') change({unknown: input.checked}, 'unknown' + input.checked);
      if (input.dataset.value) change({shown: view.shown.map((list, k) => list.map((on, i) => k === Number(input.dataset.field) && i === Number(input.dataset.value) ? input.checked : on))}, 'shown' + input.dataset.field + input.dataset.value + input.checked);
    });
    box.addEventListener('change', event => {
      const name = event.target.id.slice(3);
      if (['display', 'colour', 'base', 'plates'].includes(name)) { view[name] = name === 'plates' ? event.target.checked : event.target.value; writeDisplay(); emit(name + view[name]); if (name === 'plates') drawLines(); }
    });
    box.addEventListener('submit', async event => {
      event.preventDefault();
      const id = $('identifier').value.trim(), say = text => { tell('found', text); $('found').scrollIntoView({block: 'nearest'}); };
      if (!data || !id) return;
      const looking = find(id);
      say(t('searching', {size: megabytes(catalogue.files.ids.bytes)}));
      try {
        const row = await looking;
        if (row < 0) say(t('missing'));
        if (row >= 0) { openEvent(row); seeMap(); }
      } catch (error) { say(t('failed', {reason: error.message})); }
    });
    box.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      const {catalogue: key, example, row} = button.dataset, other = catalogues.find(item => item.key === key);
      if (other && other !== catalogue) { setState(S.serialise({...S.initial(other), display: view.display, colour: view.colour, base: view.base}, other)); emit('catalogue ' + key); }
      if (example) start(exampleView(catalogue.examples[example]), 'example ' + example);
      if (row) { openEvent(Number(row)); seeMap(); }
      const actions = {
        reset,
        again: reset,
        visible() { const bounds = map.getBounds(); change({area: areaBetween(bounds.getSouthWest(), bounds.getNorthEast())}, 'visible area'); },
        draw: drawArea,
        cancel: stopDrawing,
        everywhere() { change({area: null}, 'everywhere'); },
        fit() { fit(S.limits(rows, data)); },
        expand() { const dialog = $('dialog'); if (dialog.open) return dialog.close(); dialog.append($('map-card')); dialog.showModal(); button.textContent = t('close'); button.focus(); },
        toggle() { const shown = !$('filters').classList.contains('is-open'); showFilters(shown); $(shown ? 'filters' : 'map-card').scrollIntoView(); },
        csv: exportCsv,
        async copy() {
          /* Without a clipboard, the address is written and selected, as in the other workspaces. */
          try { await navigator.clipboard.writeText(location.href); } catch { $('by-hand').hidden = false; $('link').value = location.href; return $('link').select(); }
          button.textContent = t('copied');
          setTimeout(() => { button.textContent = t('copy'); }, 2000);
        }
      };
      actions[button.id.slice(3)]?.();
    });
    programmatic(() => map.setView([0, 0], 1));
    map.getPane('overlayPane').append(canvas);
    render();

    return Object.freeze({
      setState,
      setLanguage: render,
      setVisible(visible) { if (!visible) { stopDrawing(); $('dialog').close(); } }
    });
  }
  root.LargeCatalogueView = Object.freeze({mount, COPY});
})(window);
