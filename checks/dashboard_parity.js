// Parity test: the dashboard's in-browser rule against the Python rule in dashboard_build.py.
// Usage: node checks/dashboard_parity.js   (needs only dashboard.html and checks/fixtures.json)
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "dashboard.html"), "utf8");
const fx = JSON.parse(fs.readFileSync(path.join(__dirname, "fixtures.json"), "utf8"));
const logic = html.match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
const data = JSON.parse(html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const sandbox = { module: { exports: {} } };
vm.runInNewContext(logic, sandbox);
const L = sandbox.module.exports;

let n = 0;
const fails = [];
const eq = (what, got, want, tol = 0) => {
  n++;
  const ok = tol ? Math.abs(got - want) <= tol : got === want;
  if (!ok) fails.push(`${what}: page ${got}, Python ${want}`);
};
const iso = di => new Date(Date.UTC(2014, 0, 1) + di * 864e5).toISOString().slice(0, 10);
const keys = alarms => alarms.map(a => `${a.g}|${iso(a.di)}`).sort().join(",");

const rows = L.prepare(data.series, data.meta.window, data.meta.minBaseUnits);
const sig = L.sigmaZ(rows, data.meta.minMR), fac = L.factors(rows);
const one = Object.fromEntries(Object.keys(sig).map(g => [g, 1]));
for (const [g, v] of Object.entries(fx.sigma)) eq(`sigma_z group ${g}`, sig[g], v, 1e-12);
for (const k of ["platform", "mix"]) fx.factors[k].forEach((v, w) => eq(`${k} factor ${w}`, fac[k][w], v, 1e-12));
eq("weeks", L.weeks(rows), fx.weeks, 1e-12);

for (const c of fx.cases) {
  const tag = JSON.stringify(c.p), alarms = L.flags(rows, sig, fac, c.p);
  eq(`alarms ${tag}`, keys(alarms), c.alarms.join(","));
  eq(`all-dates alarms ${tag}`, keys(L.flags(rows, sig, fac, c.p, true)), c.every.join(","));
  eq(`platform reviews ${tag}`, JSON.stringify(L.clusters(alarms).map(r => [r.start, r.opens, r.end, r.n, r.groups])), JSON.stringify(c.clusters));
  eq(`eligible group-days ${tag}`, L.eligible(rows, c.p.minUnits), c.eligible);
  // the page's normal tail is an approximation (|error| < 1.5e-7 per group-day), hence the tolerance
  eq(`expected from chance ${tag}`, L.eligible(rows, c.p.minUnits) * L.tail(c.p.k), c.noise, 1e-3);
}
for (const k of [2, 2.5, 3, 3.5, 4]) {
  const c = L.caught(rows, sig, k), c1 = L.caught(rows, one, k);
  for (const g of Object.keys(fx.caught)) {
    eq(`caught group ${g} k ${k}`, c[g].pp, fx.caught[g][String(k)][0], 1e-9);
    eq(`caught group ${g} k ${k}, no noise correction`, c1[g].pp, fx.caught[g][String(k)][1], 1e-9);
  }
}
// The memo's cluster rule at the memo's settings: one platform review from 2 Sep 2015 holding the 10 September alarms.
const cl = L.clusters(L.flags(rows, sig, fac, data.defaults));
eq("platform reviews at the memo's settings", cl.length, 1);
eq("review opens on 2 Sep 2015 (memo)", cl.length ? iso(cl[0].opens) : "", "2015-09-02");
eq("review holds the 10 September alarms", cl.length ? cl[0].n : 0, 10);

if (fails.length) {
  console.error(`FAIL ${fails.length} of ${n}`);
  fails.slice(0, 20).forEach(f => console.error("  " + f));
  process.exit(1);
}
console.log(`PASS ${n}/${n}: the page's rule matches dashboard_build.py on ${fx.cases.length} settings`);
