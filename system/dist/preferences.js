/* Numbers in Spanish are written as in Mexico, 4,613,668 and 7.2. The language "es" alone would give those of Spain, 4.613.668 and 7,2. Those in French
   have a space between the thousands, 4 613 668, and the point of the source data before the decimals, because the page shows both side by side. */
(function () {
  'use strict';
  const local = locale => locale === 'es' ? 'es-MX' : locale, pointed = (locale, text) => locale === 'fr' ? text.replace(',', '.') : text;
  const written = Number.prototype.toLocaleString;
  Number.prototype.toLocaleString = function (locale, options) {return pointed(locale, written.call(this, local(locale), options));};
  const format = (Format, locale, options) => {const own = new Format(local(locale), options);return locale === 'fr' ? {format: value => pointed(locale, own.format(value))} : own;};
  Intl.NumberFormat = new Proxy(Intl.NumberFormat, {construct: (Format, [locale, options]) => format(Format, locale, options),
    apply: (Format, own, [locale, options]) => format(Format, locale, options)});
})();
(function (root) {
  'use strict';
  const key = 'seismic-observatory:appearance:v1';
  const themes = ['green', 'blue', 'maroon'], modes = ['system', 'light', 'dark'];
  const defaults = {theme: 'blue', mode: 'light'}, listeners = new Set();
  function parse(raw) {
    try {const data = JSON.parse(raw);return {theme: themes.includes(data?.theme) ? data.theme : defaults.theme,
      mode: modes.includes(data?.mode) ? data.mode : defaults.mode};} catch (_) {return {...defaults};}
  }
  let settings;
  try {settings = parse(root.localStorage.getItem(key));} catch (_) {settings = {...defaults};}
  let media;
  try {media = root.matchMedia?.('(prefers-color-scheme: dark)');} catch (_) {media = null;}
  const effectiveMode = () => settings.mode === 'system' ? media?.matches ? 'dark' : 'light' : settings.mode;
  function get() {return {...settings, effectiveMode: effectiveMode()};}
  function apply(notify = true) {
    root.document.documentElement.setAttribute('data-theme', settings.theme);
    root.document.documentElement.setAttribute('data-mode', effectiveMode());
    if (notify) for (const listener of listeners) listener(get());
  }
  // `chosen` is what the reader chose, and the only thing that is kept. A figure of the article shows its own appearance: `show` does not keep it.
  let chosen = settings;
  const merged = (from, next) => ({theme: themes.includes(next.theme) ? next.theme : from.theme, mode: modes.includes(next.mode) ? next.mode : from.mode});
  // Only presentation parameters on large-catalogue links can override the reader's choices.
  // Two earlier article links predate those parameters. Match their complete state in any key order.
  function linkedAppearance(url) {
    const params = url?.searchParams;
    if (!params || params.get('workspace') !== 'large') return null;
    const theme = params.get('theme'), mode = params.get('mode');
    if (theme !== null || mode !== null) {
      const overrides = {};
      if (themes.includes(theme)) overrides.theme = theme;
      if (modes.includes(mode)) overrides.mode = mode;
      return Object.keys(overrides).length ? overrides : null;
    }
    if (!url.pathname.endsWith('/index.html') || params.get('lang') !== 'en') return null;
    const count = Array.from(params).length;
    const ridgecrest = {catalogue: 'scsn-gc2025', from: '2019-07-04', to: '2019-12-31',
      mmin: '1.5', unknown: '0', area: '35.3,-118.1,36.3,-117.1'};
    if (count === 2 || (count === 8 && Object.keys(ridgecrest).every(key => params.get(key) === ridgecrest[key]))) {
      return {theme: 'blue', mode: 'light'};
    }
    return null;
  }
  function show(next) {settings = merged(settings, next);apply();}
  function set(next) {
    chosen = merged(chosen, next);
    try {root.localStorage.setItem(key, JSON.stringify(chosen));} catch (_) { /* Preferences still work without storage. */ }
    show(next);
  }
  const systemChanged = () => {if (settings.mode === 'system') apply();};
  if (media?.addEventListener) media.addEventListener('change', systemChanged);
  else if (media?.addListener) media.addListener(systemChanged);
  root.addEventListener?.('storage', event => {if (event.key === key) {settings = chosen = parse(event.newValue);apply();}});
  if (root.location?.href) settings = merged(chosen, linkedAppearance(new URL(root.location.href)) || {});
  apply(false); // This local script runs in <head>, before the style sheet and first paint.
  root.SeismicPreferences = {key, themes, modes, get, set, show, linkedAppearance,
    subscribe(listener) {listeners.add(listener);return () => listeners.delete(listener);}};
})(window);
