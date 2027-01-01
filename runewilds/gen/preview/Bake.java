import com.google.gson.*;
import com.runewilds.anim.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;

/** Runs every clip through the animator with its springs (hair, tails, cloth) and writes the result as sparse keyframes for Bedrock. */
public class Bake {
    static List<float[]> thin(float[] t, float[] v, int a, int b, float tol, List<float[]> out) {
        float worst = 0; int k = -1;
        for (int i = a + 1; i < b; i++) { float l = v[a] + (v[b] - v[a]) * (t[i] - t[a]) / (t[b] - t[a]); float d = Math.abs(v[i] - l); if (d > worst) { worst = d; k = i; } }
        if (worst > tol) { thin(t, v, a, k, tol, out); out.add(new float[]{t[k], v[k]}); thin(t, v, k, b, tol, out); }
        return out;
    }

    public static void main(String[] a) throws Exception {
        JsonObject all = new JsonObject();
        Field f = Animator.State.class.getDeclaredField("fin"); f.setAccessible(true);
        for (int q = 1; q < a.length; q++) {
            Rig r = Rig.get(a[q]); Animator an = new Animator(r); an.bare = true; JsonObject ro = new JsonObject();
            for (String cn : new TreeSet<>(r.clips.keySet())) {
                Rig.Clip c = r.clips.get(cn); boolean hold = cn.equals("death") || cn.equals("sleep"); float len = c.len + (hold ? 0 : .3f); int n = Math.round(len * 60);
                Animator.State st = new Animator.State(); float[] t = new float[n + 1]; float[][] v = new float[r.bones.length * 9][n + 1];
                for (int i = -10; i <= n; i++) { Animator.In in = new Animator.In(); in.time = 5 + i / 60f; float ct = i / 60f; if (i >= 0 && (ct < c.len || hold)) { in.clip = c; in.clipTime = Math.min(ct, c.len); } an.pose(st, in); if (i < 0) continue; t[i] = ct; float[] p = (float[]) f.get(st); for (int k = 0; k < v.length; k++) v[k][i] = p[k]; }
                JsonObject co = new JsonObject(); co.addProperty("len", len); JsonArray h = new JsonArray(); for (float x : c.hits) h.add(x); co.add("hits", h); co.addProperty("clen", c.len); JsonObject tr = new JsonObject();
                for (int k = 0; k < v.length; k++) { int ch = k % 9; float base = ch >= 6 ? 1 : 0, m = 0; for (float x : v[k]) m = Math.max(m, Math.abs(x - base)); if (m < (ch < 3 ? .01f : ch < 6 ? .06f : .01f)) continue;
                    if (ch < 3) for (int i = 0; i <= n; i++) v[k][i] *= 57.29578f; if (ch == 4) for (int i = 0; i <= n; i++) v[k][i] = -v[k][i];
                    List<float[]> o = new ArrayList<>(); o.add(new float[]{0, v[k][0]}); thin(t, v[k], 0, n, ch < 3 ? .55f : ch < 6 ? .07f : .012f, o); o.add(new float[]{t[n], hold ? v[k][n] : base});
                    JsonArray ka = new JsonArray(); for (float[] x : o) { JsonArray e = new JsonArray(); e.add(Math.round(x[0] * 1000) / 1000.0); e.add(Math.round(x[1] * 100) / 100.0); ka.add(e); }
                    tr.add(r.bones[k / 9].name + "." + List.of("rx", "ry", "rz", "tx", "ty", "tz", "sx", "sy", "sz").get(ch), ka); }
                co.add("tracks", tr); ro.add(cn, co);
            }
            all.add(a[q], ro);
        }
        try (Writer w = new FileWriter(a[0])) { new Gson().toJson(all, w); }
    }
}
