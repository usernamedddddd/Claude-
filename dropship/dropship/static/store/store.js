(() => {
  const slug = document.body.dataset.store;
  const KEY = `cart:${slug}`;
  const money = c => `$${(c / 100).toFixed(2)}`;
  const esc = s => String(s).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };
  const save = c => { localStorage.setItem(KEY, JSON.stringify(c)); count(); };
  const count = () => { const el = document.getElementById('cart-count'); if (el) el.textContent = load().reduce((n, l) => n + l.quantity, 0); };

  // Remember ad attribution for the session.
  const utm = new URLSearchParams(location.search).get('utm_campaign');
  if (utm) sessionStorage.setItem('utm', utm.slice(0, 80));

  document.querySelectorAll('[data-add]').forEach(b => b.addEventListener('click', () => {
    const qty = Math.max(1, Math.min(10, parseInt(document.getElementById('qty')?.value || '1', 10)));
    const cart = load(); const id = +b.dataset.add;
    const line = cart.find(l => l.listing_id === id);
    if (line) line.quantity = Math.min(10, line.quantity + qty);
    else cart.push({ listing_id: id, quantity: qty, title: b.dataset.title, price: +b.dataset.price });
    save(cart); b.textContent = 'Added ✓'; setTimeout(() => (b.textContent = 'Add to cart'), 1200);
  }));

  const cartEl = document.getElementById('cart');
  const render = () => {
    const cart = load(); const form = document.getElementById('checkout');
    if (!cart.length) { cartEl.innerHTML = `<p class="empty">Your cart is empty. <a href="/s/${slug}">Keep shopping</a></p>`; form.hidden = true; return; }
    const total = cart.reduce((s, l) => s + l.price * l.quantity, 0);
    cartEl.innerHTML = cart.map((l, i) => `<div class="line"><span>${esc(l.title)} × ${l.quantity}</span>
      <span>${money(l.price * l.quantity)} <button data-rm="${i}" aria-label="Remove ${esc(l.title)}">Remove</button></span></div>`).join('')
      + `<div class="line"><strong>Total (free shipping)</strong><strong>${money(total)}</strong></div>`;
    cartEl.querySelectorAll('[data-rm]').forEach(b => b.onclick = () => { const c = load(); c.splice(+b.dataset.rm, 1); save(c); render(); });
    form.hidden = false;
  };
  if (cartEl) {
    render();
    const form = document.getElementById('checkout');
    let key = sessionStorage.getItem('idem') || crypto.randomUUID();
    sessionStorage.setItem('idem', key);
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      const btn = form.querySelector('button'); btn.disabled = true;
      const data = Object.fromEntries(new FormData(form));
      data.country = data.country.toUpperCase();
      const body = { ...data, cart: load().map(({ listing_id, quantity }) => ({ listing_id, quantity })),
                     idempotency_key: key, utm_campaign: sessionStorage.getItem('utm') };
      try {
        const r = await fetch(`/api/store/${slug}/checkout`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
        const j = await r.json();
        if (!r.ok) throw new Error(typeof j.detail === 'string' ? j.detail : 'Please check the form');
        sessionStorage.setItem('lastEmail', data.email);
        sessionStorage.removeItem('idem'); localStorage.removeItem(KEY);
        location.href = j.redirect_url;
      } catch (e) { document.getElementById('err').textContent = e.message; btn.disabled = false; }
    });
  }

  const showOrder = async (number, email, out) => {
    const r = await fetch(`/api/store/${slug}/order?number=${encodeURIComponent(number)}&email=${encodeURIComponent(email)}`);
    const j = await r.json();
    out.innerHTML = r.ok ? `<div class="status"><h2>Order ${esc(j.number)}</h2><p>${esc(j.message)}</p>
      <ul>${j.items.map(i => `<li>${esc(i.title)} × ${i.quantity}</li>`).join('')}</ul><p>Total ${money(j.total_cents)}</p></div>`
      : `<p class="err">${esc(j.detail || 'Not found')}</p>`;
  };
  const track = document.getElementById('track');
  if (track) {
    const out = document.getElementById('result');
    const email = sessionStorage.getItem('lastEmail');
    if (email) track.email.value = email;
    if (email && track.number.value) showOrder(track.number.value, email, out);
    track.addEventListener('submit', ev => { ev.preventDefault(); showOrder(track.number.value.trim(), track.email.value.trim(), out); });
  }

  const contact = document.getElementById('contact');
  if (contact) contact.addEventListener('submit', async ev => {
    ev.preventDefault();
    const r = await fetch(`/api/store/${slug}/contact`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(Object.fromEntries(new FormData(contact))) });
    const j = await r.json();
    document.getElementById('result').innerHTML = `<div class="status"><p>${esc(r.ok ? j.reply : (j.detail?.toString() || 'Error'))}</p></div>`;
    if (r.ok) contact.reset();
  });
  count();
})();
