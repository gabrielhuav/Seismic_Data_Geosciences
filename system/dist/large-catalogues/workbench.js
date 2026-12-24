/* Loads the page of the large catalogues when its workspace opens. */
(function (global) {
  'use strict';
  const folder = new URL('.', document.currentScript.src);
  const ASSETS={
  "styles": [
    "large-catalogues/large-catalogues.css?v=bc66ae1b1832"
  ],
  "scripts": [
    "large-catalogues/view.js?v=b403a9284c0d"
  ],
  "manifest": "large-catalogues/data/manifest.json?v=bd9b84a3a67e"
};
  const url = path => new URL('../' + path, folder).href;
  let loaded = null;

  function add(tag, attributes) {
    return new Promise((resolve, reject) => {
      const node = Object.assign(document.createElement(tag), attributes);
      node.onload = resolve;
      node.onerror = () => { node.remove(); reject(new Error(node.src || node.href)); };
      document.head.append(node);
    });
  }
  /* The files of the catalogues, shared by all the parts of the site that show them. */
  let files = null;
  function open(options) {
    files ||= (async () => {
      const address = url(ASSETS.manifest), response = await fetch(address).catch(() => null);
      if (!response?.ok) throw new Error(address);
      const bytes = await response.arrayBuffer(), F = global.SeismicLargeFiles;
      return F.create({...options, manifest: JSON.parse(F.text(bytes)), folder, hash: F.hex(await crypto.subtle.digest('SHA-256', bytes))});
    })().catch(error => { files = null; throw error; });
    return files;
  }
  function load() {
    loaded ||= Promise.all([open(), ...ASSETS.styles.map(path => add('link', {rel: 'stylesheet', href: url(path)})),
      ...ASSETS.scripts.map(path => add('script', {async: false, src: url(path)}))]).catch(error => { loaded = null; throw error; });
    return loaded.then(([files]) => files);
  }

  /* The state is the query of the address, `workspace=large&catalogue=...`. One that arrives while the files load is the one that opens. */
  function mount(container, {query, getLanguage, onStateChange}) {
    let page = null;
    async function start() {
      const text = (en, es) => global.SeismicI18n?.say?.(en, es) ?? (getLanguage() === 'es' ? es : en), line = document.createElement('p');
      line.setAttribute('role', 'status');
      line.textContent = text('Loading the large catalogues…', 'Cargando los catálogos grandes…');
      container.replaceChildren(line);
      try {
        const files = await load();
        page = global.LargeCatalogueView.mount(container, {files, query, getLanguage, onStateChange});
      } catch (error) {
        const retry = document.createElement('button');
        line.setAttribute('role', 'alert');
        line.textContent = text('The large catalogues could not be loaded: ', 'No se pudieron cargar los catálogos grandes: ') + error.message;
        retry.type = 'button';
        retry.textContent = text('Retry', 'Reintentar');
        retry.addEventListener('click', start);
        container.replaceChildren(line, retry);
      }
    }
    start();
    return Object.freeze({
      setState(next) { query = next; page?.setState(next); },
      setLanguage() { page?.setLanguage(); },
      setVisible(visible) { page?.setVisible(visible); }
    });
  }
  global.SeismicLargeCatalogues = Object.freeze({mount, open});
})(window);
