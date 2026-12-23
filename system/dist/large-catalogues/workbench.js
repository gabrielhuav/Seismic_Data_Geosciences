/* Loads the page of the large catalogues when its workspace opens. */
(function (global) {
  'use strict';
  const folder = new URL('.', document.currentScript.src);
  const ASSETS={
  "styles": [
    "large-catalogues/large-catalogues.css?v=81b81cf1af7f"
  ],
  "scripts": [
    "large-catalogues/store.js?v=dba16f983937",
    "large-catalogues/view.js?v=fbfb0368c79e"
  ],
  "manifest": "large-catalogues/data/manifest.json?v=069dd87c0491"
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
  async function readManifest() {
    const address = url(ASSETS.manifest), response = await fetch(address).catch(() => null);
    if (!response?.ok) throw new Error(address);
    return response.json();
  }
  function load() {
    loaded ||= Promise.all([readManifest(), ...ASSETS.styles.map(path => add('link', {rel: 'stylesheet', href: url(path)})),
      ...ASSETS.scripts.map(path => add('script', {async: false, src: url(path)}))]).catch(error => { loaded = null; throw error; });
    return loaded.then(([manifest]) => manifest);
  }

  /* The state is the query of the address, `workspace=large&catalogue=...`. One that arrives while the files load is the one that opens. */
  function mount(container, {query, getLanguage, onStateChange}) {
    let page = null;
    async function start() {
      const text = (en, es) => getLanguage() === 'en' ? en : es, line = document.createElement('p');
      line.setAttribute('role', 'status');
      line.textContent = text('Loading the large catalogues…', 'Cargando los catálogos grandes…');
      container.replaceChildren(line);
      try {
        const manifest = await load();
        page = global.LargeCatalogueView.mount(container, {manifest, folder, query, getLanguage, onStateChange});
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
  global.SeismicLargeCatalogues = Object.freeze({mount});
})(window);
