/* BLC Roofing landing page: interactions, lead form, Meta Pixel. No dependencies. */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.add("js");
  var CFG = window.BLC_CONFIG || {};
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Attribution: keep UTM / fbclid for the whole visit ---------- */
  var ATTR_KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "fbclid"];
  var attribution = {};
  try {
    var qs = new URLSearchParams(location.search);
    var saved = JSON.parse(sessionStorage.getItem("blc_attr") || "{}");
    ATTR_KEYS.forEach(function (k) { attribution[k] = qs.get(k) || saved[k] || ""; });
    sessionStorage.setItem("blc_attr", JSON.stringify(attribution));
  } catch (e) { /* private mode: ignore */ }

  function readCookie(name) {
    var m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
    return m ? decodeURIComponent(m[1]) : "";
  }

  /* ---------- Meta Pixel (loads only when an ID is configured) ---------- */
  var pixelOn = /^\d{6,20}$/.test(CFG.metaPixelId || "");
  if (pixelOn) {
    /* Standard Meta snippet, deferred until the page is idle so it never blocks first paint */
    var loadPixel = function () {
      !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); }; if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0"; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s); }(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
      window.fbq("init", CFG.metaPixelId);
      window.fbq("track", "PageView");
    };
    if ("requestIdleCallback" in window) requestIdleCallback(loadPixel, { timeout: 2500 }); else setTimeout(loadPixel, 1200);
  }
  function track(event, params, eventId, custom) {
    if (!pixelOn || !window.fbq) return;
    window.fbq(custom ? "trackCustom" : "track", event, params || {}, eventId ? { eventID: eventId } : undefined);
  }
  function uid() { return "blc-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10); }

  /* Click tracking: calls and CTAs */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-track]");
    if (!a) return;
    var kind = a.getAttribute("data-track"), loc = a.getAttribute("data-loc") || "";
    if (kind === "call") track("Contact", { content_name: "phone_call", content_category: loc });
    else if (kind === "cta") track("CTAClick", { location: loc }, null, true);
    else if (kind === "instagram") track("InstagramClick", {}, null, true);
    else if (kind === "directions") track("FindLocation", {});
  });

  /* ---------- Year ---------- */
  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();

  /* ---------- Scroll reveal ---------- */
  var reveals = document.querySelectorAll(".reveal");
  if (!("IntersectionObserver" in window) || reduceMotion) {
    reveals.forEach(function (el) { el.classList.add("is-in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  }

  /* ---------- Before / After ---------- */
  /*
   * One entry per real project. Tabs only appear when two or more projects have
   * their OWN photo pair (never label one photo set with several places).
   * Add real pairs like:
   * { id: "norton", label: "Norton", location: "Norton, OH", systems: "...", outcome: "...",
   *   before: "/assets/img/norton-before.webp", after: "/assets/img/norton-after.webp",
   *   beforeAlt: "...", afterAlt: "..." }
   */
  var PROJECTS = [
    {
      id: "sample",
      label: "Full exterior",
      location: "Northeast Ohio (illustration)",
      systems: "Class 4 shingles, gutters, soffit & fascia",
      outcome: "Worn, leaking roof replaced with a complete water-tight system.",
      before: "/assets/img/before.svg",
      after: "/assets/img/after.svg",
      beforeAlt: "Before: worn roof with missing shingles, moss and a sagging gutter",
      afterAlt: "After: new charcoal shingle roof with white gutters and fascia"
    }
  ];

  var frame = document.querySelector(".ba__frame");
  if (frame) {
    var range = frame.querySelector(".ba__range");
    var imgAfter = frame.querySelector(".ba__img--after");
    var imgBefore = frame.querySelector(".ba__before .ba__img");
    var tabs = document.querySelector(".ba-tabs");
    var setPos = function (v) { frame.style.setProperty("--pos", v + "%"); };

    range.addEventListener("input", function () { frame.classList.remove("nudge"); setPos(range.value); });

    var showProject = function (p) {
      imgBefore.src = p.before; imgBefore.alt = p.beforeAlt;
      imgAfter.src = p.after; imgAfter.alt = p.afterAlt;
      document.querySelector('[data-ba="location"]').textContent = p.location;
      document.querySelector('[data-ba="systems"]').textContent = p.systems;
      document.querySelector('[data-ba="outcome"]').textContent = p.outcome;
      range.value = 50; setPos(50);
    };

    var uniquePairs = {};
    PROJECTS.forEach(function (p) { uniquePairs[p.before + "|" + p.after] = 1; });
    if (PROJECTS.length > 1 && Object.keys(uniquePairs).length === PROJECTS.length) {
      tabs.hidden = false;
      PROJECTS.forEach(function (p, i) {
        var b = document.createElement("button");
        b.type = "button"; b.setAttribute("role", "tab"); b.textContent = p.label;
        b.setAttribute("aria-selected", i === 0 ? "true" : "false");
        b.addEventListener("click", function () {
          tabs.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-selected", "false"); });
          b.setAttribute("aria-selected", "true");
          showProject(p);
          track("ProjectTab", { project: p.id }, null, true);
        });
        tabs.appendChild(b);
      });
    }
    showProject(PROJECTS[0]);

    /* Visible cue that the slider moves: one nudge when it scrolls into view */
    if ("IntersectionObserver" in window) {
      var seen = false;
      var bio = new IntersectionObserver(function (en) {
        if (en[0].isIntersecting && !seen) {
          seen = true; bio.disconnect();
          track("ViewBeforeAfter", {}, null, true);
          if (!reduceMotion && window.CSS && CSS.registerProperty !== undefined) {
            setTimeout(function () { frame.classList.add("nudge"); }, 400);
            frame.addEventListener("animationend", function () { frame.classList.remove("nudge"); }, { once: true });
          }
        }
      }, { threshold: 0.6 });
      bio.observe(frame);
    }
  }

  /* ---------- Hail animation: only runs while visible (saves battery) ---------- */
  var impact = document.querySelector(".impact");
  if (impact && "IntersectionObserver" in window && !reduceMotion) {
    new IntersectionObserver(function (en) {
      impact.classList.toggle("is-playing", en[0].isIntersecting);
    }, { threshold: 0.2 }).observe(impact);
  }

  /* ---------- Sticky mobile bar: hide while the form is on screen ---------- */
  var mbar = document.querySelector(".mbar");
  var formSec = document.getElementById("inspection");
  if (mbar && formSec && "IntersectionObserver" in window) {
    new IntersectionObserver(function (en) {
      mbar.classList.toggle("is-hidden", en[0].isIntersecting);
    }, { threshold: 0.15 }).observe(formSec);
  }

  /* ---------- Lead form ---------- */
  var form = document.getElementById("lead-form");
  if (!form) return;
  var btn = form.querySelector('button[type="submit"]');
  var errBox = form.querySelector(".form__error");
  var started = false;
  var loadedAt = Date.now();

  form.addEventListener("focusin", function () {
    if (started) return; started = true;
    track("FormStart", {}, null, true);
  });

  /* Format phone as (330) 123-4567 while typing */
  var phone = form.elements.phone;
  phone.addEventListener("input", function () {
    var d = phone.value.replace(/\D/g, "");
    if (d.length === 11 && d[0] === "1") d = d.slice(1);
    d = d.slice(0, 10);
    var out = d;
    if (d.length > 6) out = "(" + d.slice(0, 3) + ") " + d.slice(3, 6) + "-" + d.slice(6);
    else if (d.length > 3) out = "(" + d.slice(0, 3) + ") " + d.slice(3);
    else if (d.length > 0) out = "(" + d;
    phone.value = out;
  });

  var rules = {
    name: function (v) { return v.trim().length >= 2 ? "" : "Please enter your name."; },
    phone: function (v) { return v.replace(/\D/g, "").length === 10 ? "" : "Please enter a 10-digit phone number."; },
    address: function (v) { return v.trim().length >= 3 ? "" : "Please enter the property address or city."; }
  };
  function check(name) {
    var input = form.elements[name], field = input.closest(".field");
    var msg = rules[name](input.value);
    field.classList.toggle("has-error", !!msg);
    input.setAttribute("aria-invalid", msg ? "true" : "false");
    field.querySelector(".field__err").textContent = msg;
    return !msg;
  }
  Object.keys(rules).forEach(function (n) {
    form.elements[n].addEventListener("blur", function () { if (form.elements[n].value) check(n); });
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    errBox.hidden = true;
    var ok = true, firstBad = null;
    Object.keys(rules).forEach(function (n) { if (!check(n)) { ok = false; firstBad = firstBad || form.elements[n]; } });
    if (!ok) { firstBad.focus(); return; }

    /* Bots: honeypot filled, or submitted faster than a human could type */
    if (form.elements.company.value || Date.now() - loadedAt < 2500) { showDone(); return; }

    var eventId = uid();
    var payload = {
      name: form.elements.name.value.trim(),
      phone: form.elements.phone.value.trim(),
      address: form.elements.address.value.trim(),
      service: form.elements.service.value,
      notes: form.elements.notes.value.trim(),
      submitted_at: new Date().toISOString(),
      page_url: location.href,
      referrer: document.referrer || "",
      /* For Meta Conversions API deduplication (send the same event_id server-side) */
      meta_event_id: eventId,
      fbp: readCookie("_fbp"),
      fbc: readCookie("_fbc") || (attribution.fbclid ? "fb.1." + Date.now() + "." + attribution.fbclid : ""),
      user_agent: navigator.userAgent
    };
    ATTR_KEYS.forEach(function (k) { payload[k] = attribution[k] || ""; });

    var webhook = (form.getAttribute("data-webhook-url") || "").trim();
    if (!webhook) {
      /* Never pretend a lead was sent. Without a webhook, ask them to call. */
      console.warn("[BLC] No webhook configured: set webhookUrl in site.config.json and rebuild.");
      fail();
      return;
    }

    btn.disabled = true; form.classList.add("is-sending");
    var ctrl = "AbortController" in window ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 15000);

    fetch(webhook, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: ctrl ? ctrl.signal : undefined
    }).then(function (res) {
      clearTimeout(timer);
      if (!res.ok) throw new Error("HTTP " + res.status);
      track("Lead", { content_name: payload.service, content_category: "roof_inspection", currency: "USD", value: 0 }, eventId);
      showDone(payload.name);
    }).catch(function (err) {
      clearTimeout(timer);
      console.error("[BLC] Lead send failed:", err);
      fail();
    }).finally(function () {
      btn.disabled = false; form.classList.remove("is-sending");
    });
  });

  function fail() {
    errBox.hidden = false;
    track("LeadSendFailed", {}, null, true);
  }
  function showDone(name) {
    var first = (name || "").split(/\s+/)[0];
    if (first) form.querySelector("[data-first-name]").textContent = first;
    form.querySelector('[data-state="form"]').hidden = true;
    var done = form.querySelector('[data-state="done"]');
    done.hidden = false;
    done.focus();
    if (history.replaceState) history.replaceState(null, "", "#thank-you");
  }
})();
