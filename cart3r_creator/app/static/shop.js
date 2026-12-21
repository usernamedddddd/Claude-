(function () {
  const err = document.getElementById("checkout-error");
  document.querySelectorAll("form.order-form").forEach((form) => {
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const btn = form.querySelector("button");
      btn.disabled = true;
      btn.setAttribute("aria-busy", "true");
      if (err) err.hidden = true;
      try {
        const r = await fetch("/api/orders", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            pack_key: form.dataset.pack,
            contact: form.elements.contact.value,
            ref: window.CART3R_REF || "",
          }),
        });
        const d = await r.json();
        if (!r.ok) throw new Error(d.detail || "Ordering is unavailable right now.");
        window.location.href = d.order_url;
      } catch (e) {
        if (err) { err.textContent = e.message; err.hidden = false; err.scrollIntoView({ block: "center" }); }
        btn.disabled = false;
        btn.removeAttribute("aria-busy");
      }
    });
  });
})();
