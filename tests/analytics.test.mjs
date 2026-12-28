import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import fs from 'node:fs';
const code = fs.readFileSync(new URL('../site/js/analytics.js', import.meta.url), 'utf8');
function environment(hostname) {
  const scripts = [], listeners = {};
  const sandbox = { URL, URLSearchParams, Set, Date, location: { hostname, origin: `https://${hostname}`, pathname: '/blog/test', search: '?utm_source=google&email=private' },
    document: { referrer: 'https://referrer.example/?email=private#x', head: { append: script => scripts.push(script) },
      createElement: () => ({}), addEventListener: (name, handler) => { listeners[name] = handler; } } };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  return { sandbox, scripts, listeners };
}
test('preview does not load or send production measurement', () => {
  const e = environment('preview--piste-ai.netlify.app');
  vm.runInContext(code, e.sandbox);
  assert.equal(e.scripts.length, 0);
  assert.equal(e.sandbox.gtag, undefined);
});
test('production initializes once, strips private parameters and counts one click', () => {
  const e = environment('www.piste-ai.com');
  vm.runInContext(code, e.sandbox); vm.runInContext(code, e.sandbox);
  assert.equal(e.scripts.length, 2);
  assert.equal(e.sandbox.dataLayer.filter(x => x[0] === 'config').length, 1);
  assert.equal(e.sandbox.dataLayer[1][2].page_location, 'https://www.piste-ai.com/blog/test?utm_source=google');
  e.listeners.click({ target: { closest: () => ({ href: 'https://lin.ee/Pul5f6V' }) } });
  assert.equal(e.sandbox.dataLayer.filter(x => x[1] === 'line_click').length, 1);
  e.sandbox.pisteTrack('generate_lead', { email: 'private@example.com', method: 'contact_form' });
  assert.equal(JSON.stringify(e.sandbox.dataLayer).includes('private'), false);
  assert.equal(e.sandbox.dataLayer.filter(x => x[1] === 'generate_lead').length, 1);
});
test('blog CTA clicks to the support page are counted with their position only', () => {
  const e = environment('www.piste-ai.com');
  vm.runInContext(code, e.sandbox);
  const anchor = (href, position) => ({ href, getAttribute: name => (name === 'data-cta' ? position : null) });
  e.listeners.click({ target: { closest: () => anchor('https://www.piste-ai.com/claude-code-support', 'mid') } });
  e.listeners.click({ target: { closest: () => anchor('https://www.piste-ai.com/claude-code-support', 'evil?email=x') } });
  e.listeners.click({ target: { closest: () => anchor('https://www.piste-ai.com/#contact', 'end') } });
  const hits = e.sandbox.dataLayer.filter(x => x[1] === 'support_page_click');
  assert.equal(hits.length, 2);
  assert.equal(hits[0][2].cta_position, 'mid');
  assert.equal(hits[1][2].cta_position, undefined);
});
test('blog CTA clicks to the training page are counted separately', () => {
  const e = environment('www.piste-ai.com');
  vm.runInContext(code, e.sandbox);
  const anchor = (href, position) => ({ href, getAttribute: name => (name === 'data-cta' ? position : null) });
  e.listeners.click({ target: { closest: () => anchor('https://www.piste-ai.com/training', 'end') } });
  e.listeners.click({ target: { closest: () => anchor('https://www.piste-ai.com/claude-code-support', 'end') } });
  const hits = e.sandbox.dataLayer.filter(x => x[1] === 'training_page_click');
  assert.equal(hits.length, 1);
  assert.equal(hits[0][2].cta_position, 'end');
  assert.equal(e.sandbox.dataLayer.filter(x => x[1] === 'support_page_click').length, 1);
});
test('clicks to the contact section and LINE are counted with their position only', () => {
  const e = environment('www.piste-ai.com');
  vm.runInContext(code, e.sandbox);
  const anchor = (href, position) => ({ href, getAttribute: name => (name === 'data-cta' ? position : null) });
  e.listeners.click({ target: { closest: () => anchor('https://www.piste-ai.com/#contact', 'mid') } });
  e.listeners.click({ target: { closest: () => anchor('https://www.piste-ai.com/#plans', 'mid') } });
  e.listeners.click({ target: { closest: () => anchor('https://lin.ee/Pul5f6V', 'mid') } });
  const contact = e.sandbox.dataLayer.filter(x => x[1] === 'contact_click');
  assert.equal(contact.length, 1);
  assert.equal(contact[0][2].cta_position, 'mid');
  assert.equal(e.sandbox.dataLayer.filter(x => x[1] === 'line_click')[0][2].cta_position, 'mid');
});
test('price and LINE sections count once, only after staying in view for a second', () => {
  const e = environment('www.piste-ai.com');
  const observers = [], timers = new Map();
  let id = 0;
  e.sandbox.location.pathname = '/';
  e.sandbox.setTimeout = fn => { timers.set(++id, fn); return id; };
  e.sandbox.clearTimeout = key => timers.delete(key);
  e.sandbox.document.readyState = 'complete';
  e.sandbox.document.querySelector = selector => ({ selector });
  e.sandbox.IntersectionObserver = class {
    constructor(callback) { this.callback = callback; observers.push(this); }
    observe(target) { this.target = target; }
    disconnect() { this.done = true; }
  };
  vm.runInContext(code, e.sandbox);
  assert.deepEqual(observers.map(o => o.target.selector), ['#spot', '#plans', '#line-cta', '#contact']);
  const plans = observers[1], line = observers[2];
  const run = () => { for (const [key, fn] of [...timers]) { timers.delete(key); fn(); } };
  line.callback([{ isIntersecting: true }]); line.callback([{ isIntersecting: false }]); run();
  assert.equal(e.sandbox.dataLayer.filter(x => x[1] === 'line_view').length, 0);
  plans.callback([{ isIntersecting: true }]); run();
  assert.equal(e.sandbox.dataLayer.filter(x => x[1] === 'plans_view').length, 1);
  assert.equal(plans.done, true);
});
