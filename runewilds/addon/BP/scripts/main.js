import { world, system } from "@minecraft/server";
import { DATA } from "./data.js";
system.runTimeout(() => {
  const d = world.getDimension("overworld");
  let ok = 0;
  for (const id in DATA) {
    try { const e = d.spawnEntity("rw:" + id, { x: 5, y: -59, z: 5 }); if (e.isValid) ok++; e.setProperty("rw:act", 1); e.triggerEvent("rw:hold"); e.triggerEvent("rw:free"); e.remove(); } catch (x) { console.error("[test] FAIL spawn " + id + " " + x); }
  }
  console.warn("[test] PASS spawned " + ok);
}, 200);
