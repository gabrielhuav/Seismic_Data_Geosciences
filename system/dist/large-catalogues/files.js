/* The files of the large catalogues. Each one is asked for once, and its SHA-256 is checked before it is decoded; after a failure or a stop it can be asked for again. */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./store.js'), require('./rows.js'));
  else root.SeismicLargeFiles = factory(root.LargeCatalogueStore, root.SeismicLargeRows);
})(typeof globalThis === 'object' ? globalThis : this, function (S, R) {
  'use strict';
  /* The pages say a failure in their own words: `offline` when the connection is lost, `changed` when a file is not the one of the manifest, or else the answer of the server. */
  function failure(code, message) { return Object.assign(new Error(message), {code}); }
  const hex = buffer => Array.from(new Uint8Array(buffer), byte => byte.toString(16).padStart(2, '0')).join('');
  const text = bytes => new TextDecoder().decode(bytes);

  /* `folder` is the address of large-catalogues/. `onProgress` receives the same events as in the loader of the other catalogues. */
  function create({manifest, folder, hash = null, onProgress = () => {}, fetch = globalThis.fetch.bind(globalThis), crypto = globalThis.crypto, pause = () => new Promise(resolve => setTimeout(resolve))}) {
    const kept = new Map(), entryOf = key => manifest.catalogues.find(entry => entry.key === key);
    function once(name, make) {
      if (!kept.has(name)) {
        const made = make().catch(error => { if (kept.get(name) === made) kept.delete(name); throw error; });
        kept.set(name, made);
      }
      return kept.get(name);
    }
    /* What several parts of the page can ask for at the same time is downloaded once. It stops when all of them have stopped, and can be asked for again at that very moment. */
    const jobs = new Map(), stopped = () => new DOMException('Stopped', 'AbortError');
    function share(name, make, {signal, progress} = {}) {
      if (signal?.aborted) return Promise.reject(stopped());
      let job = jobs.get(name);
      if (!job) {
        const control = new AbortController(), heard = [], end = () => { if (jobs.get(name) === job) jobs.delete(name); };
        job = {control, heard, count: 0, result: once(name, () => make({signal: control.signal, progress: value => heard.forEach(tell => tell(value))}))};
        jobs.set(name, job);
        job.result.then(end, end);
      }
      job.count++;
      if (progress) job.heard.push(progress);
      if (!signal) return job.result;
      return new Promise((resolve, reject) => {
        const stop = () => { if (!--job.count) { jobs.delete(name); kept.delete(name); job.control.abort(); } reject(stopped()); };
        signal.addEventListener('abort', stop, {once: true});
        job.result.then(resolve, reject).finally(() => signal.removeEventListener('abort', stop));
      });
    }
    const unpack = async packed => new Uint8Array(await new Response(packed.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());

    async function download(address, {signal, progress} = {}) {
      const online = promise => promise.catch(error => { throw error.name === 'AbortError' ? error : failure('offline', address + ': no connection'); });
      const response = await online(fetch(new URL(address, folder), {signal})), chunks = [];
      if (!response.ok) throw failure('http', 'HTTP ' + response.status);
      const reader = response.body.getReader();
      for (let done = 0, chunk; !(chunk = await online(reader.read())).done;) { chunks.push(chunk.value); progress?.(done += chunk.value.length); }
      return new Blob(chunks);
    }
    /* The unpacked bytes of a file of the manifest. */
    async function bytes(file, options) {
      const packed = await download('data/' + file.path + '?v=' + file.sha256.slice(0, 12), options);
      if (hex(await crypto.subtle.digest('SHA-256', await packed.arrayBuffer())) !== file.sha256) throw failure('changed', file.path + ': SHA-256 differs from the manifest');
      return unpack(packed);
    }
    const json = async (file, options) => JSON.parse(text(await bytes(file, options)));

    const regions = () => once('regions', () => json(manifest.regions));
    const world = () => once('world', async () => (await json(manifest.world)).countries);
    /* The outlines of the states of one country. */
    const states = id => once('states ' + id, async () => {
      const country = (await regions()).countries.find(item => item.id === id);
      return country ? json(country.states) : {type: 'FeatureCollection', features: []};
    });
    const columns = (key, options) => share(key + ' columns', async own => S.decode(await bytes(entryOf(key).files.columns, own), entryOf(key)), options);
    const identifiers = (key, options) => share(key + ' ids', async own => R.identifiers(await bytes(entryOf(key).files.ids, own), entryOf(key).events), options);

    /* A catalogue with everything that the site shows of it, as `rows.js` describes. */
    const open = (key, options) => share(key, async ({signal}) => {
      const entry = entryOf(key), names = ['columns', 'ids', 'more', 'places'].filter(name => entry.files[name]), total = names.reduce((sum, name) => sum + entry.files[name].bytes, 0), done = {}, url = R.definition(entry, manifest).events_url;
      /* After a failure the other files still arrive, for the next attempt, but in silence. */
      let failed = false;
      const say = (phase, loaded) => failed || onProgress({url, phase, encoding: 'gzip', loaded, total}), options = name => ({signal, progress(value) { done[name] = value; say('download', Object.values(done).reduce((a, b) => a + b, 0)); }});
      say('download', 0);
      const [data, ids, more, places, names_of_regions] = await Promise.all([columns(key, options('columns')), identifiers(key, options('ids')), bytes(entry.files.more, options('more')), entry.files.places ? bytes(entry.files.places, options('places')) : null, regions()]).catch(error => { failed = true; throw error; });
      say('parse', total);
      await pause();
      return R.open(entry, manifest, {data, ids, more, places}, names_of_regions, {manifest: hash});
    }, options);
    /* Lets a catalogue go from the memory. It can be opened again at any moment, and the browser keeps its files for that. */
    const forget = key => { for (const name of [key, key + ' columns', key + ' ids']) if (!jobs.has(name)) kept.delete(name); };
    return Object.freeze({manifest, catalogues: manifest.catalogues.map(entry => R.definition(entry, manifest)), download, unpack, bytes, json, once, regions, world, states, columns, identifiers, open, forget});
  }
  return Object.freeze({create, failure, hex, text});
});
