/* Tessera Tools — calculators. No network, no storage, no dependencies. */
(function () {
  'use strict';

  var SYMBOL = { USD: '$', GBP: '£', EUR: '€', CAD: '$', AUD: '$', NZD: '$', SGD: '$', INR: '₹', JPY: '¥', KRW: '₩' };

  function fmt(n, cur) {
    if (!isFinite(n)) return '—';
    try {
      return new Intl.NumberFormat('en-US', {
        style: 'currency', currency: cur || 'USD',
        maximumFractionDigits: Math.abs(n) < 100 ? 2 : 0
      }).format(n);
    } catch (e) {
      return SYMBOL[cur || 'USD'] + Math.round(n).toLocaleString('en-US');
    }
  }
  function pct(x) { return (x * 100).toFixed(Math.abs(x * 100 % 1) < 0.05 ? 0 : 1) + '%'; }
  function el(id) { return document.getElementById(id); }
  function val(id, dflt) {
    var e = el(id);
    if (!e) return dflt;
    var n = parseFloat(String(e.value).replace(/[^0-9.\-]/g, ''));
    return isFinite(n) ? n : dflt;
  }
  function text(id, s) { var e = el(id); if (e) e.textContent = s; }
  function clamp(n, lo, hi) { return Math.max(lo, Math.min(hi, n)); }

  /* ---------------------------------------------------------------- rate */

  function computeRate(inp) {
    var taxF = clamp((inp.tax || 0) / 100, 0, 0.95);
    var bufferF = clamp((inp.buffer || 0) / 100, 0, 5);
    var income = Math.max(0, inp.income || 0);
    var overhead = Math.max(0, inp.overhead || 0);
    var hours = Math.max(0, inp.billable || 0) * Math.max(0, inp.weeks || 0);
    var revenue = (income + overhead) / (1 - taxF);
    var withBuffer = revenue * (1 + bufferF);
    var rate = hours > 0 ? withBuffer / hours : 0;
    var floor = hours > 0 ? revenue / hours : 0;
    return {
      hours: hours,
      revenue: revenue,
      revenueWithBuffer: withBuffer,
      rate: rate,
      floor: floor,
      premium: rate * 1.25,
      day: rate * Math.max(1, inp.dayHours || 8),
      week: rate * Math.max(0, inp.billable || 0),
      month: withBuffer / 12,
      allHours: hours > 0 ? withBuffer / (Math.max(0, inp.weeks || 0) * 40) : 0,
      effectiveTax: taxF
    };
  }

  function rateUI() {
    var box = document.querySelector('[data-calc="rate"]');
    if (!box) return;
    var curSel = el('r_currency');

    function draw() {
      var cur = curSel ? curSel.value : 'USD';
      box.querySelectorAll('[data-cur]').forEach(function (s) { s.textContent = SYMBOL[cur] || '$'; });
      var r = computeRate({
        income: val('r_income', 60000),
        overhead: val('r_overhead', 6000),
        tax: val('r_tax', 30),
        billable: val('r_billable', 25),
        weeks: val('r_weeks', 46),
        dayHours: val('r_day', 8),
        buffer: val('r_buffer', 10)
      });
      var big = el('r_rate');
      if (big) big.innerHTML = (r.hours > 0 ? fmt(r.rate, cur) : '—') + '<span class="u">/ hour</span>';
      text('r_sub', 'Day rate ' + fmt(r.day, cur) + ' · week rate ' + fmt(r.week, cur) + ' · month ' + fmt(r.month, cur));
      text('r_floor', fmt(r.floor, cur) + ' / hour');
      text('r_premium', fmt(r.premium, cur) + ' / hour');
      text('r_revenue', fmt(r.revenueWithBuffer, cur));
      text('r_hours', Math.round(r.hours).toLocaleString('en-US') + ' h');
      text('r_month', fmt(r.month, cur) + ' / month');
      text('r_allhours', fmt(r.allHours, cur) + ' / hour');
      text('r_formula',
        'Formula: (' + fmt(val('r_income', 0), cur) + ' + ' + fmt(val('r_overhead', 0), cur) + ') ÷ ' +
        (1 - r.effectiveTax).toFixed(2) + ' = ' + fmt(r.revenue, cur) + ' before the buffer; × ' +
        (1 + clamp(val('r_buffer', 0) / 100, 0, 5)).toFixed(2) + ' = ' + fmt(r.revenueWithBuffer, cur) +
        ' ÷ ' + Math.round(r.hours) + ' billable hours = ' + fmt(r.rate, cur) + ' per hour. Figures are rounded for display.');
    }
    box.addEventListener('input', draw);
    box.addEventListener('change', draw);
    draw();
  }

  /* ---------------------------------------------------------------- tax */

  var P2026 = {
    year: 2026,
    std: { single: 16100, mfj: 32200, hoh: 24150 },
    ssBase: 184500,
    ssRate: 0.124,
    medRate: 0.029,
    addlThr: { single: 200000, mfj: 250000, hoh: 200000 },
    addlRate: 0.009,
    seFactor: 0.9235,
    qbi: 0.20,
    brackets: {
      single: [[12400, .10], [50400, .12], [105700, .22], [201775, .24], [256225, .32], [640600, .35], [Infinity, .37]],
      mfj: [[24800, .10], [100800, .12], [211400, .22], [403550, .24], [512450, .32], [768700, .35], [Infinity, .37]],
      hoh: [[17700, .10], [67450, .12], [105700, .22], [201750, .24], [256200, .32], [640600, .35], [Infinity, .37]]
    }
  };

  function bracketTax(taxable, table) {
    var tax = 0, lower = 0, rows = [];
    for (var i = 0; i < table.length; i++) {
      var upper = table[i][0], rate = table[i][1];
      if (taxable <= lower) break;
      var top = Math.min(taxable, upper);
      var part = (top - lower) * rate;
      tax += part;
      rows.push({ from: lower, to: top, rate: rate, amount: part });
      lower = upper;
      if (taxable <= upper) break;
    }
    return { tax: tax, rows: rows };
  }

  function computeTax(profitIn, filing, stateRatePct) {
    var profit = Math.max(0, profitIn || 0);
    filing = P2026.brackets[filing] ? filing : 'single';
    var table = P2026.brackets[filing];
    var seBase = profit >= 400 ? profit * P2026.seFactor : 0;
    var ssTax = Math.min(seBase, P2026.ssBase) * P2026.ssRate;
    var medTax = seBase * P2026.medRate;
    var addlMed = Math.max(0, seBase - P2026.addlThr[filing]) * P2026.addlRate;
    var seTax = ssTax + medTax + addlMed;
    var halfSE = seTax / 2;
    var agi = profit - halfSE;
    var std = P2026.std[filing];
    var qbi = Math.min(P2026.qbi * Math.max(0, agi), P2026.qbi * Math.max(0, agi - std));
    var taxable = Math.max(0, agi - std - qbi);
    var br = bracketTax(taxable, table);
    var stateTax = taxable * clamp((stateRatePct || 0) / 100, 0, 0.2);
    var total = br.tax + seTax + stateTax;
    var marginal = 0.10;
    for (var i = 0; i < table.length; i++) { if (taxable <= table[i][0]) { marginal = table[i][1]; break; } }
    return {
      profit: profit, seBase: seBase, ssTax: ssTax, medTax: medTax, addlMed: addlMed, seTax: seTax,
      halfSE: halfSE, agi: agi, std: std, qbi: qbi, taxable: taxable, federal: br.tax,
      stateTax: stateTax, total: total, marginal: marginal,
      effective: profit > 0 ? total / profit : 0
    };
  }

  function taxUI() {
    var box = document.querySelector('[data-calc="tax"]');
    if (!box) return;
    function draw() {
      var filingEl = el('t_filing');
      var filing = filingEl ? filingEl.value : 'single';
      var t = computeTax(val('t_profit', 85000), filing, val('t_state', 0));
      var paid = Math.max(0, val('t_paid', 0));
      var prior = val('t_prior', NaN);
      var highAgi = el('t_prior_agi') && el('t_prior_agi').value === 'yes';
      var perQ = t.total / 4;

      var big = el('t_total');
      if (big) big.innerHTML = fmt(t.total, 'USD') + '<span class="u">total tax</span>';
      text('t_perq', fmt(perQ, 'USD') + ' per quarter · ' + pct(t.effective) + ' of profit · marginal ' + pct(t.marginal));
      text('t_se', fmt(t.seTax, 'USD'));
      text('t_halfse', '−' + fmt(t.halfSE, 'USD'));
      text('t_std', '−' + fmt(t.std, 'USD'));
      text('t_qbi', '−' + fmt(t.qbi, 'USD'));
      text('t_taxable', fmt(t.taxable, 'USD'));
      text('t_fed', fmt(t.federal, 'USD'));
      text('t_state_out', fmt(t.stateTax, 'USD'));
      text('t_q1', fmt(perQ, 'USD'));
      text('t_q2', fmt(perQ, 'USD'));
      text('t_q3', fmt(perQ, 'USD'));
      text('t_q4', fmt(perQ, 'USD'));

      var note;
      if (t.profit < 400) {
        note = 'Net earnings below $400 carry no self-employment tax, and at this level there is usually no federal income tax to prepay.';
      } else if (isFinite(prior) && prior > 0) {
        var target = Math.min(0.9 * t.total, prior * (highAgi ? 1.10 : 1.00));
        var left = Math.max(0, target - paid);
        note = 'Safe harbour: pay the smaller of 90% of this year (' + fmt(0.9 * t.total, 'USD') + ') or ' +
          (highAgi ? '110%' : '100%') + ' of last year (' + fmt(prior * (highAgi ? 1.10 : 1.00), 'USD') + ') = ' +
          fmt(target, 'USD') + ' for the year, ' + fmt(target / 4, 'USD') + ' an installment. ' +
          (left > 0 ? 'You have ' + fmt(paid, 'USD') + ' in, so ' + fmt(left, 'USD') + ' remains.' : 'You have already met it.');
      } else {
        note = 'Without last year\'s tax figure the target is 100% of this year\'s estimate: ' + fmt(t.total, 'USD') +
          ', or ' + fmt(perQ, 'USD') + ' per installment.' + (paid > 0 ? ' ' + fmt(paid, 'USD') + ' already sent leaves ' + fmt(Math.max(0, t.total - paid), 'USD') + '.' : '');
      }
      note += ' Federal only; state tax is your own percentage. Not tax advice.';
      text('t_note', note);
    }
    box.addEventListener('input', draw);
    box.addEventListener('change', draw);
    draw();
  }

  /* ---------------------------------------------------------------- quote */

  function computeQuote(inp) {
    var hours = Math.max(0, inp.hours || 0);
    var contF = clamp((inp.contingency || 0) / 100, 0, 1);
    var qh = hours * (1 + contF);
    var labour = qh * Math.max(0, inp.rate || 0);
    var mat = Math.max(0, inp.materials || 0);
    var subtotal = labour + mat;
    var disc = subtotal * clamp((inp.discount || 0) / 100, 0, 0.9);
    var base = subtotal - disc;
    var tax = base * clamp((inp.tax || 0) / 100, 0, 0.4);
    var total = base + tax;
    var dep = total * clamp((inp.deposit || 0) / 100, 0, 1);
    return {
      hours: qh, labour: labour, materials: mat, subtotal: subtotal, discount: disc,
      tax: tax, total: total, deposit: dep, balance: total - dep,
      effective: qh > 0 ? Math.max(0, (base - mat) / qh) : 0
    };
  }

  function quoteUI() {
    var box = document.querySelector('[data-calc="quote"]');
    if (!box) return;
    var curSel = el('q_currency');
    function draw() {
      var cur = curSel ? curSel.value : 'USD';
      box.querySelectorAll('[data-cur]').forEach(function (s) { s.textContent = SYMBOL[cur] || '$'; });
      var inp = {
        hours: val('q_hours', 40), rate: val('q_rate', 85), contingency: val('q_cont', 10),
        materials: val('q_mat', 0), discount: val('q_disc', 0), tax: val('q_tax', 0), deposit: val('q_dep', 50)
      };
      var q = computeQuote(inp);
      var big = el('q_total');
      if (big) big.innerHTML = fmt(q.total, cur) + '<span class="u">quote total</span>';
      text('q_deposit', 'Deposit ' + fmt(q.deposit, cur) + ' · balance ' + fmt(q.balance, cur));
      text('q_qh', Math.round(q.hours) + ' h');
      text('q_labour', fmt(q.labour, cur));
      text('q_matout', fmt(q.materials, cur));
      text('q_discount', q.discount > 0 ? '−' + fmt(q.discount, cur) : fmt(0, cur));
      text('q_taxout', fmt(q.tax, cur));
      text('q_depout', fmt(q.deposit, cur));
      text('q_bal', fmt(q.balance, cur));
      text('q_eff', fmt(q.effective, cur) + ' / hour');

      var note = 'Hours ' + Math.round(inp.hours) + ' × ' + (1 + clamp(inp.contingency / 100, 0, 1)).toFixed(2) +
        ' = ' + Math.round(q.hours) + ' quoted hours × ' + fmt(inp.rate, cur) + ' = ' + fmt(q.labour, cur) + '. ';
      if (inp.deposit <= 0) note += 'No deposit means you fund the work until delivery — 30–50% is usual.';
      else if (inp.deposit < 25) note += 'A deposit under 25% rarely filters out clients who were never going to pay.';
      else note += 'Say in the contract what happens to the deposit if the project is cancelled.';
      if (inp.contingency <= 0) note += ' Add a contingency: briefs grow.';
      text('q_note', note);
    }
    box.addEventListener('input', draw);
    box.addEventListener('change', draw);
    draw();
  }

  function init() {
    rateUI();
    taxUI();
    quoteUI();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  window.TesseraCalc = { computeRate: computeRate, computeTax: computeTax, computeQuote: computeQuote, P2026: P2026 };
})();
