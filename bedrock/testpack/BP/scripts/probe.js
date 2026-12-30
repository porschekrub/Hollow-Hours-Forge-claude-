// CI only: asks the game how it turns its redstone blocks (which state value faces where).   scriptevent hhtest:probe
import { world, system, BlockPermutation, ItemStack } from "@minecraft/server";
const log = (s) => console.warn("[probe] " + s);
const wait = (t) => new Promise((r) => system.runTimeout(r, t));
const V = { down: [0, -1, 0], up: [0, 1, 0], north: [0, 0, -1], south: [0, 0, 1], west: [-1, 0, 0], east: [1, 0, 0] };
const D = () => world.getDimension("overworld");
const B = (p, d) => D().getBlock(d ? { x: p.x + V[d][0], y: p.y + V[d][1], z: p.z + V[d][2] } : p);
const set = (p, d, id, st) => { const b = B(p, d); b.setPermutation(st ? BlockPermutation.resolve("minecraft:" + id, st) : BlockPermutation.resolve("minecraft:" + id)); return b; };
const clear = (p) => { for (let x = -3; x <= 3; x++) for (let y = -2; y <= 3; y++) for (let z = -3; z <= 3; z++) D().getBlock({ x: p.x + x, y: p.y + y, z: p.z + z }).setType("minecraft:air"); };
const id = (b) => b.typeId.replace("minecraft:", "");
const items = (p) => D().getEntities({ type: "minecraft:item", location: { x: p.x + 0.5, y: p.y + 0.5, z: p.z + 0.5 }, maxDistance: 4 });

export async function probe(o) {
  let n = 0;
  const spot = () => { const i = n++; const p = { x: o.x + (i % 8) * 8, y: o.y, z: o.z + Math.floor(i / 8) * 8 }; clear(p); return p; };
  const jobs = [];
  const run = (name, fn) => jobs.push(fn(spot()).then((r) => log(name + " -> " + r)).catch((e) => log(name + " !! " + e)));
  for (const k of [0, 1, 2, 3, 4, 5]) {
    run("piston facing_direction=" + k, async (p) => {
      set(p, null, "piston", { facing_direction: k }); await wait(4);
      set(p, k === 1 ? "down" : "up", "redstone_block"); await wait(12);
      return Object.keys(V).filter((d) => /arm/.test(id(B(p, d)))).join(",") || "no arm; " + Object.keys(V).map((d) => d + "=" + id(B(p, d))).join(" ");
    });
    run("sticky_piston facing_direction=" + k, async (p) => {
      set(p, null, "sticky_piston", { facing_direction: k }); await wait(4);
      set(p, k === 1 ? "down" : "up", "redstone_block"); await wait(12);
      return Object.keys(V).filter((d) => /arm/.test(id(B(p, d)))).join(",") || "no arm; " + Object.keys(V).map((d) => d + "=" + id(B(p, d))).join(" ");
    });
    run("dispenser facing_direction=" + k, async (p) => {
      set(p, null, "dispenser", { facing_direction: k }); await wait(2);
      B(p).getComponent("minecraft:inventory").container.setItem(0, new ItemStack("minecraft:cobblestone", 1));
      set(p, k === 1 ? "down" : "up", "redstone_block"); await wait(8);
      return items(p).map((e) => [e.location.x - p.x, e.location.y - p.y, e.location.z - p.z].map((v) => v.toFixed(1)).join(" ")).join(" | ") || "nothing";
    });
    run("hopper facing_direction=" + k, async (p) => {
      set(p, null, "hopper", { facing_direction: k });
      for (const d of ["down", "north", "south", "west", "east"]) set(p, d, "barrel");
      await wait(2);
      B(p).getComponent("minecraft:inventory").container.setItem(0, new ItemStack("minecraft:cobblestone", 1)); await wait(20);
      return ["down", "north", "south", "west", "east"].filter((d) => B(p, d).getComponent("minecraft:inventory").container.getItem(0)).join(",") || "none";
    });
    run("stone_button facing_direction=" + k, async (p) => {
      for (const d in V) set(p, d, "stone");
      set(p, null, "stone_button", { facing_direction: k }); await wait(2);
      const out = [];
      for (const d in V) { set(p, d, "air"); await wait(3); if (id(B(p)) !== "stone_button") { out.push("hangs on " + d); break; } set(p, d, "stone"); await wait(2); }
      return out.join("") || "never falls";
    });
    run("wall_sign facing_direction=" + k, async (p) => {
      for (const d in V) set(p, d, "stone");
      set(p, null, "wall_sign", { facing_direction: k }); await wait(2);
      for (const d in V) { set(p, d, "air"); await wait(3); if (id(B(p)) !== "wall_sign") return "hangs on " + d; set(p, d, "stone"); await wait(2); }
      return "never falls";
    });
  }
  for (const k of ["down", "up", "north", "south", "west", "east"]) {
    run("observer facing=" + k, async (p) => {
      set(p, null, "observer", { "minecraft:facing_direction": k }); await wait(12);
      const out = [];
      for (const d in V) {
        set(p, d, "stone"); let hit = false;
        for (let i = 0; i < 8; i++) { await wait(1); if (B(p).permutation.getState("powered_bit")) hit = true; }
        if (hit) { out.push("watches " + d); const o2 = Object.keys(V).filter((q) => q !== d); void o2; }
      }
      return out.join(",") || "never";
    });
  }
  for (const k of ["north", "south", "west", "east"]) {
    for (const what of ["unpowered_repeater", "unpowered_comparator"])
      run(what + " cardinal=" + k, async (p) => {
        for (let x = -1; x <= 1; x++) for (let z = -1; z <= 1; z++) D().getBlock({ x: p.x + x, y: p.y - 1, z: p.z + z }).setType("minecraft:stone");
        set(p, null, what, { "minecraft:cardinal_direction": k }); await wait(2);
        const out = [];
        for (const d of ["north", "south", "west", "east"]) { set(p, d, "redstone_block"); await wait(8); if (id(B(p)).startsWith("powered") || B(p).permutation.getState("output_lit_bit")) out.push("input from " + d); set(p, d, "air"); await wait(8); }
        return out.join(",") || "never lit";
      });
    run("redstone_torch torch_facing_direction=" + k, async (p) => {
      for (const d of ["north", "south", "west", "east"]) set(p, d, "stone");
      set(p, null, "redstone_torch", { torch_facing_direction: k }); await wait(2);
      for (const d of ["north", "south", "west", "east"]) { set(p, d, "air"); await wait(3); if (!/torch/.test(id(B(p)))) return "hangs on " + d; set(p, d, "stone"); await wait(2); }
      return "never falls";
    });
    run("lever lever_direction=" + k, async (p) => {
      for (const d in V) set(p, d, "stone");
      set(p, null, "lever", { lever_direction: k }); await wait(2);
      for (const d in V) { set(p, d, "air"); await wait(3); if (id(B(p)) !== "lever") return "hangs on " + d; set(p, d, "stone"); await wait(2); }
      return "never falls";
    });
  }
  for (const k of [0, 1, 2, 3]) {
    run("beehive direction=" + k, async (p) => {
      set(p, null, "beehive", { direction: k, honey_level: 5 });
      set(p, "down", "stone");
      const b = { x: p.x, y: p.y + 1, z: p.z }; // dispenser above, facing down
      D().getBlock(b).setPermutation(BlockPermutation.resolve("minecraft:dispenser", { facing_direction: 0 })); await wait(2);
      D().getBlock(b).getComponent("minecraft:inventory").container.setItem(0, new ItemStack("minecraft:shears", 1));
      D().getBlock({ x: b.x, y: b.y + 1, z: b.z }).setType("minecraft:redstone_block"); await wait(5);
      return "honey " + B(p).permutation.getState("honey_level") + " drops at " + items(p).map((e) => [e.location.x - p.x, e.location.y - p.y, e.location.z - p.z].map((v) => v.toFixed(1)).join(" ")).join(" | ");
    });
  }
  // does a note block carry a repeater's signal on, like a full block?
  run("repeater -> noteblock -> repeater", async (p) => {
    for (let x = -3; x <= 3; x++) D().getBlock({ x: p.x + x, y: p.y - 1, z: p.z }).setType("minecraft:stone");
    const at = (x, i, st) => D().getBlock({ x: p.x + x, y: p.y, z: p.z }).setPermutation(BlockPermutation.resolve("minecraft:" + i, st));
    const out = [];
    for (const k of ["west", "east"]) {
      at(-2, "stone"); at(-1, "unpowered_repeater", { "minecraft:cardinal_direction": k }); at(0, "noteblock"); at(1, "unpowered_repeater", { "minecraft:cardinal_direction": k }); at(2, "redstone_lamp"); await wait(4);
      const src = k === "west" ? -2 : 2; at(src, "redstone_block"); await wait(20);
      out.push(k + ": " + [-2, -1, 0, 1, 2].map((x) => id(D().getBlock({ x: p.x + x, y: p.y, z: p.z }))).join(" "));
      for (let x = -2; x <= 2; x++) at(x, "air"); await wait(6);
    }
    return out.join(" || ");
  });
  await Promise.all(jobs);
  log("done");
}
