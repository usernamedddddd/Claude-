// Installable web app: service worker + iPhone "Add to Home Screen" hint.
(function () {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }
  const hint = document.getElementById("install-hint");
  if (!hint) return;
  const ua = navigator.userAgent;
  const isIOS = /iPhone|iPad|iPod/.test(ua) || (ua.includes("Mac") && "ontouchend" in document);
  const isSafari = /Safari/.test(ua) && !/CriOS|FxiOS|EdgiOS|Telegram|Discord/.test(ua);
  const standalone = window.navigator.standalone || matchMedia("(display-mode: standalone)").matches;
  if (!isIOS || !isSafari || standalone || localStorage.getItem("cart3r-hint")) return;
  hint.hidden = false;
  hint.querySelector(".dismiss")?.addEventListener("click", () => {
    hint.hidden = true;
    localStorage.setItem("cart3r-hint", "1");
  });
})();
