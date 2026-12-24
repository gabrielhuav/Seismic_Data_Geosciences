/* Every text of the site that has an English and a Spanish version: the messages of i18n.js, the texts that the modules keep, and the labels of the
   data. The modules are read with the parser that Node carries for itself, so this file needs «node --expose-internals». */
const fs = require('node:fs'), path = require('node:path');
const acorn = require('internal/deps/acorn/acorn/dist/acorn'), walk = require('internal/deps/acorn/acorn-walk/dist/walk');
const DATA = ['large-catalogues/data/manifest.json', 'data/catalogs.json'], PLATES = 'data/tectonic-plates.geojson', COUNTRIES = 'data/country-index.json', HELPERS = ['pair', 't', 'text', 'say', 'both'];

/* The page without a page: only what i18n.js and the files of the languages ask for. */
function languages(dist) {
  const root = {}, page = {documentElement: {}, querySelectorAll: () => [], querySelector: () => ({}), getElementById: () => null};
  const files = ['i18n.js', ...fs.readdirSync(path.join(dist, 'lang')).filter(name => name.endsWith('.js')).map(name => 'lang/' + name)];
  for (const file of files) new Function('window', 'document', fs.readFileSync(path.join(dist, file), 'utf8'))(root, page);
  return root.SeismicI18n;
}

function modules(dist) {
  return ['', ...fs.readdirSync(dist).map(name => name + '/').filter(folder => fs.existsSync(path.join(dist, folder, 'workbench.js')))]
    .flatMap(folder => fs.readdirSync(path.join(dist, folder)).filter(name => name.endsWith('.js')).map(name => folder + name)).filter(name => name !== 'i18n.js');
}

/* The texts of one module: {en: '…', es: '…'} at any depth, and the calls of its helpers, as say('…', '…'). `unread` are the pairs that are not plain
   texts, and the texts chosen with a condition on the language, which would leave the other languages out. */
function textsOf(source) {
  const found = [], unread = [], tree = acorn.parse(source, {ecmaVersion: 'latest', sourceType: 'script', locations: true});
  const plain = node => node?.type === 'Literal' && typeof node.value === 'string' ? node.value : node?.type === 'TemplateLiteral' && !node.expressions.length ? node.quasis[0].value.cooked : null;
  const named = node => new Map(node.properties.filter(item => item.key).map(item => [item.key.name ?? item.key.value, item.value]));
  const pair = (node, en, es, own = []) => {
    if (en?.type === 'ObjectExpression' && es?.type === 'ObjectExpression') { const other = named(es); for (const [name, value] of named(en)) pair(value, value, other.get(name), own); return; }
    if (en?.type === 'ArrayExpression' && es?.type === 'ArrayExpression') { en.elements.forEach((value, i) => pair(value, value, es.elements[i], own)); return; }
    const a = plain(en), b = plain(es), line = node.loc.start.line;
    if (a !== null && b !== null) found.push({en: a, es: b, line, own}); else unread.push({line, source: source.slice(node.start, Math.min(node.end, node.start + 160)).replace(/\s+/g, ' ')});
  };
  walk.full(tree, node => {
    if (node.type === 'ObjectExpression') { const own = named(node); if (own.has('en') && own.has('es')) pair(node, own.get('en'), own.get('es'), [...own.keys()].filter(name => !['en', 'es'].includes(name))); }
    else if (node.type === 'CallExpression' && HELPERS.includes(node.callee.name) && node.arguments.length > 1) {
      const [en, es] = node.arguments;
      if (plain(en) !== null && plain(es) !== null) pair(node, en, es);
    } else if (node.type === 'ConditionalExpression' && /['"](?:es|en)['"]|\bspanish\b/.test(source.slice(node.test.start, node.test.end))) {
      const words = [node.consequent, node.alternate].map(plain);
      if (words.some(text => /\p{L}{3}/u.test(text ?? ''))) unread.push({line: node.loc.start.line, source: source.slice(node.start, Math.min(node.end, node.start + 160)).replace(/\s+/g, ' ')});
    }
  });
  return {found, unread};
}

/* Every different English text, with its Spanish one and where it is. A text without a word of two letters needs no translation. */
function texts(dist) {
  const all = new Map(), unread = [], word = /\p{L}{2}/u, others = fs.readdirSync(path.join(dist, 'lang')).filter(name => name.endsWith('.js')).map(name => name.slice(0, -3));
  const add = (en, es, where) => { if (word.test(en)) { if (all.has(en)) all.get(en).where.push(where); else all.set(en, {en, es, where: [where]}); } };
  for (const file of modules(dist)) {
    const read = textsOf(fs.readFileSync(path.join(dist, file), 'utf8'));
    for (const item of read.found) if (!others.every(code => item.own.includes(code))) add(item.en, item.es, file + ':' + item.line);   // a table can have all the languages in itself
    unread.push(...read.unread.map(item => ({file, ...item})));
  }
  for (const file of DATA) {
    const look = (value, where) => {
      if (!value || typeof value !== 'object') return;
      if (typeof value.en === 'string' && typeof value.es === 'string') add(value.en, value.es, file + where);
      for (const [name, inside] of Object.entries(value)) look(inside, where + (Array.isArray(value) ? '' : '.' + name));
    };
    look(JSON.parse(fs.readFileSync(path.join(dist, file), 'utf8')), '');
  }
  /* The names of the countries are in a file of each language; the index also has the points outside them. */
  for (const {id, label} of JSON.parse(fs.readFileSync(path.join(dist, COUNTRIES), 'utf8')).regions) if (['outside', 'boundary', 'invalid'].includes(id)) add(label.en, label.es, COUNTRIES);
  for (const {properties: {kind, plate_name: name}} of JSON.parse(fs.readFileSync(path.join(dist, PLATES), 'utf8')).features) if (kind === 'plate') add(name, '', PLATES);
  return {texts: all, unread};
}
module.exports = {languages, modules, texts, textsOf};
