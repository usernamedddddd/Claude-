(function () {
  const err = document.getElementById("checkout-error");
  document.querySelectorAll("button.subscribe[data-plan]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      btn.setAttribute("aria-busy", "true");
      btn.disabled = true;
      if (err) err.hidden = true;
      try {
        const r = await fetch("/api/checkout/web", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ plan_key: btn.dataset.plan, ref: window.CART3R_REF || "" }),
        });
        const d = await r.json();
        if (!r.ok) throw new Error(d.detail || "Checkout is unavailable right now.");
        window.location.href = d.checkout_url;
      } catch (e) {
        if (err) { err.textContent = e.message; err.hidden = false; }
        btn.disabled = false;
        btn.removeAttribute("aria-busy");
      }
    });
  });

  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const el = document.querySelector(btn.dataset.copy);
      if (!el) return;
      try { await navigator.clipboard.writeText(el.textContent.trim()); btn.textContent = "Copied"; }
      catch { btn.textContent = "Select the code to copy it"; }
    });
  });
})();
