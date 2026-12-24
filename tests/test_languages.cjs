/* Every text of the site has its version in each language of the menu. Run it with «node --expose-internals tests/test_languages.cjs». */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
const {languages, texts} = require('./site_texts.cjs');
const DIST = path.join(__dirname, '../system/dist'), read = name => fs.readFileSync(path.join(DIST, name)), I = languages(DIST), {messages, packs, spanishValues} = I;
const page = read('index.html').toString('utf8'), codes = Object.keys(packs), pass = text => console.log('PASS ' + text);
const sorted = object => Object.keys(object).sort(), marks = (text, find) => (text.match(find) || []).sort().join(' ');
/* French typography: the curved apostrophe, and a no-break space beside its quotation marks and before the double signs. */
const typing = {fr: text => {const plain = text.replace(/<[^>]*>/g, '').replace(/\{\w+\}/g, 'x').replace(/https?:\S+/g, ''); return !/\p{L}'\p{L}/u.test(plain) && !/«(?!\u00a0)|(?<!\u00a0)»/.test(plain) && !/ [:;!?%»]/.test(plain);}};

/* The menu, with English first. */
const menu = page.match(/<select id="language">(.*?)<\/select>/)[1], options = [...menu.matchAll(/<option value="(\w+)" lang="([\w-]+)">/g)].map(found => found.slice(1));
assert.deepEqual(options, [['en', 'en'], ['es', 'es'], ...codes.map(code => [code, packs[code].tag])]);
assert.match(page, /<html lang="en"/);
assert.equal(I.language, 'en'); I.apply('de'); assert.equal(I.language, 'en');
pass('the menu has English, Spanish and ' + codes.join(', ') + '; the page starts in English, also when its address asks for an unknown language');

/* Texts. */
const site = texts(DIST), missing = [], known = new Set(['app.js', 'history-explorer.js', 'map-tools.js', 'map.js', 'source-workbench.js', 'large-catalogues/rows.js', 'large-catalogues/world-map.js']);
const own = site.unread.filter(({file, source}) => !(known.has(file) && !/['"`][^'"`]*\p{L}{3}/u.test(source.replace(/\$\{[^}]*\}/g, '')) || file === 'large-catalogues/rows.js' && /^\{en: \(km/.test(source)));
assert.deepEqual(own, [], 'texts that a module chooses by itself; use say() or words() of i18n.js');
const worded = table => sorted(table).filter(key => !key.startsWith('country.'));   // a country without a message has its name in the data
assert.deepEqual(worded(messages.es), worded(messages.en));
for (const code of codes) {
  const {messages: byKey, texts: byText, values} = packs[code];
  for (const key of sorted(messages.en)) if (!(key in byKey)) missing.push(`${code} message ${key}: ${messages.en[key]}`);
  for (const [en, {where}] of site.texts) if (!(en in byText)) missing.push(`${code} text of ${where[0]}: ${en}`);
  for (const word of sorted(spanishValues)) if (!(word in values)) missing.push(`${code} word of a provider: ${word}`);
  const idle = [...sorted(byKey).filter(key => !(key in messages.en)), ...sorted(byText).filter(en => !site.texts.has(en)), ...sorted(values).filter(word => !(word in spanishValues))];
  for (const [en, text] of [...Object.keys(messages.en).map(key => [messages.en[key], byKey[key]]), ...Object.entries(byText)]) if (typeof text === 'string') {
    assert.equal(marks(text, /\{\w+\}/g), marks(en, /\{\w+\}/g), en + ' => ' + text);
    assert.equal(marks(text, /<[^>]+>/g), marks(en, /<[^>]+>/g), en + ' => ' + text);
    assert.equal(marks(text, /[→↗↓←↑≥≤]/g), marks(en, /[→↗↓←↑≥≤]/g), en + ' => ' + text);
    if (typing[code]) assert.ok(typing[code](text), 'typography: ' + text);
  }
  assert.deepEqual(missing, []); assert.deepEqual(idle, [], 'texts that nothing shows any more');
  pass(`${code}: ${sorted(byKey).length} messages, ${sorted(byText).length} texts of the modules and the data, and ${sorted(values).length} words of the providers`);
}

/* Names of the countries and of their subdivisions. */
(async () => {
  const {countries, states} = JSON.parse(zlib.gunzipSync(read('large-catalogues/data/regions.json.gz'))), index = JSON.parse(read('data/country-index.json')).regions, units = JSON.parse(read('data/admin1-index.json')).regions;
  for (const code of codes) {
    const names = JSON.parse(read(packs[code].placesFile.split('?')[0])), without = [...countries, ...states, ...units, ...index].map(({id}) => id).filter(id => !names[id] && !['outside', 'boundary', 'invalid'].includes(id));
    assert.deepEqual(without, []);
    let asked = 0, broken = true;
    global.fetch = async address => { asked++; assert.equal(address, packs[code].placesFile); return broken ? {ok: false, status: 503} : {ok: true, json: async () => names}; };
    I.apply(code);
    assert.equal(await I.readPlaces(), false); assert.equal(I.nameOf('MEX', 'Mexico', 'México'), 'Mexico'); assert.deepEqual(I.placesNamed(names.MEX), []);
    broken = false; const both = await Promise.all([I.readPlaces(), I.readPlaces()]);
    assert.deepEqual(both.sort(), [false, true]); assert.equal(asked, 2); assert.equal(await I.readPlaces(), false); assert.equal(asked, 2);
    assert.equal(I.nameOf('MEX', 'Mexico', 'México'), names.MEX); assert.equal(I.nameOf('ZZZ-1', 'Nowhere', 'Ningún lugar'), 'Nowhere');
    if (code === 'fr') {
      assert.deepEqual(['Japon', 'etats-unis', 'Nouvelle Zélande', 'Jap', 'Japan'].map(I.placesNamed), [['JPN'], ['USA'], ['NZL'], [], []]);
      const georgia = I.placesNamed('géorgie'); assert.equal(georgia.length, 2); assert.ok(georgia.includes('GEO') && georgia.some(id => id.startsWith('USA-')));
      assert.equal(I.literal('landslide'), packs.fr.values.landslide);
    }
    pass(`${code}: names of ${countries.length} countries and territories and of ${states.length} subdivisions, read once and only in this language; a failed reading leaves the English names`);
  }
  I.apply('es'); assert.equal(I.nameOf('MEX', 'Mexico', 'México'), 'México'); assert.equal(I.say('to', 'a'), 'a'); assert.equal(I.say('{n} rows', '{n} filas', {n: 3}), '3 filas');
  assert.equal(await I.readPlaces(), false); assert.equal(I.literal('landslide'), spanishValues.landslide);
  const table = {en: {one: 'to', list: ['to', 4]}, es: {one: 'a', list: ['a', 4]}};
  assert.equal(I.words(table), table.es); I.apply('en'); assert.equal(I.words(table), table.en);
  for (const code of codes) { I.apply(code); const words = I.words(table); assert.deepEqual(words, {one: packs[code].texts.to, list: [packs[code].texts.to, 4]}); assert.equal(I.words(table), words); assert.equal(I.say('not a text of the site', 'x'), 'not a text of the site'); }
  pass('a text without its version in a language is shown in English');
})().catch(error => { console.error(error); process.exit(1); });
