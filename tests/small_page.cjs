'use strict';
/* A small stand-in for the document: it reads the markup that a panel writes, so that a test can use the controls. It has no layout and no styles. */
const plain = text => text.replace(/&(amp|lt|gt|quot|#39);/g, (_, name) => ({amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'"})[name]);

class Element {
  constructor(tag, page) { Object.assign(this, {tag, page, own: {}, childNodes: [], parentElement: null, listeners: {}, text: ''}); }
  get ownerDocument() { return this.page; }
  get attributes() { return Object.entries(this.own).map(([name, value]) => ({name, value})); }
  get dataset() { return Object.fromEntries(this.attributes.filter(({name}) => name.startsWith('data-')).map(({name, value}) => [name.slice(5).replace(/-(\w)/g, (_, letter) => letter.toUpperCase()), value])); }
  hasAttribute(name) { return name in this.own; }
  setAttribute(name, value) { this.own[name] = String(value); }
  get classList() {
    const turn = (name, on) => { const names = new Set((this.own.class || '').split(' ').filter(Boolean)); if (on) names.add(name); else names.delete(name); this.own.class = [...names].join(' '); };
    return {add: name => turn(name, true), remove: name => turn(name, false), toggle: turn};
  }
  get textContent() { return this.text + this.childNodes.map(node => node.textContent).join(''); }
  set textContent(text) { this.childNodes = []; this.text = String(text); }
  append(node) { if (node.parentElement) node.parentElement.childNodes = node.parentElement.childNodes.filter(other => other !== node); node.parentElement = this; this.childNodes.push(node); }
  set innerHTML(markup) {
    this.textContent = ''; delete this.written;
    let at = this;
    for (const [, close, tag, own, whole, text] of markup.matchAll(/<(\/?)([a-zA-Z]\w*)((?:\s+[^\s=>/]+(?:="[^"]*")?)*)\s*(\/?)>|([^<]+)/g)) {
      if (close) { at = at.parentElement; continue; }
      const node = new Element((tag || '').toLowerCase(), this.page);
      at.append(node);
      if (text) { node.text = plain(text); continue; }
      for (const [, name, value] of own.matchAll(/([^\s=]+)(?:="([^"]*)")?/g)) node.own[name] = plain(value || '');
      if (!whole && node.tag !== 'input') at = node;
    }
  }
  get all() { return this.childNodes.flatMap(node => [node, ...node.all]); }
  matches(selector) {
    const steps = selector.trim().split(/\s+/), last = steps.pop();
    const fits = last.match(/^[a-z][\w-]*|#[\w-]+|\.[\w-]+|\[[^\]]+\]/g).every(part => {
      if (part[0] === '#') return this.own.id === part.slice(1);
      if (part[0] === '.') return (this.own.class || '').split(' ').includes(part.slice(1));
      if (part[0] !== '[') return this.tag === part;
      const [, name, value] = part.match(/^\[([\w-]+)(?:="([^"]*)")?\]$/);
      return name in this.own && (value === undefined || this.own[name] === value);
    });
    return fits && (!steps.length || Boolean(this.parentElement?.closest(steps.join(' '))));
  }
  closest(selector) { return this.matches(selector) ? this : this.parentElement?.closest(selector) || null; }
  querySelectorAll(selector) { return this.all.filter(node => node.tag && node.matches(selector)); }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  contains(node) { return node === this || this.all.includes(node); }
  get options() { return this.querySelectorAll('option'); }
  get value() {
    if (this.tag !== 'select') return this.written ?? this.own.value ?? '';
    const values = this.options.map(option => option.own.value ?? option.textContent);
    return values.includes(this.written) ? this.written : this.options.find(option => option.hasAttribute('selected'))?.own.value ?? values[0] ?? '';
  }
  set value(value) { this.written = String(value); }
  get offsetParent() { return this.closest('[hidden]') ? null : this.parentElement; }
  focus() { this.page.activeElement = this; }
  addEventListener(type, listener) { (this.listeners[type] ??= []).push(listener); }
  removeEventListener(type, listener) { this.listeners[type] = (this.listeners[type] || []).filter(other => other !== listener); }
  /* As in the page, an event goes up from the control. A button that cannot be used does nothing. */
  dispatch(type) {
    if (type === 'click' && (this.disabled || !this.offsetParent)) throw Error('This button cannot be pressed: ' + this.textContent);
    const event = {type, target: this, preventDefault() {}}, answers = [];
    for (let node = this; node; node = node.parentElement) for (const listener of [...node.listeners[type] || []]) answers.push(listener(event));
    return Promise.all(answers);
  }
}
for (const name of ['hidden', 'disabled', 'open']) Object.defineProperty(Element.prototype, name, {get() { return name in this.own; }, set(on) { if (on) this.own[name] = ''; else delete this.own[name]; }});
for (const name of ['id', 'type']) Object.defineProperty(Element.prototype, name, {get() { return this.own[name] || (name === 'type' && this.tag === 'button' ? 'submit' : ''); }});

/* An empty page with one container for the panel. */
exports.container = () => { const page = {activeElement: null}, body = new Element('body', page), box = new Element('div', page); body.append(box); return box; };
/* Lets the promises that are ready go on. */
exports.settle = () => new Promise(resolve => setTimeout(resolve, 0));
