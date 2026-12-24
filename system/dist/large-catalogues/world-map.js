/* The map of the site when the selection has events of the large catalogues: the whole world, several catalogues at once and millions of events.
   It draws over the Leaflet map of map.js, which keeps the controls, the backgrounds and the cards. */
(function (root) {
  'use strict';
  const S = root.LargeCatalogueStore, G = root.SeismicGlobe, L = root.L;
  const CELL = 2, MANY = 20000, SLOW = 50, REACH = 14, HEAT = 8, LARGEST = 24;   // pixels, but for MANY circles and SLOW milliseconds
  const BARS = {first: -3, count: 130};   // bars of 0.1 of magnitude from -3 to 10: they give the order and the size of the circles
  const page = () => globalThis.SeismicI18n;   // the texts of the page, when there is one
  const COPY = {
    en: {inView: '{n} records in view', beyond: '{n} records beyond {limit}° of latitude are counted, but not drawn', none: 'Record without magnitude', plates: 'Plate boundaries (PB2002)', perCell: 'Records per square of about {km} km', narrower: ', narrower towards the poles', counts: 'Every record in view is counted.', symbols: 'Every record in view is counted; of those at the same half pixel, the largest is drawn.',
      depth: 'Depth, km', unknownDepth: 'Depth without a documented unit', magnitude: 'Reported magnitude', size: 'Size', tones: 'Lighter to darker: M < 3, 3 to 5, 5 to 7, 7 or more', density: 'Density of records', loading: 'Loading the outlines of the countries…', failed: 'The outlines of the countries could not be loaded. The records are complete.'},
    es: {inView: '{n} registros a la vista', beyond: '{n} registros más allá de {limit}° de latitud se cuentan, pero no se dibujan', none: 'Registro sin magnitud', plates: 'Límites de placas (PB2002)', perCell: 'Registros por cuadro de unos {km} km', narrower: ', más angosto hacia los polos', counts: 'Se cuentan todos los registros a la vista.', symbols: 'Se cuentan todos los registros a la vista; de los que caen en el mismo medio píxel se dibuja el mayor.',
      depth: 'Profundidad, km', unknownDepth: 'Profundidad sin unidad documentada', magnitude: 'Magnitud reportada', size: 'Tamaño', tones: 'De claro a oscuro: M < 3, 3 a 5, 5 a 7, 7 o más', density: 'Densidad de registros', loading: 'Cargando los contornos de los países…', failed: 'No se pudieron cargar los contornos de los países. Los registros están completos.'}
  };
  const PLATES = {AF: 'África', AN: 'Antártida', SO: 'Somalia', IN: 'India', AU: 'Australia', EU: 'Eurasia', NA: 'Norteamérica', SA: 'Sudamérica', NZ: 'Nazca', PA: 'Pacífico', AR: 'Arabia', SU: 'Sonda', TI: 'Timor', KE: 'Kermadec', TO: 'Tonga', NI: 'Niuafo’ou', WL: 'Woodlark', MO: 'Maoke', SB: 'Bismarck del Sur', SS: 'Mar de Salomón', NB: 'Bismarck del Norte', NH: 'Nuevas Hébridas', CA: 'Caribe', CO: 'Cocos', OK: 'Ojotsk', JF: 'Juan de Fuca', AP: 'Altiplano', ND: 'Andes del Norte', ON: 'Okinawa', PS: 'Mar de Filipinas', AM: 'Amur', CL: 'Carolinas', MA: 'Marianas', FT: 'Futuna', SC: 'Scotia', SL: 'Shetland', AS: 'Mar Egeo', AT: 'Anatolia', YA: 'Yangtsé', BU: 'Birmania', RI: 'Rivera', BH: 'Cabeza de Pájaro', MS: 'Mar de las Molucas', BS: 'Mar de Banda', MN: 'Manus', CR: 'Arrecife Conway', BR: 'Arrecife Balmoral', EA: 'Pascua', JZ: 'Juan Fernández', GP: 'Galápagos', SW: 'Sandwich', PM: 'Panamá'};

  const escape = text => String(text ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
  const mix = (stops, p) => { const at = p * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(at)); return stops[k].map((v, c) => Math.round(v + (stops[k + 1][c] - v) * (at - k))); };
  const pixel = ([r, g, b]) => (255 << 24 | b << 16 | g << 8 | r) >>> 0, rgb = colour => `rgb(${colour})`;
  const roundUp = value => { const ten = 10 ** Math.floor(Math.log10(value)); return [1, 2, 5, 10].find(k => k * ten >= value) * ten; };

  /* The positions, magnitudes and depths of every part of a selection. A part is {pack, index} in the large catalogues and {catalog, rows} in the others. */
  function layersOf(parts) {
    return parts.map(part => {
      if (part.pack?.large) {
        const {pack, index} = part;
        return {id: pack.catalog.id, rows: index, x: pack.roundX ||= G.turned(pack.x), y: pack.y, magnitude: pack.magnitude, unit: pack.entry.magnitude_scale, depth: pack.depth, towns: pack.entry.places, event: i => pack.events[i], find: id => pack.rowOf(id)};
      }
      const {catalog, rows} = part, n = rows.length, x = new Float32Array(n), y = new Float32Array(n), magnitude = new Int32Array(n), depth = new Int32Array(n), known = catalog.provider === 'usgs' || catalog.depth_unit === 'km';
      for (let i = 0; i < n; i++) {
        const row = rows[i];
        x[i] = G.worldX(row.longitude);
        y[i] = G.worldY(row.latitude);
        magnitude[i] = Number.isFinite(row.mag) ? Math.round(row.mag * 1000) : S.NONE;
        depth[i] = known && Number.isFinite(row.depth) ? Math.round(row.depth * 1000) : S.NONE;
      }
      return {id: catalog.id, rows: new Uint32Array(n).map((_, i) => i), x, y, magnitude, unit: 1000, depth, towns: [], event: i => rows[i], find: id => rows.findIndex(row => row.id === id)};
    });
  }

  function create({map, files, panes, styleOf, shapes = {}, tone, colour: css, getLanguage, towns = [], onDraw = () => {}, onPlaces = () => {}}) {
    let layers = [], total = 0, active = false, queued = 0, cost = 0, display = 'auto', colour = 'catalogue', base = 'local';
    let land = null, countries = null, outlines = [], coasts = [], states = null, plates = [], plateShapes = [], country = '', state = '', chosen = null, hovered = null, strongest = 5.5, deep = [], beyond = 0, order = null, view = {circles: false, inView: 0}, drawnKey = '';
    const room = {}, small = document.createElement('canvas'), t = (key, values = {}) => (page()?.words?.(COPY, getLanguage()) ?? COPY[getLanguage()] ?? COPY.en)[key].replace(/\{(\w+)\}/g, (_, name) => values[name]);
    const plain = (value, most = 0) => value.toLocaleString(getLanguage(), {maximumFractionDigits: most}), number = value => plain(value);
    /* Three canvases: the ground, the events, and the names with the outlines and the ring of what is chosen. */
    const [ground, events, top] = ['ground', 'events', 'top'].map(name => {
      const canvas = document.createElement('canvas');
      canvas.className = 'world-map-canvas leaflet-zoom-animated';
      canvas.setAttribute('aria-hidden', 'true');
      canvas.hidden = true;
      panes[name].append(canvas);
      return canvas;
    });
    const all = [ground, events, top];

    const frame = () => { const corner = map.getPixelBounds().min, size = map.getSize(); return {scale: 2 ** map.getZoom(), left: corner.x, top: corner.y, width: size.x, height: size.y}; };
    const paint = () => { if (active && !queued) queued = requestAnimationFrame(() => { queued = 0; draw(); }); };
    const radius = m => Math.min(LARGEST, Math.max(.8, LARGEST * 1.6 ** (m - strongest)));
    const magnitudeOf = (layer, i) => layer.magnitude[i] === S.NONE ? null : layer.magnitude[i] / layer.unit;
    const radiusOf = (k, i) => { const m = magnitudeOf(layers[k], i); return m === null ? 2.4 : radius(m); };

    /* ---------- outlines ---------- */
    async function readLand() {
      const [regions, rings] = await Promise.all([files.regions(), files.world()]);
      land = regions;
      outlines = regions.countries.map(item => rings[item.outline].rings.map(G.shape));
      coasts = regions.countries.map(item => G.linesOf(rings[item.outline].rings));
      countries = new Map(regions.countries.map((item, k) => [item.id, k]));
    }
    let reading = null, failed = false, tries = 0;
    /* Without its outlines the map says so and asks for them again by itself, four times. */
    const ready = () => reading ||= readLand().then(() => { failed = false; tries = 0; paint(); onPlaces(); }, error => {
      reading = null; failed = true; paint();
      if (tries++ < 4) setTimeout(() => ready().catch(() => {}), 4000 * tries);
      throw error;
    });
    /* The states of one country. The last country asked for is the one shown. */
    async function setCountry(id) {
      country = id || '';
      state = '';
      states = null;
      paint();
      if (!country) return;
      await ready();
      const data = await files.states(country);
      if (country !== id) return;
      const list = data.features.map(feature => ({feature, rings: feature.geometry ? (feature.geometry.type === 'Polygon' ? [feature.geometry.coordinates] : feature.geometry.coordinates).flat() : []}));
      states = {features: list.map(item => item.feature), shapes: list.map(item => item.rings.map(G.shape)), lines: list.map(item => G.linesOf(item.rings))};
      paint();
    }
    const setState = id => { state = id || ''; paint(); };
    function setPlates(geometry) {
      const parts = kind => geometry ? geometry.features.filter(feature => feature.properties.kind === kind) : [];
      plates = parts('boundary').flatMap(({geometry: g}) => (g.type === 'LineString' ? [g.coordinates] : g.coordinates).map(G.shape));
      plateShapes = parts('plate').map(({geometry: g, properties: p}) => ({code: p.plate_code, name: p.plate_name, rings: (g.type === 'Polygon' ? [g.coordinates] : g.coordinates).flat().map(G.shape)}));
      paint();
    }

    /* ---------- selection ---------- */
    function show(parts) {
      layers = layersOf(parts);
      total = layers.reduce((sum, layer) => sum + layer.rows.length, 0);
      order = null;
      chosen = null;
      hovered = null;
      beyond = 0;
      let most = -Infinity;
      const counts = new Uint32Array(80);   // depths in bars of 10 km, and of 1 km for the shallow catalogues
      for (const {rows, y, magnitude, unit} of layers) {
        let top = S.NONE;
        for (let j = 0; j < rows.length; j++) { const i = rows[j]; if (magnitude[i] > top) top = magnitude[i]; if (!Number.isFinite(y[i])) beyond++; }
        if (top !== S.NONE) most = Math.max(most, top / unit);
      }
      for (const {rows, depth} of layers) for (let j = 0; j < rows.length; j++) { const d = depth[rows[j]]; if (d !== S.NONE) counts[Math.min(79, Math.max(0, d / 10000 | 0))]++; }
      strongest = Math.max(5.5, most);
      deep = S.depthLimits(counts, {first: 0, width: 10000});
      if (deep[4] === 20) deep = shallow();
      if (!active) { active = true; for (const canvas of all) canvas.hidden = false; }
      ready().catch(() => {});
      if (map.getSize().x) draw();
    }
    /* The bars of 10 km cannot tell the first two scales of depth from each other. */
    function shallow() {
      const counts = new Uint32Array(101);
      for (const {rows, depth} of layers) for (let j = 0; j < rows.length; j++) { const d = depth[rows[j]]; if (d !== S.NONE) counts[Math.min(100, Math.max(0, d / 1000 | 0))]++; }
      return S.depthLimits(counts, {first: 0, width: 1000});
    }
    function hide() {
      active = false;
      layers = [];
      total = 0;
      chosen = hovered = null;
      for (const canvas of all) { canvas.hidden = true; canvas.width = canvas.height = 0; }
      room.kindAt = room.rowAt = undefined;
    }

    /* ---------- drawing ---------- */
    /* Number of every event in the order of drawing: 0 without magnitude, and the others by their bar of magnitude and then by their colour. Only another selection, scale or colour changes it. */
    function arrange() {
      const made = [colour, layers.map(layer => layer.id), deep].join(' ');
      if (order?.made === made && order.layers === layers) return;
      const byDepth = colour === 'depth', shades = byDepth ? 7 : Math.max(1, layers.length);
      layers.forEach((layer, k) => {
        const {magnitude, unit, depth} = layer, n = magnitude.length, kindOf = new Uint16Array(n), limits = deep.map(km => km * 1000);
        for (let i = 0; i < n; i++) {
          const m = magnitude[i];
          if (m === S.NONE) continue;
          let shade = k;
          if (byDepth) { const d = depth[i]; shade = 0; if (d === S.NONE) shade = 6; else while (shade < 5 && d >= limits[shade]) shade++; }
          kindOf[i] = 1 + Math.min(BARS.count - 1, Math.max(0, Math.floor(m * 10 / unit - BARS.first * 10 + 1e-6))) * shades + shade;
        }
        layer.kindOf = kindOf;
      });
      order = {made, layers, shades, byDepth};
    }

    function fitCanvas(canvas, at) {
      const ratio = Math.min(devicePixelRatio || 1, 2), ctx = canvas.getContext('2d');
      canvas.width = Math.round(at.width * ratio);
      canvas.height = Math.round(at.height * ratio);
      canvas.style.width = at.width + 'px';
      canvas.style.height = at.height + 'px';
      L.DomUtil.setPosition(canvas, map.containerPointToLayerPoint([0, 0]));
      canvas.origin = map.getCenter();
      canvas.zoom = map.getZoom();
      ctx.scale(ratio, ratio);
      return ctx;
    }

    function draw() {
      if (!active || !map.getSize().x) return;
      const started = performance.now(), at = frame();
      drawGround(fitCanvas(ground, at), at);
      const ctx = fitCanvas(events, at);
      const dense = display === 'heat' ? null : display === 'points' ? null : G.density(layers, at, CELL);
      let key = '';
      if (display === 'heat') { view = drawHeat(ctx, at); }
      else if (dense && (display === 'density' || dense.inView > MANY)) { const most = drawDensity(ctx, dense); view = {mode: 'density', circles: false, inView: dense.inView, most, cells: dense.counts.reduce((n, count) => n + (count > 0), 0)}; key = densityKey(most); }
      else { view = {...drawCircles(ctx, at), mode: 'points', circles: true}; key = circleKey(); }
      drawTop(at);
      cost = performance.now() - started;
      const list = [t('inView', {n: number(view.inView)}), view.circles ? t('symbols') : display === 'heat' ? '' : t('counts')];
      if (beyond) list.push(t('beyond', {n: number(beyond), limit: plain(G.EDGE, 2)}));
      if (view.hollow) list.push('<svg width="14" height="10" aria-hidden="true"><circle cx="6" cy="5" r="2.4" fill="none" stroke="currentColor"/></svg> ' + t('none'));
      if (plates.length) list.push('<svg width="26" height="10" aria-hidden="true"><path d="M0 5H24" stroke="var(--map-plates)" stroke-width="1.7" fill="none"/></svg> ' + t('plates'));
      if (failed) list.push(t('failed'));
      key = (total ? key : '') + `<ul class="world-map-notes">${list.filter(Boolean).map(item => `<li>${item}</li>`).join('')}</ul>`;
      onDraw({evidence: evidence(at), key: key === drawnKey ? null : key, milliseconds: cost});
      drawnKey = key;
    }

    function drawGround(ctx, at) {
      const line = css('--map-boundary');
      if (base === 'local') {
        ctx.beginPath(); for (const rings of outlines) G.trace(ctx, rings, at); ctx.fillStyle = css('--map-land'); ctx.fill('evenodd');
        const own = countries?.get(country);
        if (own !== undefined) { ctx.beginPath(); G.trace(ctx, outlines[own], at); ctx.fillStyle = css('--map-focus-land'); ctx.fill('evenodd'); }
        ctx.beginPath(); for (const lines of coasts) G.trace(ctx, lines, at); ctx.strokeStyle = line; ctx.lineWidth = .7; ctx.stroke();
      }
      if (states) { ctx.beginPath(); for (const lines of states.lines) G.trace(ctx, lines, at); ctx.strokeStyle = css('--green'); ctx.globalAlpha = .6; ctx.lineWidth = .8; ctx.stroke(); ctx.globalAlpha = 1; }
    }

    function drawHeat(ctx, at) {
      const heat = root.SeismicMapHeat, grid = G.density(layers, at, HEAT), smooth = heat.smooth({columns: grid.columns, rows: grid.lines, counts: grid.counts}), image = new ImageData(heat.rgba(smooth), grid.columns, grid.lines);
      small.width = grid.columns;
      small.height = grid.lines;
      small.getContext('2d').putImageData(image, 0, 0);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(small, grid.x0, grid.y0, grid.columns * HEAT, grid.lines * HEAT);
      return {mode: 'heat', circles: false, inView: grid.inView, most: smooth.max, cells: grid.counts.reduce((n, count) => n + (count > 0), 0)};
    }
    function drawDensity(ctx, grid) {
      const most = roundUp(Math.max(10, grid.most)), stops = S.colours(css('--map-density')), shades = Array.from({length: 256}, (_, k) => pixel(mix(stops, k / 255)));
      const image = new ImageData(grid.columns, grid.lines), pixels = new Uint32Array(image.data.buffer), k = 255 / Math.log(most);
      for (let i = 0; i < pixels.length; i++) if (grid.counts[i]) pixels[i] = shades[Math.round(Math.log(grid.counts[i]) * k)];
      small.width = grid.columns;
      small.height = grid.lines;
      small.getContext('2d').putImageData(image, 0, 0);
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(small, grid.x0, grid.y0, grid.columns * CELL, grid.lines * CELL);
      return most;
    }

    /* Colour of the circles of a bar of magnitude. The four tones of a catalogue are those of the rest of the site. */
    function fillOf(bar, shade) {
      if (order.byDepth) return shade === 6 ? css('--point-unknown') : rgb(mix(S.colours(css('--map-depth')), shade / 5));
      return tone(styleOf(layers[shade].id, colour).color, BARS.first + bar / 10);
    }
    const numbers = colour => { const ctx = small.getContext('2d'); ctx.fillStyle = colour; const text = ctx.fillStyle; return text.startsWith('#') ? S.colours(text)[0] : text.match(/[\d.]+/g).slice(0, 3).map(Number); };

    /* Symbols from the smallest to the largest magnitude, above the small rings of the events without it. Up to MANY they are drawn as shapes; more are written pixel by pixel, which is much faster, and with twice the pixels, for smooth edges. */
    function drawCircles(ctx, at) {
      arrange();
      const {shades} = order, kinds = 1 + BARS.count * shades, {rows: shown, starts, inView} = G.drawingOrder(layers, at, LARGEST + 2, kinds, room), paper = css('--paper'), muted = css('--muted');
      const look = k => {
        if (!k) return {r: 2.4, inside: null, edge: muted, shape: null};
        const bar = Math.floor((k - 1) / shades), shade = (k - 1) % shades;
        return {r: radius(BARS.first + bar / 10), inside: fillOf(bar, shade), edge: paper, shape: order.byDepth ? null : shapes[styleOf(layers[shade].id, colour).shape] || null};
      };
      Object.assign(order, {shown, near: null});   // the pointer looks among the symbols of this drawing
      const drawn = {hollow: starts[1] > 0, inView, symbols: shown.length};
      const X = value => G.pixelX(layers[G.layerOf(value)].x[G.rowOf(value)], at), Y = value => layers[G.layerOf(value)].y[G.rowOf(value)] * at.scale - at.top;
      if (shown.length <= MANY) {
        for (let k = 0; k < kinds; k++) {
          if (starts[k] === starts[k + 1]) continue;
          const {r, inside, edge, shape} = look(k);
          ctx.beginPath();
          for (let j = starts[k]; j < starts[k + 1]; j++) {
            const px = X(shown[j]), py = Y(shown[j]);
            if (shape) shape.forEach(([x, y], n) => n ? ctx.lineTo(px + x * r, py + y * r) : ctx.moveTo(px + x * r, py + y * r));
            else ctx.moveTo(px + r, py), ctx.arc(px, py, r, 0, 7);
            if (shape) ctx.closePath();
          }
          if (inside) { ctx.fillStyle = inside; ctx.fill(); }
          if (r > 1.6) { ctx.strokeStyle = edge; ctx.lineWidth = inside ? Math.min(1, r / 5) : 1; ctx.stroke(); }
        }
        return drawn;
      }
      const fine = 2, margin = (LARGEST + 2) * fine, width = at.width * fine + 2 * margin, image = new ImageData(width, at.height * fine + 2 * margin), pixels = new Uint32Array(image.data.buffer);
      for (let k = 0; k < kinds; k++) {
        if (starts[k] === starts[k + 1]) continue;
        const {r, inside, edge, shape} = look(k), {inner, outer} = G.stamp(shape, r * fine, inside ? r > 3 ? .8 * fine : 0 : fine), fill = inside && pixel(numbers(inside)), rim = pixel(numbers(edge)), offsets = list => list.map(([x, y]) => y * width + x), [ins, outs] = [offsets(inner), offsets(outer)];
        for (let j = starts[k]; j < starts[k + 1]; j++) {
          const centre = (Math.floor(Y(shown[j]) * fine) + margin) * width + Math.floor(X(shown[j]) * fine) + margin;
          if (inside) for (let q = 0; q < ins.length; q++) pixels[centre + ins[q]] = fill;
          for (let q = 0; q < outs.length; q++) pixels[centre + outs[q]] = rim;
        }
      }
      small.width = width;
      small.height = image.height;
      small.getContext('2d').putImageData(image, 0, 0);
      ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(small, -margin / fine, -margin / fine, width / fine, image.height / fine);
      return drawn;
    }

    /* Names, plate boundaries, the outlines of what is chosen or under the pointer, and the ring of an event. */
    function drawTop(at = frame()) {
      const ctx = fitCanvas(top, at), green = css('--green');
      const outline = (shapes, width) => { ctx.beginPath(); G.trace(ctx, shapes, at); ctx.strokeStyle = css('--selection-halo'); ctx.lineWidth = width + 2; ctx.stroke(); ctx.strokeStyle = green; ctx.lineWidth = width; ctx.stroke(); };
      ctx.lineJoin = 'round';
      if (plates.length) {
        ctx.beginPath(); G.trace(ctx, plates, at);
        ctx.strokeStyle = css('--map-label-halo'); ctx.lineWidth = 4; ctx.stroke();
        ctx.strokeStyle = css('--map-plates'); ctx.lineWidth = 1.7; ctx.stroke();
      }
      const own = countries?.get(country), part = states ? states.features.findIndex(feature => feature.properties.admin1_id === state) : -1;
      if (own !== undefined) outline(coasts[own], 1.3);
      if (part >= 0) { ctx.beginPath(); G.trace(ctx, states.shapes[part], at); ctx.fillStyle = green; ctx.globalAlpha = .11; ctx.fill('evenodd'); ctx.globalAlpha = 1; outline(states.lines[part], 1.8); }
      if (hovered) outline(hovered.lines, 1.3);
      if (base === 'local') drawNames(ctx, at);
      if (chosen) {
        const {layer, row} = chosen, r = Math.max(6, radiusOf(layer, row)) + 3;
        ctx.beginPath(); ctx.arc(G.pixelX(layers[layer].x[row], at), layers[layer].y[row] * at.scale - at.top, r, 0, 7);
        ctx.lineWidth = 5; ctx.strokeStyle = css('--selection-halo'); ctx.stroke(); ctx.lineWidth = 2.5; ctx.strokeStyle = css('--point-selected'); ctx.stroke();
      }
    }
    /* Names of the plates, the towns of a region and the countries, in this order; one that would cover another is left out. */
    function drawNames(ctx, at) {
      const taken = [], language = getLanguage(), zoom = map.getZoom(), nameOf = (id, en, es) => page()?.nameOf?.(id, en, es, language) ?? (language === 'es' ? es : en);
      const write = (text, x, y, {font = '600 11px', dot = false, colour = css('--map-label')} = {}) => {
        ctx.font = font + ' Inter, "Segoe UI", Arial, sans-serif';
        const width = ctx.measureText(text).width, left = dot ? x + 6 : x - width / 2;
        if (left < 4 || left + width > at.width - 4 || y < 12 || y > at.height - 12 || taken.some(([a, b, c]) => left < a + c + 10 && a < left + width + 10 && Math.abs(y - b) < 14)) return false;
        taken.push([left, y, width]);
        ctx.textAlign = 'left';
        ctx.strokeStyle = css('--map-label-halo'); ctx.lineWidth = 3.5; ctx.strokeText(text, left, y + 4);
        ctx.fillStyle = colour; ctx.fillText(text, left, y + 4);
        if (dot) { ctx.beginPath(); ctx.arc(x, y, 2.4, 0, 7); ctx.lineWidth = 2; ctx.stroke(); ctx.fill(); }
        return true;
      };
      const turns = (longitude, latitude, draw) => { const x = G.worldX(longitude) * at.scale - at.left, y = S.worldY(latitude) * at.scale - at.top, world = G.WORLD * at.scale; for (let px = x + Math.ceil(-x / world) * world; px < at.width; px += world) draw(px, y); };
      if (plates.length && zoom >= 2) for (const plate of plateShapes) {
        const spot = inside(plate, at);
        if (spot) write(page()?.words?.({en: plate.name, es: PLATES[plate.code] || plate.name}, language) ?? plate.name, ...spot, {font: '700 11px', colour: css('--map-plates')});
      }
      if (zoom >= 5) for (const list of [towns, ...layers.map(layer => layer.towns)]) for (const town of list) turns(town.longitude, town.latitude, (x, y) => write(town.name, x, y, {dot: true}));
      /* On the largest piece of the state: the middle of Tokyo and its islands is in the open sea. */
      if (states && zoom >= 4) states.features.forEach((feature, k) => {
        const [left, top, right, bottom] = G.boxOf(states.shapes[k], -Infinity), own = feature.properties, name = nameOf(own.admin1_id, own.label_en, own.label_es) || own.source_name;
        if (name && (right - left) * at.scale > 60) turns((left + right) / 2 * 360 / G.WORLD - 180, latitudeAt((top + bottom) / 2), (x, y) => write(name, x, y, {font: '500 10px'}));
      });
      for (const item of [...land?.countries || []].sort((a, b) => a.zoom - b.zoom)) if (zoom >= item.zoom) turns(...item.label, (x, y) => write(nameOf(item.id, item.en, item.es), x, y));
    }
    const latitudeAt = y => map.unproject([0, y], 0).lat;
    /* A place in view inside a plate, far from its edges: the best of a grid. */
    function inside({rings}, at) {
      const cell = 8, columns = 12, spots = [];
      for (let j = 1; j < cell; j++) for (let i = 1; i < columns; i++) { const px = at.width * i / columns, py = at.height * j / cell; if (G.areaAt([rings], (px + at.left) / at.scale, (py + at.top) / at.scale) === 0) spots.push([px, py]); }
      if (spots.length < 3) return null;
      const centre = [0, 1].map(axis => spots.reduce((sum, spot) => sum + spot[axis], 0) / spots.length);
      return spots.reduce((a, b) => Math.hypot(a[0] - centre[0], a[1] - centre[1]) <= Math.hypot(b[0] - centre[0], b[1] - centre[1]) ? a : b);
    }

    /* ---------- key ---------- */
    const ramp = (title, background, ticks) => `<div class="world-map-ramp"><p>${title}</p><div style="background:${background}"></div><ol>${ticks.map(([p, text]) => `<li style="left:${(p * 100).toFixed(2)}%">${text}</li>`).join('')}</ol></div>`;
    function densityKey(most) {
      const cosine = latitude => Math.cos(latitude * Math.PI / 180), bounds = map.getBounds(), centre = cosine(map.getCenter().lat), narrower = Math.min(cosine(bounds.getSouth()), cosine(bounds.getNorth())) < .8 * centre;
      const km = CELL * 40075 * centre / (G.WORLD * 2 ** map.getZoom()), stops = S.colours(css('--map-density')).map(rgb), ticks = [];
      for (let v = 1; v < most; v *= 10) { const p = Math.log(v) / Math.log(most); ticks.push([p, p * 320 + number(v).length * 3.7 + 10 < 320 - number(most).length * 7.4 ? number(v) : '']); }   // a scale of 320 px, with figures of 7.4
      ticks.push([1, number(most)]);
      return ramp(t('perCell', {km: plain(Number(km.toPrecision(2)), 4)}) + (narrower ? t('narrower') : ''), `linear-gradient(to right, ${stops})`, ticks);
    }
    function circleKey() {
      const last = Math.floor(strongest), marks = [];
      let x = 0, colours = '';
      for (let m = Math.max(-2, last - 5); m <= last; m++) { const r = radius(m); x += Math.max(r, 7) + 5; marks.push(`<circle cx="${x.toFixed(1)}" cy="${LARGEST + 1}" r="${r.toFixed(2)}"/><text x="${x.toFixed(1)}" y="${2 * LARGEST + 14}">${m}</text>`); x += Math.max(r, 7); }
      if (order.byDepth) {
        const stops = S.colours(css('--map-depth')), six = Array.from({length: 6}, (_, k) => rgb(mix(stops, k / 5)));
        colours = ramp(t('depth'), `linear-gradient(to right, ${six.flatMap((c, k) => [`${c} ${k * 100 / 6}%`, `${c} ${(k + 1) * 100 / 6}%`])})`, deep.map((v, k) => [(k + 1) / 6, number(v)]));
        if (layers.some(({rows, depth}) => rows.length && depth[rows[0]] === S.NONE)) colours += `<p class="world-map-unknown"><i style="background:${escape(css('--point-unknown'))}"></i>${t('unknownDepth')}</p>`;
      }
      return colours + `<div class="world-map-sizes"><p>${t('magnitude')}</p><svg width="${Math.ceil(x + 5)}" height="${2 * LARGEST + 18}" aria-hidden="true">${marks.join('')}</svg></div>`;
    }

    /* ---------- pointer ---------- */
    const spotOf = (found, at) => ({event: layers[found.layer].event(found.row), ...found, latlng: map.containerPointToLatLng([G.pixelX(layers[found.layer].x[found.row], at), layers[found.layer].y[found.row] * at.scale - at.top])});
    /* The event of a click: the largest of the symbols, or of the records of a square of the density, at that point, or else the nearest one. With `drawn`, only among the symbols of the map, which is quick enough for every movement of the pointer. */
    function nearest(point, drawn = false) {
      if (!active) return null;
      const at = frame();
      let list = layers;
      if (drawn) {
        if (!view.circles || !order?.shown || order.shown.length > 3 * MANY) return null;
        const rows = layers.map(() => []);
        for (const value of order.shown) rows[G.layerOf(value)].push(G.rowOf(value));
        list = order.near ||= layers.map((layer, k) => ({...layer, rows: rows[k]}));
      }
      const found = G.pick(list, at, point.x, point.y, REACH, view.circles ? radiusOf : () => CELL);
      return found && spotOf(found, at);
    }
    /* The state and the country of a point of the map. */
    function placeAt(latlng) {
      if (!land) return null;
      const x = G.worldX(latlng.lng), y = S.worldY(Math.max(-89, Math.min(89, latlng.lat))), part = states ? G.areaAt(states.shapes, x, y) : -1, own = G.areaAt(outlines, x, y);
      if (own < 0 && part < 0) return null;
      return {country: own < 0 ? null : land.countries[own], state: part < 0 ? null : states.features[part].properties, lines: part < 0 ? coasts[own] : states.lines[part]};
    }
    function hover(place) {
      if (place?.lines === hovered?.lines) return;
      hovered = place;
      if (active && map.getSize().x) drawTop();
    }
    function choose(id) {
      chosen = null;
      if (id) layers.some((layer, k) => { const row = layer.find(id); if (row < 0 || !layer.rows.includes(row)) return false; chosen = {layer: k, row}; return true; });
      if (active && map.getSize().x) drawTop();
      return chosen && spotOf(chosen, frame());
    }

    /* ---------- limits ---------- */
    const boundsOf = box => box && L.latLngBounds(map.unproject([box[0], Math.min(256, box[3])], 0), map.unproject([box[2], Math.max(0, box[1])], 0));
    const limits = () => boundsOf(G.limits(layers));
    const countryBounds = id => { const k = countries?.get(id); return k === undefined ? null : boundsOf(G.boxOf(outlines[k])); };
    const stateBounds = id => { const k = states ? states.features.findIndex(feature => feature.properties.admin1_id === id) : -1; return k < 0 ? null : boundsOf(G.boxOf(states.shapes[k])); };

    function evidence(at) {
      return {mode: view.mode, extent: 'world', color_encoding: view.mode === 'density' ? 'records_per_screen_cell' : view.mode === 'heat' ? 'relative_source_row_concentration' : colour, selected_rows: total, visible_rows: view.inView, rows_beyond_map_edge: beyond, map_edge_latitude: G.EDGE,
        ...(view.circles ? {drawn_symbols: view.symbols, symbol_rule: 'Of the records whose centres fall in the same half pixel, the one with the largest magnitude is drawn. All are counted. A symbol that reaches the map from outside its edge is drawn too, and its record is not counted as visible.', symbol_size: `Radius ${LARGEST} px at M ${strongest}, 1.6 times smaller for each unit of magnitude below it, at least 0.8 px.`} : {cell_css_pixels: view.mode === 'heat' ? HEAT : CELL, occupied_cells: view.cells, ...(view.mode === 'heat' ? {max_smoothed_cell_weight: view.most} : {scale_maximum: view.most, scale: 'logarithmic'})}),
        ...(colour === 'depth' && view.circles ? {depth_limits_km: [...deep]} : {}), viewport_css_pixels: [at.width, at.height],
        catalogue_palette: layers.map(layer => ({...styleOf(layer.id, colour), selected_rows: layer.rows.length}))};
    }

    map.on('move', () => { if (cost < SLOW) paint(); }).on('moveend zoomend resize viewreset', paint);
    /* The canvases follow the animation of a zoom and are drawn again when it ends. */
    map.on('zoomanim', ({center, zoom}) => {
      if (!active) return;
      for (const canvas of all) if (canvas.origin) {
        const scale = map.getZoomScale(zoom, canvas.zoom), half = map.getSize().multiplyBy(.5);
        L.DomUtil.setTransform(canvas, half.multiplyBy(-scale).add(map.project(canvas.origin, zoom)).subtract(map._getNewPixelOrigin(center, zoom)), scale);
      }
    });

    return Object.freeze({
      get active() { return active; }, get evidence() { return active ? evidence(frame()) : null; }, get country() { return country; }, get state() { return state; },
      show, hide, draw, paint, ready, setCountry, setState, setPlates, nearest, placeAt, hover, choose, limits, countryBounds, stateBounds,
      setDisplay(mode) { display = mode; paint(); }, setColour(mode) { colour = mode; paint(); }, setBase(id) { base = id; paint(); }, themeChanged() { drawnKey = ''; paint(); }
    });
  }
  root.SeismicWorldMap = Object.freeze({create, layersOf, COPY, PLATES});
})(window);
