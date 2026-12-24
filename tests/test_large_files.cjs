'use strict';
/* Downloads of the large catalogues: each file once, its SHA-256 before its use, and a way out after a stop, a lost connection or a file that is not the right one. */
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const folder = path.join(__dirname, '../system/dist/large-catalogues'), F = require(folder + '/files.js'), manifest = JSON.parse(fs.readFileSync(folder + '/data/manifest.json', 'utf8'));
const KEY = 'scsn-hs2011', entry = manifest.catalogues.find(item => item.key === KEY), pass = text => console.log('PASS ' + text);

/* A server over the files of the site. `rule(name)` can answer something else, and `asked` keeps the names in order. */
function server(rule = () => null) {
  const asked = [], stopped = [];
  const fetch = async (url, {signal} = {}) => {
    const name = decodeURIComponent(url.pathname.split('/data/')[1]); asked.push(name);
    const special = rule(name, asked.filter(item => item === name).length);
    if (special === 'offline') throw new TypeError('Failed to fetch');
    if (special === 'missing') return new Response('', {status: 503});
    const body = new Uint8Array(fs.readFileSync(folder + '/data/' + name)); if (special === 'changed') body[body.length >> 1] ^= 1;
    let at = 0;
    return new Response(new ReadableStream({async pull(control) {
      if (signal?.aborted) { stopped.push(name); return control.error(new DOMException('Stopped', 'AbortError')); }
      if (special === 'cut' && at > 0) return control.error(new TypeError('network error'));
      await new Promise(setImmediate); control.enqueue(body.slice(at, at += 262144)); if (at >= body.length) control.close();
    }}));
  };
  return {fetch, asked, stopped};
}
const make = (own, more = {}) => F.create({manifest, folder: 'https://example.org/large-catalogues/', fetch: own.fetch, ...more});
const codeOf = promise => promise.then(() => 'opened', error => typeof error.code === 'string' ? error.code : error.name);

(async () => {
  {
    const own = server(), steps = [], files = make(own, {hash: 'abc', onProgress: step => steps.push(step)}), [a, b] = await Promise.all([files.open(KEY), files.open(KEY)]);
    assert.equal(a, b); assert.equal(await files.open(KEY), a); assert.equal(a.events.length, entry.events); assert.equal(a.hashes.manifest, 'abc');
    assert.deepEqual([...own.asked].sort(), [...['columns', 'ids', 'more'].map(name => entry.files[name].path), manifest.regions.path].sort());
    const loaded = steps.filter(step => step.phase === 'download').map(step => step.loaded), total = ['columns', 'ids', 'more'].reduce((sum, name) => sum + entry.files[name].bytes, 0);
    assert.ok(loaded.every((value, k) => !k || value >= loaded[k - 1])); assert.deepEqual([loaded[0], loaded.at(-1), steps.at(-1).phase, steps[0].total], [0, total, 'parse', total]);
    pass('each file is asked for once, its progress ends with its size, and several parts of the page share it');
  }
  for (const [problem, code] of [['changed', 'changed'], ['offline', 'offline'], ['cut', 'offline'], ['missing', 'http']]) {
    const own = server((name, time) => name === entry.files.more.path && time === 1 ? problem : null), files = make(own);
    assert.equal(await codeOf(files.open(KEY)), code, problem); assert.equal((await files.open(KEY)).events.length, entry.events);
    assert.equal(own.asked.filter(name => name === entry.files.columns.path).length, 1, 'what was right is not downloaded again');
  }
  pass('a changed file, a lost connection and an error of the server are told apart, and the next attempt works');
  {
    const own = server(), files = make(own), first = new AbortController(), second = new AbortController(), a = codeOf(files.open(KEY, {signal: first.signal})), b = files.open(KEY, {signal: second.signal});
    first.abort(); assert.equal(await a, 'AbortError'); assert.equal((await b).events.length, entry.events); assert.deepEqual(own.stopped, []);
    const other = server(), again = make(other), one = new AbortController(), two = new AbortController(), both = [codeOf(again.open(KEY, {signal: one.signal})), codeOf(again.open(KEY, {signal: two.signal}))];
    await new Promise(setImmediate); one.abort(); two.abort(); assert.deepEqual(await Promise.all(both), ['AbortError', 'AbortError']);
    for (let k = 0; k < 200 && !other.stopped.length; k++) await new Promise(setImmediate);
    assert.ok(other.stopped.length, 'the download stops when nobody waits for it');
    assert.equal(await codeOf(again.open(KEY, {signal: AbortSignal.abort()})), 'AbortError'); assert.equal((await again.open(KEY)).events.length, entry.events);
    pass('a download stops only when all that wait for it have stopped, and it can start again');
  }
  {
    /* Somebody stops a download and asks for the same catalogue at once, as when the page goes from one address to another. */
    const files = make(server()), first = new AbortController(), second = new AbortController(), a = codeOf(files.open(KEY, {signal: first.signal}));
    await new Promise(resolve => setTimeout(resolve, 20)); first.abort(); const b = files.open(KEY, {signal: second.signal});
    assert.equal(await a, 'AbortError'); assert.equal((await b).events.length, entry.events); assert.equal(await files.open(KEY), await b);
    /* The special page asks for the columns while the rest of the site downloads the whole catalogue: one download, and both hear of it. */
    const own = server(), shared = make(own), steps = [], whole = new AbortController(), stopped = codeOf(shared.open(KEY, {signal: whole.signal}));
    await new Promise(setImmediate); const columns = shared.columns(KEY, {signal: new AbortController().signal, progress: value => steps.push(value)}); whole.abort();
    assert.equal(await stopped, 'AbortError'); assert.equal((await columns).time.length, entry.events); assert.equal(own.asked.filter(name => name === entry.files.columns.path).length, 1); assert.equal(steps.at(-1), entry.files.columns.bytes);
    assert.equal((await shared.open(KEY)).time, (await columns).time, 'the numbers are in memory only once');
    pass('a catalogue can be asked for in the moment in which its download stops, and two parts of the page share its columns');
  }
  {
    const files = make(server()), regions = await files.regions(), japan = await files.states('JPN');
    assert.equal((await files.world()).length, regions.countries.length); assert.equal(japan.features.length, regions.states.filter(state => state.country === 'JPN').length);
    assert.deepEqual((await files.states('nowhere')).features, []);
    pass('outlines of the world and of the states of a country');
  }
  {
    const own = server(), files = make(own), first = await files.open(KEY), before = own.asked.length, opening = files.open(KEY); files.forget(KEY); assert.equal(await opening, first);
    files.forget(KEY); const next = files.open(KEY); files.forget(KEY); assert.equal(await files.open(KEY), await next, 'what is being opened stays'); assert.notEqual(await next, first); assert.equal((await next).events.length, entry.events);
    assert.equal(own.asked.length - before, 3, 'its three files are asked for again, and the regions are not');
    pass('a catalogue leaves the memory and opens again');
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
