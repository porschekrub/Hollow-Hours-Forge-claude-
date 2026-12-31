package com.runewilds.anim;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * One creature: bones, cuboids and animation clips, read from assets/runewilds/rigs/ID.json (made by gen/).
 * No Minecraft classes here: the game, the server (hit timings) and the offline preview all read the same file.
 */
public final class Rig {
    public static final int RX = 0, RY = 1, RZ = 2, TX = 3, TY = 4, TZ = 5, SX = 6, SY = 7, SZ = 8, N = 9;

    public static final class Quad {
        /** 4 corners x,y,z,u,v (pixels, y down, relative to the bone) */
        public final float[] v = new float[20];
        public float nx, ny, nz;
    }

    public static final class Bone {
        public String name;
        public int index, parent = -1;
        public float ox, oy, oz, rx, ry, rz;
        public Quad[] quads;
    }

    public static final class Track {
        public int bone, channel;
        public float[] t, v;
        public byte[] e;

        public float at(float x) {
            int n = t.length;
            if (x <= t[0]) return v[0];
            if (x >= t[n - 1]) return v[n - 1];
            int i = 1;
            while (t[i] < x) i++;
            float d = t[i] - t[i - 1];
            float u = d <= 1e-6f ? 1 : (x - t[i - 1]) / d;
            return v[i - 1] + (v[i] - v[i - 1]) * ease(e[i], u);
        }
    }

    public static float ease(int e, float u) {
        switch (e) {
            case 0: return u;
            case 2: return u * u * u;
            case 3: { float k = 1 - u; return 1 - k * k * k; }
            case 4: { float k = u - 1; return 1 + 2.4f * k * k * k + 1.4f * k * k; }
            case 5: return u <= 0 ? 0 : u >= 1 ? 1 : (float) (Math.pow(2, -9 * u) * Math.sin((u * 7 - .75) * 2.0944) + 1);
            default: return (float) (.5 - .5 * Math.cos(Math.PI * u));
        }
    }

    public static final class Clip {
        public String name;
        public float len;
        public float[] hits;
        public Track[] tracks;
        /** bones this clip moves: the walk cycle steps back there while it plays */
        public boolean[] touches;

        public int ticks() { return Math.max(1, Math.round(len * 20)); }

        public int hitTick(int i) { return Math.max(1, Math.round(hits[Math.min(i, hits.length - 1)] * 20)); }
    }

    public String id;
    public float texW, texH, width, height;
    public boolean glow;
    public Bone[] bones;
    public final Map<String, Integer> index = new HashMap<>();
    public final Map<String, Clip> clips = new HashMap<>();
    public JsonObject roles, meta;

    private static final Map<String, Rig> CACHE = new ConcurrentHashMap<>();

    public static Rig get(String id) {
        return CACHE.computeIfAbsent(id, k -> {
            try (InputStream in = Rig.class.getResourceAsStream("/assets/runewilds/rigs/" + k + ".json")) {
                if (in == null) throw new IllegalStateException("no rig " + k);
                return new Rig(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
            } catch (java.io.IOException e) {
                throw new IllegalStateException("rig " + k, e);
            }
        });
    }

    public Clip clip(String name) {
        Clip c = clips.get(name);
        if (c == null) throw new IllegalStateException("rig " + id + " has no clip " + name);
        return c;
    }

    public int bone(String n) {
        Integer i = index.get(n);
        if (i == null) throw new IllegalStateException("rig " + id + " has no bone " + n);
        return i;
    }

    private Rig(JsonObject o) {
        id = o.get("id").getAsString();
        texW = o.getAsJsonArray("tex").get(0).getAsFloat();
        texH = o.getAsJsonArray("tex").get(1).getAsFloat();
        width = o.getAsJsonArray("size").get(0).getAsFloat();
        height = o.getAsJsonArray("size").get(1).getAsFloat();
        glow = o.get("glow").getAsBoolean();
        roles = o.getAsJsonObject("roles");
        meta = o.getAsJsonObject("meta");
        JsonArray bs = o.getAsJsonArray("bones");
        bones = new Bone[bs.size()];
        float[][] piv = new float[bs.size()][3];
        for (int i = 0; i < bones.length; i++) index.put(bs.get(i).getAsJsonObject().get("n").getAsString(), i);
        for (int i = 0; i < bones.length; i++) {
            JsonObject b = bs.get(i).getAsJsonObject();
            Bone k = bones[i] = new Bone();
            k.name = b.get("n").getAsString();
            k.index = i;
            JsonArray p = b.getAsJsonArray("piv"), r = b.getAsJsonArray("rot");
            for (int a = 0; a < 3; a++) piv[i][a] = p.get(a).getAsFloat();
            k.rx = (float) Math.toRadians(r.get(0).getAsFloat());
            k.ry = (float) Math.toRadians(r.get(1).getAsFloat());
            k.rz = (float) Math.toRadians(r.get(2).getAsFloat());
            if (b.get("p").isJsonNull()) {
                k.ox = piv[i][0]; k.oy = 24 - piv[i][1]; k.oz = piv[i][2];
            } else {
                k.parent = index.get(b.get("p").getAsString());
                if (k.parent >= i) throw new IllegalStateException(id + ": bone order " + k.name);
                k.ox = piv[i][0] - piv[k.parent][0];
                k.oy = -(piv[i][1] - piv[k.parent][1]);
                k.oz = piv[i][2] - piv[k.parent][2];
            }
            List<Quad> q = new ArrayList<>();
            for (JsonElement e : b.getAsJsonArray("cubes")) box(q, e.getAsJsonArray(), piv[i]);
            k.quads = q.toArray(new Quad[0]);
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("clips").entrySet()) {
            JsonObject c = e.getValue().getAsJsonObject();
            Clip k = new Clip();
            k.name = e.getKey();
            k.len = c.get("len").getAsFloat();
            JsonArray h = c.getAsJsonArray("hits");
            k.hits = new float[h.size()];
            for (int i = 0; i < k.hits.length; i++) k.hits[i] = h.get(i).getAsFloat();
            k.touches = new boolean[bones.length];
            List<Track> ts = new ArrayList<>();
            for (Map.Entry<String, JsonElement> te : c.getAsJsonObject("tracks").entrySet()) {
                int dot = te.getKey().indexOf('.');
                Track t = new Track();
                t.bone = bone(te.getKey().substring(0, dot));
                t.channel = List.of("rx", "ry", "rz", "tx", "ty", "tz", "sx", "sy", "sz").indexOf(te.getKey().substring(dot + 1));
                if (t.channel < 0) throw new IllegalStateException(id + " " + te.getKey());
                JsonArray ks = te.getValue().getAsJsonArray();
                t.t = new float[ks.size()]; t.v = new float[ks.size()]; t.e = new byte[ks.size()];
                float mul = t.channel < 3 ? (float) (Math.PI / 180) : t.channel == TY ? -1 : 1;
                for (int i = 0; i < t.t.length; i++) {
                    JsonArray f = ks.get(i).getAsJsonArray();
                    t.t[i] = f.get(0).getAsFloat(); t.v[i] = f.get(1).getAsFloat() * mul; t.e[i] = f.get(2).getAsByte();
                }
                k.touches[t.bone] = true;
                ts.add(t);
            }
            k.tracks = ts.toArray(new Track[0]);
            clips.put(k.name, k);
        }
    }

    private void box(List<Quad> out, JsonArray a, float[] piv) {
        float inf = a.get(6).getAsFloat();
        float w = a.get(3).getAsFloat(), h = a.get(4).getAsFloat(), d = a.get(5).getAsFloat();
        float x0 = a.get(0).getAsFloat() - piv[0] - inf, x1 = x0 + w + 2 * inf;
        float y1 = -(a.get(1).getAsFloat() - piv[1]) + inf, y0 = y1 - h - 2 * inf;
        float z0 = a.get(2).getAsFloat() - piv[2] - inf, z1 = z0 + d + 2 * inf;
        float u = a.get(7).getAsFloat(), v = a.get(8).getAsFloat();
        float W = a.get(9).getAsFloat(), H = a.get(10).getAsFloat(), D = a.get(11).getAsFloat();
        float f5 = u + D, f6 = u + D + W, f7 = u + D + W + W, f8 = u + D + W + D, f9 = f8 + W, f11 = v + D, f12 = v + D + H;
        if (w > 0 && d > 0) {
            quad(out, 0, -1, 0, f5, v, f6, f11, x1, y0, z1, x0, y0, z1, x0, y0, z0, x1, y0, z0);
            quad(out, 0, 1, 0, f6, f11, f7, v, x1, y1, z0, x0, y1, z0, x0, y1, z1, x1, y1, z1);
        }
        if (d > 0 && h > 0) {
            quad(out, -1, 0, 0, u, f11, f5, f12, x0, y0, z0, x0, y0, z1, x0, y1, z1, x0, y1, z0);
            quad(out, 1, 0, 0, f6, f11, f8, f12, x1, y0, z1, x1, y0, z0, x1, y1, z0, x1, y1, z1);
        }
        if (w > 0 && h > 0) {
            quad(out, 0, 0, -1, f5, f11, f6, f12, x1, y0, z0, x0, y0, z0, x0, y1, z0, x1, y1, z0);
            quad(out, 0, 0, 1, f8, f11, f9, f12, x0, y0, z1, x1, y0, z1, x1, y1, z1, x0, y1, z1);
        }
    }

    private void quad(List<Quad> out, float nx, float ny, float nz, float u1, float v1, float u2, float v2, float... p) {
        Quad q = new Quad();
        q.nx = nx; q.ny = ny; q.nz = nz;
        float[] us = {u2, u1, u1, u2}, vs = {v1, v1, v2, v2};
        for (int i = 0; i < 4; i++) {
            System.arraycopy(p, i * 3, q.v, i * 5, 3);
            q.v[i * 5 + 3] = us[i] / texW;
            q.v[i * 5 + 4] = vs[i] / texH;
        }
        out.add(q);
    }
}
