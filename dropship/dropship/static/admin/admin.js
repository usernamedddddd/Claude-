'use strict';
const $ = (s, el = document) => el.querySelector(s);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const money = c => c == null ? 'n/a' : `${c < 0 ? '−' : ''}$${(Math.abs(c) / 100).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const pct = x => x == null ? 'n/a' : `${(x * 100).toFixed(1)}%`;
const when = t => t ? new Date(t * 1000).toLocaleString() : '';
const status = s => `<span class="status ${esc(s)}">${esc(String(s).replaceAll('_', ' '))}</span>`;
let ME = null;

async function api(method, path, body) {
  const r = await fetch(path, {
    method, headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'dropship' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (r.status === 401) { showLogin(); throw new Error('Sign in again'); }
  const ct = r.headers.get('content-type') || '';
  const data = ct.includes('json') ? await r.json() : await r.text();
  if (!r.ok) throw new Error(typeof data.detail === 'string' ? data.detail : (data.detail?.[0]?.msg || `Request failed (${r.status})`));
  return data;
}
const get = p => api('GET', p);
const post = (p, b = {}) => api('POST', p, b);

function toast(msg) { const t = $('#toast'); t.textContent = msg; t.classList.add('show'); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 3500); }

// Runs an action from a button, disabling it meanwhile and reporting the outcome.
async function act(btn, fn, done) {
  btn.disabled = true;
  try { const r = await fn(); if (done) toast(typeof done === 'function' ? done(r) : done); await route(); return r; }
  catch (e) { toast(e.message); }
  finally { btn.disabled = false; }
}
const can = role => ME && { viewer: 0, operator: 1, owner: 2 }[ME.role] >= { viewer: 0, operator: 1, owner: 2 }[role];

function table(rows, cols, opts = {}) {
  if (!rows.length) return `<div class="empty">${opts.empty || 'Nothing here yet.'}</div>`;
  const head = cols.map(c => `<th class="${c.num ? 'num' : ''}">${esc(c.label)}</th>`).join('');
  const body = rows.map((r, i) => `<tr ${opts.click ? `class="click" data-i="${i}" tabindex="0"` : ''}>${cols.map(c =>
    `<td class="${c.num ? 'num' : ''}">${c.html ? c.html(r) : esc(r[c.key])}</td>`).join('')}</tr>`).join('');
  return `<div class="scroll"><table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}
function bindRows(el, rows, fn) {
  el.querySelectorAll('tr.click').forEach(tr => {
    const go = () => fn(rows[+tr.dataset.i]);
    tr.onclick = e => { if (!e.target.closest('button,a,input,select')) go(); };
    tr.onkeydown = e => { if (e.key === 'Enter') go(); };
  });
}

function chart(series) {
  if (!series.length) return '';
  const W = 900, H = 200, P = 24, n = series.length, bw = (W - P * 2) / n;
  const vals = series.flatMap(d => [d.revenue_cents, d.net_cents]);
  const max = Math.max(1, ...vals), min = Math.min(0, ...vals), y = v => H - P - (v - min) / (max - min) * (H - P * 2);
  const bars = series.map((d, i) => `<rect class="rev" x="${P + i * bw + 1}" y="${y(d.revenue_cents)}" width="${Math.max(1, bw - 2)}" height="${Math.max(0, y(0) - y(d.revenue_cents))}"><title>${d.day}: revenue ${money(d.revenue_cents)}, net ${money(d.net_cents)}</title></rect>`).join('');
  const line = series.map((d, i) => `${i ? 'L' : 'M'}${P + i * bw + bw / 2},${y(d.net_cents)}`).join('');
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Daily revenue and net profit">
    <line class="zero" x1="${P}" x2="${W - P}" y1="${y(0)}" y2="${y(0)}"/>${bars}<path class="net" d="${line}"/>
    <text x="${P}" y="${H - 6}">${series[0].day}</text><text x="${W - P}" y="${H - 6}" text-anchor="end">${series[n - 1].day}</text></svg>
    <div class="legend"><span><i style="background:color-mix(in srgb,var(--ink) 22%,transparent)"></i>Revenue</span><span><i style="background:var(--gain)"></i>Net after costs and ads</span></div>`;
}

// ---------- views ----------
const V = {};

V.overview = async el => {
  const o = await get('/api/overview');
  const f = o.finance;
  const sentence = f.orders
    ? `In the last 30 days you took <strong>${money(f.revenue_cents)}</strong> from ${f.orders} orders and kept <strong class="${f.net_profit_cents < 0 ? 'loss' : 'gain'}">${money(f.net_profit_cents)}</strong> after costs and ads.`
    : `No paid orders in the last 30 days. Import products, publish a store, then run the agents.`;
  el.innerHTML = `
    ${o.payment_mode === 'test' ? '<div class="banner">Test payments are on: checkouts are marked paid without charging anyone.</div>' : ''}
    ${o.payment_mode === 'none' ? '<div class="banner">Checkout is off until you add a Stripe key in Settings.</div>' : ''}
    <p class="lede">${sentence}</p>
    <dl class="facts">
      <div><dt>Gross profit</dt><dd>${money(f.gross_profit_cents)}</dd></div>
      <div><dt>Ad spend</dt><dd>${money(f.ad_spend_cents)}</dd></div>
      <div><dt>Average order</dt><dd>${money(f.aov_cents)}</dd></div>
      <div><dt>Acquisition cost</dt><dd>${money(f.cac_cents)}</dd></div>
      <div><dt>Conversion</dt><dd>${pct(f.conversion_rate)}</dd></div>
      <div><dt>Refund rate</dt><dd>${pct(f.refund_rate)}</dd></div>
    </dl>
    <h2>Daily revenue and net</h2><div class="panel">${chart(o.series)}</div>
    <div class="cols">
      <div><h2>Needs attention</h2>${table(o.problems, [
        { label: 'Order', html: r => esc(r.order || '—') }, { label: 'Problem', key: 'problem' }, { label: 'Status', html: r => status(r.status) }],
        { empty: 'No stuck or failed orders.' })}</div>
      <div><h2>Orders by status</h2>${table(o.orders_by_status, [{ label: 'Status', html: r => status(r.status) }, { label: 'Orders', key: 'n', num: true }], { empty: 'No orders yet.' })}</div>
    </div>
    <h2>CEO briefing</h2>
    <div class="panel">
      ${o.ceo ? `<p class="muted">Last run ${when(o.ceo.finished_at)}</p><pre>${esc(JSON.parse(o.ceo.detail || '{}').briefing || o.ceo.summary)}</pre>` : '<p>The agents have not run yet.</p>'}
      ${can('operator') ? '<button class="primary" id="ceo">Run all agents now</button>' : ''}
    </div>`;
  $('#ceo', el)?.addEventListener('click', e => act(e.target, () => post('/api/agents/ceo/run'), r => r.summary));
};

V.agents = async el => {
  const list = await get('/api/agents');
  const names = { ceo: 'CEO (runs all agents)', market_research: 'Market research', product_hunter: 'Product hunter', supplier: 'Supplier',
    store_builder: 'Store builder', pricing: 'Pricing', order_management: 'Order management', customer_service: 'Customer service',
    marketing: 'Marketing', financial: 'Financial', optimization: 'Optimization' };
  el.innerHTML = `<h1>Agents</h1><p class="muted">Agents read data, draft content and ask for approval. They never spend money, publish listings or launch ads on their own. Schedule <code>dropship agents</code> with cron to run them daily.</p>
    ${table(list, [
      { label: 'Agent', html: a => esc(names[a.name] || a.name) },
      { label: 'Last result', html: a => a.last ? `${status(a.last.status)} ${esc(a.last.summary || '')}<br><span class="muted">${when(a.last.finished_at)}</span>` : '<span class="muted">Never run</span>' },
      { label: '', html: a => `<div class="actions">${can('operator') ? `<button data-run="${a.name}">Run</button>` : ''}
          ${a.name !== 'ceo' && can('owner') ? `<button data-toggle="${a.name}">${a.enabled ? 'Turn off' : 'Turn on'}</button>` : ''}
          ${a.last ? `<button data-log="${a.name}">Details</button>` : ''}</div>` }])}`;
  el.querySelectorAll('[data-run]').forEach(b => b.onclick = () => act(b, () => post(`/api/agents/${b.dataset.run}/run`), r => r.summary));
  el.querySelectorAll('[data-toggle]').forEach(b => b.onclick = () => act(b, () => post(`/api/agents/${b.dataset.toggle}/toggle`), r => r.enabled ? 'Turned on' : 'Turned off'));
  el.querySelectorAll('[data-log]').forEach(b => b.onclick = async () => {
    const [run] = await get(`/api/agents/runs?agent=${b.dataset.log}`);
    drawer(`<h2>${esc(names[run.agent] || run.agent)}</h2><p>${status(run.status)} ${when(run.finished_at)}</p><pre>${esc(JSON.stringify(run.detail, null, 2))}</pre>`);
  });
};

V.research = async el => {
  const [opps, niches, stores] = await Promise.all([get('/api/research/opportunities?limit=100'), get('/api/research/niches'), get('/api/stores')]);
  const storeSel = stores.map(s => `<option value="${s.id}">${esc(s.name)}</option>`).join('');
  el.innerHTML = `<h1>Product research</h1>
    <p class="muted">Scores (0–100) weigh margin after fees and ad cost, demand, competition, supplier reliability, shipping time, return risk and trend. Missing data scores neutral and is listed, never guessed.</p>
    ${can('operator') ? `<div class="cols"><div class="panel"><h3>Import a supplier feed (CSV)</h3>
      <form id="csv"><label>Supplier name <input name="supplier_name" required></label>
      <label>Platform <select name="platform"><option>csv</option><option>aliexpress</option><option>alibaba</option><option>manual</option></select></label>
      <label>File <input type="file" accept=".csv,text/csv" name="file" required></label><br><button class="primary">Import and score</button></form>
      <p class="muted">Columns: external_id, title, cost, plus optional variant_id, category, shipping_cost, shipping_days, stock, demand_signal, competitor_count, competitor_price.</p></div>
      <div class="panel"><h3>Search CJdropshipping</h3><form id="cj" class="inline"><label>Keyword <input name="keyword" required minlength="2"></label><button>Search and import</button></form>
      <p class="muted">Needs a CJ API key in Settings.</p></div></div>` : ''}
    <h2>Niches by average score</h2>
    ${table(niches, [{ label: 'Category', key: 'category' }, { label: 'Products', key: 'products', num: true }, { label: 'Average score', key: 'avg_score', num: true },
      { label: 'Best', key: 'best', num: true }, { label: 'Avg ship days', key: 'avg_ship_days', num: true }], { empty: 'Import products to compare niches.' })}
    <h2>Today's opportunities</h2>
    ${table(opps, [
      { label: 'Score', html: o => `<strong>${o.score}</strong><div class="bar"><i style="width:${o.score}%"></i></div>` },
      { label: 'Product', html: o => `${esc(o.title)}<br><span class="muted">${esc(o.category)} · ${esc(o.supplier)}</span><br>${o.flags.map(f => `<span class="flag">${esc(f)}</span>`).join('')}` },
      { label: 'Cost + ship', num: true, html: o => money(o.cost_cents + o.shipping_cents) },
      { label: 'Price', num: true, html: o => money(o.score_detail.price_cents) },
      { label: 'Profit/order', num: true, html: o => `<span class="${o.score_detail.profit_cents < 0 ? 'loss' : ''}">${money(o.score_detail.profit_cents)}</span>` },
      { label: 'Ships', num: true, html: o => `${o.shipping_days}d` },
      { label: '', html: o => can('operator') ? `<div class="actions">${stores.length ? `<select data-store="${o.id}" aria-label="Store">${storeSel}</select><button data-list="${o.id}">List</button>` : ''}
          <button data-reject="${o.id}">Reject</button></div>` : status(o.status) }],
      { empty: 'No scored products. Import a feed above.' })}`;
  $('#csv', el)?.addEventListener('submit', async e => {
    e.preventDefault(); const f = e.target;
    const text = await f.file.files[0].text();
    act(f.querySelector('button'), () => post('/api/research/import-csv', { supplier_name: f.supplier_name.value, platform: f.platform.value, csv: text }), r => `Imported ${r.imported} products`);
  });
  $('#cj', el)?.addEventListener('submit', e => { e.preventDefault(); act(e.target.querySelector('button'), () => post('/api/research/cj-search', { keyword: e.target.keyword.value }), r => `Imported ${r.imported} products`); });
  el.querySelectorAll('[data-list]').forEach(b => b.onclick = () => {
    const sid = el.querySelector(`[data-store="${b.dataset.list}"]`).value;
    act(b, () => post(`/api/stores/${sid}/listings`, { product_id: +b.dataset.list }), 'Draft listing created. Publish it in Stores.');
  });
  el.querySelectorAll('[data-reject]').forEach(b => b.onclick = () => act(b, () => post(`/api/products/${b.dataset.reject}/status`, { value: 'rejected' }), 'Rejected'));
};

V.suppliers = async el => {
  const d = await get('/api/suppliers');
  el.innerHTML = `<h1>Suppliers</h1>
    ${table(d.suppliers, [{ label: 'Supplier', key: 'name' }, { label: 'Platform', key: 'platform' },
      { label: 'Reliability', num: true, html: s => pct(s.rating) }, { label: 'Products', key: 'products', num: true },
      { label: 'Orders', key: 'orders', num: true }, { label: 'Failed', key: 'failed', num: true }], { empty: 'Suppliers appear when you import products.' })}
    <h2>Integrations</h2>
    ${table(Object.entries(d.platforms).map(([k, v]) => ({ k, ...v })), [
      { label: 'Platform', key: 'k' },
      { label: 'Connection', html: p => p.api ? (d.credentials[p.credential] === 'missing' ? 'API: key missing (add in Settings)' : 'API connected') : 'CSV import, manual fulfilment' },
      { label: 'Notes', html: p => esc(p.note || '') }])}`;
};

V.stores = async el => {
  const stores = await get('/api/stores');
  el.innerHTML = `<h1>Stores</h1>
    ${can('operator') ? `<div class="panel"><h3>New store</h3><form id="new" class="inline">
      <label>Niche <input name="niche" required placeholder="Pet supplies"></label>
      <label>Store name <input name="name" required list="ideas"></label><datalist id="ideas"></datalist>
      <label>Support email <input name="support_email" type="email"></label>
      <label>Sells on <select name="platform"><option value="shopify">Shopify</option><option value="own">Built-in storefront</option></select></label>
      <button class="primary">Create store</button></form>
      <p class="muted">Name ideas appear as you type a niche. Check trademarks and domain availability before launch.
      Shopify stores get products as drafts in your Shopify admin; set the shop in Settings first.</p></div>` : ''}
    <h2>Your stores</h2>
    ${table(stores, [{ label: 'Store', html: s => `<strong>${esc(s.name)}</strong><br><span class="muted">${esc(s.tagline || '')}</span>` },
      { label: 'Niche', key: 'niche' }, { label: 'Sells on', html: s => s.platform === 'shopify' ? 'Shopify' : 'Built-in storefront' },
      { label: 'Status', html: s => s.platform === 'shopify' ? '' : status(s.status) },
      { label: 'Listings', num: true, html: s => s.platform === 'shopify' ? `${s.listings}` : `${s.published}/${s.listings}` },
      { label: '', html: s => s.platform === 'shopify' ? '<span class="muted">Publish products in Shopify admin</span>' : `<div class="actions"><a href="/s/${esc(s.slug)}" target="_blank" rel="noopener">Open storefront</a>
        ${can('operator') ? `<button data-status="${s.id}" data-to="${s.status === 'live' ? 'paused' : 'live'}">${s.status === 'live' ? 'Pause' : 'Go live'}</button>` : ''}</div>` }],
      { click: true, empty: 'Create your first store above.' })}
    <div id="listings"></div>`;
  const f = $('#new', el);
  f?.niche.addEventListener('change', async () => { $('#ideas', el).innerHTML = (await get(`/api/brand-ideas?niche=${encodeURIComponent(f.niche.value)}`)).map(n => `<option value="${esc(n)}">`).join(''); });
  f?.addEventListener('submit', e => { e.preventDefault(); act(f.querySelector('button'), () => post('/api/stores', Object.fromEntries(new FormData(f))), 'Store created'); });
  el.querySelectorAll('[data-status]').forEach(b => b.onclick = () => act(b, () => post(`/api/stores/${b.dataset.status}/status`, { value: b.dataset.to }), 'Store updated'));
  bindRows(el, stores, s => showListings(s, $('#listings', el)));
  if (stores.length) showListings(stores[0], $('#listings', el));
};

async function showListings(store, box) {
  const ls = await get(`/api/stores/${store.id}/listings`);
  box.innerHTML = `<h2>Listings in ${esc(store.name)}</h2>${table(ls, [
    { label: 'Product', html: l => `${esc(l.title)}<br><span class="muted">${esc(l.collection)} · score ${l.score ?? 'n/a'}</span>` },
    { label: 'Status', html: l => l.shopify_variant_id ? 'In Shopify' : l.shopify_product_id ? 'Price not set in Shopify' : status(l.status) },
    { label: 'Price', num: true, html: l => can('operator') ? `<input type="number" step="0.01" min="0.5" value="${(l.price_cents / 100).toFixed(2)}" data-price="${l.id}" style="width:90px" aria-label="Price">` : money(l.price_cents) },
    { label: 'Unit cost', num: true, html: l => money(l.cost_cents + l.shipping_cents) },
    { label: '', html: l => !can('operator') ? '' : l.shopify_product_id ? `<div class="actions">${l.shopify_variant_id ? '' : `<button data-push="${l.id}">Retry Shopify</button>`}<button data-cre="${l.id}">Make ads</button></div>` : `<div class="actions"><button data-pub="${l.id}" data-to="${l.status === 'published' ? 'hidden' : 'published'}">${l.status === 'published' ? 'Hide' : 'Publish'}</button>
        <button data-cre="${l.id}">Make ads</button>${l.status === 'published' ? `<a target="_blank" rel="noopener" href="/s/${esc(store.slug)}/p/${esc(l.slug)}">View</a>` : ''}</div>` }],
    { empty: 'No listings. List products from Research.' })}`;
  box.querySelectorAll('[data-pub]').forEach(b => b.onclick = () => act(b, () => api('PATCH', `/api/listings/${b.dataset.pub}`, { status: b.dataset.to }), b.dataset.to === 'published' ? 'Published' : 'Hidden').then(() => showListings(store, box)));
  box.querySelectorAll('[data-push]').forEach(b => b.onclick = () => act(b, () => post(`/api/listings/${b.dataset.push}/shopify-push`), 'Sent to Shopify').then(() => showListings(store, box)));
  box.querySelectorAll('[data-price]').forEach(i => i.onchange = async () => {
    try { await api('PATCH', `/api/listings/${i.dataset.price}`, { price_cents: Math.round(parseFloat(i.value) * 100) }); toast('Price saved'); } catch (e) { toast(e.message); }
  });
  box.querySelectorAll('[data-cre]').forEach(b => b.onclick = async () => {
    b.disabled = true;
    try { showCreatives(await post(`/api/listings/${b.dataset.cre}/creatives`)); } catch (e) { toast(e.message); } finally { b.disabled = false; }
  });
}

function showCreatives(list) {
  drawer(`<h2>Ad creatives</h2><p class="muted">Review before use. Source: ${esc(list[0]?.source || '')}.</p>` + list.map(c => c.kind === 'promo_svg'
    ? `<h3>Promo graphic</h3><img alt="Promo graphic" style="width:100%;border-radius:8px" src="data:image/svg+xml;charset=utf-8,${encodeURIComponent(c.content)}">`
    : `<h3>${esc(c.kind.replaceAll('_', ' '))}</h3><pre>${esc(c.kind === 'ad_copy' ? JSON.stringify(JSON.parse(c.content), null, 2) : c.content)}</pre>`).join(''));
}

V.orders = async el => {
  const st = new URLSearchParams(location.hash.split('?')[1] || '').get('status') || '';
  const list = await get(`/api/orders${st ? `?status=${st}` : ''}`);
  const opts = ['', 'pending_payment', 'awaiting_approval', 'awaiting_manual_fulfilment', 'submission_failed', 'submitted', 'shipped', 'delivered', 'failed', 'refunded']
    .map(s => `<option value="${s}" ${s === st ? 'selected' : ''}>${s ? s.replaceAll('_', ' ') : 'All orders'}</option>`).join('');
  el.innerHTML = `<h1>Orders</h1><form class="inline"><label>Show <select id="st">${opts}</select></label></form>
    ${table(list, [{ label: 'Order', key: 'number' }, { label: 'Placed', html: o => when(o.created_at) }, { label: 'Customer', key: 'email' },
      { label: 'Store', key: 'store' }, { label: 'Total', num: true, html: o => money(o.total_cents) },
      { label: 'Status', html: o => status(o.status) + (o.fraud_score ? ` <span class="flag">fraud ${o.fraud_score}</span>` : '') }],
      { click: true, empty: 'No orders yet. They appear here as soon as a customer checks out.' })}`;
  $('#st', el).onchange = e => { location.hash = `orders${e.target.value ? `?status=${e.target.value}` : ''}`; };
  bindRows(el, list, o => openOrder(o.id));
};

async function openOrder(id) {
  const o = await get(`/api/orders/${id}`);
  const s = o.status;
  const btn = (k, label) => `<button data-a="${k}">${label}</button>`;
  const acts = can('operator') ? [
    s === 'awaiting_manual_fulfilment' && `<form class="inline" data-f="manual"><label>Supplier order ref <input name="v" required></label><button>Mark placed with supplier</button></form>`,
    s === 'submitted' && `<form class="inline" data-f="tracking"><label>Tracking number <input name="v" required></label><label>Carrier <input name="c"></label><button>Mark shipped</button></form>`,
    s === 'shipped' && btn('delivered', 'Mark delivered'),
    s === 'submission_failed' && btn('retry', 'Ask to retry purchase'),
    s === 'paid' && btn('prepare', 'Check stock and queue purchase'),
    s === 'pending_payment' && btn('cancel', 'Cancel order'),
    o.paid_at && o.refunded_cents < o.total_cents && `<form class="inline" data-f="refund"><label>Refund amount ($) <input name="v" type="number" step="0.01" min="0.01" max="${(o.total_cents - o.refunded_cents) / 100}" required></label><label>Reason <input name="c" required minlength="3"></label><button>Request refund</button></form>`,
  ].filter(Boolean).join('') : '';
  drawer(`<h2>Order ${esc(o.number)}</h2><p>${status(s)} ${o.fraud_score ? `<span class="flag">fraud score ${o.fraud_score}: ${esc(JSON.parse(o.fraud_reasons || '[]').join(', '))}</span>` : ''}</p>
    <dl class="facts"><div><dt>Total</dt><dd>${money(o.total_cents)}</dd></div><div><dt>Cost</dt><dd>${money(o.cogs_cents)}</dd></div>
      <div><dt>Refunded</dt><dd>${money(o.refunded_cents)}</dd></div><div><dt>Tracking</dt><dd style="font-size:14px">${esc(o.tracking_number || 'none')}</dd></div></dl>
    <h3 style="margin-top:16px">Ship to</h3><p>${esc(o.ship_name)}, ${esc(o.ship_line1)} ${esc(o.ship_line2 || '')}, ${esc(o.ship_city)} ${esc(o.ship_region || '')} ${esc(o.ship_postal)}, ${esc(o.ship_country)}<br>${esc(o.email)}</p>
    ${table(o.items, [{ label: 'Item', key: 'title' }, { label: 'Qty', key: 'quantity', num: true }, { label: 'Price', num: true, html: i => money(i.unit_price_cents) }, { label: 'Cost', num: true, html: i => money(i.unit_cost_cents + i.unit_shipping_cents) }])}
    <div class="actions" style="margin:14px 0">${acts}</div>
    <h3>History</h3>${table(o.events, [{ label: 'When', html: e => when(e.at) }, { label: 'Status', html: e => status(e.status) }, { label: 'Note', key: 'note' }])}`);
  const box = $('#drawer');
  const after = () => openOrder(id);
  box.querySelectorAll('[data-a]').forEach(b => b.onclick = () => {
    const a = b.dataset.a;
    const call = { delivered: () => post(`/api/orders/${id}/delivered`), retry: () => post(`/api/orders/${id}/retry`), prepare: () => post(`/api/orders/${id}/prepare`),
      cancel: () => post(`/api/orders/${id}/cancel`, { value: 'cancelled by staff' }) }[a];
    act(b, call, 'Order updated').then(after);
  });
  box.querySelectorAll('[data-f]').forEach(f => f.onsubmit = e => {
    e.preventDefault();
    const v = f.v.value, c = f.c?.value;
    const call = { manual: () => post(`/api/orders/${id}/manual-submit`, { value: v }), tracking: () => post(`/api/orders/${id}/tracking`, { tracking_number: v, carrier: c }),
      refund: () => post(`/api/orders/${id}/refund-request`, { amount_cents: Math.round(parseFloat(v) * 100), reason: c }) }[f.dataset.f];
    act(f.querySelector('button'), call, f.dataset.f === 'refund' ? 'Refund sent to the owner for approval' : 'Order updated').then(after);
  });
}

V.approvals = async el => {
  const [pending, all] = await Promise.all([get('/api/approvals'), get('/api/approvals?status=all')]);
  const kinds = { supplier_purchase: 'Supplier purchase', refund: 'Refund', ad_budget: 'Ad budget (per day)', price_change: 'New price' };
  el.innerHTML = `<h1>Approvals</h1><p class="muted">Nothing that spends or returns money happens until the owner approves it here.</p>
    ${pending.length ? pending.map(a => `<div class="approval"><div><strong>${esc(kinds[a.kind])}</strong><br>${esc(a.summary)}<br>
      <span class="muted">Requested by ${esc(a.requested_by)}, ${when(a.created_at)}</span></div>
      <div class="amt">${money(a.amount_cents)}</div>
      ${can('owner') ? `<div class="actions"><button class="approve" data-yes="${a.id}">Approve</button><button data-no="${a.id}">Reject</button></div>` : '<span class="muted">Owner decides</span>'}</div>`).join('')
      : '<div class="empty">Nothing waiting for you.</div>'}
    <h2>History</h2>${table(all.filter(a => a.status !== 'pending'), [{ label: 'Decided', html: a => when(a.decided_at) }, { label: 'What', html: a => esc(kinds[a.kind]) },
      { label: 'Summary', key: 'summary' }, { label: 'Amount', num: true, html: a => money(a.amount_cents) }, { label: 'Outcome', html: a => `${status(a.status)} ${esc(a.result || '')}` },
      { label: 'By', key: 'decided_by' }], { empty: 'No decisions yet.' })}`;
  el.querySelectorAll('[data-yes]').forEach(b => b.onclick = () => act(b, () => post(`/api/approvals/${b.dataset.yes}/decide`, { approve: true }), r => `Approved: ${r.status}${r.result ? ` (${r.result})` : ''}`));
  el.querySelectorAll('[data-no]').forEach(b => b.onclick = () => act(b, () => post(`/api/approvals/${b.dataset.no}/decide`, { approve: false }), 'Rejected'));
};

V.marketing = async el => {
  const [d, stores] = await Promise.all([get('/api/campaigns'), get('/api/stores')]);
  el.innerHTML = `<h1>Marketing</h1>
    <p class="muted">Campaigns run in your ad accounts (TikTok, Meta, Google). Here you plan them, get budget approval, track spend and see which orders they brought in via <code>?utm_campaign=</code> links.</p>
    ${d.advice.length ? `<h2>Budget advice</h2>${table(d.advice, [{ label: 'Campaign', key: 'campaign' }, { label: 'Suggestion', key: 'action' }, { label: 'Why', key: 'why' }])}` : ''}
    ${can('operator') && stores.length ? `<div class="panel" style="margin-top:16px"><h3>New campaign</h3><form id="camp" class="inline">
      <label>Store <select name="store_id">${stores.map(s => `<option value="${s.id}">${esc(s.name)}</option>`).join('')}</select></label>
      <label>Name <input name="name" required></label>
      <label>Channel <select name="channel"><option>tiktok</option><option>instagram</option><option>facebook</option><option>google</option><option>email</option><option>other</option></select></label>
      <label>Daily budget ($) <input name="budget" type="number" min="0" step="1" value="20" required></label>
      <label>Listing id <input name="listing_id" type="number" min="1"></label><button class="primary">Create draft</button></form></div>` : ''}
    <h2>Campaigns (last 30 days)</h2>
    ${table(d.campaigns, [{ label: 'Campaign', html: c => `${esc(c.name)}<br><span class="muted">${esc(c.channel)} · utm_campaign=${esc(c.utm)}</span>` },
      { label: 'Status', html: c => status(c.status) }, { label: 'Budget/day', num: true, html: c => money(c.daily_budget_cents) },
      { label: 'Spend', num: true, html: c => money(c.spend_cents) }, { label: 'Orders', key: 'orders', num: true },
      { label: 'ROAS', num: true, html: c => c.roas ?? 'n/a' }, { label: 'CPA', num: true, html: c => money(c.cpa_cents) },
      { label: 'Profit after ads', num: true, html: c => `<span class="${c.profit_after_ads_cents < 0 ? 'loss' : ''}">${money(c.profit_after_ads_cents)}</span>` },
      { label: '', html: c => can('operator') ? `<div class="actions">${['draft', 'paused'].includes(c.status) ? `<button data-launch="${c.id}">Ask to launch</button>` : ''}
        ${c.status === 'approved' ? `<button data-st="${c.id}" data-to="running">Mark running</button>` : ''}
        ${c.status === 'running' ? `<button data-st="${c.id}" data-to="paused">Pause</button>` : ''}
        <button data-spend="${c.id}">Add spend</button></div>` : '' }], { empty: 'No campaigns yet.' })}
    ${can('operator') ? `<div class="panel" style="margin-top:16px"><h3>Import spend (CSV export from ads manager)</h3>
      <form id="spendcsv"><input type="file" name="file" accept=".csv" required> <button>Import</button></form>
      <p class="muted">Columns: utm, day (YYYY-MM-DD), spend, impressions, clicks.</p></div>` : ''}`;
  $('#camp', el)?.addEventListener('submit', e => {
    e.preventDefault(); const f = e.target;
    act(f.querySelector('button'), () => post('/api/campaigns', { store_id: +f.store_id.value, name: f.name.value, channel: f.channel.value,
      daily_budget_cents: Math.round(+f.budget.value * 100), listing_id: f.listing_id.value ? +f.listing_id.value : null }), 'Draft campaign created');
  });
  el.querySelectorAll('[data-launch]').forEach(b => b.onclick = () => act(b, () => post(`/api/campaigns/${b.dataset.launch}/launch-request`), 'Budget sent to the owner for approval'));
  el.querySelectorAll('[data-st]').forEach(b => b.onclick = () => act(b, () => post(`/api/campaigns/${b.dataset.st}/status`, { value: b.dataset.to }), 'Campaign updated'));
  el.querySelectorAll('[data-spend]').forEach(b => b.onclick = () => {
    const day = prompt('Day (YYYY-MM-DD)', new Date().toISOString().slice(0, 10)); if (!day) return;
    const amt = prompt('Spend in dollars'); if (amt == null) return;
    act(b, () => post(`/api/campaigns/${b.dataset.spend}/spend`, { day, spend_cents: Math.round(parseFloat(amt) * 100) }), 'Spend recorded');
  });
  $('#spendcsv', el)?.addEventListener('submit', async e => {
    e.preventDefault(); const text = await e.target.file.files[0].text();
    act(e.target.querySelector('button'), () => post('/api/campaigns/spend-csv', { csv: text }), r => `Imported ${r.rows} rows`);
  });
};

V.finance = async el => {
  const days = +(new URLSearchParams(location.hash.split('?')[1] || '').get('days') || 30);
  const d = await get(`/api/finance?days=${days}`);
  const s = d.summary;
  el.innerHTML = `<h1>Finance</h1>
    <form class="inline"><label>Period <select id="days">${[1, 7, 30, 90, 365].map(n => `<option value="${n}" ${n === days ? 'selected' : ''}>Last ${n} day${n > 1 ? 's' : ''}</option>`).join('')}</select></label>
      <button type="button" data-rep="daily">Daily report</button><button type="button" data-rep="weekly">Weekly report</button><button type="button" data-rep="monthly">Monthly report</button></form>
    <dl class="facts">
      <div><dt>Revenue</dt><dd>${money(s.revenue_cents)}</dd></div><div><dt>Refunds</dt><dd>${money(s.refunds_cents)}</dd></div>
      <div><dt>Supplier costs</dt><dd>${money(s.cogs_cents)}</dd></div><div><dt>Payment fees</dt><dd>${money(s.payment_fees_cents)}</dd></div>
      <div><dt>Gross profit</dt><dd>${money(s.gross_profit_cents)}</dd></div><div><dt>Ad spend</dt><dd>${money(s.ad_spend_cents)}</dd></div>
      <div><dt>Other expenses</dt><dd>${money(s.other_expenses_cents)}</dd></div><div><dt>Net profit</dt><dd class="${s.net_profit_cents < 0 ? 'loss' : 'gain'}">${money(s.net_profit_cents)}</dd></div>
      <div><dt>Orders</dt><dd>${s.orders}</dd></div><div><dt>Average order</dt><dd>${money(s.aov_cents)}</dd></div>
      <div><dt>Acquisition cost</dt><dd>${money(s.cac_cents)}</dd></div><div><dt>Gross margin</dt><dd>${pct(s.gross_margin)}</dd></div>
    </dl>
    <h2>Cash flow</h2><div class="panel">${chart(d.series)}</div>
    <h2>Profit by product</h2>${table(d.products, [{ label: 'Product', key: 'title' }, { label: 'Units', key: 'units', num: true },
      { label: 'Revenue', num: true, html: p => money(p.revenue_cents) }, { label: 'Cost', num: true, html: p => money(p.cost_cents) },
      { label: 'Contribution', num: true, html: p => `<span class="${p.contribution_cents < 0 ? 'loss' : ''}">${money(p.contribution_cents)}</span>` }], { empty: 'No sales in this period.' })}
    ${can('operator') ? `<div class="panel" style="margin-top:16px"><h3>Record an expense</h3><form id="exp" class="inline">
      <label>Day <input name="day" type="date" required value="${new Date().toISOString().slice(0, 10)}"></label>
      <label>Category <input name="category" required placeholder="apps, samples, hosting"></label>
      <label>Amount ($) <input name="amount" type="number" step="0.01" min="0.01" required></label>
      <label>Note <input name="note"></label><button>Add expense</button></form></div>` : ''}`;
  $('#days', el).onchange = e => { location.hash = `finance?days=${e.target.value}`; };
  el.querySelectorAll('[data-rep]').forEach(b => b.onclick = async () => drawer(`<pre>${esc(await get(`/api/finance/report/${b.dataset.rep}`))}</pre>`));
  $('#exp', el)?.addEventListener('submit', e => {
    e.preventDefault(); const f = e.target;
    act(f.querySelector('button'), () => post('/api/expenses', { day: f.day.value, category: f.category.value, amount_cents: Math.round(+f.amount.value * 100), note: f.note.value }), 'Expense recorded');
  });
};

V.support = async el => {
  const list = await get('/api/tickets');
  el.innerHTML = `<h1>Customer support</h1><p class="muted">Order-status questions are answered automatically when the email matches the order. Everything else gets a drafted reply for you to edit and send.</p>
    ${table(list, [{ label: 'Updated', html: t => when(t.updated_at) }, { label: 'From', key: 'email' }, { label: 'Subject', key: 'subject' }, { label: 'Status', html: t => status(t.status) }],
      { click: true, empty: 'No messages from customers yet.' })}`;
  bindRows(el, list, async t => {
    const d = await get(`/api/tickets/${t.id}`);
    const draft = d.messages.find(m => m.is_draft);
    drawer(`<h2>${esc(d.subject)}</h2><p class="muted">${esc(d.email)}</p>
      ${d.messages.filter(m => !m.is_draft).map(m => `<div class="panel" style="margin-bottom:8px"><span class="muted">${esc(m.author)}, ${when(m.at)}</span><p>${esc(m.body)}</p></div>`).join('')}
      ${can('operator') ? `<form id="reply"><label>Reply ${draft ? `(drafted by ${esc(draft.author.replace('draft:', ''))}, edit before sending)` : ''}<textarea name="body" required>${esc(draft?.body || '')}</textarea></label>
        <label style="flex-direction:row;gap:6px;align-items:center"><input type="checkbox" name="close"> Close ticket</label><button class="primary">Send reply</button></form>` : ''}`);
    $('#reply')?.addEventListener('submit', e => {
      e.preventDefault(); const f = e.target;
      act(f.querySelector('button'), () => post(`/api/tickets/${t.id}/reply`, { body: f.body.value, close: f.close.checked }), 'Reply sent').then(closeDrawer);
    });
  });
};

V.notifications = async el => {
  const [n, out] = await Promise.all([get('/api/notifications'), get('/api/outbox')]);
  el.innerHTML = `<h1>Notifications</h1><button id="read">Mark all read</button>
    ${table(n, [{ label: 'When', html: x => when(x.at) }, { label: 'Level', html: x => status(x.level === 'info' ? 'info' : x.level === 'warning' ? 'pending' : 'error') },
      { label: 'Source', key: 'source' }, { label: 'Message', html: x => `${x.read ? '' : '<strong>'}${esc(x.message)}${x.read ? '' : '</strong>'}` }], { empty: 'All quiet.' })}
    <h2>Customer emails</h2><p class="muted">Queued emails go out when <code>dropship send-outbox</code> runs with SMTP settings.</p>
    ${table(out, [{ label: 'Queued', html: m => when(m.at) }, { label: 'To', key: 'to_email' }, { label: 'Subject', key: 'subject' }, { label: 'Sent', html: m => m.sent_at ? when(m.sent_at) : 'waiting' }], { empty: 'No emails yet.' })}`;
  $('#read', el).onclick = e => act(e.target, () => post('/api/notifications/read'), 'Marked read');
};

V.settings = async el => {
  const s = await get('/api/settings');
  const owner = can('owner');
  const [users, audit] = owner ? await Promise.all([get('/api/users'), get('/api/audit')]) : [[], []];
  const credLabels = { ANTHROPIC_API_KEY: 'Claude API key (writes copy, ads, replies)', CJ_API_KEY: 'CJdropshipping API key', STRIPE_SECRET_KEY: 'Stripe secret key', STRIPE_WEBHOOK_SECRET: 'Stripe webhook signing secret',
    SHOPIFY_ACCESS_TOKEN: 'Shopify Admin API access token', SHOPIFY_CLIENT_ID: 'Shopify app client ID', SHOPIFY_CLIENT_SECRET: 'Shopify app client secret (also signs webhooks)' };
  el.innerHTML = `<h1>Settings</h1>
    <div class="cols"><div class="panel"><h3>Automation</h3><form id="set">
      <label>Product hunter keywords (comma separated) <input name="hunt_keywords" value="${esc(s.settings.hunt_keywords || '')}" ${owner ? '' : 'disabled'}></label>
      <label>Store builder drafts products scoring at least <input name="auto_list_min_score" type="number" min="0" max="100" value="${esc(s.settings.auto_list_min_score || 60)}" ${owner ? '' : 'disabled'}></label>
      <label>Default store id <input name="default_store_id" type="number" value="${esc(s.settings.default_store_id || '')}" ${owner ? '' : 'disabled'}></label>
      <label>Shopify shop domain <input name="shopify_shop" value="${esc(s.settings.shopify_shop || '')}" placeholder="your-store.myshopify.com" ${owner ? '' : 'disabled'}></label>
      <label>Shopify API version <input name="shopify_api_version" value="${esc(s.settings.shopify_api_version || '')}" placeholder="2026-10" ${owner ? '' : 'disabled'}></label>
      <label>Countries you ship to (ISO codes, comma separated) <input name="ship_countries" value="${esc(s.settings.ship_countries || '')}" placeholder="US,CA,GB" ${owner ? '' : 'disabled'}></label>
      ${owner ? '<button class="primary">Save settings</button>' : ''}</form></div>
    <div class="panel"><h3>Connections</h3><p class="muted">Keys are encrypted at rest and never shown again. Payments: <strong>${esc(s.payment_mode)}</strong>. Copywriting model: ${esc(s.model)}.</p>
      ${table(Object.entries(s.credentials).map(([k, v]) => ({ k, v })), [{ label: 'Key', html: r => esc(credLabels[r.k] || r.k) }, { label: 'Status', html: r => status(r.v === 'missing' ? 'missing' : 'ok') }])}
      ${owner ? `<form id="cred" class="inline"><label>Key <select name="name">${Object.keys(credLabels).map(k => `<option value="${k}">${esc(credLabels[k])}</option>`).join('')}</select></label>
        <label>Value <input name="value" type="password" autocomplete="off" required></label><button>Save key</button></form>` : ''}</div></div>
    <h2>Pricing assumptions</h2><p class="muted">Set with environment variables. Payment fee ${pct(s.assumptions.payment_fee_pct)} + ${money(s.assumptions.payment_fee_fixed_cents)}, expected ad cost per order ${money(s.assumptions.ad_cost_per_order_cents)}, target net margin ${pct(s.assumptions.target_margin)}.</p>
    ${owner ? `<h2>Team</h2>${table(users, [{ label: 'Email', key: 'email' }, { label: 'Role', key: 'role' }])}
      <form id="user" class="inline"><label>Email <input name="email" type="email" required></label><label>Password <input name="password" type="password" minlength="10" required></label>
      <label>Role <select name="role"><option>operator</option><option>viewer</option><option>owner</option></select></label><button>Add person</button></form>
      <h2>Audit log</h2>${table(audit.slice(0, 100), [{ label: 'When', html: a => when(a.at) }, { label: 'Who', key: 'actor' }, { label: 'Action', key: 'action' }, { label: 'Target', key: 'target' }])}` : ''}`;
  $('#set', el)?.addEventListener('submit', e => { e.preventDefault(); act(e.target.querySelector('button'), () => post('/api/settings', Object.fromEntries(new FormData(e.target))), 'Settings saved'); });
  $('#cred', el)?.addEventListener('submit', e => { e.preventDefault(); act(e.target.querySelector('button'), () => post('/api/credentials', Object.fromEntries(new FormData(e.target))), 'Key saved'); });
  $('#user', el)?.addEventListener('submit', e => { e.preventDefault(); act(e.target.querySelector('button'), () => post('/api/users', Object.fromEntries(new FormData(e.target))), 'Person added'); });
};

// ---------- shell ----------
const NAV = [['overview', 'Overview'], ['agents', 'Agents'], ['research', 'Research'], ['suppliers', 'Suppliers'], ['stores', 'Stores'], ['orders', 'Orders'],
  ['approvals', 'Approvals'], ['marketing', 'Marketing'], ['finance', 'Finance'], ['support', 'Support'], ['notifications', 'Notifications'], ['settings', 'Settings']];

function drawer(html) { const d = $('#drawer'); $('.drawer-body', d).innerHTML = `<button class="ghost" id="x">Close</button>${html}`; d.hidden = false; $('#x').onclick = closeDrawer; $('#x').focus(); }
function closeDrawer() { $('#drawer').hidden = true; }
$('#drawer').addEventListener('click', e => { if (e.target.id === 'drawer') closeDrawer(); });
addEventListener('keydown', e => { if (e.key === 'Escape') closeDrawer(); });

async function refreshChrome() {
  try {
    const o = await get('/api/overview?days=1');
    const p = o.pending_approvals;
    const tape = $('#tape');
    tape.hidden = !p.n;
    tape.innerHTML = `${p.n} approval${p.n === 1 ? '' : 's'} waiting<small>${money(p.amount_cents)} on hold</small>`;
    const counts = { notifications: o.unread, support: o.open_tickets, approvals: p.n };
    $('#nav').querySelectorAll('a').forEach(a => { const c = counts[a.dataset.v]; a.querySelector('.count').textContent = c ? c : ''; });
  } catch { /* chrome refresh is best effort */ }
}

async function route() {
  const v = (location.hash.slice(1).split('?')[0]) || 'overview';
  const view = V[v] ? v : 'overview';
  $('#nav').querySelectorAll('a').forEach(a => a.dataset.v === view ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  const el = $('#view');
  try { await V[view](el); } catch (e) { el.innerHTML = `<div class="empty">Could not load this page: ${esc(e.message)}</div>`; }
  refreshChrome();
}

function showLogin() { $('#app').hidden = true; $('#login').hidden = false; }

async function start() {
  try { ME = await get('/api/me'); } catch { return; }
  $('#login').hidden = true; $('#app').hidden = false;
  $('#who').textContent = `${ME.email} (${ME.role})`;
  $('#nav').innerHTML = NAV.map(([k, l]) => `<a href="#${k}" data-v="${k}">${l}<span class="count"></span></a>`).join('');
  await route();
}

$('#login-form').addEventListener('submit', async e => {
  e.preventDefault(); const f = e.target;
  try { await post('/api/auth/login', { email: f.email.value, password: f.password.value }); f.reset(); start(); }
  catch (err) { $('.err', f).textContent = err.message; }
});
$('#logout').onclick = async () => { await post('/api/auth/logout'); location.reload(); };
const setThemeLabel = () => { $('#theme').textContent = document.documentElement.dataset.theme === 'dark' ? 'Light mode' : 'Dark mode'; };
$('#theme').onclick = () => { const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; document.documentElement.dataset.theme = t; localStorage.setItem('theme', t); setThemeLabel(); };
setThemeLabel();
addEventListener('hashchange', () => { closeDrawer(); route(); });
setInterval(() => { if (!document.hidden && ME) refreshChrome(); }, 15000);
start();
