/* site.js — everything interactive on the site, no libraries. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  function all(sel, el) { return Array.prototype.slice.call((el || doc).querySelectorAll(sel)); }

  /* ---- Menu screen ---- */
  var btn = doc.querySelector("[data-menu-btn]"), menu = doc.querySelector("[data-menu]");
  function setMenu(open) {
    root.classList.toggle("menu-open", open);
    btn.setAttribute("aria-expanded", String(open));
    btn.querySelector("[data-menu-label]").textContent = open ? "Close" : "Menu";
    if (menu) menu.inert = !open;
  }
  if (btn && menu) {
    setMenu(false);
    btn.addEventListener("click", function () { setMenu(!root.classList.contains("menu-open")); });
    menu.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
    // a page restored from the back/forward cache must not come back with the menu open
    addEventListener("pageshow", function (e) { if (e.persisted) setMenu(false); });
  }

  /* ---- Home: show the header name once the big name scrolls away ---- */
  var bigName = doc.querySelector("[data-name]");
  if (bigName && "IntersectionObserver" in window) {
    new IntersectionObserver(function (es) {
      doc.body.classList.toggle("name-off", !es[0].isIntersecting);
    }, { rootMargin: "-56px 0px 0px 0px" }).observe(bigName);
  } else if (doc.body.classList.contains("home")) {
    doc.body.classList.add("name-off");
  }

  /* ---- Pacific-time clock ---- */
  var clocks = all("[data-clock]");
  if (clocks.length) {
    try {
      var fmt = new Intl.DateTimeFormat("en-US", { timeZone: "America/Los_Angeles", hour: "numeric", minute: "2-digit", timeZoneName: "short" });
      var last = "";
      var tick = function () {
        var t = fmt.format(new Date());
        if (t === last) return;
        last = t;
        clocks.forEach(function (c) { c.textContent = t; });
      };
      tick(); setInterval(tick, 1000);
    } catch (e) {}
  }

  /* ---- Logo slot: hard cut between marks ---- */
  all("[data-slot]").forEach(function (slot) {
    var items = all(".slot__item", slot);
    if (items.length < 2 || reduce) return;
    var at = 0;
    setInterval(function () {
      if (doc.hidden) return;
      items[at].classList.remove("is-on");
      at = (at + 1) % items.length;
      items[at].classList.add("is-on");
    }, 1100);
  });

  /* ---- Image viewer (delegated, so unlocked content works too) ---- */
  var view = doc.querySelector("[data-view]");
  if (view && view.showModal) {
    var shots = [], big = view.querySelector("img"), i = 0;
    var show = function (n) {
      i = (n + shots.length) % shots.length;
      var sel = window.getSelection && getSelection(); if (sel && sel.rangeCount) sel.removeAllRanges();
      big.src = shots[i].getAttribute("data-full");
      big.alt = shots[i].querySelector("img").alt;
    };
    doc.addEventListener("click", function (e) {
      var s = e.target.closest && e.target.closest("[data-full]");
      if (!s) return;
      shots = all("[data-full]");
      show(shots.indexOf(s)); view.showModal();
    });
    view.querySelector("[data-view-prev]").addEventListener("click", function () { show(i - 1); });
    view.querySelector("[data-view-next]").addEventListener("click", function () { show(i + 1); });
    // Anywhere but the photo and its arrows closes the viewer.
    view.addEventListener("click", function (e) { if (e.target !== big && !e.target.closest(".view__btn")) view.close(); });
    view.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") show(i - 1);
      if (e.key === "ArrowRight") show(i + 1);
    });
  }

  /* ---- Clean URLs: section links scroll without leaving #hash in the address ---- */
  var onHome = doc.body.classList.contains("home");
  var jump = function (id, smooth) {
    var t = doc.getElementById(id);
    if (t) t.scrollIntoView({ behavior: smooth && !reduce ? "smooth" : "auto", block: "start" });
  };
  doc.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href*="home#"]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var id = a.getAttribute("href").split("#")[1];
    e.preventDefault();
    if (onHome) { setMenu(false); jump(id, true); return; }
    try { sessionStorage.setItem("goto", id); } catch (x) {}
    location.href = a.getAttribute("href").split("#")[0];
  });
  if (onHome) {
    var goto = location.hash.slice(1);
    try { goto = goto || sessionStorage.getItem("goto"); sessionStorage.removeItem("goto"); } catch (x) {}
    if (location.hash) history.replaceState(null, "", location.pathname + location.search);
    if (goto) requestAnimationFrame(function () { jump(goto, false); });
  }

  /* ---- Password-protected pages: decrypt in the browser ---- */
  var lock = doc.querySelector("[data-lock]");
  if (lock && window.crypto && crypto.subtle) {
    var b64 = function (t) { return Uint8Array.from(atob(t), function (c) { return c.charCodeAt(0); }); };
    var open = function (pw) {
      var enc = new TextEncoder();
      return crypto.subtle.importKey("raw", enc.encode(pw), "PBKDF2", false, ["deriveKey"]).then(function (base) {
        return crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(lock.dataset.salt), iterations: 250000, hash: "SHA-256" },
          base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
      }).then(function (key) {
        return crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(lock.dataset.iv) }, key, b64(lock.dataset.ct));
      }).then(function (buf) {
        doc.querySelector("[data-lock-out]").innerHTML = new TextDecoder().decode(buf);
        lock.remove();
      });
    };
    lock.addEventListener("submit", function (e) {
      e.preventDefault();
      var err = lock.querySelector("[data-lock-err]");
      err.hidden = true;
      open(lock.elements.pw.value).catch(function () { err.hidden = false; lock.elements.pw.select(); });
    });
  }

  /* ---- Email links copy the address instead of opening mail ---- */
  all("[data-copy]").forEach(function (b) {
    var label = b.textContent, t;
    b.addEventListener("click", function (e) {
      if (!(navigator.clipboard && navigator.clipboard.writeText)) return; // falls back to mailto
      e.preventDefault();
      navigator.clipboard.writeText(b.getAttribute("data-copy")).then(function () {
        b.textContent = b.getAttribute("data-copied") || "Copied to clipboard";
        b.classList.add("is-done");
        clearTimeout(t);
        t = setTimeout(function () { b.textContent = label; b.classList.remove("is-done"); }, 1600);
      }, function () { location.href = b.href; });
    });
  });
})();
