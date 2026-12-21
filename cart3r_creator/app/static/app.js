(function () {
  const genBtn = document.getElementById("generate");
  const out = document.getElementById("generated");

  if (genBtn) {
    genBtn.addEventListener("click", async () => {
      genBtn.disabled = true;
      genBtn.textContent = "Drafting…";
      if (out) {
        out.classList.remove("hidden");
        out.textContent = "Generating draft…";
      }
      try {
        const r = await fetch("/api/admin/drafts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            customer_message: document.getElementById("customer")?.value || "",
            offer_context: document.getElementById("offer")?.value || "",
            recipient_label: document.getElementById("recipient")?.value || "Community",
            channel: document.getElementById("channel")?.value || "general",
          }),
        });
        const d = await r.json();
        if (!r.ok) throw new Error(d.detail || "Draft failed");
        if (out) {
          out.textContent =
            "Draft #" + d.id + " created — pending human review.\n\n" + d.body +
            "\n\n(Refresh the page to see Approve / Reject buttons.)";
        }
      } catch (e) {
        if (out) out.textContent = String(e.message || e);
      } finally {
        genBtn.disabled = false;
        genBtn.textContent = "Generate draft";
      }
    });
  }

  document.querySelectorAll("button.copy").forEach((btn) => {
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.text);
        btn.textContent = "Copied";
      } catch {
        prompt("Copy this link:", btn.dataset.text);
      }
    });
  });

  document.querySelectorAll("button.order-act").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const action = btn.dataset.action;
      if (action === "cancel" && !confirm("Cancel this order?")) return;
      btn.disabled = true;
      try {
        const r = await fetch("/api/admin/orders/" + btn.dataset.id + "/" + action, { method: "POST" });
        const d = await r.json();
        if (!r.ok) throw new Error(d.detail || action + " failed");
        location.reload();
      } catch (e) {
        alert(e.message);
        btn.disabled = false;
      }
    });
  });

  async function draftAction(id, action) {
    const r = await fetch("/api/admin/drafts/" + id + "/" + action, { method: "POST" });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || action + " failed");
    return d;
  }

  document.querySelectorAll("button.approve").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.getAttribute("data-id");
      btn.disabled = true;
      try {
        const d = await draftAction(id, "approve");
        const row = btn.closest("tr");
        if (row) row.remove();
        alert("Draft #" + d.id + " approved for manual send only.\nCopy the text and send it yourself on Discord/Telegram.");
      } catch (e) {
        alert(e.message);
        btn.disabled = false;
      }
    });
  });

  document.querySelectorAll("button.reject").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.getAttribute("data-id");
      btn.disabled = true;
      try {
        await draftAction(id, "reject");
        const row = btn.closest("tr");
        if (row) row.remove();
      } catch (e) {
        alert(e.message);
        btn.disabled = false;
      }
    });
  });
})();
