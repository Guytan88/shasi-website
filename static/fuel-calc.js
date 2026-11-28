// Fuel cost calculator. Shared by shasi.co.il and shasi.app; everything
// language- or unit-specific comes from the JSON in #fuel-config.
(function () {
  "use strict";

  var cfg = JSON.parse(document.getElementById("fuel-config").textContent);
  var t = cfg.t;
  var form = document.getElementById("fuel-form");
  var out = document.getElementById("fuel-result");
  var f = {
    distance: document.getElementById("fuel-distance"),
    round: document.getElementById("fuel-round"),
    unit: document.getElementById("fuel-unit"),
    consumption: document.getElementById("fuel-consumption"),
    price: document.getElementById("fuel-price"),
    people: document.getElementById("fuel-people"),
  };
  var KM_PER_MI = 1.609344;
  var L_PER_GAL = 3.785411784;
  var units = {};
  cfg.units.forEach(function (u) { units[u.id] = u; });
  var current = f.unit.value;
  var interacted = false;
  var barShown = false;

  function num(el) {
    var v = parseFloat(String(el.value).replace(",", "."));
    return isFinite(v) && v > 0 ? v : null;
  }
  function imperial(id) { return units[id].system === "us"; }
  function fmt(v, digits) {
    return new Intl.NumberFormat(cfg.locale, { maximumFractionDigits: digits, minimumFractionDigits: 0 }).format(v);
  }
  function money(v, unitId) {
    var cur = units[unitId].currency;
    if (cur) {
      return new Intl.NumberFormat(cfg.locale, { style: "currency", currency: cur, maximumFractionDigits: v < 100 ? 2 : 0 }).format(v);
    }
    return fmt(v, v < 100 ? 2 : 0);
  }
  function esc(v) {
    return String(v).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function round1(v) { return Math.round(v * 10) / 10; }
  function round2(v) { return Math.round(v * 100) / 100; }

  /** Consumption in km per liter, whatever the unit. */
  function toKmpl(v, id) {
    if (id === "l100") return 100 / v;
    if (id === "mpg") return (v * KM_PER_MI) / L_PER_GAL;
    return v;
  }
  function fromKmpl(v, id) {
    if (id === "l100") return 100 / v;
    if (id === "mpg") return (v * L_PER_GAL) / KM_PER_MI;
    return v;
  }

  /** Changing units converts what's already typed instead of making it wrong. */
  function onUnitChange() {
    var next = f.unit.value;
    var c = num(f.consumption);
    if (c) f.consumption.value = round1(fromKmpl(toKmpl(c, current), next));
    if (imperial(current) !== imperial(next)) {
      var d = num(f.distance);
      var p = num(f.price);
      var toUs = imperial(next);
      if (d) f.distance.value = Math.round(toUs ? d / KM_PER_MI : d * KM_PER_MI);
      if (p) f.price.value = round2(toUs ? p * L_PER_GAL : p / L_PER_GAL);
    }
    current = next;
    labels();
    calc();
  }

  function labels() {
    var u = units[current];
    document.getElementById("fuel-distance-unit").textContent = u.dist;
    document.getElementById("fuel-price-unit").textContent = u.priceLabel;
  }

  function row(label, value) {
    return "<div><dt>" + esc(label) + "</dt><dd>" + value + "</dd></div>";
  }

  function calc() {
    var u = units[current];
    var d = num(f.distance);
    var c = num(f.consumption);
    var p = num(f.price);
    var people = Math.max(1, parseInt(f.people.value, 10) || 1);
    if (!d || !c) {
      out.innerHTML = '<div class="res-loading">' + esc(t.fill) + "</div>";
      return;
    }
    var dist = d * (f.round.checked ? 2 : 1);
    var volume = current === "l100" ? (dist * c) / 100 : dist / c;
    var rows = row(t.distance, esc(fmt(dist, 0) + " " + u.dist)) +
      row(t.fuel, esc(fmt(volume, 1) + " " + u.vol));
    var big;
    if (p) {
      var cost = volume * p;
      big = '<p class="fuel-big">' + esc(money(cost, current)) + "</p>" +
        '<p class="res-sub">' + esc(f.round.checked ? t.totalRound : t.total) + "</p>";
      if (people > 1) rows += row(t.perPerson.replace("{n}", people), "<strong>" + esc(money(cost / people, current)) + "</strong>");
      rows += row(t.perDist.replace("{unit}", u.dist1), esc(money(cost / dist, current)));
      rows += row(t.monthly, esc(money(cost * 22, current)));
    } else {
      big = '<p class="fuel-big">' + esc(fmt(volume, 1) + " " + u.vol) + "</p>" +
        '<p class="res-sub">' + esc(t.noPrice) + "</p>";
    }
    var promo = window.ShasiPromo ? window.ShasiPromo.remindButton(t.remind) : "";
    out.innerHTML = '<div class="res-card fuel-card">' + big + '<dl class="kv">' + rows + "</dl>" +
      '<p class="res-note">' + esc(t.note) + "</p>" + promo + "</div>";

    if (interacted && !barShown && p && window.ShasiPromo) {
      barShown = true;
      window.ShasiPromo.showBar(t.bar);
    }
  }

  form.addEventListener("submit", function (e) { e.preventDefault(); interacted = true; calc(); });
  form.addEventListener("input", function (e) {
    if (e.target === f.unit) return;
    interacted = true;
    calc();
  });
  f.unit.addEventListener("change", function () { interacted = true; onUnitChange(); });
  labels();
  calc();
})();
