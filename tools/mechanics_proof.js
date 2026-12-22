/* Deterministic headless proof: vendor mechanics drive bodies.
   Run: node tools/mechanics_proof.js  (exit 1 on any FAIL) */
"use strict";
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
global.MEndorphinVendor = require(path.join(root, "private-engine/vendor_bridge.js"));
const MECH = require(path.join(root, "private-engine/mechanics.js"));
const JOINTS = ["pelvis","chest","head","shL","elL","haL","shR","elR","haR","hipL","kneeL","footL","hipR","kneeR","footR"];
const MASS = {pelvis:3.2,chest:3,head:1.1,shL:.8,elL:.55,haL:.4,shR:.8,elR:.55,haR:.4,hipL:1,kneeL:.7,footL:.5,hipR:1,kneeR:.7,footR:.5};
let pass = 0, fail = 0; const lines = [];
function check(name, ok, detail) { (ok ? pass++ : fail++); lines.push(`${ok ? "PASS" : "FAIL"} ${name} ${detail || ""}`); }
function makeBody(vx) {
  const p = {}, prev = {}, motorK = {};
  JOINTS.forEach((j, i) => { p[j] = [0, 1 + i * 0.01, 0]; prev[j] = [-vx / 60, p[j][1], 0]; motorK[j] = 0.5; });
  return { p, prev, motorK };
}
function run(env, state, steps) {
  const e = MECH.createEngine({ environment: env });
  const b = makeBody(5.1); // spear charge speed from playable
  const dt = 1 / 240;
  for (let i = 0; i < steps; i++) {
    e.preIntegrate(b, dt, state, MASS);
    for (const j of JOINTS) { const p = b.p[j], pr = b.prev[j];
      const vx = p[0]-pr[0], vy = p[1]-pr[1], vz = p[2]-pr[2];
      pr[0]=p[0]; pr[1]=p[1]; pr[2]=p[2]; p[0]+=vx; p[1]+=vy-12.5*dt*dt; p[2]+=vz; }
  }
  return { x: b.p.pelvis[0], y: b.p.pelvis[1], motorK: b.motorK.pelvis, stats: e.stats };
}
const vac = run("vacuum", "spearRun", 240), atm = run("atmosphere", "spearRun", 240),
      flu = run("fluid", "spearRun", 240), down = run("atmosphere", "down", 240);
check("env drag orders distance vacuum>atmosphere>fluid",
  vac.x > atm.x && atm.x > flu.x, `vac=${vac.x.toFixed(3)} atm=${atm.x.toFixed(3)} fluid=${flu.x.toFixed(3)} m in 1s`);
check("fluid buoyancy raises body vs atmosphere", flu.y > atm.y, `fluid y=${flu.y.toFixed(3)} atm y=${atm.y.toFixed(3)}`);
check("ToriLLE contract stiffens motors (spearRun)", atm.motorK > 0.5, `motorK pelvis=${atm.motorK.toFixed(3)} (base 0.5)`);
check("ToriLLE relax loosens motors (down)", down.motorK < 0.5, `motorK pelvis=${down.motorK.toFixed(3)} (base 0.5)`);
check("stats count every joint/substep", atm.stats.jointsDriven === 240 * 15 && atm.stats.substeps === 240,
  JSON.stringify(atm.stats));
const gs = MECH.createEngine({}).guideStiffness("spear4", 0.5);
check("guide stiffness spear mid atk>def", gs.atk > gs.def, JSON.stringify(gs));
for (const f of ["playable/index.html", "playable3d/index.html"]) {
  const s = fs.readFileSync(path.join(root, f), "utf8");
  check(f + " loads vendor+mechanics before game + hooks substeps",
    s.indexOf("mechanics.js") > -1 && s.indexOf("mechanics.js") < s.indexOf("const JOINTS") &&
    s.includes("MECH.preIntegrate(f.body,h,f.state,MASS)"));
}
check("playable guide stiffness via mechanics",
  fs.readFileSync(path.join(root, "playable/index.html"), "utf8").includes("MECH.guideStiffness"));
console.log(lines.join("\n"));
console.log(`MECHANICS PROOF: ${pass} PASS / ${fail} FAIL`);
process.exit(fail ? 1 : 0);
