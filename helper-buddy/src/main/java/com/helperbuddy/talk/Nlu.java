package com.helperbuddy.talk;

import com.helperbuddy.gen.ExtraGen;
import com.helperbuddy.gen.Gen;
import com.helperbuddy.gen.StatueGen;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * The built-in brain that understands Thai and English orders (no AI needed). Pure Java, no Minecraft classes.
 * Typos are tolerated, Thai/English number words are read, several orders can be chained with "แล้ว / then".
 */
public final class Nlu {
    private Nlu() {}

    /** A bilingual text. */
    public record L(String th, String en) {
        public String get(boolean thai) {
            return thai ? th : en;
        }
    }

    // ================================================================== regex helpers
    static final String WB = "(?:(?<=[a-z0-9_])(?![a-z0-9_])|(?<![a-z0-9_])(?=[a-z0-9_]))";
    private static final Map<String, Pattern> CACHE = new HashMap<>();

    /** Compiles a JavaScript-style pattern: \b only counts ASCII letters/digits as word characters (Thai never is). */
    public static Pattern re(String js) {
        synchronized (CACHE) {
            return CACHE.computeIfAbsent(js, k -> Pattern.compile(k.replace("\\b", WB)));
        }
    }

    public static boolean test(String js, String t) {
        return re(js).matcher(t).find();
    }

    static Matcher match(String js, String t) {
        Matcher m = re(js).matcher(t);
        return m.find() ? m : null;
    }

    /** Thai words match anywhere (no spaces in Thai); English words must be whole words. */
    public static boolean has(String t, String... words) {
        for (String w : words) {
            if (!w.matches("[a-z' ]+")) {
                if (t.contains(w)) return true;
                continue;
            }
            if (re("(^|[^a-z])" + w.replace("'", "'?") + "([^a-z]|$)").matcher(t).find()) return true;
        }
        return false;
    }

    // ================================================================== normalising
    static final String PARTICLES = "(?:^|(?<=\\s))(?:ครับผม|ครับ|ค่ะ|คะ|นะครับ|นะคะ|นะจ๊ะ|นะจ้ะ|จ้า|จ้ะ|จ๊ะ|ด้วยนะ|หน่อยนะ|หน่อย|เถอะ|เถิด|ซิ|สิ(?!บ)|นะ|เลยนะ|ละ|ล่ะ)(?=\\s|$)"
            + "|(?:ครับผม|ครับ|ค่ะ|คะ|นะครับ|นะคะ|นะจ๊ะ|จ้า|จ้ะ|จ๊ะ|หน่อยนะ|หน่อย|เถอะ|ซิ|นะ|ล่ะ)$";

    public static String norm(String s) {
        String t = s.replaceAll("§.", "").toLowerCase(Locale.ROOT);
        StringBuilder b = new StringBuilder();
        for (char ch : t.toCharArray()) b.append(ch >= '๐' && ch <= '๙' ? (char) ('0' + (ch - '๐')) : ch);
        t = b.toString().replaceAll("(.)\\1{2,}", "$1$1").replaceAll("[!！?？~…]+", " ").replaceAll("\\s+", " ").trim();
        // words that merely end like a particle ("สถานะ" = status) are protected
        t = t.replace("สถานะ", "\uE000");
        for (int i = 0; i < 2; i++) t = t.replaceAll(PARTICLES, "").replaceAll("\\s+", " ").trim();
        t = t.replace("\uE000", "สถานะ");
        // common English contractions and fillers
        t = t.replace("can't", "cannot").replace("don't", "dont").replace("won't", "wont").replace("i'm", "im").replace("let's", "lets");
        t = t.replaceAll("^(please|pls|plz|hey buddy|buddy|hey)\\s+", "").replaceAll("\\s+(please|pls|plz)$", "");
        if (!t.startsWith("ช่วยด้วย") && !t.startsWith("ช่วยฉัน") && !t.startsWith("ช่วยเรา") && !t.equals("ช่วย"))
            t = t.replaceAll("^(ช่วยไป|ช่วย|รบกวน|ฝาก|ขอให้|อยากให้|ไหว้วาน)\\s*(?=\\S)", "");
        return t.trim();
    }

    static final Map<String, Integer> TH_D = Map.of("หนึ่ง", 1, "เอ็ด", 1, "สอง", 2, "ยี่", 2, "สาม", 3, "สี่", 4, "ห้า", 5, "หก", 6, "เจ็ด", 7, "แปด", 8);
    static final Map<String, Integer> EN_D = new HashMap<>();

    static {
        String[] w = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
                "sixteen", "seventeen", "eighteen", "nineteen", "twenty"};
        for (int i = 0; i < w.length; i++) EN_D.put(w[i], i);
        EN_D.put("thirty", 30);
        EN_D.put("forty", 40);
        EN_D.put("fifty", 50);
        EN_D.put("sixty", 60);
        EN_D.put("hundred", 100);
        EN_D.put("dozen", 12);
        EN_D.put("a couple of", 2);
        EN_D.put("a few", 3);
        EN_D.put("several", 5);
    }

    static int thDigit(String s) {
        if (s == null) return -1;
        if (s.equals("เก้า")) return 9;
        Integer v = TH_D.get(s);
        return v == null ? -1 : v;
    }

    /** Turns number words into digits (only used to read numbers, never for matching keywords). */
    public static String numify(String t) {
        String s = t.replaceAll("ติดลบ\\s*", "-").replaceAll("ลบ\\s*(?=\\d|หนึ่ง|สอง|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า|สิบ)", "-");
        // ร้อย (hundreds)
        Matcher m = Pattern.compile("(หนึ่ง|สอง|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า)?ร้อย").matcher(s);
        StringBuilder sb = new StringBuilder();
        while (m.find()) m.appendReplacement(sb, String.valueOf((m.group(1) != null ? thDigit(m.group(1)) : 1) * 100) + "+");
        m.appendTail(sb);
        s = sb.toString();
        m = Pattern.compile("(หนึ่ง|สอง|ยี่|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า)?สิบ(เอ็ด|หนึ่ง|สอง|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า)?").matcher(s);
        sb = new StringBuilder();
        while (m.find()) {
            int v = (m.group(1) != null ? thDigit(m.group(1)) : 1) * 10 + (m.group(2) != null ? thDigit(m.group(2)) : 0);
            m.appendReplacement(sb, String.valueOf(v));
        }
        m.appendTail(sb);
        s = sb.toString();
        m = Pattern.compile("(หนึ่ง|สอง|สาม|สี่|ห้า|หก|เจ็ด|แปด|เก้า)").matcher(s);
        sb = new StringBuilder();
        while (m.find()) m.appendReplacement(sb, String.valueOf(thDigit(m.group(1))));
        m.appendTail(sb);
        s = sb.toString();
        // "100+20" -> "120"
        m = Pattern.compile("(\\d+)\\+(\\d+)").matcher(s);
        sb = new StringBuilder();
        while (m.find()) m.appendReplacement(sb, String.valueOf(Integer.parseInt(m.group(1)) + Integer.parseInt(m.group(2))));
        m.appendTail(sb);
        s = sb.toString().replace("+", "");
        // english: "twenty five" -> 25, "two hundred" -> 200
        m = re("\\b(twenty|thirty|forty|fifty|sixty)[ -](one|two|three|four|five|six|seven|eight|nine)\\b").matcher(s);
        sb = new StringBuilder();
        while (m.find()) m.appendReplacement(sb, String.valueOf(EN_D.get(m.group(1)) + EN_D.get(m.group(2))));
        m.appendTail(sb);
        s = sb.toString();
        m = re("\\b(a couple of|a few|several|dozen|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty)\\b").matcher(s);
        sb = new StringBuilder();
        while (m.find()) m.appendReplacement(sb, String.valueOf(EN_D.get(m.group(1))));
        m.appendTail(sb);
        s = sb.toString();
        s = s.replaceAll("(\\d+) hundred", "$100").replace("เดียว", "1");
        return s;
    }

    // ================================================================== typo tolerance
    static int lev(String a, String b, int max) {
        if (Math.abs(a.length() - b.length()) > max) return max + 1;
        int[] prev = new int[b.length() + 1];
        for (int i = 0; i <= b.length(); i++) prev[i] = i;
        for (int i = 1; i <= a.length(); i++) {
            int[] cur = new int[b.length() + 1];
            cur[0] = i;
            int rowMin = i;
            for (int j = 1; j <= b.length(); j++) {
                int v = Math.min(Math.min(prev[j] + 1, cur[j - 1] + 1), prev[j - 1] + (a.charAt(i - 1) == b.charAt(j - 1) ? 0 : 1));
                cur[j] = v;
                rowMin = Math.min(rowMin, v);
            }
            if (rowMin > max) return max + 1;
            prev = cur;
        }
        return prev[b.length()];
    }

    static int tol(int len) {
        return len >= 11 ? 2 : len >= 6 ? 1 : 0;
    }

    static int[] fuzzyFind(String text, String word) {
        int i = text.indexOf(word);
        if (i >= 0) return new int[] {i, i + word.length()};
        int m = tol(word.length());
        if (m == 0) return null;
        int[] best = null;
        int bd = m + 1;
        for (int len = word.length() - 1; len <= word.length() + 1; len++) {
            if (len < 3) continue;
            for (int s = 0; s + len <= text.length(); s++) {
                String piece = text.substring(s, s + len);
                if (piece.charAt(0) != word.charAt(0)) continue;
                int d = lev(piece, word, m);
                if (d < bd) {
                    bd = d;
                    best = new int[] {s, s + len};
                }
            }
        }
        return bd <= m ? best : null;
    }

    public static String fixTypos(String text, String[] keys) {
        String t = text;
        for (String k : keys) {
            if (t.contains(k)) continue;
            int[] r = fuzzyFind(t, k);
            if (r != null) t = t.substring(0, r[0]) + k + t.substring(r[1]);
        }
        return t;
    }

    static final String[] ORDER_KEYS = {
            "ขุดแร่", "ตัดไม้", "ตัดต้นไม้", "สร้างบ้าน", "สร้างเหมือง", "หาอาหาร", "ทำอาหาร", "เก็บเข้าหีบ", "เอาของมา", "ยกเลิก", "สถานะ",
            "เลเวล", "กลับบ้าน", "ตามมา", "รอตรงนี้", "ช่วยด้วย", "ช่วยสู้", "ปราสาท", "ปิรามิด", "โรงแรม", "โรงเรียน", "โรงพยาบาล", "ห้องสมุด", "รูปปั้น",
            "ประตูเนเธอร์", "เรือนจำ", "โรงนา", "อิกลู", "หอคอย", "คฤหาสน์", "ประภาคาร", "ใต้ดิน", "บังเกอร์", "บ้านหรู", "หลบภัย", "ต้นไม้", "ทะเลทราย",
            "เนเธอร์", "แบล็กสโตน", "ดีพสเลท", "ควอตซ์", "เพชร", "เหล็ก", "ทองแดง", "เรดสโตน", "มรกต", "โมเดิร์น", "ยุคกลาง", "สระ", "ปล่องไฟ", "ระเบียง",
            "ชั้น", "ล่าสัตว์", "เก็บเกี่ยว", "คราฟต์", "ถลุงแร่", "ปลูกผัก", "คบเพลิง",
            "castle", "pyramid", "igloo", "tower", "mansion", "lighthouse", "underground", "bunker", "treehouse", "shelter", "villa", "luxury",
            "diamond", "build", "house", "chop", "mine", "follow", "status", "cancel", "come", "stay", "craft", "smelt", "harvest", "hospital", "library",
            "school", "prison", "church", "market", "statue", "portal",
    };

    // ================================================================== ores / directions
    public static final String[][] ORE_WORDS = {
            {"copper", "(ทองแดง|copper)"}, {"gold", "(ทอง(?!แดง)|gold)"}, {"diamond", "(เพชร|diamond)"}, {"iron", "(เหล็ก|iron)"},
            {"coal", "(ถ่าน|coal)"}, {"redstone", "(เรดสโตน|หินแดง|redstone)"}, {"lapis", "(ลาพิส|ลาปิส|lapis)"}, {"emerald", "(มรกต|emerald)"},
            {"nether", "(ควอตซ์|ควอทซ์|quartz)"}, {"debris", "(เศษโบราณ|debris|netherite|เนเธอร์ไรท์|นีเธอไรต์|เนเธอไรต์|เนเธอร์ไรต์|เนเธอไรท์)"},
    };

    public static List<String> oresIn(String t) {
        List<String> out = new ArrayList<>();
        // words that only look like an ore: "กระบองเพชร" (cactus), "หินเหล็กไฟ" (flint), "ถ่านไม้" / charcoal
        String s = t.replaceAll("กระบองเพชร|หินเหล็กไฟ|เหล็กไฟ|ถ่านไม้|charcoal|flint and steel", " ");
        for (String[] o : ORE_WORDS) if (test(o[1], s)) out.add(o[0]);
        return out;
    }

    static String dirIn(String t) {
        if (test("(ตะวันออก|\\beast\\b)", t)) return "east";
        if (test("(ตะวันตก|\\bwest\\b)", t)) return "west";
        if (test("((ทิศ|ทาง|ไป)\\s*เหนือ|\\bnorth\\b)", t)) return "north";
        if (test("((ทิศ|ทาง|ไป)\\s*ใต้(?!ดิน)|\\bsouth\\b)", t)) return "south";
        return null;
    }

    // ================================================================== mine description
    public static final class MineOpts {
        public Integer y, depth, length, branch;
        public boolean flat, atHelper;
        public String dir;
    }

    static final Map<String, Integer> ORE_LEVEL = Map.of("diamond", -54, "redstone", -54, "gold", -16, "iron", 16, "copper", 48, "lapis", 0, "coal", 48, "debris", 15, "emerald", 100);

    public record MineReq(MineOpts o, List<L> said) {}

    public static MineReq parseMine(String t) {
        String n = numify(t);
        MineOpts o = new MineOpts();
        List<L> said = new ArrayList<>();
        Matcher m = match("(?:\\by\\b|ระดับ|ความสูง|\\blevel\\b)\\s*[=:]?\\s*(-?\\d+)", n);
        if (m != null) {
            o.y = Integer.parseInt(m.group(1));
            said.add(new L("ระดับ Y=" + o.y, "down to Y=" + o.y));
        }
        m = match("(?:ลึก|depth|deep)\\s*(?:ลง)?\\s*(\\d+)", n);
        if (m == null) m = match("(?:ลง(?:ไป)?)\\s*(\\d+)\\s*(?:บล็อก|blocks?)", n);
        if (m == null) m = match("(\\d+)\\s*(?:บล็อก|blocks?)?\\s*(?:down|deep)", n);
        if (m != null && o.y == null) {
            o.depth = Math.abs(Integer.parseInt(m.group(1)));
            said.add(new L("ลึก " + o.depth + " บล็อก", o.depth + " blocks deep"));
        }
        m = match("(?:ยาว|length|long)\\s*(\\d+)", n);
        if (m == null) m = match("(\\d+)\\s*(?:บล็อก|blocks?)?\\s*long", n);
        if (m != null) {
            o.length = Integer.parseInt(m.group(1));
            said.add(new L("ยาว " + o.length, o.length + " long"));
        }
        m = match("(?:กิ่ง|แขนง|ทางแยก|branch(?:es)?)\\s*(?:ยาว|length|long)?\\s*(\\d+)", n);
        if (m != null) {
            o.branch = Integer.parseInt(m.group(1));
            said.add(new L("กิ่งยาว " + o.branch, "branches " + o.branch + " long"));
        }
        if (test("(ไม่(ต้อง)?(มี|เอา)?(กิ่ง|แขนง|ทางแยก)|no branch|without branch)", t)) {
            o.branch = 0;
            said.add(new L("ไม่มีกิ่ง", "no branches"));
        }
        if (test("(แนวนอน|ไม่ต้องลง|ไม่ต้องขุดลง|ระดับนี้|ตรงระดับนี้|\\bflat\\b|horizontal|this level|same level|straight)", t)) {
            o.flat = true;
            said.add(new L("แนวนอนที่ระดับนี้", "straight at this level"));
        }
        String d = dirIn(t);
        if (d != null) {
            o.dir = d;
            said.add(new L(switch (d) {
                case "north" -> "ไปทิศเหนือ";
                case "south" -> "ไปทิศใต้";
                case "east" -> "ไปทิศตะวันออก";
                default -> "ไปทิศตะวันตก";
            }, "heading " + d));
        }
        if (o.y == null && o.depth == null && !o.flat) {
            for (String g : oresIn(t)) {
                Integer lv = ORE_LEVEL.get(g);
                if (lv != null) {
                    o.y = lv;
                    said.add(new L("ลงไปที่ Y=" + lv + " (ดีสำหรับ" + oreName(g, true) + ")", "down to Y=" + lv + " (best for " + oreName(g, false) + ")"));
                    break;
                }
            }
        }
        if (test("(ตรงนั้น|ที่นั่น|ตรงที่นาย|ตรงที่อยู่|where you are|\\bthere\\b)", t)) o.atHelper = true;
        return new MineReq(o, said);
    }

    public static String oreName(String g, boolean th) {
        return switch (g) {
            case "coal" -> th ? "ถ่านหิน" : "coal";
            case "copper" -> th ? "ทองแดง" : "copper";
            case "iron" -> th ? "เหล็ก" : "iron";
            case "gold" -> th ? "ทอง" : "gold";
            case "redstone" -> th ? "เรดสโตน" : "redstone";
            case "lapis" -> th ? "ลาพิส" : "lapis";
            case "diamond" -> th ? "เพชร" : "diamonds";
            case "emerald" -> th ? "มรกต" : "emeralds";
            case "nether" -> th ? "ควอตซ์/ทองเนเธอร์" : "nether quartz/gold";
            case "debris" -> th ? "เศษโบราณ" : "ancient debris";
            default -> g;
        };
    }

    // ================================================================== house description
    static final Object[][] NEW_TYPES = {
            {"skyscraper", "(ตึกระฟ้า|ตึกสูง|ตึกออฟฟิศ|ตึกสำนักงาน|อาคารสูง|ตึกใหญ่|skyscraper|office (?:tower|building)|high.?rise|tower block)", true},
            {"elevator", "(ลิฟต์น้ำ|ลิฟท์น้ำ|ลิฟต์|ลิฟท์|water (?:elevator|lift)|bubble (?:column )?(?:elevator|lift)|\\belevator\\b)", false},
            {"windmill", "(กังหันลม|โรงสีลม|wind ?mill)", true},
            {"ship", "(เรือโจรสลัด|เรือใบ|เรือสำเภา|เรือรบ|เรือสินค้า|เรือลำใหญ่|(?:สร้าง|ทำ|ต่อ)เรือ(?!น)|pirate ship|sailing ship|galleon|\\bship\\b)", false},
            {"bank", "(ธนาคาร|แบงค์|แบงก์|\\bbank\\b)", true},
            {"secrethouse", "(บ้านลับ|บ้านซ่อน|บ้านที่ซ่อน|ห้องลับ|ประตูลับ|ทางลับ|ทางเข้าลับ|ชั้นหนังสือลับ|secret (?:house|room|door|passage|entrance)|hidden (?:house|room|door|passage|entrance))", true},
            {"basement", "(เบสเมนต์|เบสเม้นต์|เบสเมน|เบสเม้น|ห้องใต้ถุน|บ้าน(?:ที่)?มีห้องใต้ดิน|basement)", true},
            {"sorter", "(เครื่องคัดแยกของ|เครื่องคัดแยก|เครื่องคัดของ|เครื่องแยกของ|ระบบคัดแยก|ระบบแยกของ|ระบบคัดของ|คัดแยกของอัตโนมัติ|แยกของอัตโนมัติ|item ?sorter|sorting (?:system|machine)|auto(?:matic)? ?sorter|storage sorter|\\bsorter\\b)", false},
            {"storage", "(ห้องเก็บของ|บ้านเก็บของ|ที่เก็บของ|โรงเก็บของ|คลังเก็บของ|โกดังเก็บของ|ห้องหีบ|storage|store ?room|storehouse|chest room)", false},
            {"underground", "(ห้องนิรภัย|นิรภัย|\\bvault\\b|ไซโล|\\bsilo\\b)", true},
            {"statue", "(รูปปั้น|ปั้น|ประติมากรรม|โมเดล|statue|sculpture|\\bmodel\\b|pixel ?art|พิกเซล)", true},
            {"portal", "(ประตูเนเธอร์|ประตูนรก|ประตูมิติ|พอร์ทัล|พอร์ตัล|nether ?portal|\\bportal\\b)", true},
            {"autodoor", "(ประตูอัตโนมัติ|ประตูออโต้|ประตูเหล็กอัตโนมัติ|ประตูเปิดเอง|automatic door|auto ?door|self.?opening door)", true},
            {"supersmelter", "((?:ซูเปอร์|ซุปเปอร์|ซุเปอร์) ?(?:สเมล|เตา)|เตาเผาหลายเตา|เตาหลายเตา|super ?smelter|mega ?smelter|furnace array)", false},
            {"smelter", "(เตาอัตโนมัติ|เตาเผาอัตโนมัติ|เตาถลุงอัตโนมัติ|ระบบเผาอัตโนมัติ|auto ?smelter|automatic furnace|auto ?furnace)", true},
            {"canefarm", "(ฟาร์มอ้อย|ไร่อ้อย|อ้อยอัตโนมัติ|อ้อยออโต้|sugar ?cane farm|cane farm|auto ?sugar ?cane)", false},
            {"bamboofarm", "(ฟาร์มไผ่|ฟาร์มต้นไผ่|ฟาร์มหน่อไม้|ไร่ไผ่|ไผ่อัตโนมัติ|ไผ่ออโต้|bamboo ?farm|auto ?bamboo)", false},
            {"cactusfarm", "(ฟาร์มกระบองเพชร|ฟาร์มแคคตัส|ไร่กระบองเพชร|กระบองเพชรอัตโนมัติ|cactus ?farm|cacti ?farm|auto ?cactus)", false},
            {"music", "(เครื่องเล่นเพลง|เครื่องทำเพลง|เครื่องดนตรีเรดสโตน|กล่องดนตรี|เพลงโน้ตบล็อก|เพลงโน๊ตบล็อก|เพลงโน้ตบล็อค|เพลงเรดสโตน|note ?block (?:song|music|player|machine)|music (?:box|machine|player)|song (?:player|machine)|noteblock song|redstone music)", false},
            {"fruitfarm", "(ฟาร์มฟักทอง|ฟาร์มแตงโม|ฟาร์มแตง|ไร่ฟักทอง|ไร่แตงโม|ฟักทองอัตโนมัติ|แตงโมอัตโนมัติ|pumpkin farm|melon farm|auto ?pumpkin|auto ?melon)", false},
            {"chickencooker", "(เครื่องอบไก่|เครื่องย่างไก่|ที่อบไก่|อบไก่อัตโนมัติ|ย่างไก่อัตโนมัติ|ไก่สุกอัตโนมัติ|ไก่ย่างอัตโนมัติ|ฟาร์มไก่(?:สุก|ย่าง|อบ|อัตโนมัติ|ออโต้)|ฟาร์มไข่ไก่อัตโนมัติ|chicken cooker|cooked chicken farm|auto(?:matic)? chicken farm|chicken farm auto)", true},
            {"chickencooker", "(ฟาร์มไก่|chicken farm)", false},
            {"tradinghall", "(ห้องค้าขาย(?:ชาวบ้าน)?|ห้องเทรด(?:ชาวบ้าน)?|ห้องแลกของ(?:ชาวบ้าน)?|ห้องแลกเปลี่ยน(?:ชาวบ้าน)?|ห้องขังชาวบ้าน|คุกชาวบ้าน|ตลาดชาวบ้าน|ที่เทรดชาวบ้าน|trading hall|villager trading|trade hall|villager hall|villager trader)", true},
            {"honeyfarm", "(ฟาร์มน้ำผึ้ง|ฟาร์มผึ้ง|ฟาร์มรวงผึ้ง|ฟาร์มรังผึ้ง|น้ำผึ้งอัตโนมัติ|รวงผึ้งอัตโนมัติ|honey ?farm|bee ?farm|honeycomb farm|auto(?:matic)? honey)", true},
            {"ironfarm", "(ฟาร์มเหล็ก|ฟาร์มไอรอน|ฟาร์มโกเล็ม|ฟาร์มโกเลม|ไอรอนฟาร์ม|iron ?farm|(?:iron )?golem farm)", true},
            {"mobfarm", "(ฟาร์มม็อบ|ฟาร์มมอบ|ฟาร์มมอนสเตอร์|ฟาร์มมอน|ฟาร์ม ?xp|ฟาร์ม ?exp|ฟาร์มเอ็กซ์พี|ฟาร์มเลเวล|ฟาร์มเวล|ฟาร์มประสบการณ์|mob ?farm|monster farm|xp ?farm|exp ?farm|experience farm|mob grinder|dark ?room farm)", true},
            {"cropfarm", "(ฟาร์มผัก|ฟาร์มพืช|ฟาร์มข้าวสาลี|ฟาร์มข้าว|ฟาร์มแครอท|ฟาร์มมันฝรั่ง|ฟาร์มกดปุ่ม|crop farm|wheat farm|carrot farm|potato farm|vegetable farm|veggie farm)", false},
            {"flyingmachine", "(เครื่องบินสไลม์|เครื่องบินเรดสโตน|เครื่องบินลูกสูบ|เครื่องบินได้|เครื่องบินอัตโนมัติ|เครื่องจักรบิน|ยานสไลม์|flying ?machine|slime ?(?:block )?(?:flying )?machine|piston ?(?:flying )?machine|redstone (?:plane|airship))", false},
            {"cobblegen", "(เครื่องปั๊มหิน|เครื่องปั้มหิน|เครื่องทำหิน|เครื่องผลิตหิน|ปั๊มหิน|cobble(?:stone)? ?gen(?:erator)?|stone generator|rock generator)", false},
            {"lamp", "(ไฟเปิดปิด|สวิตช์ไฟ|สวิทช์ไฟ|โคมไฟเรดสโตน|ไฟเรดสโตน|ไฟพื้น|light switch|redstone lamps?|lamp switch|floor lights?)", true},
            {"prison", "(คุก|เรือนจำ|ที่คุมขัง|ห้องขัง|สถานีตำรวจ|\\bprison\\b|\\bjail\\b|\\bcell ?block\\b|police)", true},
            {"hospital", "(โรงพยาบาล|สถานพยาบาล|คลินิก|สถานีอนามัย|\\bhospital\\b|\\bclinic\\b)", true},
            {"hotel", "(โรงแรม|โฮเทล|โฮสเทล|เกสต์เฮ้าส์|เกสต์เฮาส์|โรงเตี๊ยม|ที่พักแรม|อพาร์ทเมนท์|คอนโด|\\bhotel\\b|\\bhostel\\b|\\bmotel\\b|\\binn\\b|guest ?house|apartment|condo)", true},
            {"school", "(โรงเรียน|วิทยาลัย|มหาวิทยาลัย|อนุบาล|ห้องเรียน|\\bschool\\b|\\bcollege\\b|\\buniversity\\b|\\bacademy\\b|\\bclassroom\\b)", true},
            {"library", "(ห้องสมุด|หอสมุด|พิพิธภัณฑ์|\\blibrary\\b|\\bmuseum\\b)", true},
            {"church", "(โบสถ์|มหาวิหาร|ศาลเจ้า|มัสยิด|\\bchurch\\b|\\bchapel\\b|\\bcathedral\\b|\\btemple\\b|\\bshrine\\b|\\bmosque\\b|วัด)", false},
            {"barn", "(โรงนา|คอกม้า|คอกสัตว์|เล้าไก่|คอกวัว|คอกหมู|โรงม้า|โกดัง|คลังสินค้า|โรงงาน|โรงจอดรถ|โรงรถ|\\bbarn\\b|\\bstable\\b|\\bcoop\\b|\\bwarehouse\\b|\\bgarage\\b|\\bfactory\\b)", true},
            {"market", "(ตลาด|ร้านค้า|ร้านขาย|ร้านอาหาร|ร้านกาแฟ|คาเฟ่|ซุปเปอร์|\\bmarket\\b|\\bshop\\b|\\bbazaar\\b|\\bstore\\b|\\bcafe\\b|\\brestaurant\\b)", false},
    };
    static final String BUILD_VERB = "(สร้าง|ทำ|ก่อ|ปั้น|อยากได้|ขอ|ตั้ง|เอา|build|make|create|construct|put up|want|need)";

    public static String matchNewType(String t) {
        for (Object[] e : NEW_TYPES)
            if (test((String) e[1], t) && ((Boolean) e[2] || test(BUILD_VERB, t))) return (String) e[0];
        return null;
    }

    static final Object[][] BUNKER_WORDS = {
            {1, "(บังเกอร์ทหาร|ทหาร|ฐานทัพ|military|army|ทางเดินยาว|corridor)"},
            {2, "(โถง|ถ้ำ|ทรงกลม|วงกลม|cavern|cave|round|circular|dome)"},
            {3, "(นิรภัย|ห้องเก็บ|ของมีค่า|vault|treasure|safe room)"},
            {4, "(ไซโล|หลุมลึก|หลุมใหญ่|ปล่อง|silo|shaft|deep)"},
            {0, "(คลาสสิก|ธรรมดา|classic|basic|cellar|ห้องใต้ดิน)"},
    };
    static final String[][] TYPE_RE = {
            {"underground", "(ใต้ดิน|ใต้พื้น|ฝังดิน|ขุดบ้าน|บังเกอร์|bunker|ฐานลับ|ห้องลับ|บ้านถ้ำ|ในถ้ำ|underground|basement|dugout|ฐานทัพลับ|secret base)"},
            {"safehouse", "(หลบภัย|ที่หลบ|ปลอดภัย|กันมอน|กันซอมบี้|กันครีปเปอร์|กันสัตว์ประหลาด|เซฟเฮ|เซฟ ?เฮ้?าส์|safe ?house|shelter|refuge|panic ?room|หลบมอน|หนีมอน|zombie ?proof|monster ?proof)"},
            {"mansion", "(บ้านหรู|หรูหรา|หรู|คฤหาสน์|วิลล่า|วิลลา|villa|mansion|luxur|palace|พระราชวัง|วังหลวง|ไฮโซ|เศรษฐี|บ้านรวย|บ้านโอ่อ่า|โอ่อ่า|ระดับห้าดาว|รีสอร์ท|resort|rich)"},
            {"lighthouse", "(ประภาคาร|light ?house)"},
            {"igloo", "(อิกลู|igloo|บ้านหิมะ|บ้านน้ำแข็ง|snow ?house|ice ?house)"},
            {"pyramid", "(ปิรามิด|พีระมิด|พีรามิด|pyramid)"},
            {"treehouse", "(บ้านต้นไม้|ต้นไม้|tree ?house|บนต้นไม้|บนต้น|บ้านบนต้น)"},
            {"nether", "(เนเธอร์|nether|ป้อมนรก|นรก|แบล็กสโตน|แบลคสโตน|blackstone)"},
            {"castle", "(ปราสาท|castle|ป้อมปราการ|ป้อม|fortress|\\bkeep\\b|อัศวิน|kingdom)"},
            {"tower", "(หอคอย|หอสูง|หอสังเกต|หอนาฬิกา|tower|watchtower)"},
            {"desert", "(ทะเลทราย|desert|อาหรับ|arab)"},
    };
    /** Words for the designer themes, in the order of DesignGen.THEMES (null: only picked at random, its words belong to a building type). */
    static final String[] THEME_RE = {
            "(สแกนดิเนเวีย|สแกนดิ|scandi|scandinavian|nordic|นอร์ดิก)", "(ญี่ปุ่น|japan|เจแปน|ซามูไร|samurai)",
            "(เมดิเตอร์เรเนียน|เมดิเตอร์|ซานโตรินี|กรีก|mediterranean|greek|santorini|สเปน|spanish)", "(โกธิค|โกธิก|gothic|ผีสิง|haunted|แวมไพร์|vampire|บ้านมืด|dark house)",
            "(ซากุระ|sakura|cherry blossom)", "(ขาวดำ|black.?and.?white|ล้ำๆ|ล้ำสมัย|อนาคต|futuristic|ultra.?modern)", "(ลอฟท์|ลอฟ|\\bloft\\b|industrial|อินดัส)",
            "(ริมทะเล|ชายทะเล|ชายหาด|beach|seaside|ocean house|ocean villa)", null, null, "(ไม้ไผ่|bamboo|ทรอปิคอล|tropical|บาหลี|bali|ฮาวาย|hawai)",
            "(บ้านหิน|stone house|stone manor|stone cottage)", "(ป่าโกงกาง|swamp|หนองน้ำ|บึง)", "(ชาเลต์|ชาเลท|chalet|ฤดูหนาว|winter)", null,
            "(บ้านเห็ด|เห็ด|mushroom|เทพนิยาย|fairy|แฟนตาซี|fantasy)", "(โมเดิร์นกระจก|บ้านกระจก|glass house|glass modern)",
            "(โมเดิร์นไม้|บ้านไม้โมเดิร์น|modern wood|wooden modern)", "(ทิวดอร์|tudor|ไม้ครึ่งปูน|half.?timber)", "(ไม้สัก|teak)",
            "(ฟาร์มเฮาส์|farm ?house|บ้านไร่)",
    };
    static final String COOL_RE = "(เฟี้ยว|เฟียว|เท่ๆ|เท่มาก|บ้านเท่|สุดเท่|ดีไซน์|เก๋|ชิค|สวยๆ|สวยมาก|\\bcool\\b|stylish|awesome|\\bdesign|\\bchic\\b|fancy|ไม่ซ้ำ|แบบใหม่|สไตล์ใหม่)";

    static final String[] TYPE_KEYS = {"โรงแรม", "โรงเรียน", "โรงพยาบาล", "ห้องสมุด", "รูปปั้น", "ประตูเนเธอร์", "เรือนจำ", "โรงนา", "ปราสาท", "ปิรามิด", "อิกลู",
            "หอคอย", "คฤหาสน์", "ประภาคาร", "ใต้ดิน", "บังเกอร์", "บ้านหรู", "หลบภัย", "ต้นไม้", "ทะเลทราย", "เนเธอร์", "แบล็กสโตน", "ดีพสเลท", "ควอตซ์",
            "โมเดิร์น", "ยุคกลาง", "castle", "pyramid", "igloo", "tower", "mansion", "lighthouse", "underground", "bunker", "treehouse", "shelter", "villa",
            "luxury", "safehouse", "ธนาคาร", "บ้านลับ", "เบสเมนต์", "ห้องเก็บของ", "ตึกระฟ้า", "ลิฟต์น้ำ", "กังหันลม", "เรือใบ"};
    static final Object[][] MAT_RE = {
            {1, "(อิฐหิน|หินอิฐ|stone ?brick|หิน|stone|cobble|แกรนิต|granite)"},
            {3, "(อิฐแดง|อิฐ|brick)"},
            {4, "(หินทราย|ทราย|sand)"},
            {5, "(ดีพสเลท|ดีปสเลท|deepslate)"},
            {6, "(แบล็กสโตน|แบลคสโตน|หินดำ|blackstone)"},
            {7, "(ควอตซ์|ควอทซ์|quartz|ขาวล้วน|white marble|marble)"},
            {8, "(อิฐโคลน|โคลน|\\bmud\\b)"},
            {9, "(ปริซึม|prismarine)"},
    };

    /** House options read from a sentence + what was understood (for the reply). `rel` = changes to the last design. */
    public static final class HouseReq {
        public final Gen.Opts o = new Gen.Opts();
        public final List<L> said = new ArrayList<>();
        public Integer relSize, relFloors;
        public boolean same;
        public String typeAsked; // "ai" when nothing known matched but the player wants something built
        public String free;

        public boolean rel() {
            return relSize != null || relFloors != null || same;
        }
    }

    public static HouseReq parseHouse(String raw0) {
        return parseHouse(raw0, null);
    }

    /**
     * The AI's exact form for a ready-made design: "build design ironfarm", "build design tradinghall 6 cells",
     * "build design standard 3 floors with a pool". The id is one of ExtraGen.TYPES, so the tested design is built
     * whatever words the AI chose; the rest is read like any other order (size, floors, counts, style).
     */
    static final Pattern DESIGN_FORM = Pattern.compile("^(?:build|make|construct)\\s+(?:a\\s+|the\\s+)?design\\s*[:=]?\\s*([a-z_]+)\\b\\s*(.*)$", Pattern.CASE_INSENSITIVE | Pattern.DOTALL);

    /** The design id in an exact "build design <id> ..." order, or null. */
    public static String designOf(String raw) {
        Matcher m = DESIGN_FORM.matcher(raw.trim());
        if (!m.find()) return null;
        String id = m.group(1).toLowerCase(Locale.ROOT).replace("_", "");
        if (id.equals("house")) id = "standard";
        return ExtraGen.isType(id) ? id : null;
    }

    static HouseReq parseHouse(String raw0, String forced) {
        String t0 = fixTypos(raw0, TYPE_KEYS);
        String t = t0;
        String n = numify(t0);
        HouseReq r = new HouseReq();
        Gen.Opts o = r.o;
        List<L> said = r.said;
        // ---- exact size
        Matcher m = match("(\\d+)\\s*(?:x|×|\\*|คูณ|by)\\s*(\\d+)", n);
        if (m != null) {
            o.w = Math.max(5, Math.min(41, Integer.parseInt(m.group(1))));
            o.d = Math.max(5, Math.min(41, Integer.parseInt(m.group(2))));
            said.add(new L("กว้าง " + o.w + " ยาว " + o.d, o.w + " x " + o.d));
        } else {
            m = match("(?:กว้าง|width|wide)\\s*(\\d+)", n);
            if (m == null) m = match("(\\d+)\\s*(?:blocks?\\s*)?wide", n);
            if (m != null) {
                o.w = Math.max(5, Math.min(41, Integer.parseInt(m.group(1))));
                said.add(new L("กว้าง " + o.w, o.w + " wide"));
            }
            m = match("(?:ยาว|ลึก|length|long|deep)\\s*(\\d+)", n);
            if (m == null) m = match("(\\d+)\\s*(?:blocks?\\s*)?(?:long|deep)", n);
            if (m != null) {
                o.d = Math.max(5, Math.min(41, Integer.parseInt(m.group(1))));
                said.add(new L("ยาว " + o.d, o.d + " long"));
            }
        }
        m = match("(?:สูง|height|tall)\\s*(\\d+)\\s*(?:บล็อก|บล็อค|เมตร|blocks?|m)?(?!\\s*ชั้น)", n);
        if (m == null) m = match("(\\d+)\\s*(?:blocks?|m)\\s*(?:tall|high)", n);
        if (m != null && !test("(สูง|height|tall)\\s*\\d+\\s*(ชั้น|floor)", n)) {
            o.height = Math.max(8, Math.min(60, Integer.parseInt(m.group(1))));
            said.add(new L("สูง " + o.height + " บล็อก", o.height + " blocks tall"));
        }
        // ---- relative changes
        if (test("(ใหญ่ขึ้น|ใหญ่กว่า|ใหญ่กว่าเดิม|ขยาย|ใหญ่อีก|bigger|larger|expand)", t0)) r.relSize = 1;
        else if (test("(เล็กลง|เล็กกว่า|ย่อ|smaller|shrink)", t0)) r.relSize = -1;
        if (test("(เพิ่มชั้น|อีกชั้น|สูงขึ้น|สูงกว่า|เพิ่มอีกชั้น|more floors|taller|one more floor|extra floor)", t0)) r.relFloors = 1;
        else if (test("(ลดชั้น|เตี้ยลง|น้อยชั้นลง|fewer floors|shorter)", t0)) r.relFloors = -1;
        if (test("(แบบเดิม|เหมือนเดิม|อันเดิม|หลังเดิม|เหมือนหลังที่แล้ว|อีกหลัง|same as before|same again|another one|อีกหลังนึง|same one)", t0)) r.same = true;
        if (r.rel()) {
            said.add(new L("ปรับจากแบบล่าสุด" + (r.relSize != null ? (r.relSize > 0 ? " ใหญ่ขึ้น" : " เล็กลง") : "") + (r.relFloors != null ? (r.relFloors > 0 ? " เพิ่มชั้น" : " ลดชั้น") : ""),
                    "like the last one" + (r.relSize != null ? (r.relSize > 0 ? ", bigger" : ", smaller") : "") + (r.relFloors != null ? (r.relFloors > 0 ? ", one more floor" : ", one floor less") : "")));
        }
        // ---- type
        String nt = forced != null ? forced : matchNewType(raw0);
        if (nt == null) nt = matchNewType(t0);
        if ("standard".equals(nt)) {
            // a plain house: no other kind of building, whatever the rest says
        } else if (nt != null) o.type = nt;
        else
            for (String[] e : TYPE_RE)
                if (test(e[1], t0)) {
                    o.type = e[0];
                    break;
                }
        if (o.type != null) said.add(new L("ประเภท" + ExtraGen.typeName(o.type, true), ExtraGen.typeName(o.type, false)));
        // ---- variant / model
        m = match("(?:แบบที่|แบบ|variant|version|\\bv)\\s*(\\d{1,2})(?!\\s*(?:ชั้น|floor|x|×|คูณ))", n);
        if (m != null && Integer.parseInt(m.group(1)) >= 1 && o.type != null) {
            o.variant = Integer.parseInt(m.group(1)) - 1;
            said.add(new L("แบบที่ " + m.group(1), "variant " + m.group(1)));
        } else if ("underground".equals(o.type)) {
            for (Object[] e : BUNKER_WORDS)
                if (test((String) e[1], t0.replace("ใต้ดิน", " "))) {
                    o.variant = (Integer) e[0];
                    said.add(new L("แบบ" + com.helperbuddy.gen.BunkerGen.VARIANTS[o.variant][0], com.helperbuddy.gen.BunkerGen.VARIANTS[o.variant][1]));
                    break;
                }
        }
        if ("music".equals(o.type) && o.variant == null) {
            for (int i = 0; i < com.helperbuddy.gen.RedstoneGen.SONG_WORDS.length; i++)
                if (test(com.helperbuddy.gen.RedstoneGen.SONG_WORDS[i], t0)) {
                    o.variant = i;
                    said.add(new L("เพลง" + com.helperbuddy.gen.RedstoneGen.SONGS[i].th(), com.helperbuddy.gen.RedstoneGen.SONGS[i].en()));
                    break;
                }
        }
        if ("ship".equals(o.type) && o.variant == null && test("(สินค้า|merchant|trade|ใบขาว|white)", t0)) o.variant = 1;
        if ("skyscraper".equals(o.type) && o.variant == null) {
            if (test("(ดำ|black|dark)", t0)) o.variant = 1;
            else if (test("(ขาว|white|office|ออฟฟิศ|สำนักงาน)", t0)) o.variant = 2;
        }
        if ("windmill".equals(o.type) && o.variant == null && test("(ดัตช์|ฮอลแลนด์|dutch|ใบแดง|red)", t0)) o.variant = 1;
        if ("fruitfarm".equals(o.type) && o.variant == null) {
            o.variant = test("(แตงโม|แตง|melon)", t0) ? 1 : 0;
            said.add(new L(com.helperbuddy.gen.RedstoneGen.FRUITS[o.variant][0], com.helperbuddy.gen.RedstoneGen.FRUITS[o.variant][1]));
        }
        if ("cropfarm".equals(o.type)) {
            if (o.variant == null) {
                boolean w = test("(ข้าวสาลี|wheat)", t0), c = test("(แครอท|carrot)", t0), pt = test("(มันฝรั่ง|potato)", t0);
                if (w && !c && !pt) o.variant = 0;
                else if (c && !w && !pt) o.variant = 1;
                else if (pt && !w && !c) o.variant = 2;
                if (o.variant != null) said.add(new L(com.helperbuddy.gen.RedstoneGen.CROPS[o.variant][1], com.helperbuddy.gen.RedstoneGen.CROPS[o.variant][2]));
            }
            Matcher fm = match("(\\d+)\\s*(?:ช่อง|คอลัมน์|แถว|blocks? wide|wide|columns?|rows?)", n);
            if (fm != null) {
                o.w = Math.max(3, Math.min(15, Integer.parseInt(fm.group(1))));
                said.add(new L("กว้าง " + o.w, o.w + " wide"));
            }
        }
        if ("tradinghall".equals(o.type)) {
            Matcher hm = match("(\\d+)\\s*(?:ห้อง|ช่อง|คน|ตัว|cells?|villagers?|rooms?|stalls?)", n);
            if (hm != null) {
                o.w = Math.max(2, Math.min(10, Integer.parseInt(hm.group(1))));
                said.add(new L(o.w + " ห้อง", o.w + " cells"));
            }
        }
        if ("cactusfarm".equals(o.type)) {
            Matcher cm = match("(\\d+)\\s*(?:ต้น|อัน|ช่อง|cacti|cactus(?:es)?|plants?)", n);
            if (cm != null) {
                o.w = Math.max(2, Math.min(14, Integer.parseInt(cm.group(1))));
                said.add(new L(o.w + " ต้น", o.w + " cacti"));
            }
        }
        if ("honeyfarm".equals(o.type)) {
            Matcher hm = match("(\\d+)\\s*(?:รัง|hives?|nests?)", n);
            if (hm != null) {
                o.w = Math.max(1, Math.min(6, Integer.parseInt(hm.group(1))));
                said.add(new L(o.w + " รัง", o.w + " hives"));
            }
        }
        if ("sorter".equals(o.type)) {
            Matcher fm = match("(\\d+)\\s*(?:ช่อง|ชนิด|อย่าง|แบบ|kinds?|slots?|items?|types?)", n);
            if (fm != null) {
                o.w = Math.max(2, Math.min(16, Integer.parseInt(fm.group(1))));
                said.add(new L(o.w + " ช่อง", o.w + " kinds"));
            }
        }
        if ("supersmelter".equals(o.type)) {
            Matcher fm = match("(\\d+)\\s*(?:เตา|furnaces?)", n);
            if (fm != null) {
                o.w = Math.max(2, Math.min(16, Integer.parseInt(fm.group(1))));
                said.add(new L(o.w + " เตา", o.w + " furnaces"));
            }
        }
        if ("statue".equals(o.type)) {
            for (int i = 0; i < StatueGen.MODELS.length; i++)
                if (StatueGen.MODELS[i].re().matcher(t0).find()) {
                    o.model = i;
                    said.add(new L("โมเดล" + StatueGen.MODELS[i].th(), StatueGen.MODELS[i].en()));
                    break;
                }
        }
        if (o.variant == null && test("(สุ่ม|random|แบบอื่น|แบบใหม่|อีกแบบ|different|another style|surprise me)", t0)) {
            o.variant = (int) (Math.random() * 1000);
            said.add(new L("สุ่มแบบใหม่", "a random new design"));
        }
        // ---- roof (first, so "spruce roof" is not read as the wood of the house)
        String roofStr = "";
        Matcher rTh = match("หลังคา\\s*((?:สี\\s*)?[^\\s,]*)", t);
        Matcher rEn = match("((?:[a-z]+\\s)?[a-z]+)\\s+roof", t);
        if (rEn == null) rEn = match("roof\\s+(?:of\\s+|made of\\s+)?((?:[a-z]+\\s)?[a-z]+)", t);
        if (rTh != null) {
            roofStr = rTh.group(1);
            t = t.replace(rTh.group(0), " ");
        } else if (rEn != null) {
            roofStr = rEn.group(1);
            t = t.replace(rEn.group(0), " ");
        }
        if (!roofStr.isEmpty()) {
            int rr = -1;
            if (test("(อิฐ|brick|ส้ม|แดง|red|orange)", roofStr)) rr = 4;
            else if (test("(ดีพ|deepslate|slate|กระเบื้อง|tile|เทา|ดำ|gr[ae]y|black|dark)", roofStr)) rr = 5;
            else if (test("(หิน|stone)", roofStr)) rr = 6;
            else if (test("(โอ๊คเข้ม|ดาร์ค|dark oak)", roofStr)) rr = 3;
            else if (test("(สปรูซ|spruce|น้ำตาล|brown)", roofStr)) rr = 2;
            else if (test("(เดียวกัน|same|match)", roofStr)) rr = 1;
            if (rr >= 0) {
                o.roof = rr;
                said.add(new L("หลังคา" + com.helperbuddy.gen.HouseGen.ROOFS[rr][0], com.helperbuddy.gen.HouseGen.ROOFS[rr][1] + " roof"));
            }
        }
        if (test("(ใหญ่|large|\\bbig\\b|huge|giant|massive|ยักษ์|มหึมา|ใหญ่โต|กว้างขวาง|โอ่อ่า|สุดหรู|enormous)", t) && r.relSize == null) o.size = 2;
        else if (test("(กลาง|medium|\\bmid\\b|normal size|ขนาดปกติ)", t)) o.size = 1;
        else if (test("(เล็ก|small|tiny|little|จิ๋ว|มินิ|mini|กะทัดรัด|compact|cozy)", t) && r.relSize == null) o.size = 0;
        if (o.size != null) said.add(new L("ขนาด" + com.helperbuddy.gen.HouseGen.SIZE_NAMES[o.size][0], com.helperbuddy.gen.HouseGen.SIZE_NAMES[o.size][1]));
        m = match("(\\d+)\\s*(?:ชั้น|floors?|stor(?:e)?ys?|stories|levels?)", n);
        if (m == null) m = match("(?:ชั้น|floors?)\\s*(\\d+)", n);
        if (m != null) {
            o.floors = Math.max(1, Math.min(com.helperbuddy.gen.DesignGen.MAX_FLOORS, (int) Math.min(9999, Long.parseLong(m.group(1)))));
            o.floorsExact = true;
            said.add(new L(o.floors + " ชั้น", o.floors + (o.floors == 1 ? " floor" : " floors")));
        } else if (test("(single.?stor|one.?stor|bungalow|ชั้นเดียว)", t)) {
            o.floors = 1;
            said.add(new L("1 ชั้น", "1 floor"));
        }
        // ---- how many people live there: a bed each ("for 4 players", "สำหรับ 5 คน", "ตามจำนวนผู้เล่น" = everyone online)
        m = match("(\\d+)\\s*(?:คน|ผู้เล่น|เพลเยอร์|players?|people|persons?|guys|friends|เพื่อน)", n);
        if (m == null) m = match("(?:for|สำหรับ|ให้|อยู่ได้|นอนได้|จุ)\\s*(\\d+)\\s*(?:คน|ผู้เล่น|of us|$)", n);
        if (m != null) {
            o.people = Math.max(1, Math.min(200, (int) Math.min(9999, Long.parseLong(m.group(1)))));
            said.add(new L("สำหรับ " + o.people + " คน (เตียงครบทุกคน)", "for " + o.people + (o.people == 1 ? " person" : " people") + " (a bed each)"));
        } else if (test("(ตามจำนวน(?:ผู้เล่น|คน|เพื่อน|player)|ทุกคน(?:ใน(?:เซิร์ฟ|เซิฟ|โลก))?|ทั้งเซิร์ฟ|ทั้งเซิฟ|ผู้เล่นทุกคน|for (?:all|every)(?:one| ?body| the players| players| of us)|for the whole (?:server|team|group)|everyone online|all players)", t)) {
            o.people = -1; // everyone online: Talk counts them
            said.add(new L("ตามจำนวนผู้เล่น (เตียงครบทุกคน)", "for everyone online (a bed each)"));
        }
        if (test("(โมเดิร์น|โมเดิน|modern|ทันสมัย|มินิมอล|minimal|contemporary)", t)) o.style = 2;
        else if (test("(ยุคกลาง|medieval|อัศวิน|knight|tudor)", t)) o.style = 1;
        else if (test("(เรือนไทย|ไทย|thai)", t)) o.style = 3;
        else if (test("(คันทรี|country|cottage|กระท่อม|ชนบท|rustic|cabin)", t)) o.style = 0;
        // designer looks (style 4): a named theme, or just "make it cool" for a random one
        for (int i = 0; i < THEME_RE.length; i++)
            if (THEME_RE[i] != null && test(THEME_RE[i], t)) {
                o.style = 4;
                o.variant = i;
                break;
            }
        if (o.style == null && test(COOL_RE, t)) o.style = 4;
        if (o.style != null && o.style == 4 && o.variant != null)
            said.add(new L(com.helperbuddy.gen.DesignGen.THEMES[o.variant].th(), com.helperbuddy.gen.DesignGen.THEMES[o.variant].en()));
        else if (o.style != null) said.add(new L(com.helperbuddy.gen.HouseGen.STYLES[o.style][0], com.helperbuddy.gen.HouseGen.STYLES[o.style][1]));
        Object[][] WOOD_RE = {
                {5, "(โอ๊คเข้ม|โอ๊กเข้ม|ดาร์คโอ๊ค|dark ?oak|ไม้เข้ม)"}, {8, "(โอ๊คซีด|โอ๊กซีด|pale ?oak|ไม้ซีด)"}, {0, "(โอ๊ค|โอ๊ก|\\boak\\b)"},
                {1, "(สปรูซ|spruce|ไม้สน|pine)"}, {2, "(เบิร์ช|เบิช|birch|ไม้ขาว)"}, {3, "(ป่าดิบ|จังเกิ้ล|จังเกิล|jungle)"},
                {4, "(อะเคเชีย|อาคาเซีย|อะคาเซีย|acacia)"}, {6, "(โกงกาง|แมงโกรฟ|mangrove)"}, {7, "(เชอร์รี่|เชอรี่|ซากุระ|cherry|sakura|ชมพู|pink)"},
        };
        for (Object[] w : WOOD_RE)
            if (test((String) w[1], t)) {
                o.wood = (Integer) w[0];
                said.add(new L(com.helperbuddy.gen.HouseGen.WOODS[o.wood][1], com.helperbuddy.gen.HouseGen.WOODS[o.wood][2] + " wood"));
                break;
            }
        // ---- features
        if (neg(t, "สระ") || test("(no pool|without (a )?pool)", t)) {
            o.pool = false;
            said.add(new L("ไม่มีสระ", "no pool"));
        } else if (test("(สระ|pool|swimming)", t)) {
            o.pool = true;
            said.add(new L("มีสระว่ายน้ำ", "with a pool"));
        }
        if (neg(t, "ปล่อง") || test("no chimney", t)) {
            o.chimney = false;
            said.add(new L("ไม่มีปล่องไฟ", "no chimney"));
        } else if (test("(ปล่อง|chimney)", t)) {
            o.chimney = true;
            said.add(new L("มีปล่องไฟ", "with a chimney"));
        }
        if (neg(t, "ระเบียง|เฉลียง|ทางเข้า|บันไดหน้าบ้าน") || test("no porch", t)) {
            o.porch = false;
            said.add(new L("ไม่มีทางเข้าหน้าบ้าน", "no porch"));
        } else if (test("(ระเบียง|เฉลียง|porch|veranda|balcony)", t)) {
            o.porch = true;
            said.add(new L("มีระเบียงหน้าบ้าน", "with a porch"));
        }
        if (neg(t, "ไฟ|ตะเกียง|โคม") || test("no lights?", t)) {
            o.light = false;
            said.add(new L("ไม่มีตะเกียง", "no lamps"));
        }
        if (neg(t, "ของใช้|เฟอร์|ของในบ้าน|ของ") || test("(no furniture|unfurnished|empty house|บ้านเปล่า)", t)) {
            o.furniture = false;
            said.add(new L("บ้านเปล่า ไม่มีของใช้", "empty, no furniture"));
        } else if (test("(ของใช้|เฟอร์นิเจอร์|furniture|furnished|เตา|หีบ|ครบครัน)", t)) {
            o.furniture = true;
            said.add(new L("มีของใช้ครบ", "fully furnished"));
        }
        // ---- material
        int matIdx = -1;
        if (test("(อิฐหิน|หินอิฐ|stone ?brick)", t)) matIdx = 1;
        if (matIdx < 0)
            for (int idx : new int[] {5, 6, 8, 9, 7, 4, 3, 1}) {
                for (Object[] e : MAT_RE)
                    if ((Integer) e[0] == idx && test((String) e[1], t)) {
                        matIdx = idx;
                        break;
                    }
                if (matIdx >= 0) break;
            }
        if (matIdx < 0 && o.type != null && test("(บ้านไม้|ไม้ล้วน|wooden|\\bwood\\b)", t)) matIdx = 2;
        if (matIdx >= 0 && !(matIdx == 4 && "desert".equals(o.type)) && !(matIdx == 6 && "nether".equals(o.type))) {
            o.mat = matIdx;
            said.add(new L("วัสดุ" + ExtraGen.MATS[matIdx][1], ExtraGen.MATS[matIdx][2]));
            if (o.type == null && o.style == null) {
                o.type = "box";
                said.add(new L("ประเภทบ้านทรงกล่อง", "box house"));
            }
        }
        if (o.type == null && o.style != null) o.type = "standard";
        if (test("(เร็วมาก|เร็วที่สุด|very fast|super fast|fastest|ด่วนมาก|instant)", t)) o.speed = 2;
        else if (test("(เร็ว|\\bfast\\b|quick|ด่วน|hurry)", t)) o.speed = 1;
        else if (test("(ช้าๆ|ช้า|\\bslow\\b)", t)) o.speed = 0;
        if (o.speed != null) said.add(new L(new String[] {"สร้างแบบปกติ", "สร้างเร็ว", "สร้างเร็วมาก"}[o.speed], new String[] {"normal speed", "fast", "very fast"}[o.speed]));
        return r;
    }

    static boolean neg(String t, String words) {
        return re("(ไม่(ต้อง)?(เอา|มี|ใส่)?(" + words + "))").matcher(t).find();
    }

    // ================================================================== blocks, animals, amounts
    public record BlockWord(String[] ids, String th, String en, String re) {}

    public static final BlockWord[] BLOCK_WORDS = {
            new BlockWord(new String[] {"bamboo"}, "ไม้ไผ่", "bamboo", "(ไม้ไผ่|ไผ่|bamboo)"),
            new BlockWord(new String[] {"sugar_cane"}, "อ้อย", "sugar cane", "(อ้อย|sugar ?cane|\\bcanes?\\b|\\breeds?\\b)"),
            new BlockWord(new String[] {"cactus"}, "กระบองเพชร", "cactus", "(กระบองเพชร|แคคตัส|cactus|cacti)"),
            new BlockWord(new String[] {"pumpkin"}, "ฟักทอง", "pumpkins", "(ฟักทอง|pumpkins?)"),
            new BlockWord(new String[] {"melon"}, "แตงโม", "melons", "(แตงโม|melons?)"),
            new BlockWord(new String[] {"clay"}, "ดินเหนียว", "clay", "(ดินเหนียว|\\bclay\\b)"),
            new BlockWord(new String[] {"soul_sand", "soul_soil"}, "ทรายวิญญาณ", "soul sand", "(ทรายวิญญาณ|ดินวิญญาณ|soul sand|soul soil)"),
            new BlockWord(new String[] {"sandstone"}, "หินทราย", "sandstone", "(หินทราย|sandstone)"),
            new BlockWord(new String[] {"red_sand"}, "ทรายแดง", "red sand", "(ทรายแดง|red sand)"),
            new BlockWord(new String[] {"sand", "red_sand"}, "ทราย", "sand", "(ทราย|\\bsand\\b)"),
            new BlockWord(new String[] {"gravel"}, "กรวด", "gravel", "(กรวด|gravel)"),
            new BlockWord(new String[] {"granite"}, "หินแกรนิต", "granite", "(แกรนิต|granite)"),
            new BlockWord(new String[] {"diorite"}, "หินไดออไรต์", "diorite", "(ไดออไรต์|ไดโอไรต์|ไดออไรท์|diorite)"),
            new BlockWord(new String[] {"andesite"}, "หินแอนดีไซต์", "andesite", "(แอนดีไซต์|แอนดีไซท์|แอนดิไซต์|andesite)"),
            new BlockWord(new String[] {"tuff"}, "หินทัฟฟ์", "tuff", "(ทัฟฟ์|ทัฟ|\\btuff\\b)"),
            new BlockWord(new String[] {"deepslate", "cobbled_deepslate"}, "ดีพสเลท", "deepslate", "(ดีพสเลท|ดีปสเลท|deepslate)"),
            new BlockWord(new String[] {"netherrack"}, "เนเธอร์แร็ค", "netherrack", "(เนเธอร์แร็ค|เนเธอร์แรค|netherrack)"),
            new BlockWord(new String[] {"obsidian"}, "ออบซิเดียน", "obsidian", "(ออบซิเดียน|โอบซิเดียน|obsidian)"),
            new BlockWord(new String[] {"glowstone"}, "กลาวสโตน", "glowstone", "(กลาวสโตน|glowstone|หินเรืองแสง)"),
            new BlockWord(new String[] {"ice", "packed_ice", "blue_ice"}, "น้ำแข็ง", "ice", "(น้ำแข็ง|\\bice\\b)"),
            new BlockWord(new String[] {"snow_block", "snow"}, "หิมะ", "snow", "(หิมะ|\\bsnow\\b)"),
            new BlockWord(new String[] {"mud"}, "โคลน", "mud", "(โคลน|\\bmud\\b)"),
            new BlockWord(new String[] {"moss_block"}, "บล็อกมอส", "moss", "(มอส|\\bmoss\\b)"),
            new BlockWord(new String[] {"red_mushroom", "brown_mushroom"}, "เห็ด", "mushrooms", "(เห็ด|mushrooms?)"),
            new BlockWord(new String[] {"dandelion", "poppy", "blue_orchid", "allium", "azure_bluet", "red_tulip", "orange_tulip", "white_tulip", "pink_tulip", "oxeye_daisy", "cornflower", "lily_of_the_valley", "sunflower", "lilac", "rose_bush", "peony"},
                    "ดอกไม้", "flowers", "(ดอกไม้|flowers?)"),
            new BlockWord(new String[] {"oak_leaves", "spruce_leaves", "birch_leaves", "jungle_leaves", "acacia_leaves", "dark_oak_leaves", "mangrove_leaves", "cherry_leaves", "azalea_leaves"},
                    "ใบไม้", "leaves", "(ใบไม้|leaves|\\bleaf\\b)"),
            new BlockWord(new String[] {"dirt", "grass_block", "coarse_dirt", "podzol", "rooted_dirt"}, "ดิน", "dirt", "((?<!เ)ดิน|\\bdirt\\b|\\bsoil\\b)"),
            new BlockWord(new String[] {"stone", "cobblestone"}, "หิน", "stone", "(หิน|\\bstones?\\b|cobblestone|cobble|\\brocks?\\b)"),
    };

    public static BlockWord blockIn(String t) {
        String s = t.replaceAll("ใต้ดิน|underground|ประตูเนเธอร์|หินเหล็กไฟ|หินแดง|หินทราย(?!$)", " ");
        for (BlockWord b : BLOCK_WORDS) if (test(b.re, b.re.contains("หินทราย") ? t : s)) return b;
        return null;
    }

    public static final String[][] ANIMAL_WORDS = {
            {"cow", "(วัว|\\bcows?\\b|\\bbeef\\b|\\bcattle\\b)", "วัว", "cows"}, {"pig", "(หมู|\\bpigs?\\b|porkchop|\\bpork\\b)", "หมู", "pigs"},
            {"chicken", "(ไก่|chickens?)", "ไก่", "chickens"}, {"sheep", "(แกะ|\\bsheep\\b|mutton|lamb)", "แกะ", "sheep"},
            {"rabbit", "(กระต่าย|rabbits?|bunny|bunnies)", "กระต่าย", "rabbits"},
    };

    public static String[] animalIn(String t) {
        for (String[] a : ANIMAL_WORDS) if (test(a[1], t)) return a;
        return null;
    }

    public record Qty(Integer n, boolean full, boolean trees) {}

    /** "20 ท่อน", "2 กอง", "จนเต็ม", "a stack", "until your bag is full" ... */
    public static Qty extractQty(String t) {
        if (test("(จน(กว่า)?(กระเป๋า)?(จะ)?เต็ม|ให้เต็ม|เต็มกระเป๋า|until (the |your )?(bag |inventory )?(is )?full|fill (up )?(your |the )?(bag|inventory)|as (much|many) as (you can|possible))", t))
            return new Qty(null, true, false);
        String n = numify(t);
        Matcher m = match("(\\d+)\\s*(?:กอง|แถว|stacks?)", n);
        if (m != null) return new Qty(clampN(Integer.parseInt(m.group(1)) * 64), false, false);
        if (test("(ครึ่งกอง|half a stack)", t)) return new Qty(32, false, false);
        if (test("(?:^|[^\\d])(กอง|a stack|one stack)", n)) return new Qty(64, false, false);
        m = match("(\\d+)\\s*(?:ต้น|trees?)", n);
        if (m != null) return new Qty(clampN(Integer.parseInt(m.group(1)) * 5), false, true);
        m = match("(\\d+)\\s*(?:ท่อน|ก้อน|อัน|ชิ้น|บล็อก|บล็อค|ตัว|ลูก|หัว|ใบ|เม็ด|แท่ง|ฟอง|เล่ม|blocks?|logs?|pieces?|items?|ores?|animals?|pcs)", n);
        if (m != null) return new Qty(clampN(Integer.parseInt(m.group(1))), false, false);
        m = match("(?:^|[^\\d\\-.])(\\d{1,4})(?![\\d.]|\\s*(?:ชั้น|วินาที|วิ|นาที|seconds?|minutes?|floors?|x|×|\\*|คูณ|by))", n);
        if (m != null) return new Qty(clampN(Integer.parseInt(m.group(1))), false, false);
        return new Qty(null, false, false);
    }

    static int clampN(int v) {
        return Math.max(1, Math.min(2304, v));
    }

    // ================================================================== places: "where is the village?", "take me to a desert"
    /** kind: structure / biome / bed / death / spawn / me / helper / work / coords / search; ids: registry ids ("#" = a tag). */
    public record Place(String kind, String[] ids, String th, String en, String text, int[] pos) {}

    /** {kind, Thai regex, English regex, Thai name, English name, ids...} */
    static final String[][] PLACES = {
            {"structure", "หมู่บ้าน|ชุมชน|ชาวบ้าน", "\\bvillages?\\b|\\btowns?\\b", "หมู่บ้าน", "a village", "#minecraft:village"},
            {"structure", "เหมืองร้าง|เหมืองเก่า|เหมืองทิ้ง", "mineshafts?|abandoned mines?", "เหมืองร้าง", "a mineshaft", "#minecraft:mineshaft"},
            {"structure", "สตรองโฮลด์|ป้อมใต้ดิน|ประตูเอนด์|พอร์ทัลเอนด์|ประตูไปเอนด์|ป้อมปราการใต้ดิน", "strongholds?|end portal", "สตรองโฮลด์ (ประตูไปเอนด์)", "the stronghold", "minecraft:stronghold"},
            {"structure", "ประตูเนเธอร์พัง|พอร์ทัลพัง|ประตูร้าง|ซากประตู|พอร์ทัลร้าง", "ruined portals?", "ซากประตูเนเธอร์", "a ruined portal", "#minecraft:ruined_portal"},
            {"structure", "เรืออับปาง|ซากเรือ|เรือจม|เรือแตก|เรือโจรสลัด|เรือผี|เรือร้าง", "shipwrecks?|sunken ships?|\\bwrecks?\\b|pirate ships?", "ซากเรือ", "a shipwreck", "#minecraft:shipwreck"},
            {"structure", "ซากใต้น้ำ|ซากปรักหักพังใต้ทะเล|ซากเมืองใต้น้ำ", "ocean ruins?|underwater ruins?", "ซากใต้น้ำ", "ocean ruins", "#minecraft:ocean_ruin"},
            {"structure", "วิหารใต้ทะเล|วิหารใต้น้ำ|มอนูเมนต์|ปราสาทใต้น้ำ", "monuments?|guardian temple", "วิหารใต้ทะเล", "an ocean monument", "minecraft:monument"},
            {"structure", "คฤหาสน์|แมนชั่น", "mansions?", "คฤหาสน์", "a woodland mansion", "minecraft:mansion"},
            {"structure", "พีระมิด|ปิรามิด|วิหาร(ใน|กลาง)?ทะเลทราย", "pyramids?|desert temples?", "พีระมิดทะเลทราย", "a desert pyramid", "minecraft:desert_pyramid"},
            {"structure", "วิหาร(ใน)?ป่า", "jungle temples?|jungle pyramids?", "วิหารป่า", "a jungle temple", "minecraft:jungle_pyramid"},
            {"structure", "บ้านแม่มด|กระท่อมแม่มด", "witch huts?|swamp huts?", "บ้านแม่มด", "a witch hut", "minecraft:swamp_hut"},
            {"structure", "อิกลู|บ้านน้ำแข็ง", "igloos?", "อิกลู", "an igloo", "minecraft:igloo"},
            {"structure", "ป้อมโจร|ป้อมพิลเลเจอร์|ค่ายโจร|หอโจร", "outposts?", "ป้อมโจร", "a pillager outpost", "minecraft:pillager_outpost"},
            {"structure", "เมืองโบราณ|นครโบราณ|เมืองวอร์เดน", "ancient cit(y|ies)", "เมืองโบราณ", "an ancient city", "minecraft:ancient_city"},
            {"structure", "ซากโบราณสถาน|ซากเมืองเก่า", "trail ruins?", "ซากโบราณสถาน", "trail ruins", "minecraft:trail_ruins"},
            {"structure", "สมบัติ|หีบสมบัติ", "(buried )?treasure", "สมบัติที่ฝังไว้", "buried treasure", "minecraft:buried_treasure"},
            {"structure", "ห้องทดสอบ|ห้องทดลอง", "trial chambers?", "ห้องทดสอบ", "trial chambers", "minecraft:trial_chambers"},
            {"structure", "ป้อมเนเธอร์|ป้อมนรก|ฟอร์ทเรส", "fortress(es)?", "ป้อมเนเธอร์", "a nether fortress", "minecraft:fortress"},
            {"structure", "บาสเตียน|ป้อมพิกลิน|ป้อมหมูทอง", "bastions?", "บาสเตียน", "a bastion", "minecraft:bastion_remnant"},
            {"structure", "เมืองเอนด์|เอนด์ซิตี้", "end cit(y|ies)", "เมืองเอนด์", "an end city", "minecraft:end_city"},
            {"biome", "ทะเลทราย", "\\bdeserts?\\b", "ทะเลทราย", "a desert", "minecraft:desert"},
            {"biome", "ป่าดิบ|ป่าดงดิบ|ป่าฝน|จังเกิล", "jungles?", "ป่าดงดิบ", "a jungle", "#minecraft:is_jungle"},
            {"biome", "ป่าไผ่", "bamboo", "ป่าไผ่", "a bamboo jungle", "minecraft:bamboo_jungle"},
            {"biome", "ป่าสน|ไทกา", "taigas?|spruce", "ป่าสน", "a taiga", "#minecraft:is_taiga"},
            {"biome", "ป่ามืด|ป่ารกทึบ", "dark forests?|roofed forests?", "ป่ามืด", "a dark forest", "minecraft:dark_forest"},
            {"biome", "ซากุระ|เชอร์รี่|ป่าชมพู", "cherry", "ป่าซากุระ", "a cherry grove", "minecraft:cherry_grove"},
            {"biome", "ทุ่งดอกไม้|ป่าดอกไม้", "flowers?|meadows?", "ทุ่งดอกไม้", "flowers", "minecraft:flower_forest", "minecraft:meadow", "minecraft:sunflower_plains"},
            {"biome", "เกาะเห็ด|ทุ่งเห็ด|มูชรูม", "mushroom", "เกาะเห็ด", "a mushroom island", "minecraft:mushroom_fields"},
            {"biome", "ทะเล(?!ทราย)|มหาสมุทร", "\\boceans?\\b|\\bseas?\\b", "ทะเล", "the ocean", "#minecraft:is_ocean"},
            {"biome", "ชายหาด|หาด", "beach(es)?", "ชายหาด", "a beach", "#minecraft:is_beach"},
            {"biome", "แม่น้ำ|ลำธาร", "rivers?", "แม่น้ำ", "a river", "#minecraft:is_river"},
            {"biome", "ภูเขา|ยอดเขา|เขาสูง", "mountains?|peaks?", "ภูเขา", "mountains", "#minecraft:is_mountain"},
            {"biome", "เมซา|แบดแลนด์|ดินแดง", "badlands|mesa", "เมซา (ดินแดง)", "the badlands", "#minecraft:is_badlands"},
            {"biome", "ซาวันนา|สะวันนา", "savannas?", "ซาวันนา", "a savanna", "#minecraft:is_savanna"},
            {"biome", "หนองน้ำ|หนอง|บึง|ป่าชายเลน", "swamps?|marsh|mangroves?", "หนองน้ำ", "a swamp", "minecraft:swamp", "minecraft:mangrove_swamp"},
            {"biome", "หิมะ|ทุ่งหิมะ|น้ำแข็ง", "snowy|\\bsnow\\b|ice spikes|frozen", "ทุ่งหิมะ", "snow", "minecraft:snowy_plains", "minecraft:ice_spikes", "minecraft:snowy_taiga", "minecraft:grove"},
            {"biome", "ถ้ำเขียว|ถ้ำต้นไม้", "lush caves?", "ถ้ำเขียว", "lush caves", "minecraft:lush_caves"},
            {"biome", "ทุ่งหญ้า|ที่ราบ", "\\bplains\\b|grasslands?", "ทุ่งหญ้า", "plains", "minecraft:plains", "minecraft:sunflower_plains"},
            {"biome", "ป่า(?!ดิบ|ดง|ฝน|สน|ไผ่|มืด|รก|ชมพู|ดอก|ชายเลน)", "\\bforests?\\b|\\bwoods\\b", "ป่า", "a forest", "#minecraft:is_forest"},
            {"portal", "ประตูเนเธอร์|ประตูนรก|ประตูมิติ|พอร์ทัล|พอร์ตัล|ประตูไปเนเธอร์", "nether portals?|\\bportals?\\b", "ประตูเนเธอร์", "the nether portal", ""},
            {"death", "ที่ตาย|จุดตาย|ที่ฉันตาย|ที่เราตาย|ศพ|ของที่ตก|ของที่หล่น|หลุมศพ|ที่ตายล่าสุด", "where (did )?i (die|died)|death (point|spot|place)|my grave|my (stuff|items|loot)", "ที่คุณตายล่าสุด", "where you died", ""},
            {"spawn", "จุดเกิดโลก|สปอน|สปอว์น|จุดเกิดของโลก", "\\bspawn\\b", "จุดเกิดของโลก", "the world spawn", ""},
            {"me", "(?<!บ้าน)(?<!บ้านของ)(?<!เตียง)(?<!เตียงของ)(?<!ฐาน)(?<!ฐานของ)(ฉัน|กู|ข้า|ผม|หนู|เรา|เค้า)(ตอนนี้)?อยู่(ที่|ตรง)?ไหน|ตอนนี้(ฉัน|กู|ข้า|ผม|เรา)?อยู่(ที่|ตรง)?ไหน|พิกัด(ของ)?(ฉัน|กู|ข้า|ผม|เรา|ตอนนี้)|ตำแหน่ง(ของ)?(ฉัน|กู|ข้า|ผม|เรา)", "where am i|where are we|my (coords|coordinates|position)", "ตำแหน่งของคุณ", "where you are", ""},
            {"helper", "(แก|เอ็ง|นาย|ตัวเอง|มึง|เธอ)อยู่(ที่|ตรง)?ไหน", "where are you", "ตำแหน่งของผม", "where I am", ""},
            {"work", "ที่ทำงาน|จุดทำงาน", "work ?(spot|place)", "ที่ทำงานของผม", "my work spot", ""},
            {"bed", "(?<!หมู่)บ้าน|เตียง|ฐานทัพ|ฐาน(?!ะ)", "\\bhome\\b|\\bhouse\\b|\\bbed\\b|\\bbase\\b", "บ้านของคุณ (เตียง)", "your home (bed)", ""},
    };

    static final String WHERE = "((หา|เจอ|มี|ได้|เอา)(ได้|มา)?(ที่|จาก)ไหน|ที่ไหนมี|อยู่(ที่|ตรง)?ไหน|อยู่ทางไหน|ทางไหน|ทิศไหน|ไปยังไง|ไปไง|ไปทางไหน|บอกทาง|ใกล้สุด|ใกล้ที่สุด|หาให้หน่อย|ช่วยหา|อยู่แถวไหน|^ไป.+(ยังไง|ไง)$|(แถวนี้|ใกล้ๆ(นี้)?|รอบๆ(นี้)?)\\s*(มี)?\\s*(ไหม|มั้ย|ป่ะ|ปะ|รึเปล่า|หรือเปล่า|บ้างไหม|บ้าง)"
            + "|where('s| is| are| can i find| do i find)?\\b|which way|how (do i|can i|to) get( to)?|\\bnearest\\b|\\bclosest\\b|\\blocate\\b|direction to|way to|is there an?)";
    static final String LEAD = "(พา(ฉัน|เรา|ผม|กู|ข้า|หนู)?ไป|เดินนำ(หน้า)?(ไป)?|นำ(หน้า)?ไป|นำทาง|พาทาง|ไปด้วยกัน|take me|lead me|guide me|bring me to|show me the way|escort me|walk me to|lead the way)";

    /** The place named in t, or null. */
    public static Place placeIn(String t) {
        String nt = numify(t);
        Matcher c = match("(-?\\d+)[\\s,]+(-?\\d+)[\\s,]+(-?\\d+)", nt);
        if (c != null) return new Place("coords", new String[0], "พิกัดนั้น", "those coordinates", t,
                new int[] {Integer.parseInt(c.group(1)), Integer.parseInt(c.group(2)), Integer.parseInt(c.group(3))});
        String[] p = placeRow(t);
        if (p == null) return null;
        String[] ids = java.util.Arrays.copyOfRange(p, 5, p.length);
        if (ids.length == 1 && ids[0].isEmpty()) ids = new String[0];
        return new Place(p[0], ids, p[3], p[4], t, null);
    }

    /** The PLACES row for t, or null. */
    static String[] placeRow(String t) {
        for (String[] p : PLACES) if (test("(" + p[1] + ")", t) || test("(" + p[2] + ")", t)) return p;
        return null;
    }

    /** Whatever is left of a where-question once the question words are gone ("dungeon" in "where is the dungeon"). */
    /** Creatures that are not monsters, for "where is the nearest ...": {id, Thai, English}. */
    static final String[][] CREATURES = {
            {"mooshroom", "วัวเห็ด|มูชรูม", "mooshrooms?"}, {"cow", "วัว", "cows?|cattle"}, {"pig", "หมู(?!่)", "pigs?"}, {"chicken", "ไก่", "chickens?"}, {"sheep", "แกะ", "sheep"},
            {"rabbit", "กระต่าย", "rabbits?|bunny|bunnies"}, {"horse", "ม้า", "horses?"}, {"donkey", "ตัวลา", "donkeys?"}, {"mule", "ล่อ", "mules?"}, {"llama", "ลามะ", "llamas?"},
            {"wandering_trader", "พ่อค้าเร่|พ่อค้าพเนจร", "wandering traders?"}, {"villager", "ชาวบ้าน", "villagers?"}, {"iron_golem", "โกเลมเหล็ก|ไอร่อนโกเลม|ไอรอนโกเลม|ไอออนโกเลม|ไอร่อนโกเล็ม|ไอรอนโกเล็ม|โกเลม|โกเล็ม", "iron golems?|golems?"},
            {"snow_golem", "โกเลมหิมะ|สโนว์โกเลม|มนุษย์หิมะ", "snow golems?|snowm[ae]n"}, {"warden", "วอร์เดน|วาร์เดน", "wardens?"},
            {"wolf", "หมาป่า|หมา|สุนัข", "wolf|wolves|dogs?"}, {"cat", "แมว", "cats?"}, {"ocelot", "แมวป่า|โอซีลอต", "ocelots?"}, {"fox", "จิ้งจอก|หมาจิ้งจอก", "fox(es)?"},
            {"bee", "ผึ้ง", "bees?"}, {"turtle", "เต่า", "turtles?"}, {"panda", "แพนด้า", "pandas?"}, {"parrot", "นกแก้ว", "parrots?"}, {"axolotl", "แอกโซลอเติล|อะโซลอต", "axolotls?"},
            {"frog", "กบ", "frogs?"}, {"camel", "อูฐ", "camels?"}, {"goat", "แพะ", "goats?"}, {"dolphin", "โลมา|ปลาโลมา", "dolphins?"}, {"squid", "ปลาหมึก|หมึก", "squids?"},
            {"polar_bear", "หมีขั้วโลก|หมีขาว", "polar bears?"}, {"bat", "ค้างคาว", "bats?"}, {"allay", "อัลเลย์", "allays?"}, {"sniffer", "สนิฟเฟอร์", "sniffers?"},
            {"armadillo", "อาร์มาดิลโล|ตัวนิ่ม", "armadillos?"}, {"strider", "สไตรเดอร์", "striders?"}, {"salmon", "แซลมอน", "salmon"}, {"cod", "ปลาค็อด", "cod"},
    };

    /** A creature ("mob") or an item / block ("thing") someone asks the way to; null when the words name neither. */
    static Place thingPlace(String w) {
        String words = w.replaceAll("\\b(can|could|do|does|would|should|i|we|you|find|get|some|any|is|are|there|nearest|closest|around|here|nearby|look for|search for)\\b", " ")
                .replaceAll("หาได้|หาจาก|ได้จาก|แถวนี้|ใกล้ที่สุด|ใกล้สุด|ใกล้ๆ|มั้ย|ไหม|(บ้าง|ล่ะ|อะ|หรอ|เหรอ|วะ|ครับ|คะ|ค่ะ|นะ)+$", " ").replaceAll("^\\s*(ไป)?หา\\s*", "").replaceAll("\\s+", " ").trim();
        if (words.isEmpty() || words.length() > 40) return null;
        String[] mob = mobIn(words);
        // "ครีปเปอร์" is the creature; "blaze rods", "กระดูกสเกเลตัน" are things
        boolean only = mob != null && words.replaceAll("(" + mob[1] + ")|\\b(" + mob[2] + ")\\b", "").replaceAll("(ตัว|พวก|ฝูง|\\s)+", "").isEmpty();
        String id = only ? null : ItemWords.resolve(words);
        if (id == null && mob != null) return new Place("mob", new String[] {"minecraft:" + mob[0]}, mob[0].replace('_', ' '), mob[0].replace('_', ' '), words, null);
        // an animal and nothing else ("วัวอยู่ไหน"; "เนื้อวัว" is a thing)
        for (String[] c : CREATURES) {
            if (!test("(" + c[1] + ")", words) && !test("\\b(" + c[2] + ")\\b", words)) continue;
            if (id != null && !words.replaceAll("(" + c[1] + ")|\\b(" + c[2] + ")\\b", "").replaceAll("(ตัว|พวก|ฝูง|\\s)+", "").isEmpty()) break;
            return new Place("mob", new String[] {"minecraft:" + c[0]}, c[0].replace('_', ' '), c[0].replace('_', ' '), words, null);
        }
        if (id == null) return null;
        String nm = id.substring(id.indexOf(':') + 1).replace('_', ' ');
        return new Place("thing", new String[] {id}, nm, nm, words, null);
    }

    static String placeWords(String t) {
        return t.replaceAll(WHERE.replace("\\b", ""), " ").replaceAll(LEAD, " ").replaceAll("\\b(the|a|an|to|me)\\b|ที่|หน่อย|ให้|ฉัน|เรา|^มี", " ").replaceAll("\\s+", " ").trim();
    }

    /** {code for Thai / English or the language's English name, Thai name, English name} */
    static final String[][] LANGUAGES = {{"th", "ไทย", "thai"}, {"en", "อังกฤษ", "english"}, {"Japanese", "ญี่ปุ่น", "japanese"}, {"Chinese", "จีน", "chinese"},
            {"Korean", "เกาหลี", "korean"}, {"Vietnamese", "เวียดนาม", "vietnamese"}, {"Lao", "ลาว", "lao"}, {"Indonesian", "อินโดนีเซีย|อินโด", "indonesian"},
            {"Malay", "มลายู|มาเลย์|มาเลเซีย", "malay"}, {"Filipino", "ฟิลิปปินส์|ตากาล็อก", "filipino|tagalog"}, {"Burmese", "พม่า", "burmese"}, {"Khmer", "เขมร|กัมพูชา", "khmer"},
            {"Hindi", "ฮินดี|อินเดีย", "hindi"}, {"Arabic", "อาหรับ", "arabic"}, {"Spanish", "สเปน", "spanish"}, {"French", "ฝรั่งเศส", "french"},
            {"German", "เยอรมัน", "german"}, {"Italian", "อิตาลี", "italian"}, {"Portuguese", "โปรตุเกส", "portuguese"}, {"Russian", "รัสเซีย", "russian"},
            {"Dutch", "ดัตช์|เนเธอร์แลนด์", "dutch"}, {"Turkish", "ตุรกี", "turkish"}, {"Polish", "โปแลนด์", "polish"}, {"Ukrainian", "ยูเครน", "ukrainian"}};

    /** "th", "en" or a language's English name ("Japanese"), from a word in Thai or English; null when it is no language. */
    public static String languageOf(String word) {
        String w = word.toLowerCase(java.util.Locale.ROOT);
        // "ไทยหน่อย", "ญี่ปุ่นนะ": the language and nothing else but a polite ending ("ใช้ลาวา" is lava, not Lao)
        for (String[] l : LANGUAGES)
            if (test("^(" + l[1] + ")(หน่อย|นะ|ด้วย|ได้ไหม|ได้มั้ย|ทีนะ|ที|เลย|ครับ|ค่ะ|คับ|จ้า|สิ|ดิ|กัน|ๆ)*$", w) || test("^(" + l[2] + ")$", w)) return l[0];
        return null;
    }

    /** {potion id, Thai words, English words} (slow falling before slowness) */
    public static final String[][] POTIONS = {
            {"swiftness", "วิ่งเร็ว|ความเร็ว|เร็ว|สปีด", "swift|speed|fast"},
            {"strength", "ความแรง|พลัง|กำลัง|ตีแรง|สเตรงท์", "strength"},
            {"healing", "เพิ่มเลือด|ฟื้นเลือด|รักษา|ฮีล|เลือด", "heal|health"},
            {"regeneration", "ฟื้นฟู|รีเจน", "regen"},
            {"fire_resistance", "กันไฟ|ทนไฟ|กันลาวา", "fire"},
            {"night_vision", "มองกลางคืน|มองในที่มืด|มองเห็นในที่มืด|ไนท์วิชั่น|ตาแมว", "night"},
            {"water_breathing", "หายใจใต้น้ำ|หายใจในน้ำ", "water ?breathing|breath"},
            {"invisibility", "ล่องหน|หายตัว", "invis"},
            {"leaping", "กระโดดสูง|กระโดด", "leap|jump"},
            {"slow_falling", "ตกช้า|ร่อน", "slow ?fall|feather"},
            {"poison", "พิษ", "poison"},
            {"harming", "ทำร้าย|ทำดาเมจ", "harm|damage"},
            {"weakness", "อ่อนแอ", "weak"},
            {"slowness", "ช้าลง|ทำให้ช้า|ความช้า", "slow"},
            {"turtle_master", "เต่า", "turtle"},
    };

    /** {words, item kind} for "enchant my sword" (pickaxe before axe, crossbow before bow) */
    static final String[][] ENCHANT_KINDS = {{"ดาบ|sword", "sword"}, {"อีเต้อ|pickaxe|\\bpick\\b", "pickaxe"}, {"ขวาน|\\baxe\\b", "axe"}, {"พลั่ว|shovel|spade", "shovel"},
            {"จอบ|\\bhoe\\b", "hoe"}, {"หน้าไม้|crossbow", "crossbow"}, {"ธนู|\\bbow\\b", "bow"}, {"เบ็ด|fishing rod|\\brod\\b", "fishing_rod"}, {"ตรีศูล|trident", "trident"},
            {"หมวก|helmet", "helmet"}, {"เสื้อ|chestplate|chest plate", "chestplate"}, {"กางเกง|leggings|pants", "leggings"}, {"รองเท้า|boots", "boots"},
            {"หนังสือ|\\bbooks?\\b", "book"}};

    static final String TRADE_FILL = "(แลกของ|แลกเปลี่ยน|แลก|ค้าขาย|เทรด|ซื้อ|ขาย|กับ|จาก|ให้|ชาวบ้าน|พ่อค้า|หน่อย|มา|เอา|ทั้งหมด|ทุกอย่าง|\\btrade\\b|\\bbarter\\b|\\bbuy\\b|\\bsell\\b"
            + "|\\bfrom\\b|\\bto\\b|\\bwith\\b|\\bthe\\b|\\bvillagers?\\b|\\btraders?\\b|\\bfor\\b|\\bsome\\b|\\bme\\b|\\ball\\b|\\d+|ชิ้น|อัน|ก้อน|pieces?)";

    /** Tree kinds: sapling id and the words for it (dark oak before oak). */
    static final String[][] SAPLINGS = {
            {"minecraft:dark_oak_sapling", "(โอ๊คดำ|โอ๊คมืด|dark ?oak)"},
            {"minecraft:cherry_sapling", "(ซากุระ|เชอร์รี่|เชอรี่|cherry)"},
            {"minecraft:mangrove_propagule", "(โกงกาง|แมงโกรฟ|mangrove)"},
            {"minecraft:birch_sapling", "(เบิร์ช|เบิช|birch)"},
            {"minecraft:spruce_sapling", "(สปรูซ|ต้นสน|spruce|pine)"},
            {"minecraft:jungle_sapling", "(ป่าดิบ|จังเกิ้ล|จังเกิล|jungle)"},
            {"minecraft:acacia_sapling", "(อะคาเซีย|อาคาเซีย|acacia)"},
            {"minecraft:oak_sapling", "(โอ๊ค|โอ๊ก|oak)"},
    };

    static final String STRUCTURE = "(บ้าน|ตึก|อาคาร|สิ่งก่อสร้าง|โครงสร้าง|ฐาน|หอ|กำแพง|ปราสาท|ฟาร์ม|สะพาน|กระท่อม|ที่(เธอ|นาย|แก|มึง|เอ็ง|คุณ)?(เพิ่ง)?สร้าง|ทั้งหลัง)";

    /** Planting trees, tearing a building down, breaking blocks (or null). */
    static Intent parseWreck(String t) {
        String nt = numify(t);
        if (test("ปลูกต้นไม้|ปลูกต้น(?!ข้าว)|ปลูกป่า|ปลูก(ต้น)?กล้า|ปลูกไม้|ลงต้นกล้า|\\bplant (\\d+ |some |a few |a |an |more )?([a-z]+ ){0,2}(trees?|saplings?|propagules?)\\b|plant a forest|grow (some |a few |\\d+ )?trees|reforest", nt)) {
            Intent i = new Intent("planttree");
            Matcher q = match("(\\d+)", nt);
            if (q != null) i.n = Math.min(64, Integer.parseInt(q.group(1)));
            for (String[] s : SAPLINGS) if (test(s[1], t)) {
                i.item = s[0];
                break;
            }
            i.full = has(t, "ให้โต", "โตเลย", "ใส่ปุ๋ย", "ผงกระดูก", "bone meal", "bonemeal", "grow them", "make them grow");
            return i;
        }
        if (has(t, "คริสตัล", "crystal", "มังกร", "dragon", "wither", "วิเธอร์")) return null;
        if (test("(ทำลาย|รื้อ|ทุบ|พัง|ถล่ม)(ทิ้ง)?(ให้หมด)?\\s*" + STRUCTURE + "|รื้อถอน|รื้อทิ้ง|\\bdemolish|\\b(tear|knock|pull|take) (it |this |that |them |the [a-z ]+ |my [a-z ]+ |your [a-z ]+ )?down\\b"
                + "|\\b(destroy|wreck|dismantle|remove|break down) (the |this |that |my |your )?(whole )?(house|building|structure|base|tower|wall|castle|farm|bridge|hut|thing you built|build|whole thing)", t)) {
            Intent i = new Intent("wreck");
            i.home = test("ที่(เธอ|นาย|แก|มึง|เอ็ง|คุณ)?(เพิ่ง)?สร้าง|you (just )?(built|made)|your (house|build|building)", t);
            return i;
        }
        boolean verb = test("ทุบ|ทำลาย|พัง|ขุดทิ้ง|\\bbreak|\\bdestroy|\\bsmash", t);
        if (!verb) return null;
        Matcher a = match("(-?\\d+)[\\s,]+(-?\\d+)[\\s,]+(-?\\d+)\\s*(ถึง|จนถึง|to|until|and|และ|กับ|-|ไป)\\s*(-?\\d+)[\\s,]+(-?\\d+)[\\s,]+(-?\\d+)", nt);
        if (a != null) {
            Intent i = new Intent("breakblocks");
            i.pos = new int[6];
            for (int k = 0; k < 3; k++) i.pos[k] = Integer.parseInt(a.group(k + 1));
            for (int k = 0; k < 3; k++) i.pos[3 + k] = Integer.parseInt(a.group(k + 5));
            return i;
        }
        boolean looked = test("บล็อ(ค|ก)(นี้|นั้น|อันนี้|อันนั้น|ตรงนี้|ตรงนั้น|ที่(ฉัน|เรา|ผม|กู|ข้า)?(มอง|ชี้|เล็ง))|\\b(this|that) block\\b|the block i'?m (looking at|pointing at)|what i'?m looking at", t);
        String id = ItemWords.resolve(t.replaceAll("บล็อ(ค|ก)|\\bblocks?\\b", " "));
        if (looked && id == null) return new Intent("breakblocks");
        if (id != null && (has(t, "บล็อก", "บล็อค", "block", "ทุบ", "smash", "break") || test("(ทำลาย|พัง)", t))) {
            for (String[] m : MOBS) if (id.endsWith(":" + m[0])) return null;
            for (String[] m : CREATURES) if (id.endsWith(":" + m[0])) return null;
            Intent i = new Intent("breakblocks");
            i.item = id;
            i.n = extractQty(t).n();
            return i;
        }
        if (has(t, "ทำลายบล็อก", "ทำลายบล็อค", "ทุบบล็อก", "ทุบบล็อค", "break blocks", "break the blocks")) return new Intent("breakblocks");
        return null;
    }


    /** Fishing, trading, enchanting, brewing, machines, bosses (null: none of those). */
    static Intent parseSkills(String t) {
        String nt = numify(t);
        if (has(t, "ตกปลา", "จับปลา", "หาปลา", "go fishing", "fishing", "catch fish", "catch some fish", "fish for") || test("^fish\\b|\\bcatch \\d+ fish", nt)) {
            Intent i = new Intent("fish");
            i.n = extractQty(t).n();
            return i;
        }
        // bosses
        if (has(t, "ฆ่ามังกร", "สู้มังกร", "ล่ามังกร", "สู้กับมังกร", "ฆ่าเอนเดอร์ดราก้อน", "ยิงคริสตัล", "ทำลายคริสตัล", "ฆ่าวิเธอร์", "สู้วิเธอร์", "สู้กับวิเธอร์", "สู้บอส",
                "ฆ่าบอส", "ตีบอส", "kill the dragon", "fight the dragon", "kill the ender dragon", "fight the ender dragon", "shoot the crystals", "destroy the crystals",
                "fight the wither", "kill the wither", "fight the boss", "kill the boss") && !has(t, "สเกเลตัน", "สเกเลตอน", "โครงกระดูก", "skeleton", "skeletons"))
            return new Intent("boss");
        // villagers
        boolean villager = has(t, "ชาวบ้าน", "villager", "พ่อค้า", "trader");
        boolean sell = test("^(ขาย|sell)\\b", t) || villager && has(t, "ขาย", "sell") || has(t, "แลกมรกต", "ได้มรกต", "for emeralds", "get emeralds");
        boolean buy = test("^(ซื้อ|buy)\\b", t) || villager && has(t, "ซื้อ", "buy", "แลก", "get");
        if (sell || buy || has(t, "แลกของ", "แลกเปลี่ยน", "ค้าขาย", "เทรด", "trade", "barter")) {
            Intent i = new Intent("trade");
            String rest = t.replaceAll(TRADE_FILL, " ").replaceAll("\\s+", " ").trim();
            String item = rest.isEmpty() ? null : ItemWords.resolve(rest);
            if (sell) {
                i.item = "minecraft:emerald";
                if (item != null && !item.equals("minecraft:emerald")) i.text = item;
            } else i.item = item != null ? item : "minecraft:emerald";
            i.n = extractQty(t).n();
            return i;
        }
        boolean question = test("(ยังไง|อย่างไร|ทำไง|ได้ไหม|ได้มั้ย|\\bhow\\b|\\bwhat\\b|\\?)", t);
        if (has(t, "ร่ายมนตร์", "ร่ายมนต์", "ร่ายเวท", "เอ็นชานท์", "เอนชานต์", "เอ็นชาน", "เอนชาน", "enchant") && !has(t, "โต๊ะร่าย", "enchanting table", "enchantment table")
                && !question) {
            Intent i = new Intent("enchant");
            for (String[] k : ENCHANT_KINDS)
                if (test("(" + k[0] + ")", t)) {
                    i.text = k[1];
                    break;
                }
            String rest = t.replaceAll("(ร่ายมนตร์|ร่ายมนต์|ร่ายเวท|เอ็นชานท์|เอนชานต์|เอ็นชาน|เอนชาน|enchant(ing|ed)?|ให้|หน่อย|ที่|ทีนึง|ของ|ใน|มือ|อันนี้|นี่|\\bmy\\b|\\bthe\\b|\\bthis\\b|\\bme\\b|\\bplease\\b|\\bin\\b|\\bhand\\b|\\ba\\b)", " ").trim();
            // "ดาบเพชร": that exact item; "ดาบ": any sword
            i.item = rest.isEmpty() || i.text != null && !has(t, "เพชร", "เหล็ก", "ทอง", "หิน", "ไม้", "เนเธอ", "หนัง", "diamond", "iron", "gold", "stone", "wood", "netherite", "leather", "chain")
                    ? null : ItemWords.resolve(rest);
            return i;
        }
        if (has(t, "ต้มยา", "ปรุงยา", "ทำยา", "โพชั่น", "potion", "brew") && !has(t, "แท่นต้มยา", "brewing stand") && !question) {
            Intent i = new Intent("brew");
            for (String[] p : POTIONS)
                if (test("(" + p[1] + ")", t) || test("(" + p[2] + ")", t)) {
                    i.text = p[0];
                    break;
                }
            boolean lng = has(t, "นานขึ้น", "นานๆ", "ยาวนาน", "อยู่นาน", "แบบนาน", "long", "extended", "8 นาที");
            boolean strong = has(t, "ระดับ 2", "ระดับสอง", "level 2", "เข้มข้น", "แรงขึ้น", "แรงกว่า", "strong") || test("\\bii\\b", t);
            i.name = lng ? "long_" : strong ? "strong_" : "";
            i.item = has(t, "ขวดปา", "ปาได้", "สาด", "splash", "ระเบิด") ? "minecraft:splash_potion" : has(t, "ค้าง", "lingering", "ฟุ้ง") ? "minecraft:lingering_potion" : null;
            i.n = extractQty(t).n();
            return i;
        }
        // machines: furnaces and other mods' machines
        Matcher mm = match("^(?:ใส่|เอา|put|load|insert|feed)\\s*(.+?)\\s*(?:ลง|เข้า)?\\s*(?:ไปใน|ใน|into|in|to)\\s*(?:the\\s*)?((?:เครื่อง|เตา|machine|furnace|smoker|blast|crusher|grinder|press|mill|smelter).*)$", t);
        if (mm != null && !has(t, "หีบ", "chest", "barrel", "กระเป๋า", "bag")) {
            Intent i = new Intent("machine");
            String what = mm.group(1).replaceAll("\\d+|ชิ้น|อัน|ก้อน|ทั้งหมด|\\ball\\b|\\bthe\\b|\\bsome\\b", " ").trim();
            i.item = what.isEmpty() ? null : ItemWords.resolve(what);
            i.text = mm.group(2);
            i.n = extractQty(mm.group(1)).n();
            i.on = true;
            return i;
        }
        if (test("(เอาของออกจาก|เก็บของจาก|เอาของจาก|collect from|take (the )?(stuff|items|things|everything) out of|empty the)", t) && has(t, "เครื่อง", "เตา", "machine", "furnace", "smoker")) {
            Intent i = new Intent("machine");
            i.text = t.replaceAll("(เอาของออกจาก|เก็บของจาก|เอาของจาก|collect from|take (the )?(stuff|items|things|everything) out of|empty the)", " ").trim();
            i.on = false;
            return i;
        }
        // redstone without saying what: the helper lists what it can make
        if (has(t, "เรดสโตน", "redstone", "วงจร", "circuit", "contraption", "กลไก") && matchNewType(t) == null && test(BUILD_VERB + "|ต่อ", t)
                && !has(t, "ขุด", "mine", "หา", "find", "เก็บ", "collect", "แร่", "ore"))
            return new Intent("redstone");
        return null;
    }

    /** Navigation, memory, personality and "what is this" (null: none of those). */
    static Intent parseExtra(String t, String raw) {
        // the language the helpers speak ("speak Thai", "พูดภาษาญี่ปุ่น", "speak my game's language")
        if (has(t, "พูดตามภาษาเกม", "ภาษาตามเกม", "speak my game's language", "speak the game's language", "game language", "ภาษาเกม", "ภาษาอัตโนมัติ", "auto language")) {
            Intent i = new Intent("lang");
            i.text = "";
            return i;
        }
        Matcher lm = match("(?:^|\\s)(?:พูด|ตอบ(?:เป็น)?|ใช้|คุย(?:เป็น)?)\\s*(?:ภาษา)?\\s*(\\S+)", t);
        if (lm == null) lm = match("\\b(?:speak|talk in|reply in|answer in|use|talk to me in|switch to)\\s+([a-z]+)\\b", t);
        if (lm != null) {
            String l = languageOf(lm.group(1));
            if (l != null) {
                Intent i = new Intent("lang");
                i.text = l;
                return i;
            }
        }
        // its character, its pranks, how easily it sulks
        if (test("(อย่า|ห้าม|เลิก|ไม่ต้อง|หยุด)(แอบ)?แกล้ง|ไม่เอา(การ)?แกล้ง|\\bno (more )?(pranks|tricks)\\b|stop (pranking|playing tricks|the pranks)|don'?t prank", t)) {
            Intent i = new Intent("pranks");
            i.on = false;
            return i;
        }
        if (test("แกล้ง(ได้|เล่นได้|ได้เลย|ได้นะ)|(เล่น)?แกล้งกันได้|you can prank|pranks? (are )?(ok|fine|on)|prank me|play tricks", t)) {
            Intent i = new Intent("pranks");
            i.on = true;
            return i;
        }
        if (test("(อย่า|ห้าม|เลิก|ไม่ต้อง)(งอน|โกรธ|เหวี่ยง)|ไม่งอน(เลย|แล้ว)?(นะ)?$|\\bnever sulk|don'?t sulk|no sulking|stop sulking forever|always obey", t)) {
            Intent i = new Intent("sulk");
            i.n = 0;
            return i;
        }
        if (test("งอน(ได้|ง่าย|เยอะ|บ่อย|ปกติ|ตามปกติ)|เอาแต่ใจ(ได้)?|ขี้งอน|sulk (more|easily|whenever|normally|sometimes)|you can sulk|be moody|have moods", t)) {
            Intent i = new Intent("sulk");
            i.n = test("ง่าย|เยอะ|บ่อย|ขี้งอน|more|easily", t) ? 3 : 2;
            return i;
        }
        if (test("งอน(น้อย|นิดหน่อย|น้อยๆ|น้อยลง)|sulk (less|a little)", t)) {
            Intent i = new Intent("sulk");
            i.n = 1;
            return i;
        }
        Matcher tm = match("(?:นิสัย|ลักษณะนิสัย|บุคลิก|personality|character)\\s*(?:แบบ|เป็น|ให้เป็น|ให้|=|:|is|to)?\\s*(\\S+(?:\\s\\S+)?)", t);
        if (tm == null) tm = match("^(?:เป็น|ทำตัว|ทำตัวให้|be)\\s*(?:คน|a |an )?(ร่าเริง|ขี้เกียจ|ขี้บ่น|ขี้แกล้ง|ขี้อาย|ขี้อ้อน|ขี้เล่น|ซน|cheerful|lazy|grumpy|playful|shy|clingy)", t);
        if (tm != null) {
            String w = tm.group(1).replaceAll("(หน่อย|นะ|ครับ|ค่ะ|ดิ|สิ|ที|please)+$", "").trim();
            if (test("^(สุ่ม|random|any|อะไรก็ได้)", w)) {
                Intent i = new Intent("trait");
                i.text = "random";
                return i;
            }
            MoodCore.Trait tr = MoodCore.Trait.find(w);
            if (tr != null) {
                Intent i = new Intent("trait");
                i.text = tr.id();
                return i;
            }
            if (test("(อะไร|ยังไง|ไง|แบบไหน|what|\\?)", w) || w.isEmpty()) {
                Intent i = new Intent("trait");
                i.text = "?";
                return i;
            }
        }
        // how much it talks
        if (test("เงียบ|หุบปาก|พูดน้อย|พูดมาก|พูดเยอะ(ไป|เกิน|จัง)|เลิกพูด|หยุดพูด|ไม่ต้องพูด|อย่าพูด|ไม่ต้องคุย|รำคาญ|\\b(be )?quiet\\b|shut up|talk less|stop talking|too chatty|talk too much|\\bsilence\\b|less talk", t)
                && !test("ไม่ต้องเงียบ|เลิกเงียบ|don'?t be quiet", t)) {
            Intent i = new Intent("chatty");
            i.on = false;
            return i;
        }
        if (test("พูดได้แล้ว|คุยได้แล้ว|พูดเล่นได้|คุยเล่นได้|ไม่ต้องเงียบ|เลิกเงียบ|พูดเยอะๆ|คุยเยอะๆ|you can talk|talk more|be chatty|don'?t be quiet|chat with me more", t)) {
            Intent i = new Intent("chatty");
            i.on = true;
            return i;
        }
        if (test("พูด(ตาม|เหมือน|แบบ)(ฉัน|เรา|ผม|กู|ข้า|สไตล์)|พูดตามสไตล์|talk like me|speak like me|match my style|mirror me|copy my style", t)) {
            Intent i = new Intent("persona");
            i.text = "auto";
            return i;
        }
        if (has(t, "ด่าน้อย", "ด่าเบา", "หยาบน้อย", "ด่าเยอะไป", "ด่ามากไป", "ด่าเกินไป", "ด่าแรงไป", "หยาบไป", "หยาบเกิน", "less rude", "swear less", "too rude", "too mean", "tone it down")) {
            Intent i = new Intent("persona");
            i.text = "sassy";
            return i;
        }
        // personality ("อย่าหยาบ" before "หยาบ")
        if (has(t, "พูดสุภาพ", "พูดดีๆ", "สุภาพหน่อย", "เลิกกวน", "อย่ากวน", "อย่าหยาบ", "เลิกหยาบ", "เลิกด่า", "อย่าด่า", "be polite", "be nice", "stop being rude", "no swearing", "stop swearing", "stop teasing")) {
            Intent i = new Intent("persona");
            i.text = "polite";
            return i;
        }
        if (has(t, "พูดหยาบ", "หยาบได้", "ด่าได้", "ด่าเลย", "ด่าแรง", "พูดกูมึง", "กูมึงได้", "be rude", "you can swear", "swear at me", "insult me", "be mean")) {
            Intent i = new Intent("persona");
            i.text = "rude";
            return i;
        }
        if (has(t, "กวนตีน", "กวนๆ", "กวนได้", "ขี้เล่นหน่อย", "แซวได้", "be sassy", "be cheeky", "tease me", "be funny")) {
            Intent i = new Intent("persona");
            i.text = "sassy";
            return i;
        }
        // memory
        Matcher rm = match("^(?:จำไว้(?:นะ)?(?:ว่า)?|จำให้ดี(?:ว่า)?|ช่วยจำ(?:ว่า)?|remember(?: that)?|don'?t forget(?: that)?|note that)\\s*(.+)$", t);
        if (rm != null && !test("(จำอะไร|จำได้ไหม|จำ.*ได้บ้าง|remember me|what do you remember)", t)) {
            Intent i = new Intent("remember");
            i.text = raw.replaceAll("§.", "").trim().replaceFirst("(?iu)^.*?(จำไว้(นะ)?(ว่า)?|จำให้ดี(ว่า)?|ช่วยจำ(ว่า)?|remember( that)?|don'?t forget( that)?|note that)\\s*", "");
            return i;
        }
        if (has(t, "จำอะไรได้บ้าง", "จำอะไรได้", "จำฉันได้ไหม", "จำได้ไหม", "รู้อะไรเกี่ยวกับฉัน", "รู้อะไรเกี่ยวกับเรา", "ความจำ", "what do you remember", "do you remember me",
                "what do you know about me", "your memory"))
            return new Intent("recall");
        Matcher fm = match("^(?:ลืม|forget)\\s*(?:เรื่อง|about|that)?\\s*(.*)$", t);
        if (fm != null && !has(t, "forget it")) {
            Intent i = new Intent("forget");
            String w = fm.group(1).trim();
            i.all = w.isEmpty() || has(w, "ทุกอย่าง", "หมด", "ทั้งหมด", "everything", "all");
            i.text = i.all ? "" : w;
            return i;
        }
        // what is this / what is around / which mods
        if (!has(t, "ร่ายมนตร์", "ร่ายมนต์", "enchant") && has(t, "นี่คืออะไร", "อันนี้คืออะไร", "นี่อะไร", "อันนี้อะไร", "ตัวนี้คืออะไร", "ตัวนี้อะไร", "บล็อกนี้คืออะไร", "บล็อกนี้อะไร", "ของในมือ", "ถืออะไรอยู่", "มองอะไรอยู่",
                "นั่นคืออะไร", "นั่นอะไร", "ตัวนั้นคืออะไร", "ของมอดอะไร", "มาจากมอดไหน", "what is this", "whats this", "what is that", "whats that", "what am i holding",
                "what am i looking at", "which mod"))
            return new Intent("whatis");
        if (has(t, "มีมอดอะไร", "ลงมอดอะไร", "มอดอะไรบ้าง", "มอดที่ลง", "what mods", "which mods", "mod list", "installed mods"))
            return new Intent("mods");
        if (has(t, "แถวนี้มีอะไร", "รอบๆ มีอะไร", "รอบตัวมีอะไร", "มีอะไรอยู่ใกล้", "เห็นอะไรบ้าง", "มีมอนอะไร", "มีสัตว์อะไร", "มีอะไรแถวนี้", "what's around", "whats around",
                "what is around", "what do you see", "anything nearby", "what mobs", "whats nearby", "what's nearby", "what is nearby", "scan the area"))
            return new Intent("around");
        // to the Nether (a portal), back, or to the End (the stronghold)
        if (test("((ไป|เข้า|ลง|พา(ฉัน|เรา|ผม|กู|ข้า|หนู)?ไป|นำทางไป)\\s*(ที่)?\\s*(เนเธอร์|นรก)|(go|take me|lead me|get|travel|bring me|head)( back)? to the nether|enter the nether)", t)
                || has(t, "กลับโลกปกติ", "กลับโลกจริง", "กลับไปโลกปกติ", "ออกจากเนเธอร์", "back to the overworld", "leave the nether", "get out of the nether")) {
            Intent i = new Intent("locate");
            i.place = new Place("portal", new String[0], "ประตูเนเธอร์", "the nether portal", t, null);
            i.lead = true;
            return i;
        }
        if (test("((ไป|เข้า|พา(ฉัน|เรา|ผม|กู|ข้า|หนู)?ไป|นำทางไป)\\s*(ที่)?\\s*(เอนด์|ดิเอนด์|end\\b)|(go|take me|lead me|get|travel|bring me|head) to the end\\b)", t)) {
            Intent i = new Intent("locate");
            i.place = placeIn("stronghold");
            i.lead = true;
            i.text = "end";
            return i;
        }
        // where is ... / take me to ...
        boolean lead = test(LEAD, t);
        boolean where = test(WHERE, t);
        // "หาหมู่บ้านให้", "find a village": finding a place is a where-question too
        if (!lead && !where && test("^(ไป)?หา|^find\\b|^look for\\b|^search for\\b", t)
                && !test("^(ไป)?หา\\s*(ไม้ไผ่|ไผ่|ดอกไม้|เห็ด|หิมะ|น้ำแข็ง)(\\s|\\d|$)|^(find|look for|search for)\\s+(me\\s+)?(some\\s+|\\d+\\s+)?(bamboo|flowers?|mushrooms?|snow|ice)(\\s+for me)?$", t)) {
            // the place is what comes after the verb ("หาดินปืน" is gunpowder, not a beach: หาด)
            String rest = t.replaceFirst("^(ไป)?หา\\s*|^(find|look for|search for)\\s+", "");
            Place pl = placeIn(rest);
            boolean mine = test("(ของ)?(ฉัน|เรา|ผม|กู|ข้า|หนู)|\\bmy\\b|\\bour\\b", rest);
            if (pl != null && (pl.kind().equals("structure") || pl.kind().equals("biome") || pl.kind().equals("portal") || pl.kind().equals("death") || pl.kind().equals("spawn")
                    || pl.kind().equals("bed") && mine)) {
                Intent i = new Intent("locate");
                i.place = pl;
                return i;
            }
            // a creature: "หาเอนเดอร์แมน", "find a creeper" (the nearest one that is around)
            String[] mob = mobIn(rest);
            if (mob != null && !test("\\d", numify(rest))) {
                Intent i = new Intent("locate");
                i.place = new Place("mob", new String[] {"minecraft:" + mob[0]}, mob[0].replace('_', ' '), mob[0].replace('_', ' '), mob[0].replace('_', ' '), null);
                return i;
            }
        }
        Matcher gm = lead || where ? null : match("^(?:ไป|เดินไป|ออกเดินทางไป|go to|head to|let'?s go to|travel to)\\s*(.+)$", t);
        if (gm != null) {
            // only a place and filler words after it ("ไปหมู่บ้านกัน"), not "ไปสร้างบ้านในป่า"
            String[] row = placeRow(gm.group(1));
            String left = row == null ? "x" : gm.group(1).replaceAll("(" + row[1] + ")|(" + row[2] + ")", " ")
                    .replaceAll("(ที่|ยัง|กัน|เลย|หน่อย|ด้วย|ดิ|ดีกว่า|นะ|ใกล้ๆ|ใกล้สุด|ใกล้ที่สุด|สักที่|ซักที่|ไหนก็ได้|the|an?|nearest|closest|now|together|please|pls)", " ").trim();
            Place pl = left.isEmpty() ? placeIn(gm.group(1)) : null;
            if (pl != null && (pl.kind().equals("structure") || pl.kind().equals("biome") || pl.kind().equals("portal"))) {
                Intent i = new Intent("locate");
                i.place = pl;
                i.lead = true;
                return i;
            }
        }
        if (lead || where) {
            Place pl = placeIn(t);
            // a creature or a thing: "ครีปเปอร์อยู่ไหน", "where are the diamonds", "พาไปหาทรายวิญญาณ"
            if (pl == null) pl = thingPlace(placeWords(t));
            if (pl == null && where && !lead) {
                // "where is <something we have no word for>": maybe a structure or biome of another mod, by name
                String w = placeWords(t);
                if (w.isEmpty() || w.length() > 40) return null;
                pl = new Place("search", new String[0], w, w, w, null);
            } else if (pl == null) {
                String w = placeWords(t);
                // "พาไปเลย", "take me there": the place asked about last
                if (w.isEmpty() || test("^(เลย|ที่นั่น|ตรงนั้น|ตรงนั้นเลย|there|now|that place|it)$", w)) pl = new Place("last", new String[0], "", "", w, null);
                else pl = new Place("search", new String[0], w, w, w, null);
            }
            Intent i = new Intent("locate");
            i.place = pl;
            // "ไปหมู่บ้านที่ใกล้ที่สุด", "go to the nearest village": go there, not just tell
            i.lead = lead || (test("^(ไป|เดินไป|go to|head to|let'?s go to|travel to)", t) && !test("(ทางไหน|ยังไง|ไปไง|ทิศไหน|อยู่(ที่|ตรง)?ไหน|which way|how)", t));
            return i;
        }
        return null;
    }

    // ================================================================== getting things, hunting, speed, outfits
    /** Verbs that mean "go and get it". */
    static final String GET_VERB = "(ขุด|เก็บ|หา|เอา|ตัก|รีด|รวบรวม|สะสม|\\bdig\\b|\\bget\\b|\\bcollect\\b|\\bgather\\b|\\bmine\\b|\\bgrab\\b|\\bbring\\b|\\bpick\\b|\\bharvest\\b|\\bfind\\b"
            + "|\\bfetch\\b|\\blook for\\b|\\bsearch for\\b|\\bobtain\\b|\\bfarm\\b|\\bi need\\b|\\bi want\\b|\\bwe need\\b)";

    /** {entity id, Thai words, English words}: monsters and other creatures to hunt (the more exact names first; farm animals are food). */
    public static final String[][] MOBS = {
            {"wither_skeleton", "วิเธอร์สเกเลตัน|วิเธอร์สเกเลตอน|โครงกระดูกวิเธอร์|โครงกระดูกดำ", "wither skeletons?"},
            {"cave_spider", "แมงมุมถ้ำ", "cave spiders?"},
            {"zombified_piglin", "ซอมบี้พิกลิน|พิกลินซอมบี้|หมูซอมบี้", "zombified piglins?|zombie pigm[ae]n"},
            {"magma_cube", "แมกม่าคิวบ์|แมกมาคิวบ์|สไลม์ลาวา", "magma cubes?"},
            {"zombie", "ซอมบี้|ซอมบี", "zombies?"},
            {"skeleton", "โครงกระดูก|สเกเลตัน|สเกเลตอน", "skeletons?"},
            {"creeper", "ครีปเปอร์|ครีเปอร์|ครีพเปอร์", "creepers?"},
            {"spider", "แมงมุม", "spiders?"},
            {"enderman", "เอนเดอร์แมน|เอ็นเดอร์แมน|เอนเดอแมน", "enderm[ae]n"},
            {"slime", "สไลม์", "slimes?"},
            {"witch", "แม่มด", "witch(es)?"},
            {"blaze", "เบลซ", "blazes?"},
            {"ghast", "กาสต์|แกสต์|กาสท์", "ghasts?"},
            {"phantom", "แฟนทอม", "phantoms?"},
            {"drowned", "ซอมบี้น้ำ|ดราวน์", "drowned"},
            {"husk", "ฮัสค์", "husks?"},
            {"stray", "สเตรย์", "strays?"},
            {"pillager", "พิลเลเจอร์|พวกโจร", "pillagers?"},
            {"vindicator", "วินดิเคเตอร์", "vindicators?"},
            {"evoker", "อีโวเกอร์", "evokers?"},
            {"ravager", "ราเวเจอร์", "ravagers?"},
            {"piglin", "พิกลิน", "piglins?"},
            {"hoglin", "ฮอกลิน", "hoglins?"},
            {"guardian", "การ์เดียน", "guardians?"},
            {"silverfish", "ซิลเวอร์ฟิช", "silverfish"},
            {"shulker", "ชัลเกอร์", "shulkers?"},
            {"squid", "ปลาหมึก", "squids?"},
            {"bat", "ค้างคาว", "\\bbats?\\b"},
    };

    /** Any creature named in t (a monster, an animal, a villager, a golem ...): its id, or null. */
    public static String creatureIn(String t) {
        String[] m = mobIn(t);
        if (m != null) return m[0];
        for (String[] c : CREATURES) if (test("(" + c[1] + ")", t) || test("\\b(" + c[2] + ")\\b", t)) return c[0];
        return null;
    }

    static final String ATTACK_VERB = "(ตี|ฆ่า|ล่า|โจมตี|จัดการ|ซัด|อัด|ยิง|สู้กับ|ลุย|attack|kill|hit|fight|hunt|beat( up)?|slay|shoot|take (it|him|her|them) (out|down)|take out|take down)";
    static final String PRONOUN = "(มัน|ตัวนี้|ตัวนั้น|ตัวนู้น|ไอ้นี่|ไอ้นั่น|ไอ้นี้|ไอ้ตัวนี้|ไอ้ตัวนั้น|อันนี้|อันนั้น|เจ้านี่|เจ้านั่น|ที่ฉันตี|ที่ผมตี|ที่กูตี|ที่เราตี"
            + "|\\bit\\b|\\bthat( one| thing| guy| mob)?\\b|\\bthis( one| thing| guy| mob)?\\b|\\bhim\\b|\\bher\\b|\\bthem\\b|what i('m| am) (hitting|fighting|attacking)|my target)";

    /** The MOBS row named in t, or null. */
    public static String[] mobIn(String t) {
        for (String[] m : MOBS) if (test("(" + m[1] + ")", t) || test("\\b(" + m[2] + ")\\b", t)) return m;
        return null;
    }

    static final String SPEED_MAX = "(เร็วสุดๆ|เร็วที่สุด|เร็วสุด|เร็วมากๆ|เร็วมาก|เร็วโคตร|โคตรเร็ว|เร็วสุดขีด|เต็มสปีด|สปีดสูงสุด|เทอร์โบ|\\bturbo\\b|max(imum)? speed|full speed|top speed"
            + "|as fast as (you can|possible)|super ?fast|very fast|really fast|fastest|lightning fast|ไวสุดๆ|ไวที่สุด)";
    static final String SPEED_UP = "(เร็วกว่านี้|เร็วขึ้น|เร็วอีก|เร็วๆ|เร็วหน่อย|เร็วเข้า|ไวๆ|ไวหน่อย|ไวกว่านี้|เร่งมือ|เร่งหน่อย|รีบหน่อย|รีบๆ|รีบ|เร็ว|\\bfaster\\b|hurry( up)?|speed (it )?up|\\bquick(er|ly)?\\b|\\bfast\\b"
            + "|pick up the pace|step on it|chop chop)";
    static final String SPEED_DOWN = "(ช้าลง|ช้าๆ|ช้าหน่อย|ไม่ต้องรีบ|ใจเย็น|ค่อยๆ ทำ|ค่อยๆทำ|\\bslower\\b|slow down|take your time|no rush|\\brelax\\b|\\bslow\\b)";
    static final String SPEED_NORMAL = "(ความเร็วปกติ|เร็วปกติ|ทำงานปกติ|สปีดปกติ|normal speed|regular speed|usual speed)";
    /** only words around a speed word: the sentence is about speed and nothing else */
    static final String SPEED_FRAME = "^(?:ทำงาน|ทำ|ขุด|เดิน|วิ่ง|ไป|สร้าง|ตัด|เก็บ|ช่วย|ให้|แบบ|โหมด|ความเร็ว|สปีด|นาย|แก|เอ็ง|มึง|งาน|work|works|go|move|do it|be|you|can you|could you|speed|mode|a bit|a little|much|way|just|\\s)*"
            + "%s(?:\\s|หน่อย|ๆ|เลย|ด้วย|ได้ไหม|ได้มั้ย|ดิ|สิ|ซิ|หน่อยดิ|หน่อยสิ|กว่านี้|อีก|ขึ้น|ที|เถอะ|now|please|pls|buddy|mode|can you|will you|!)*$";

    /** "max" / "up" / "down" / "normal", when the sentence only talks about how fast to work; else null. */
    public static String speedIn(String t) {
        if (test(String.format(SPEED_FRAME, SPEED_NORMAL), t)) return "normal";
        if (test(String.format(SPEED_FRAME, SPEED_MAX), t)) return "max";
        if (test(String.format(SPEED_FRAME, SPEED_DOWN), t)) return "down";
        if (test(String.format(SPEED_FRAME, SPEED_UP), t)) return "up";
        return null;
    }

    /** {outfit id, Thai words, English words}; the game's list of outfits has the same ids. */
    public static final String[][] OUTFITS = {
            {"knight", "อัศวิน|เกราะ|นักรบ", "knight|armou?r|warrior|paladin"},
            {"ninja", "นินจา", "ninja|shinobi"},
            {"chef", "เชฟ|พ่อครัว|แม่ครัว|กุ๊ก", "chef|cook"},
            {"pirate", "โจรสลัด", "pirate"},
            {"astronaut", "นักบินอวกาศ|อวกาศ|มนุษย์อวกาศ", "astronaut|space ?suit|spaceman|space"},
            {"wizard", "พ่อมด|จอมเวท|นักเวท|เมจ", "wizard|mage|sorcerer|witch"},
            {"santa", "ซานต้า|ซานตา|คริสต์มาส|คริสมาส", "santa|christmas|xmas"},
            {"farmer", "ชาวนา|ชาวไร่|ชาวสวน|เกษตรกร", "farmer|overalls"},
            {"robot", "หุ่นยนต์|โรบอท|โรบอต", "robot|android|cyborg"},
            {"miner", "คนงานเหมือง|นักขุด|ช่างเหมือง", "miner|hard ?hat"},
            {"doctor", "หมอ|แพทย์|พยาบาล", "doctor|medic|nurse"},
            {"police", "ตำรวจ", "police|cop|officer"},
            {"blue", "สีน้ำเงิน|น้ำเงิน|สีฟ้า", "blue"},
            {"red", "สีแดง|แดง", "red"},
            {"green", "สีเขียว|เขียว", "green"},
            {"purple", "สีม่วง|ม่วง", "purple|violet"},
            {"orange", "สีส้ม|ส้ม", "orange"},
            {"black", "สีดำ|ดำ", "black|dark"},
    };
    static final String OUTFIT_WORDS = "(เปลี่ยนชุด|เปลี่ยนเสื้อ|เปลี่ยนสกิน|เปลี่ยนลุค|ใส่ชุด|แต่งชุด|แต่งตัวเป็น|แต่งเป็น|แต่งตัว|ชุด|สกิน|คอสตูม|เครื่องแบบ|change (your )?(outfit|clothes|skin|look|costume|suit)"
            + "|\\boutfits?\\b|\\bcostumes?\\b|\\bskins?\\b|\\bwear\\b|dress (up )?(as|like)|put on|\\bclothes\\b)";

    /** The outfit named in t ("" = just the next one), or null when t is not about outfits. */
    public static String outfitIn(String t) {
        // "be a pirate", "เป็นนินจาหน่อย": only with the name of an outfit
        if (test("^(be|become|look like|turn into) an? \\w+$|^(เป็น|ลองเป็น)\\S+(หน่อย|ดิ|สิ|ที)?$", t))
            for (String[] o : OUTFITS) if (o[0].length() > 6 || !o[0].matches("blue|red|green|purple|orange|black")) if (test("(" + o[1] + ")", t) || test("\\b(" + o[2] + ")\\b", t)) return o[0];
        if (!test(OUTFIT_WORDS, t)) return null;
        if (has(t, "ชุดเกราะ") && test("(คราฟ|ทำ|ขอ|craft|make|give)", t)) return null; // a suit of armour to craft, not an outfit
        if (test("(มีชุดอะไร|ชุดอะไรบ้าง|มีชุดไหน|กี่ชุด|what outfits|which outfits|list (of )?outfits|outfit list)", t)) return "?";
        for (String[] o : OUTFITS) if (test("(" + o[1] + ")", t) || test("\\b(" + o[2] + ")\\b", t)) return o[0];
        if (test("(สุ่ม|random|surprise)", t)) return "random";
        return "";
    }

    // ================================================================== intents
    public static final class Intent {
        public String k = "unknown";
        /** where-is / take-me-to: the place, and whether to lead the way */
        public Place place;
        public boolean lead, meat;
        public String name, text, item;
        public Integer secs, n;
        public int[] pos;
        public boolean home, work, all, on = true, full;
        public List<String> ores = new ArrayList<>();
        public String[] ids;
        /** hunting: entity ids */
        public String[] mobs;
        public BlockWord block;
        public String[] animal;
        public boolean hunt = true, crops = true;
        public MineReq mine;
        public HouseReq house;

        Intent(String k) {
            this.k = k;
        }

        @Override
        public String toString() {
            return k + (item != null ? "(" + item + ")" : "") + (ids != null ? java.util.Arrays.toString(ids) : "") + (ores.isEmpty() ? "" : ores.toString())
                    + (house != null && house.o.type != null ? "[" + house.o.type + "]" : "") + (n != null ? " n=" + n : "") + (k.equals("fight") ? " on=" + on : "");
        }
    }

    static final String NAME_RE = "(?:เปลี่ยนชื่อ(?:เป็น)?|ตั้งชื่อ(?:ว่า|เป็น|ให้)?|ต่อไปนี้(?:นาย)?ชื่อ|เรียกนายว่า|นายชื่อ|your name is|rename(?: you)?(?: to)?|i(?:'ll| will) call you|call you|from now on you are)\\s*[:\"'“]?\\s*(.+?)[\"'”]?\\s*$";

    static final String CRAFT_VERB = "(คราฟต์|คราฟท์|คราฟ|ประดิษฐ์|สร้างไอเทม|ทำให้หน่อย|\\bcraft\\b|\\bcrafting\\b|\\bmake me\\b|\\bmake\\b|ทำ)";
    static final String SMELT_VERB = "(ถลุง|หลอม|เผาแร่|เผา|\\bsmelt\\b|\\bsmelting\\b|\\bmelt\\b|\\bforge\\b|\\bbake\\b|\\bburn\\b)";

    public static Intent parse(String raw) {
        return parse(raw, false);
    }

    public static Intent parse(String raw, boolean noFix) {
        String t = norm(raw);
        if (t.isEmpty()) return new Intent("unknown");
        String design = designOf(raw.replaceAll("§.", ""));
        if (design != null) {
            Matcher dm = DESIGN_FORM.matcher(raw.replaceAll("§.", "").trim());
            dm.find();
            Intent i = new Intent("house");
            i.house = parseHouse(dm.group(2), design);
            return i;
        }
        Matcher nm = Pattern.compile(NAME_RE, Pattern.CASE_INSENSITIVE).matcher(raw.replaceAll("§.", "").trim());
        if (nm.find() && !nm.group(1).trim().isEmpty()) {
            Intent i = new Intent("name");
            i.name = nm.group(1).trim();
            return i;
        }
        if (has(t, "ช่วยด้วย", "help me", "save me", "ช่วยฉันด้วย", "ช่วยเราด้วย", "i'm dying", "im dying", "i am dying", "protect me", "ปกป้องฉัน"))
            return new Intent("rescue");
        if (t.equals("?") || t.equals("ช่วย") || has(t, "help", "ทำอะไรได้", "คำสั่ง", "วิธีใช้", "สอนใช้", "ใช้ยังไง", "สั่งอะไรได้", "what can you do", "commands"))
            return new Intent("help");
        if (has(t, "ยกเลิก", "cancel", "abort", "nevermind", "never mind", "forget it")) return new Intent("cancel");
        // building a farm ("สร้างฟาร์มเหล็ก", "build a wheat farm") is a build, not farming, mining or hunting
        String farmType = matchNewType(t);
        if ("ironfarm".equals(farmType) || "mobfarm".equals(farmType) || "chickencooker".equals(farmType) || "tradinghall".equals(farmType) || "honeyfarm".equals(farmType)
                || "cropfarm".equals(farmType) && has(t, "สร้าง", "build", "construct", "create", "อัตโนมัติ", "ออโต้", "auto")) {
            Intent i = new Intent("house");
            i.house = parseHouse(t);
            return i;
        }
        Intent wr = parseWreck(t);
        if (wr != null) return wr;
        if (has(t, "หนังสือสั่งงาน", "หนังสือคำสั่ง", "สมุดสั่งงาน", "command book", "order book")) return new Intent("book");
        // things lying on the ground, and what was lost when the player died
        if (test("(เก็บของ|เอาของ|ไปเอาของ|หาของ).*(ที่|ตรงที่|ตอน)(ฉัน|เรา|ผม|กู|ข้า|หนู)?ตาย|ของที่(ฉัน|เรา|ผม|กู)?ตาย|(get|recover|fetch|bring|collect|grab|pick up|find) (back )?my (stuff|items|things|loot|gear)"
                + "|(stuff|items|things|loot|gear) (from )?(where i died|my death|my grave)|recover my|my (stuff|items|things|gear) back|ของ(ฉัน|เรา|ผม|กู)คืน", t) && !has(t, "หีบ", "chest"))
            return new Intent("recover");
        if (test("^(ช่วย)?(ไป)?เก็บของ(ที่ตก|ที่หล่น|บนพื้น|ที่ดรอป|ที่พื้น|ตก|หล่น|แถวนี้|ให้หมด|ทั้งหมด|ทุกอย่าง|ด้วย)*$|เก็บไอเทม|เก็บของที่(ตก|หล่น|ดรอป)|เก็บดรอป"
                + "|pick (it |them |everything |all )?up|pick up (the |all |my |all the )?(items?|stuff|drops?|loot|things|everything)|collect (the |all |all the )?(drops?|loot|dropped items?)|\\bloot\\b", t)
                && !has(t, "หีบ", "chest"))
            return new Intent("pickup");
        if (has(t, "อีกที", "อีกรอบ", "อีกครั้ง", "ซ้ำ", "ทำอีก", "again", "repeat", "one more time", "do it again")) return new Intent("repeat");
        if (has(t, "ทำต่อ", "สร้างต่อ", "ขุดต่อ", "ทำงานต่อ", "continue", "resume", "กลับไปทำงาน", "keep going", "carry on")) return new Intent("resume");
        if (has(t, "ไม่ต้องสู้กลับ", "ไม่ต้องตีกลับ", "อย่าตีกลับ", "don't fight back", "dont fight back", "never fight back")) {
            Intent i = new Intent("fightback");
            i.on = false;
            return i;
        }
        if (has(t, "สู้กลับ", "ตีกลับ", "fight back", "defend yourself", "ป้องกันตัว")) {
            Intent i = new Intent("fightback");
            i.on = true;
            return i;
        }
        if (has(t, "ไม่ต้องสู้", "อย่าสู้", "เลิกสู้", "หยุดสู้", "ไม่สู้", "ห้ามสู้", "อย่าตี", "ห้ามตี", "ไม่ต้องตี", "สันติ", "peace", "don't fight", "dont fight",
                "no fight", "stop fighting", "stop attacking", "be peaceful", "passive")) {
            Intent i = new Intent("fight");
            i.on = false;
            return i;
        }
        if (has(t, "ไม่ต้องตาม", "อย่าตาม", "don't follow", "dont follow", "stop following")) return new Intent("stay");
        // "ไปล่ามัน", "ตีตัวนั้น", "kill it", "attack that", "help me fight": what the player is looking at or fighting
        if (test("^(ไป|ช่วย|มา|รีบ|go |come |help me )*" + ATTACK_VERB + "\\s*" + PRONOUN, t)
                || test("^(ช่วย(ฉัน|ผม|กู|เรา|หนู)?(สู้|ตี)(ด้วย|หน่อย|ที|ดิ|สิ|เลย)*|help me (fight|kill|attack)( it| this| that| them)?|attack!*|get (him|her|them)!*|sic (him|her|it|them|'?em))$", t)) {
            Intent i = new Intent("attack");
            String c = creatureIn(t);
            if (c != null) i.mobs = new String[] {"minecraft:" + c};
            return i;
        }
        // "ตีไอร่อนโกเลม", "attack the iron golem", "ฆ่าชาวบ้านตัวนั้น": the nearest one of those, right now
        String who = creatureIn(t);
        String[] mob0 = mobIn(t);
        boolean food = animalIn(t) != null;
        if (who != null && !food && test(ATTACK_VERB, t) && !has(t, "สร้าง", "build", "รูปปั้น", "statue") && extractQty(t).n() == null) {
            Intent i = new Intent(has(t, "ล่า", "ไล่ฆ่า", "ฟาร์ม", "hunt", "farm", "exterminate") && mob0 != null ? "slay" : "attack");
            i.mobs = new String[] {"minecraft:" + who};
            return i;
        }
        if (who != null && !food && mob0 == null && test(ATTACK_VERB, t) && !has(t, "สร้าง", "build", "รูปปั้น", "statue") && extractQty(t).n() != null) {
            Intent i = new Intent("slay");
            i.mobs = new String[] {"minecraft:" + who};
            i.n = extractQty(t).n();
            return i;
        }
        // exact forms (what the AI writes): "get 64 minecraft:soul_sand", "kill 5 minecraft:zombie", "speed max", "outfit ninja"
        Matcher cm = match("^get\\s+(?:(\\d+|all|full)\\s+)?([a-z0-9_.-]+:[a-z0-9_/.-]+)$", t);
        if (cm != null) {
            Intent i = new Intent("get");
            i.item = cm.group(2);
            if (cm.group(1) != null && cm.group(1).matches("\\d+")) i.n = clampN(Integer.parseInt(cm.group(1)));
            i.full = cm.group(1) != null && !cm.group(1).matches("\\d+");
            return i;
        }
        cm = match("^attack\\s+([a-z0-9_.-]+:[a-z0-9_/.-]+)$", t);
        if (cm != null) {
            Intent i = new Intent("attack");
            i.mobs = new String[] {cm.group(1)};
            return i;
        }
        cm = match("^(?:kill|hunt|slay)\\s+(?:(\\d+)\\s+)?([a-z0-9_.-]+:[a-z0-9_/.-]+)$", t);
        if (cm != null) {
            Intent i = new Intent("slay");
            i.mobs = new String[] {cm.group(2)};
            if (cm.group(1) != null) i.n = clampN(Integer.parseInt(cm.group(1)));
            return i;
        }
        cm = match("^(where is|where are|locate|take me to|lead me to|guide me to)\\s+(?:the\\s+)?([a-z0-9_.-]+:[a-z0-9_/.-]+)$", t);
        if (cm != null) {
            Intent i = new Intent("locate");
            String id = cm.group(2), path = id.substring(id.indexOf(':') + 1);
            String[] mob = null;
            for (String[] m : MOBS) if (m[0].equals(path)) mob = m;
            for (String[] m : CREATURES) if (m[0].equals(path)) mob = m;
            if (mob != null) i.place = new Place("mob", new String[] {id}, path.replace('_', ' '), path.replace('_', ' '), path.replace('_', ' '), null);
            else if (ItemWords.EXISTS.test(id)) i.place = new Place("thing", new String[] {id}, path.replace('_', ' '), path.replace('_', ' '), path.replace('_', ' '), null);
            else i.place = new Place("search", new String[0], path.replace('_', ' '), path.replace('_', ' '), path.replace('_', ' '), null);
            i.lead = !cm.group(1).startsWith("where") && !cm.group(1).equals("locate");
            return i;
        }
        cm = match("^speed\\s+(max|turbo|up|faster|fast|down|slower|slow|normal)$", t);
        String sp = cm != null ? switch (cm.group(1)) {
            case "max", "turbo" -> "max";
            case "up", "faster", "fast" -> "up";
            case "down", "slower", "slow" -> "down";
            default -> "normal";
        } : speedIn(t);
        if (sp != null) {
            Intent i = new Intent("speed");
            i.text = sp;
            return i;
        }
        String outfit = outfitIn(t);
        if (outfit != null && !has(t, "สร้าง", "build")) {
            Intent i = new Intent("outfit");
            i.text = outfit;
            return i;
        }
        Intent extra = parseExtra(t, raw);
        if (extra != null) return extra;
        Intent skill = parseSkills(t);
        if (skill != null) return skill;
        String nt = numify(t);
        Matcher wm = match("(?:รอ|wait|พัก)\\s*(?:ก่อน|for)?\\s*(\\d+)\\s*(วินาที|วิ|seconds?|secs?|s\\b|นาที|minutes?|mins?)", nt);
        if (wm != null) {
            Intent i = new Intent("wait");
            i.secs = Math.min(3600, Integer.parseInt(wm.group(1)) * (wm.group(2).startsWith("นาที") || wm.group(2).startsWith("min") ? 60 : 1));
            return i;
        }
        Matcher gm = match("(?:ไปที่|ไป|เดินไป|พิกัด|go to|goto|walk to|travel to|move to|head to|teleport to)\\s*(?:ที่|พิกัด|the)?\\s*x?\\s*(-?\\d+)[\\s,]+y?\\s*(-?\\d+)[\\s,]+z?\\s*(-?\\d+)", nt);
        if (gm != null) {
            Intent i = new Intent("goto");
            i.pos = new int[] {Integer.parseInt(gm.group(1)), Integer.parseInt(gm.group(2)), Integer.parseInt(gm.group(3))};
            return i;
        }
        if (has(t, "กลับบ้าน", "ไปบ้าน", "กลับไปบ้าน", "go home", "return home", "back home") && !has(t, "สร้าง", "build")) {
            Intent i = new Intent("goto");
            i.home = true;
            return i;
        }
        if (has(t, "กลับไปที่ทำงาน", "กลับไปที่เดิม", "go back to work", "back to work", "go back there")) {
            Intent i = new Intent("goto");
            i.work = true;
            return i;
        }
        if (has(t, "หยุด", "เลิก", "พอแล้ว", "พอก่อน", "stop", "quit", "enough") && !has(t, "สู้", "fight")) return new Intent("stay");
        // take something out of a chest
        if (has(t, "จากหีบ", "ในหีบมา", "from the chest", "from chest", "out of the chest", "from a chest")) {
            Intent i = new Intent("fetch");
            i.text = t;
            Qty q = extractQty(t);
            i.n = q.n();
            return i;
        }
        if (has(t, "เข้าหีบ", "ใส่หีบ", "ลงหีบ", "ในหีบ", "ไว้ในหีบ", "เก็บเข้า", "into the chest", "in the chest", "in a chest", "to the chest", "put away",
                "store it", "store them", "store items", "store everything", "empty your bag", "deposit")) return new Intent("deposit");
        boolean mineBuild = has(t, "สร้างเหมือง", "ทำเหมือง", "ขุดเหมือง", "เหมืองใหม่", "อุโมงค์", "ขุดบันได", "ขุดลง", "ทางลงเหมือง", "mine shaft", "mineshaft",
                "build a mine", "build mine", "make a mine", "dig a mine", "branch mine", "strip mine", "tunnel", "staircase", "dig down")
                || (has(t, "เหมือง") && has(t, "สร้าง", "ทำ", "เจาะ"));
        if (mineBuild) {
            Intent i = new Intent("dig");
            i.mine = parseMine(t);
            return i;
        }
        boolean houseWords = has(t, "บ้าน", "house", "home", "ปราสาท", "castle", "หอคอย", "tower", "อิกลู", "igloo", "ปิรามิด", "pyramid", "บังเกอร์", "bunker",
                "ฐานลับ", "ห้องลับ", "ป้อมปราการ", "fortress", "ที่พักอาศัย", "ที่อยู่อาศัย", "treehouse", "ป้อม", "nether fortress", "nether fort", "ประภาคาร", "lighthouse",
                "คฤหาสน์", "mansion", "villa", "วิลล่า", "หลบภัย", "safe house", "safehouse", "เซฟเฮ", "shelter", "อีกหลัง", "ที่หลบภัย", "ที่พัก", "base", "cabin",
                "cottage", "hut", "กระท่อม", "building", "อาคาร", "ตึก", "farmhouse", "ฟาร์มเฮาส์")
                && !has(t, "กลับบ้าน", "go home", "กลับไปบ้าน", "ไปบ้าน", "ถึงบ้าน", "home base");
        if ((matchNewType(t) != null && !has(t, "ขุดแร่", "ตัดไม้", "กลับบ้าน") && !"cropfarm".equals(matchNewType(t))) || houseWords) {
            Intent i = new Intent("house");
            i.house = parseHouse(t);
            return i;
        }
        // cooking and smelting
        if (has(t, "ทำอาหาร", "ทำกับข้าว", "ปิ้ง", "ย่าง", "ทอด", "ทำขนมปัง", "cook", "grill", "roast", "make food", "make bread", "bake bread"))
            return new Intent("cook");
        if (test(SMELT_VERB, t) && (oresIn(t).size() > 0 || has(t, "แร่", "ore", "ores", "raw", "ดิบ", "ทราย", "sand", "glass", "กระจก", "หิน", "stone", "ถ่าน", "charcoal", "อิฐ", "brick")
                || has(t, "ถลุง", "smelt"))) {
            Intent i = new Intent("smelt");
            i.text = t;
            i.n = extractQty(t).n();
            return i;
        }
        String[] animal = animalIn(t);
        boolean cropsOnly = has(t, "เก็บเกี่ยว", "เก็บผัก", "เก็บผลไม้", "เก็บข้าวสาลี", "เก็บแครอท", "เก็บมัน", "เก็บเบอร์รี่", "harvest", "berries", "crops", "pick vegetables");
        boolean huntWords = has(t, "ล่า", "ฆ่า", "จับ", "หาเนื้อ", "เอาเนื้อ", "hunt", "kill", "slaughter", "get meat", "meat", "butcher");
        boolean meatWords = has(t, "เนื้อ", "meat", "beef", "pork", "porkchop", "porkchops", "mutton", "steak", "steaks", "drumstick", "raw chicken");
        // hunting a kind of monster: "ล่าซอมบี้ 5 ตัว", "kill 10 skeletons", "farm endermen"
        String[] mob = mobIn(t);
        if (mob != null && has(t, "ฆ่า", "ล่า", "กำจัด", "จัดการ", "ไล่ฆ่า", "ไล่ตี", "ฟาร์ม", "kill", "slay", "hunt", "exterminate", "get rid of", "clear out", "farm", "murder", "destroy")) {
            Qty q = extractQty(t);
            if (q.n() != null || has(t, "ล่า", "ไล่ฆ่า", "ฟาร์ม", "hunt", "farm", "exterminate")) {
                Intent i = new Intent("slay");
                i.mobs = new String[] {mob[0]};
                i.n = q.n();
                return i;
            }
        }
        // farming: plant seeds, breed, shear
        if (has(t, "ปลูก", "หว่าน", "ทำไร่", "ทำนา", "ทำสวน", "ทำฟาร์ม", "plant", "sow", "farm", "farming", "grow crops", "grow food", "make a farm")) {
            Intent i = new Intent("farm");
            i.text = t;
            return i;
        }
        if (has(t, "ผสมพันธุ์", "ให้อาหารสัตว์", "เพาะพันธุ์", "breed", "feed the animals", "feed animals", "make babies")) {
            Intent i = new Intent("breed");
            i.animal = animal;
            return i;
        }
        if (has(t, "ตัดขน", "เล็มขน", "shear", "wool")) return new Intent("shear");
        boolean notFood = has(t, "เนื้อเน่า", "rotten flesh", "rotten meat");
        if (!notFood && (has(t, "หาอาหาร", "หาของกิน", "หาอะไรกิน", "หาเสบียง", "หาเนื้อ", "ล่าสัตว์", "find food", "get food", "gather food", "look for food", "go hunting", "collect food")
                || test("หาข้าว(?!สาลี|โพด)", t)
                || cropsOnly || (animal != null && (huntWords || has(t, "หา", "เอา", "get", "find")))
                || (meatWords && has(t, "หา", "เอา", "ล่า", "get", "find", "bring", "fetch", "collect", "gather", "hunt")))) {
            Intent i = new Intent("findFood");
            i.hunt = !cropsOnly;
            i.crops = !huntWords && animal == null;
            i.animal = animal;
            // "64 meat", "20 beef", "เนื้อ 64 ชิ้น": count the meat, not the animals ("3 cows", "วัว 3 ตัว" count animals)
            // "หมู 20 ชิ้น" / "20 pieces of pork": pieces are meat too
            i.meat = !cropsOnly && (meatWords || test("\\d+\\s*(ชิ้น|อัน|pieces?|pcs)", numify(t)))
                    && !test("\\d+\\s*(ตัว|animals?|cows|pigs|sheep|chickens|rabbits)", numify(t));
            return i;
        }
        if (has(t, "หิว", "hungry", "starving")) return new Intent("hungry");
        if (has(t, "กิน", "eat", "ทานข้าว", "heal yourself")) return new Intent("eat");
        if (has(t, "เฝ้า", "guard", "patrol", "keep watch", "protect this", "defend this")) return new Intent("guard");
        if (has(t, "ปักคบเพลิง", "ปักไฟ", "วางคบเพลิง", "จุดไฟให้สว่าง", "ทำให้สว่าง", "light up", "place torches", "put torches", "light the area")) return new Intent("torch");
        if (has(t, "ปรับพื้น", "ปรับพื้นที่", "ถางป่า", "ถางพื้นที่", "เคลียร์พื้นที่", "ทำให้เรียบ", "flatten", "level the ground", "clear the area", "clear area", "clear land"))
            return new Intent("flatten");
        if (has(t, "ไม้ไผ่", "ไผ่", "bamboo")) {
            Intent i = new Intent("gather");
            i.block = BLOCK_WORDS[0];
            i.ids = i.block.ids;
            return i;
        }
        // crafting ("craft a table", "ทำโต๊ะคราฟ 2 อัน") is checked before chopping so "ทำไม้กระดาน" is a craft
        if (test(CRAFT_VERB, t) && ItemWords.resolve(t) != null && !has(t, "ตัดไม้", "chop") && !(has(t, "ทำ") && has(t, "เหมือง"))) {
            Intent i = new Intent("craft");
            i.item = ItemWords.resolve(t);
            i.n = extractQty(t).n();
            i.text = t;
            return i;
        }
        // ("ดอกไม้", "ใบไม้", "ไม้กระดาน" ... are not wood to chop)
        if (has(t, "ตัดไม้", "ตัดต้นไม้", "chop", "wood", "lumber", "tree", "trees", "log", "logs", "timber", "cut down")
                || test("(?<!ดอก|ใบ|ผล|แท่ง|แผ่น|ต้น|ถ่าน)ไม้(?!กระดาน|แท่ง|ไผ่|เท้า|คริมสัน|วาร์ป|ไฟ)|ต้นไม้|ท่อนไม้|ซุง", t.replace("ดอกไม้ไฟ", " ")))
            return new Intent("chop");
        // "ขอดาบเพชร" / "give me a diamond sword": a request for one item, not mining
        if (test("^(ขอ(?!บ)|เอา.+มาให้|ส่ง.+มาให้)|give me|bring me|hand me|can i have|i need|i want", t) && ItemWords.resolve(t) != null
                && !has(t, "ขุด", "mine", "dig", "ตัด", "chop")) {
            Intent i = new Intent("give");
            i.item = ItemWords.resolve(t);
            i.n = extractQty(t).n();
            return i;
        }
        List<String> ores = oresIn(t);
        BlockWord blk = blockIn(t);
        String named = ItemWords.resolve(t);
        // "iron door", "golden apple", "redstone lamp": something made, not the ore (unless it says to mine)
        if (!ores.isEmpty() && named != null && !ItemWords.ORE_ITEMS.contains(named.replace("minecraft:", "")) && !has(t, "ขุด", "แร่", "mine", "mining", "dig", "ore", "ores")) ores = new ArrayList<>();
        // a longer item word that only contains the block word: "ดินปืน" (gunpowder) is not "ดิน" (dirt)
        if (blk != null) {
            String key = ItemWords.thaiKey(t);
            Matcher bm = re(blk.re).matcher(t);
            if (key != null && bm.find() && key.length() > bm.group().length() && key.contains(bm.group()) && named != null) blk = null;
        }
        if (ores.isEmpty() && blk != null && has(t, "ขุด", "เก็บ", "หา", "เอา", "ตัก", "ทำ", "dig", "get", "collect", "gather", "mine", "grab", "bring", "farm", "pick", "harvest", "find", "fetch",
                "look for", "search for", "i need", "we need", "i want")) {
            Intent i = new Intent("gather");
            i.block = blk;
            i.ids = blk.ids;
            return i;
        }
        // anything else the game has, by name: "ไปหา soulsand", "find 20 glowstone", "เอา ender pearl มา 5 อัน", "i need string"
        if (ores.isEmpty() && test(GET_VERB, t) && !test("(อยู่(ที่|ตรง)?ไหน|ที่ไหน|ยังไง|อย่างไร|\\bwhere\\b|\\bhow\\b)", t)) {
            String id = ItemWords.resolve(t);
            if (id != null) {
                Intent i = new Intent("get");
                i.item = id;
                Qty q = extractQty(t);
                i.n = q.n();
                i.full = q.full();
                return i;
            }
        }
        if (has(t, "ขุด", "แร่", "mine", "ore", "ores", "dig", "mining") || !ores.isEmpty()) {
            Intent i = new Intent("mine");
            i.ores = ores;
            i.all = has(t, "ทุกแร่", "ทุกอย่าง", "ทุกชนิด", "all ore", "all ores", "every ore", "everything", "anything");
            return i;
        }
        if (has(t, "สู้", "โจมตี", "ฆ่า", "ปกป้อง", "คุ้มกัน", "ป้องกัน", "ตีมัน", "ตีมอน", "มอนสเตอร์", "ซอมบี้", "fight", "attack", "defend", "protect", "kill", "monsters", "zombies", "help me fight"))
            return new Intent("fight");
        if (t.equals("มา") || has(t, "มานี่", "มาหา", "มาตรงนี้", "กลับมา", "มาเร็ว", "มาที่นี่", "come", "here", "teleport", "วาร์ป", "tp", "over here", "get over here"))
            return new Intent("come");
        if (has(t, "ตาม", "follow", "with me")) return new Intent("follow");
        if (test("ทำ(อะ)?ไร(อยู่|กัน|เนี่ย)|ทำไรอยู่|ถึงไหนแล้ว|เสร็จ(หรือ)?ยัง|what('?s| is) up|how('?s| is) it going|are you done|done yet", t)) return new Intent("status");
        // "รอ" as a word of its own ("รอตรงนี้", "รอก่อน"), not a piece of another one ("ทำไรอยู่", "กรอบ")
        if (test("(?<![ก-ฮไใเแโ])รอ(?![ยงบดม]|ก(?!่))", t) || has(t, "หยุด", "อยู่ตรงนั้น", "อยู่นิ่ง", "นั่ง", "พัก", "stay", "wait", "stop", "sit", "hold", "don't move", "dont move", "stay there"))
            return new Intent("stay");
        if (has(t, "เลเวล", "เลเวิล", "อัพเลเวล", "อัปเลเวล", "ค่าประสบการณ์", "level", "lv", "exp", "xp", "เก่งขึ้น")) return new Intent("level");
        if (has(t, "สถานะ", "เป็นไง", "เป็นยังไง", "อยู่ไหน", "ที่ไหน", "เลือด", "status", "where", "hp", "health", "ทำอะไรอยู่", "report", "รายงาน", "what are you doing"))
            return new Intent("status");
        if (has(t, "เอาของมา", "ส่งของมา", "คืนของ", "ขอของ", "ส่งของคืน", "เอาของคืน", "give me", "give back", "my items", "ของมา", "เอามาให้", "เอามาส่ง", "ส่งมาให้",
                "เอามาคืน", "bring it", "bring them", "bring me", "bring back", "hand over", "give it", "ขอเอา")) {
            Intent i = new Intent("give");
            String it = ItemWords.resolve(t);
            if (it != null && !has(t, "ทั้งหมด", "everything", "all your", "all of it", "all items", "ของทั้งหมด")) {
                i.item = it;
                i.n = extractQty(t).n();
            }
            return i;
        }
        if (has(t, "หนังสือ", "book")) return new Intent("book");
        if (has(t, "อาหาร", "food", "ป้อน")) return new Intent("hungry");
        if (has(t, "สวัสดี", "หวัดดี", "ฮัลโหล", "ฮาโหล", "โย่ว", "เฮ้", "hello", "hi", "hey", "yo", "ดีจ้า", "ว่าไง", "good morning", "good evening", "sup", "what's up", "whats up"))
            return new Intent("hello");
        if (has(t, "ขอบคุณ", "ขอบใจ", "thank", "thanks", "thx", "ty", "เก่ง", "good job", "ดีมาก", "สุดยอด", "nice", "well done", "great job", "awesome"))
            return new Intent("thanks");
        if (test(BUILD_VERB, t) && has(t, "สร้าง", "build", "construct", "create")) {
            Intent i = new Intent("aibuild");
            i.text = raw.trim();
            return i;
        }
        if (!noFix) {
            String fx = fixTypos(t, ORDER_KEYS);
            if (!fx.equals(t)) {
                Intent r = parse(fx, true);
                if (!r.k.equals("unknown")) return r;
            }
        }
        // just the name of a thing ("golden apple please", "ทรายวิญญาณ"): they want it
        if (t.split("\\s+").length <= 4 && !isQuestion(raw)) {
            String id = ItemWords.resolve(t);
            // (a short Thai word inside a longer sentence is no order: the name has to be most of what was said)
            if (id != null && looksThai(t) && !t.contains(":")) {
                int letters = t.replaceAll("[^\\u0E00-\\u0E7F]", "").length();
                if (ItemWords.thaiCover(t) * 2 < letters) id = null;
            }
            if (id != null) {
                Intent i = new Intent("get");
                i.item = id;
                i.n = extractQty(t).n();
                return i;
            }
        }
        Intent u = new Intent("unknown");
        u.text = raw.trim();
        return u;
    }

    // ================================================================== several orders in one sentence
    static final String STRONG = "\\s*(?:และหลังจากนั้น|หลังจากนั้นก็|หลังจากนั้น|จากนั้นก็|จากนั้น|ต่อจากนั้น|ต่อด้วย|เสร็จแล้วก็|เสร็จแล้ว|พอเสร็จแล้ว|พอเสร็จ|แล้วค่อย|แล้วก็|แล้ว|"
            + "\\band then\\b|\\bthen\\b|\\bafter that\\b|\\bafterwards\\b|\\bwhen you'?re done\\b|\\bonce done\\b|;|\\n|,(?!\\s*-?\\d)|ต่อไป)\\s*";
    static final String WEAK = "\\s*(?:\\band\\b|และ|กับก็|พร้อมกับ|\\balso\\b)\\s*";
    static final String VERB = "(ตัด|ขุด|ไป|มา|เก็บ|หา|สร้าง|รอ|ตาม|ฆ่า|ล่า|ทำ|เอา|ส่ง|กิน|ปิ้ง|ย่าง|เฝ้า|หยุด|ใส่|คราฟ|ถลุง|ปลูก|ปัก|chop|mine|dig|\\bgo\\b|come|\\bget\\b|collect|gather|build|make|wait|follow|kill|hunt|bring|give|\\beat\\b|cook|guard|stay|stop|put|store|craft|smelt|plant|farm|breed|shear|light)";

    public static List<String> splitChain(String raw) {
        List<String> out = new ArrayList<>();
        for (String part : re(STRONG).split(raw)) {
            String p = part.trim();
            if (p.isEmpty()) continue;
            String[] pieces = re(WEAK).split(p);
            List<String> ps = new ArrayList<>();
            for (String x : pieces) if (!x.trim().isEmpty()) ps.add(x.trim());
            if (ps.isEmpty()) continue;
            String cur = ps.get(0);
            for (int i = 1; i < ps.size(); i++) {
                String prevK = parse(cur).k;
                if (test(VERB, norm(ps.get(i))) && !prevK.equals("house") && !parse(ps.get(i)).k.equals("unknown")) {
                    out.add(cur);
                    cur = ps.get(i);
                } else cur += " " + ps.get(i);
            }
            out.add(cur);
        }
        List<String> merged = new ArrayList<>();
        for (String piece : out) {
            if (!merged.isEmpty() && parse(piece).k.equals("unknown")) merged.set(merged.size() - 1, merged.get(merged.size() - 1) + " " + piece);
            else merged.add(piece);
        }
        return merged;
    }

    /** True when the text looks like a question. */
    public static boolean isQuestion(String raw) {
        String n = norm(raw);
        return test("(ตรงไหน|ที่ไหน|ยังไง|อย่างไร|ทำไม|เท่าไหร่|เท่าไร|ได้อย่างไร|ไหม$|มั้ย$|หรือเปล่า|รึเปล่า|where|how |what |why|which|who|when|\\?)", n) || raw.trim().endsWith("?");
    }

    /** Thai text in the message? (used to answer in the same language). */
    public static boolean looksThai(String s) {
        for (char c : s.toCharArray()) if (c >= 0x0E00 && c <= 0x0E7F) return true;
        return false;
    }
}
