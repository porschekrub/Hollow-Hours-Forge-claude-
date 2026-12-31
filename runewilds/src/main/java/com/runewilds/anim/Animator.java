package com.runewilds.anim;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

import static com.runewilds.anim.Rig.*;

/**
 * Poses a {@link Rig}: a walk cycle locked to the distance walked (no sliding feet), breathing, wing beats and swimming tails,
 * attack clips laid over it, a soft hand-over whenever a clip starts or ends, and springs on ears, tails, cloth and antlers so
 * that loose parts lag behind the body and settle after it. Everything is evaluated per frame, so it is smooth at any frame rate.
 */
public final class Animator {
    /** What the creature is doing this frame. */
    public static final class In {
        public float time, limb, amount, yaw, pitch, headYaw, headPitch, hurt, vy, speed;
        /** clip and seconds into it, or null */
        public Clip clip;
        public float clipTime;
        public boolean air, rage;
        public float seed;
    }

    /** Memory of one creature between frames. */
    public static final class State {
        float[] out, res, fin;
        float[] sx, sz, vx, vz;
        float[] accX, accY, accZ, pX, pY, pZ;
        float last = -1, blendAt = -9, air;
        Clip lastClip;
        float lastClipTime;
        public Matrix4f[] mats;
        float lastVy, lastSpeed;
        float flap;
    }

    private record Leg(int up, int lo, int ft, float phase, float amp, float knee, float freq, boolean sprawl, float side) {}

    private record Chain(int[] b, int axis, float amp, float freq, float lag, float walk, float grow, float phase) {}

    private record Wing(int[] b, float side, float amp, float freq, float fold) {}

    private record Spring(int b, float k, float d, float gain) {}

    private record Spin(int b, int axis, float speed) {}

    /** only the clip and its springs, no walk or idle (used when baking the clips for Bedrock) */
    public boolean bare;

    private final Rig rig;
    private final List<Leg> legs = new ArrayList<>();
    private final List<int[]> arms = new ArrayList<>();
    private final List<Chain> chains = new ArrayList<>();
    private final List<Wing> wings = new ArrayList<>();
    private final List<Spring> springs = new ArrayList<>();
    private final List<Spin> spins = new ArrayList<>();
    private final List<int[]> breathe = new ArrayList<>();
    private final int body, head, neck, jaw;
    private final float floatAmp, bob, armAmp, hop, breath, lean, idle, stand;

    public Animator(Rig rig) {
        this.rig = rig;
        JsonObject r = rig.roles;
        body = opt(r, "body"); head = opt(r, "head"); neck = opt(r, "neck"); jaw = opt(r, "jaw");
        floatAmp = num(r, "float", 0); bob = num(r, "bob", 1); armAmp = num(r, "armAmp", 32); hop = num(r, "hop", 0); breath = num(r, "breath", 1);
        lean = num(r, "lean", 5); idle = num(r, "idle", 1); stand = num(r, "stand", 0);
        for (JsonElement e : arr(r, "legs")) {
            JsonObject l = e.getAsJsonObject();
            JsonArray b = l.getAsJsonArray("b");
            legs.add(new Leg(rig.bone(b.get(0).getAsString()), b.size() > 1 ? rig.bone(b.get(1).getAsString()) : -1, b.size() > 2 ? rig.bone(b.get(2).getAsString()) : -1,
                    num(l, "ph", 0) * 6.2832f, num(l, "amp", 34), num(l, "knee", 40), num(l, "f", .7f), num(l, "sprawl", 0) > 0, num(l, "side", 1)));
        }
        for (JsonElement e : arr(r, "arms")) arms.add(ids(e.getAsJsonArray()));
        for (JsonElement e : arr(r, "chains")) {
            JsonObject l = e.getAsJsonObject();
            chains.add(new Chain(ids(l.getAsJsonArray("b")), (int) num(l, "ax", 1), num(l, "amp", 8), num(l, "f", 1.6f), num(l, "lag", .7f), num(l, "walk", 1), num(l, "grow", .25f), num(l, "ph", 0)));
        }
        for (JsonElement e : arr(r, "wings")) {
            JsonObject l = e.getAsJsonObject();
            wings.add(new Wing(ids(l.getAsJsonArray("b")), num(l, "side", 1), num(l, "amp", 40), num(l, "f", 9), num(l, "fold", 0)));
        }
        for (JsonElement e : arr(r, "springs")) {
            JsonArray l = e.getAsJsonArray();
            springs.add(new Spring(rig.bone(l.get(0).getAsString()), l.get(1).getAsFloat(), l.get(2).getAsFloat(), l.get(3).getAsFloat()));
        }
        for (JsonElement e : arr(r, "spins")) {
            JsonArray l = e.getAsJsonArray();
            spins.add(new Spin(rig.bone(l.get(0).getAsString()), l.get(1).getAsInt(), l.get(2).getAsFloat()));
        }
        for (JsonElement e : arr(r, "breathe")) breathe.add(new int[]{rig.bone(e.getAsString())});
    }

    private int opt(JsonObject r, String k) { return r.has(k) ? rig.bone(r.get(k).getAsString()) : -1; }

    private static float num(JsonObject r, String k, float d) { return r.has(k) ? r.get(k).getAsFloat() : d; }

    private static JsonArray arr(JsonObject r, String k) { return r.has(k) ? r.getAsJsonArray(k) : new JsonArray(); }

    private int[] ids(JsonArray a) {
        int[] o = new int[a.size()];
        for (int i = 0; i < o.length; i++) o[i] = rig.bone(a.get(i).getAsString());
        return o;
    }

    private static float sin(double x) { return (float) Math.sin(x); }

    private static float cos(double x) { return (float) Math.cos(x); }

    private static float rad(float d) { return d * 0.017453292f; }

    private static float clamp(float v, float a, float b) { return v < a ? a : Math.min(v, b); }

    /** computes the pose and every bone's matrix (pixels / 16, vanilla model space) */
    public Matrix4f[] pose(State s, In in) {
        int n = rig.bones.length;
        if (s.out == null) {
            s.out = new float[n * N]; s.res = new float[n * N];
            s.sx = new float[n]; s.sz = new float[n]; s.vx = new float[n]; s.vz = new float[n];
            s.accX = new float[n]; s.accY = new float[n]; s.accZ = new float[n]; s.pX = new float[n]; s.pY = new float[n]; s.pZ = new float[n];
            s.mats = new Matrix4f[n];
            for (int i = 0; i < n; i++) s.mats[i] = new Matrix4f();
        }
        float t = in.time + in.seed;
        float dt = s.last < 0 ? 0 : in.time - s.last;
        boolean first = s.last < 0 || dt < 0 || dt > .6f;
        if (first) dt = 0;
        s.last = in.time;
        s.air += (((in.air ? 1 : 0)) - s.air) * Math.min(1, dt * 8);
        if (first) s.air = in.air ? 1 : 0;

        float[] p = new float[n * N];
        for (int i = 0; i < n; i++) p[i * N + SX] = p[i * N + SY] = p[i * N + SZ] = 1;

        // how much the clip owns the body (fades in and out)
        Clip c = in.clip;
        float w = 0;
        if (c != null) w = clamp(Math.min(in.clipTime / .12f, (c.len - in.clipTime) / .22f), 0, 1);
        w = w * w * (3 - 2 * w);
        if (!bare) base(s, in, p, t, dt, c, w);
        if (c != null) for (Track k : c.tracks) {
            float v = k.at(in.clipTime);
            p[k.bone * N + k.channel] += v;
        }
        if (in.hurt > 0 && (c == null || !c.name.equals("death"))) {
            float h = in.hurt * in.hurt;
            if (body >= 0) { p[body * N + RX] -= h * .22f; p[body * N + RZ] += h * .12f * sin(in.seed * 9); }
            if (head >= 0) { p[head * N + RX] -= h * .3f; p[head * N + RY] += h * .35f * cos(in.seed * 7); }
        }

        // hand-over between clips: keep going from where the body was and let the difference melt away
        if (!bare && !first && (c != s.lastClip || (c != null && in.clipTime < s.lastClipTime - .05f))) {
            for (int i = 0; i < p.length; i++) s.res[i] = clamp(s.out[i] - p[i], -3, 3) * ((i % N) >= SX || (i % N) < TX || true ? 1 : 0);
            s.blendAt = in.time;
        }
        s.lastClip = c; s.lastClipTime = in.clipTime;
        float u = (in.time - s.blendAt) / .24f;
        if (u >= 0 && u < 1) {
            float k = 1 - u; k = k * k * (1 + 2 * u);
            for (int i = 0; i < p.length; i++) p[i] += s.res[i] * k;
        }
        System.arraycopy(p, 0, s.out, 0, p.length);

        springs(s, in, p, dt, first);
        s.fin = p;

        for (int i = 0; i < n; i++) {
            Bone b = rig.bones[i];
            Matrix4f m = s.mats[i];
            if (b.parent >= 0) m.set(s.mats[b.parent]); else m.identity();
            int o = i * N;
            m.translate((b.ox + p[o + TX]) / 16f, (b.oy + p[o + TY]) / 16f, (b.oz + p[o + TZ]) / 16f);
            float rx = b.rx + p[o + RX], ry = b.ry + p[o + RY], rz = b.rz + p[o + RZ];
            if (rx != 0 || ry != 0 || rz != 0) m.rotateZYX(rz, ry, rx);
            if (p[o + SX] != 1 || p[o + SY] != 1 || p[o + SZ] != 1) m.scale(Math.max(.001f, p[o + SX]), Math.max(.001f, p[o + SY]), Math.max(.001f, p[o + SZ]));
        }
        return s.mats;
    }

    private float keep(Clip c, int b, float w, float off) { return c != null && c.touches[b] ? 1 - w * off : 1 - w * .15f; }

    private void base(State s, In in, float[] p, float t, float dt, Clip c, float w) {
        boolean dying = c != null && c.name.equals("death");
        float amt = clamp(in.amount, 0, 1) * (dying ? Math.max(0, 1 - in.clipTime * 4) : 1);
        float calm = (1 - amt) * idle;
        float L = in.limb;
        if (stand > 0 && (c == null || !(c.name.equals("sleep") || c.name.equals("wake")))) p[TY] -= stand;
        // breathing
        if (!dying) {
            float br = sin(t * 2.1f) * .022f * breath;
            for (int[] b : breathe) { p[b[0] * N + SX] += br; p[b[0] * N + SZ] += br * 1.2f; p[b[0] * N + SY] += br * .5f; }
        }
        if (floatAmp > 0 && !dying) {
            p[TY] += sin(t * 1.8f) * floatAmp + sin(t * .73f) * floatAmp * .4f;
            if (body >= 0) {
                p[body * N + RX] += rad(lean) * amt * 2.4f + sin(t * 1.8f + 1) * .035f;
                p[body * N + RZ] += sin(t * 1.1f) * .05f;
            }
        }
        // legs
        for (Leg l : legs) {
            float a = L * l.freq + l.phase, sw = cos(a), lift = Math.max(0, sin(a));
            lift = lift * lift * (3 - 2 * lift);
            float k = keep(c, l.up, w, .9f) * amt * (1 - s.air * .8f);
            if (l.sprawl) {
                p[l.up * N + RY] += rad(l.amp) * sw * k * l.side;
                p[l.up * N + RZ] += rad(l.knee) * lift * k * l.side * -1;
                if (l.lo >= 0) p[l.lo * N + RZ] += rad(l.knee * .55f) * lift * k * l.side;
                p[l.up * N + RZ] += sin(t * 1.5f + l.phase) * .025f * calm * l.side;
            } else {
                p[l.up * N + RX] += rad(l.amp) * sw * k;
                if (l.lo >= 0) p[l.lo * N + RX] += rad(l.knee) * lift * k + rad(l.knee) * .12f * k;
                if (l.ft >= 0) p[l.ft * N + RX] -= (rad(l.amp) * sw * .55f + rad(l.knee) * lift * .35f) * k;
                p[l.up * N + RX] += s.air * rad(l.phase % 6.28f > 1 ? 24 : -30) * (1 - w * .8f) * (dying ? 0 : 1);
                if (l.lo >= 0) p[l.lo * N + RX] += s.air * rad(l.knee * .9f) * (1 - w * .8f) * (dying ? 0 : 1);
            }
        }
        float f = legs.isEmpty() ? .7f : legs.get(0).freq;
        if (body >= 0 && !legs.isEmpty() && !dying) {
            float k = 1 - w * .5f;
            p[TY] -= (Math.abs(sin(L * f)) - .5f) * 1.25f * bob * amt * k;
            p[body * N + RZ] += cos(L * f) * .055f * bob * amt * k;
            p[body * N + RY] += sin(L * f) * .07f * bob * amt * k;
            p[body * N + RX] += (rad(lean) * amt + sin(L * f * 2) * .03f * bob * amt) * k + sin(t * 2.1f) * .012f * calm;
        }
        if (hop > 0 && !dying) {
            // slime-like bounds: gather, spring, hang, squash
            float a = (L * .32f) % 1f, up = 0, sq;
            if (a < .22f) sq = -sin(a / .22f * 3.1416f) * .26f;
            else if (a < .82f) { float q = (a - .22f) / .6f; up = 4 * q * (1 - q); sq = cos(q * 6.283f) * .1f + .05f; }
            else sq = -sin((a - .82f) / .18f * 3.1416f) * .2f;
            float k = amt * (1 - w * .9f);
            p[TY] -= up * hop * k;
            float idleSq = sin(t * 2.6f) * .02f;
            p[SY] += sq * k + idleSq; p[SX] -= sq * .6f * k + idleSq * .6f; p[SZ] -= sq * .6f * k + idleSq * .6f;
        }
        int ai = 0;
        for (int[] a : arms) {
            float side = ai++ % 2 == 0 ? -1 : 1;
            float k = keep(c, a[0], w, .85f);
            float sw = cos(L * f + (side < 0 ? 3.1416f : 0));
            p[a[0] * N + RX] += (rad(armAmp) * sw * amt + sin(t * 1.4f + side) * .04f * calm) * k;
            p[a[0] * N + RZ] += (-side * (.05f + .035f * cos(t * 1.7f + side)) ) * k;
            if (a.length > 1) p[a[1] * N + RX] -= (rad(armAmp * .55f) * Math.max(0, -sw) * amt + rad(6) + sin(t * 1.4f + side + .8f) * .05f * calm) * k;
        }
        for (Chain ch : chains) {
            for (int i = 0; i < ch.b.length; i++) {
                float g = 1 + i * ch.grow;
                float idleW = sin(t * ch.freq - i * ch.lag + ch.phase), walkW = sin(L * f * (ch.walk > 1.5f ? 1.3f : 1) - i * ch.lag + ch.phase);
                float k = keep(c, ch.b[i], w, .7f) * (dying ? Math.max(0, 1 - in.clipTime * 1.5f) : 1);
                p[ch.b[i] * N + ch.axis] += rad(ch.amp) * g * (idleW * (1 - amt * .6f) + walkW * amt * ch.walk) * k;
            }
        }
        if (!wings.isEmpty()) {
            float beat = 1 + clamp(in.vy * 2.2f, -.55f, .8f) + (in.rage ? .15f : 0);
            s.flap += dt * wings.get(0).freq * beat;
            if (dt == 0 && s.flap == 0) s.flap = in.seed;
            float a = s.flap;
            boolean always = wings.get(0).fold == 0;
            float fly = always ? 1 : s.air;
            for (Wing wg : wings) {
                float k = keep(c, wg.b[0], w, .75f) * (dying ? Math.max(0, 1 - in.clipTime * 2) : 1);
                for (int i = 0; i < wg.b.length; i++) {
                    float ph = a - i * .85f;
                    float beatv = sin(ph) + .22f * sin(2 * ph + .6f);
                    int o = wg.b[i] * N;
                    p[o + RZ] += -wg.side * rad(wg.amp) * (i == 0 ? 1 : .8f) * beatv * fly * k;
                    if (i == 0) p[o + RX] += cos(a) * .16f * fly * k;
                    p[o + RY] += wg.side * rad(wg.fold) * (i == 0 ? 1 : -1.5f) * (1 - fly) * k;
                    p[o + RZ] += wg.side * sin(t * 1.6f - i) * .03f * (1 - fly);
                }
            }
            if (!dying) p[TY] += sin(a + .5f) * Math.min(2.2f, 9f / wings.get(0).freq) * fly * (1 - w * .5f);
        }
        for (Spin sp : spins) p[sp.b * N + sp.axis] += rad(sp.speed) * t * (dying ? 0 : 1) ;
        if (!dying) {
            float hy = rad(clamp(in.headYaw, -65, 65)), hp = rad(clamp(in.headPitch, -40, 40));
            if (head >= 0) {
                float share = neck >= 0 ? .55f : 1;
                p[head * N + RY] += hy * share + sin(t * .9f) * .05f * calm;
                p[head * N + RX] += hp * share - sin(L * f * 2) * .035f * amt * bob + sin(t * 1.3f) * .03f * calm;
                p[head * N + RZ] += sin(t * .7f) * .035f * calm;
                if (neck >= 0) { p[neck * N + RY] += hy * .45f; p[neck * N + RX] += hp * .45f + sin(t * 1.3f + .6f) * .03f * calm; }
            }
            if (jaw >= 0) p[jaw * N + RX] += (.05f + .05f * Math.max(0, sin(t * 2.1f))) * (1 - w * .6f) + (in.rage ? .12f : 0);
        }
    }

    private void springs(State s, In in, float[] p, float dt, boolean first) {
        int n = rig.bones.length;
        float ySpin = rad(in.yaw);
        for (int i = 0; i < n; i++) {
            int q = rig.bones[i].parent;
            float bx = q < 0 ? 0 : s.accX[q], by = q < 0 ? ySpin : s.accY[q], bz = q < 0 ? 0 : s.accZ[q];
            s.accX[i] = bx + p[i * N + RX]; s.accY[i] = by + p[i * N + RY]; s.accZ[i] = bz + p[i * N + RZ];
        }
        float dv = clamp(in.speed - s.lastSpeed, -.12f, .12f), dvy = clamp(in.vy - s.lastVy, -.25f, .25f);
        s.lastSpeed = in.speed; s.lastVy = in.vy;
        for (Spring sp : springs) {
            int i = sp.b, q = rig.bones[i].parent;
            float px = s.accX[q], py = s.accY[q], pz = s.accZ[q];
            if (!first && dt > 0) {
                float dx = clamp(px - s.pX[i], -.5f, .5f), dz = clamp(pz - s.pZ[i], -.5f, .5f);
                float dyaw = py - s.pY[i];
                while (dyaw > 3.1416f) dyaw -= 6.2832f;
                while (dyaw < -3.1416f) dyaw += 6.2832f;
                dyaw = clamp(dyaw, -.35f, .35f);
                s.sx[i] -= dx * sp.gain; s.sz[i] -= (dz + dyaw * .7f) * sp.gain;
                s.vx[i] += (dv * 14 + dvy * 9) * sp.gain;
                int steps = Math.max(1, (int) Math.ceil(dt / .012f));
                float h = dt / steps;
                for (int k = 0; k < steps; k++) {
                    s.vx[i] += (-sp.k * s.sx[i] - sp.d * s.vx[i]) * h; s.sx[i] += s.vx[i] * h;
                    s.vz[i] += (-sp.k * s.sz[i] - sp.d * s.vz[i]) * h; s.sz[i] += s.vz[i] * h;
                }
                s.sx[i] = clamp(s.sx[i], -.9f, .9f); s.sz[i] = clamp(s.sz[i], -.9f, .9f);
            } else if (first) s.sx[i] = s.sz[i] = s.vx[i] = s.vz[i] = 0;
            s.pX[i] = px; s.pY[i] = py; s.pZ[i] = pz;
            p[i * N + RX] += s.sx[i];
            p[i * N + RZ] += s.sz[i];
        }
    }
}
