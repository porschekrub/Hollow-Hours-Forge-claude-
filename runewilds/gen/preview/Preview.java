import com.runewilds.anim.*;
import org.joml.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import java.util.*;
import java.util.List;
import javax.imageio.ImageIO;

/** Offline look at the creatures: the mod's own animator and models, drawn with a small software renderer.
 *  args: out.png cell mode ids...   mode: idle | walk | <clip> | sheet ; or film: out-dir */
public class Preview {
    static int W, H; static float[] z; static float[] rgb;
    static float sky = 1;

    static void clear(int w, int h) { W = w; H = h; z = new float[w * h]; rgb = new float[w * h * 3]; Arrays.fill(z, 1e9f);
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { float k = y / (float) h; int o = (y * w + x) * 3;
            rgb[o] = .30f + .28f * k; rgb[o + 1] = .34f + .30f * k; rgb[o + 2] = .44f + .26f * k; } }

    static void tri(float[] a, float[] b, float[] c, BufferedImage tex, int[] px, float shade, boolean add) {
        float area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (java.lang.Math.abs(area) < 1e-6) return;
        int x0 = (int) java.lang.Math.max(0, java.lang.Math.floor(java.lang.Math.min(a[0], java.lang.Math.min(b[0], c[0])))), x1 = (int) java.lang.Math.min(W - 1, java.lang.Math.ceil(java.lang.Math.max(a[0], java.lang.Math.max(b[0], c[0]))));
        int y0 = (int) java.lang.Math.max(0, java.lang.Math.floor(java.lang.Math.min(a[1], java.lang.Math.min(b[1], c[1])))), y1 = (int) java.lang.Math.min(H - 1, java.lang.Math.ceil(java.lang.Math.max(a[1], java.lang.Math.max(b[1], c[1]))));
        int tw = tex.getWidth(), th = tex.getHeight();
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float X = x + .5f, Y = y + .5f;
            float w0 = ((b[0] - X) * (c[1] - Y) - (b[1] - Y) * (c[0] - X)) / area, w1 = ((c[0] - X) * (a[1] - Y) - (c[1] - Y) * (a[0] - X)) / area, w2 = 1 - w0 - w1;
            if (w0 < -1e-4 || w1 < -1e-4 || w2 < -1e-4) continue;
            float d = w0 * a[2] + w1 * b[2] + w2 * c[2]; int i = y * W + x;
            if (add ? d > z[i] + .004f : d >= z[i]) continue;
            float iz = w0 / a[2] + w1 / b[2] + w2 / c[2];
            float u = (w0 * a[3] / a[2] + w1 * b[3] / b[2] + w2 * c[3] / c[2]) / iz, v = (w0 * a[4] / a[2] + w1 * b[4] / b[2] + w2 * c[4] / c[2]) / iz;
            int tx = java.lang.Math.min(tw - 1, java.lang.Math.max(0, (int) (u * tw))), ty = java.lang.Math.min(th - 1, java.lang.Math.max(0, (int) (v * th)));
            int p = px[ty * tw + tx]; if ((p >>> 24) < 30) continue;
            float r = (p >> 16 & 255) / 255f, g = (p >> 8 & 255) / 255f, bl = (p & 255) / 255f;
            if (add) { rgb[i * 3] = java.lang.Math.min(1, rgb[i * 3] + r); rgb[i * 3 + 1] = java.lang.Math.min(1, rgb[i * 3 + 1] + g); rgb[i * 3 + 2] = java.lang.Math.min(1, rgb[i * 3 + 2] + bl); }
            else { z[i] = d; rgb[i * 3] = r * shade; rgb[i * 3 + 1] = g * shade; rgb[i * 3 + 2] = bl * shade; }
        }
    }

    static final Map<String, BufferedImage> TEX = new HashMap<>();
    static BufferedImage tex(String n) throws Exception { if (!TEX.containsKey(n)) { File f = new File(RES + "/assets/runewilds/textures/entity/" + n + ".png"); BufferedImage s = f.exists() ? ImageIO.read(f) : null;
        if (s != null) { BufferedImage a = new BufferedImage(s.getWidth(), s.getHeight(), 2); a.getGraphics().drawImage(s, 0, 0, null); s = a; } TEX.put(n, s); } return TEX.get(n); }
    static String RES;

    /** draws one creature into a cell */
    static void draw(Rig rig, Matrix4f[] mats, int cx, int cy, int cw, int ch, float yaw, float pitch, float zoom) throws Exception {
        BufferedImage t = tex(rig.id), g = tex(rig.id + "_glow");
        float size = java.lang.Math.max(rig.height * 1.15f, rig.width * 1.35f) / zoom;
        float dist = size * 2.6f + rig.width;
        Matrix4f view = new Matrix4f().translate(0, 0, -dist).rotateX(pitch).translate(0, -rig.height * .52f, 0).rotateY(yaw);
        Matrix4f model = new Matrix4f().rotateY((float) java.lang.Math.PI).scale(-1, -1, 1).translate(0, -1.501f, 0);
        float foc = ch / size * dist * .92f;
        // ground disc
        for (int y = cy; y < cy + ch; y++) for (int x = cx; x < cx + cw; x++) { }
        Vector3f l0 = new Vector3f(.2f, 1, -.7f).normalize(), l1 = new Vector3f(-.2f, 1, .7f).normalize();
        Matrix4f nrmView = new Matrix4f().rotateY(yaw);
        // shadow
        float sr = rig.width * .62f; int seg = 26;
        for (int pass = 0; pass < 2; pass++) for (int i = 0; i < rig.bones.length; i++) {
            BufferedImage im = pass == 0 ? t : g; if (im == null) continue;
            int[] px = im.getRGB(0, 0, im.getWidth(), im.getHeight(), null, 0, im.getWidth());
            Matrix4f mm = new Matrix4f(model).mul(mats[i]); Matrix4f mv = new Matrix4f(view).mul(mm);
            Matrix3f nm = new Matrix3f(mm);
            for (Rig.Quad q : rig.bones[i].quads) {
                Vector3f nn = nm.transform(new Vector3f(q.nx, q.ny, q.nz)); if (nn.lengthSquared() > 0) nn.normalize();
                float sh = java.lang.Math.min(1, .4f + .6f * (java.lang.Math.max(0, nn.dot(l0)) + java.lang.Math.max(0, nn.dot(l1))));
                float[][] vs = new float[4][];
                for (int k = 0; k < 4; k++) { Vector3f v = mv.transformPosition(new Vector3f(q.v[k * 5] / 16f, q.v[k * 5 + 1] / 16f, q.v[k * 5 + 2] / 16f));
                    float d = java.lang.Math.max(.05f, -v.z); vs[k] = new float[]{cx + cw / 2f + v.x / d * foc, cy + ch / 2f - v.y / d * foc, d, q.v[k * 5 + 3], q.v[k * 5 + 4]}; }
                tri(vs[0], vs[1], vs[2], im, px, sh, pass == 1); tri(vs[0], vs[2], vs[3], im, px, sh, pass == 1);
            }
        }
    }

    static BufferedImage image(int ss) { BufferedImage o = new BufferedImage(W / ss, H / ss, 1);
        for (int y = 0; y < H / ss; y++) for (int x = 0; x < W / ss; x++) { float r = 0, g = 0, b = 0; for (int j = 0; j < ss; j++) for (int i = 0; i < ss; i++) { int k = ((y * ss + j) * W + x * ss + i) * 3; r += rgb[k]; g += rgb[k + 1]; b += rgb[k + 2]; }
            float n = 255f / (ss * ss); o.setRGB(x, y, (int) (r * n) << 16 | (int) (g * n) << 8 | (int) (b * n)); } return o; }

    /** pose of a creature t seconds into a mode, simulated from the start so that the springs run */
    static Matrix4f[] sim(Rig rig, Animator an, Animator.State st, String mode, float t0, float t1, float fps) {
        Matrix4f[] m = null; float dt = 1 / fps; boolean fly = rig.roles.has("float") || (rig.roles.has("wings") && !rig.meta.has("ground"));
        float spd = rig.meta.has("walk") ? rig.meta.get("walk").getAsFloat() : 1f;
        for (float t = t0; t <= t1 + 1e-4; t += dt) {
            Animator.In in = new Animator.In(); in.time = 5 + t; in.seed = 1.3f; in.air = fly && rig.meta.has("fly");
            in.clip = null;
            if (mode.equals("walk")) { in.amount = java.lang.Math.min(1, t * 3); in.limb = t * 12f * spd; in.speed = .15f; }
            else if (mode.equals("idle")) { in.headYaw = 20 * (float) java.lang.Math.sin(t); }
            else { Rig.Clip c = rig.clip(mode); if (t >= 0 && (t < c.len || mode.equals("death"))) { in.clip = c; in.clipTime = java.lang.Math.min(t, c.len); } }
            m = an.pose(st, in);
        }
        return m;
    }

    public static void main(String[] a) throws Exception {
        RES = a[0]; String out = a[1]; int cell = Integer.parseInt(a[2]); String mode = a[3];
        List<String> ids = new ArrayList<>(Arrays.asList(a).subList(4, a.length)); int ss = 2;
        if (mode.equals("sheet")) {  // one 3/4 picture each
            int cols = java.lang.Math.min(8, (int) java.lang.Math.ceil(java.lang.Math.sqrt(ids.size() * 1.6))); int rows = (ids.size() + cols - 1) / cols; clear(cols * cell * ss, rows * cell * ss);
            for (int i = 0; i < ids.size(); i++) { Rig r = Rig.get(ids.get(i)); Animator an = new Animator(r); Matrix4f[] m = sim(r, an, new Animator.State(), "walk", 0, .42f, 60);
                draw(r, m, i % cols * cell * ss, i / cols * cell * ss, cell * ss, cell * ss, (float) java.lang.Math.toRadians(-34), .28f, 1); }
            BufferedImage im = image(ss); Graphics2D g = im.createGraphics(); g.setFont(new Font("SansSerif", Font.BOLD, 13)); g.setColor(Color.WHITE);
            for (int i = 0; i < ids.size(); i++) g.drawString(ids.get(i), i % cols * cell + 6, i / cols * cell + 16); ImageIO.write(im, "png", new File(out)); return;
        }
        if (mode.equals("turn")) { clear(ids.size() * cell * ss, 4 * cell * ss); float[] ys = {0, 90, 180, -40};
            for (int i = 0; i < ids.size(); i++) for (int k = 0; k < 4; k++) { Rig r = Rig.get(ids.get(i)); draw(r, sim(r, new Animator(r), new Animator.State(), "idle", 0, .3f, 60), i * cell * ss, k * cell * ss, cell * ss, cell * ss, (float) java.lang.Math.toRadians(ys[k]), .15f, 1); }
            ImageIO.write(image(ss), "png", new File(out)); return; }
        if (mode.startsWith("film:")) { // film:clip+clip fps  -> numbered frames of one creature
            String[] f = mode.substring(5).split("\\+"); new File(out).mkdirs(); int n = 0; Rig r = Rig.get(ids.get(0)); Animator an = new Animator(r); Animator.State st = new Animator.State();
            for (String c : f) { float len = c.equals("walk") || c.equals("idle") ? 2f : r.clip(c).len + .35f; for (float t = 0; t < len; t += 1 / 30f) { Matrix4f[] m = sim(r, an, st, c, t, t, 30); clear(cell * ss, cell * ss); draw(r, m, 0, 0, cell * ss, cell * ss, (float) java.lang.Math.toRadians(-38), .2f, .8f); ImageIO.write(image(ss), "png", new File(out, String.format("%04d.png", n++))); } } return; }
        // strips: each row one creature:clip, 9 frames
        int cols = 9; List<String[]> rowsL = new ArrayList<>();
        for (String id : ids) { if (id.contains(":")) rowsL.add(id.split(":")); else if (mode.equals("all")) { rowsL.add(new String[]{id, "walk"}); for (String c : new TreeSet<>(Rig.get(id).clips.keySet())) rowsL.add(new String[]{id, c}); } else rowsL.add(new String[]{id, mode}); }
        clear(cols * cell * ss, rowsL.size() * cell * ss);
        for (int i = 0; i < rowsL.size(); i++) { Rig r = Rig.get(rowsL.get(i)[0]); String c = rowsL.get(i)[1]; float len = c.equals("walk") ? 1.1f : c.equals("idle") ? 2 : r.clip(c).len; Animator an = new Animator(r); Animator.State st = new Animator.State(); float last = 0; sim(r, an, st, "idle", -.3f, 0, 60);
            for (int k = 0; k < cols; k++) { float t = len * k / (cols - 1) * (c.equals("death") ? 1f : .97f) ; Matrix4f[] m = sim(r, an, st, c, last + 1 / 60f, java.lang.Math.max(t, last + 1 / 60f), 60); last = java.lang.Math.max(t, last + 1 / 60f);
                draw(r, m, k * cell * ss, i * cell * ss, cell * ss, cell * ss, (float) java.lang.Math.toRadians(-52), .16f, .78f); } }
        BufferedImage im = image(ss); Graphics2D g = im.createGraphics(); g.setFont(new Font("SansSerif", Font.BOLD, 12)); g.setColor(Color.WHITE); for (int i = 0; i < rowsL.size(); i++) g.drawString(String.join(" ", rowsL.get(i)), 4, i * cell + 14); ImageIO.write(im, "png", new File(out));
    }
}
