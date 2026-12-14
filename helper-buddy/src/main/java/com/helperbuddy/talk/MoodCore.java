package com.helperbuddy.talk;

import java.util.Locale;
import java.util.Random;
import java.util.regex.Pattern;

/**
 * The helper's feelings without the game: its character (picked at random when it is born, the player can change it),
 * how it feels right now and how much it likes its owner. Feelings move a little at a time: a few kind words cheer it
 * up, being hit or insulted makes it sulk, and a sulk wears off on its own or with an apology, a gift or praise.
 * A sulking helper grumbles and now and then won't do an order until it is asked again nicely; orders that keep the
 * player safe (come, follow, stay, stop, help) are never refused.
 * Pure Java, so the rules are tested without a game.
 */
public final class MoodCore {
    private MoodCore() {}

    public enum Trait {
        CHEERFUL("ร่าเริง", "cheerful", 30, 0.5f, 0.6f),
        LAZY("ขี้เกียจ", "lazy", 0, 1.2f, 0.5f),
        GRUMPY("ขี้บ่น", "grumpy", -10, 1.4f, 0.4f),
        PLAYFUL("ขี้แกล้ง", "playful", 15, 0.8f, 2.0f),
        SHY("ขี้อาย", "shy", 5, 0.9f, 0.7f),
        CLINGY("ขี้อ้อน", "clingy", 20, 0.7f, 1.2f);

        public final String th, en;
        /** where its mood settles when nothing happens */
        public final int base;
        /** how easily it sulks and refuses */
        public final float touchy;
        /** how often it plays tricks */
        public final float pranky;

        Trait(String th, String en, int base, float touchy, float pranky) {
            this.th = th;
            this.en = en;
            this.base = base;
            this.touchy = touchy;
            this.pranky = pranky;
        }

        public String id() {
            return name().toLowerCase(Locale.ROOT);
        }

        public static Trait of(String s) {
            if (s == null) return null;
            String t = s.trim().toLowerCase(Locale.ROOT);
            for (Trait x : values()) if (x.id().equals(t) || x.th.equals(t) || x.en.equals(t)) return x;
            return switch (t) {
                case "happy", "สดใส", "อารมณ์ดี", "ใจดี" -> CHEERFUL;
                case "ขี้เกียจหลังยาว", "chill", "ชิล" -> LAZY;
                case "ขี้หงุดหงิด", "หงุดหงิดง่าย", "ปากร้าย", "cranky" -> GRUMPY;
                case "ซน", "กวน", "แสบ", "ขี้เล่น", "naughty", "prankster", "mischievous" -> PLAYFUL;
                case "เขิน", "ขี้เขิน", "เงียบ", "quiet" -> SHY;
                case "อ้อน", "ติดเรา", "ติดคน", "ขี้ใจน้อย", "needy", "affectionate", "sweet" -> CLINGY;
                default -> null;
            };
        }

        static final String[][] WORDS = {{"ร่าเริง", "cheerful"}, {"สดใส", "cheerful"}, {"อารมณ์ดี", "cheerful"}, {"happy", "cheerful"}, {"ขี้เกียจ", "lazy"}, {"lazy", "lazy"},
                {"ชิล", "lazy"}, {"ขี้บ่น", "grumpy"}, {"หงุดหงิด", "grumpy"}, {"ปากร้าย", "grumpy"}, {"grumpy", "grumpy"}, {"cranky", "grumpy"}, {"ขี้แกล้ง", "playful"},
                {"ขี้เล่น", "playful"}, {"ซน", "playful"}, {"แสบ", "playful"}, {"playful", "playful"}, {"prank", "playful"}, {"mischiev", "playful"}, {"ขี้อาย", "shy"},
                {"ขี้เขิน", "shy"}, {"เขิน", "shy"}, {"shy", "shy"}, {"ขี้อ้อน", "clingy"}, {"อ้อน", "clingy"}, {"ขี้ใจน้อย", "clingy"}, {"clingy", "clingy"},
                {"affection", "clingy"}, {"cuddly", "clingy"}};

        /** A character named somewhere in the words ("ขี้อ้อนเหมือนแมว"), or null. */
        public static Trait find(String w) {
            Trait t = of(w);
            if (t != null) return t;
            String l = w == null ? "" : w.toLowerCase(Locale.ROOT);
            for (String[] x : WORDS) if (l.contains(x[0])) return of(x[1]);
            return null;
        }

        public static Trait random(Random r) {
            return values()[r.nextInt(values().length)];
        }
    }

    /** How easily it sulks, set by the player: 0 never (always does what it's told), 1 a little, 2 normal, 3 very. */
    public static final String[][] SULK_NAMES = {{"ไม่งอนเลย", "never sulks"}, {"งอนนิดหน่อย", "sulks a little"}, {"งอนปกติ", "sulks normally"}, {"งอนง่าย", "sulks easily"}};
    static final float[] SULK_MULT = {0, 0.5f, 1, 1.6f};

    // ------------------------------------------------------------------ what the player says
    static final Pattern PRAISE = Pattern.compile("(เก่ง|เยี่ยม|สุดยอด|เจ๋ง|เทพ|ดีมาก|น่ารัก|รักนะ|รักเธอ|รักแก|ชอบแก|ชอบเธอ|ภูมิใจ|ปัง|ดีเลย|\\bgood (?:job|boy|girl|work)\\b|\\bwell done\\b|\\bnice\\b|\\bgreat\\b|"
            + "\\bawesome\\b|\\bamazing\\b|\\bcute\\b|\\blove (?:you|ya)\\b|\\bproud\\b|\\bthe best\\b|\\bcool\\b|\\bperfect\\b)", Pattern.CASE_INSENSITIVE);
    static final Pattern THANKS = Pattern.compile("(ขอบใจ|ขอบคุณ|แต๊งกิ้ว|\\bthanks?\\b|\\bthank you\\b|\\bty\\b|\\bthx\\b)", Pattern.CASE_INSENSITIVE);
    static final Pattern SORRY = Pattern.compile("(ขอโทษ|โทษที|ขอโทด|ไม่โกรธนะ|อย่าโกรธ|อย่างอน|หายงอน|งอนทำไม|ดีกันนะ|ดีกันเถอะ|คืนดี|ง้อ|ไม่เอาน่า|โอ๋ๆ|โอ๋|ยกโทษ|"
            + "\\bsorry\\b|\\bmy bad\\b|\\bforgive\\b|\\bdon'?t be mad\\b|\\bdon'?t be angry\\b|\\bmake up\\b|\\bfriends\\?|\\bi apologi[sz]e)", Pattern.CASE_INSENSITIVE);
    static final Pattern PET = Pattern.compile("(ลูบหัว|ตบหัว|ตบไหล่|กอด|หอม|จุ๊บ|เกาหัว|โอ๋|\\bhug\\b|\\bpat\\b|\\bpets?\\b|\\bhead ?pat|\\bkiss\\b|\\bcuddle)", Pattern.CASE_INSENSITIVE);
    static final Pattern INSULT = Pattern.compile("(โง่|ควาย|ปัญญาอ่อน|ไร้ประโยชน์|ห่วย|กาก|เฮงซวย|เส็งเคร็ง|น่ารำคาญ|รำคาญ|ไปตาย|ไอ้บ้า|ไอ้งั่ง|เหี้ย|สัส|สัด|ส้นตีน|"
            + "\\bstupid\\b|\\bidiot\\b|\\bdumb|\\buseless\\b|\\btrash\\b|\\bnoob\\b|\\bannoying\\b|\\bshut up\\b|\\bhate you\\b|\\bloser\\b|\\bmoron\\b)", Pattern.CASE_INSENSITIVE);
    static final Pattern NOT = Pattern.compile("(ไม่|อย่า|not |n't |never )", Pattern.CASE_INSENSITIVE);
    static final Pattern PLEASE = Pattern.compile("(นะ(?:ๆ|นะ)|ขอร้อง|ได้โปรด|นะครับ|นะคะ|นะจ๊ะ|นะจ้ะ|น้าา|น้า|หน่อยนะ|ช่วยหน่อย|ไหว้ล่ะ|\\bplease\\b|\\bpls\\b|\\bplz\\b|\\bpretty please\\b|\\bi beg)", Pattern.CASE_INSENSITIVE);
    static final Pattern FEELING_Q = Pattern.compile("(รู้สึก(?:ยังไง|ไง|อย่างไร)|อารมณ์(?:เป็น)?(?:ยังไง|ไง|ดีไหม|ดีมั้ย|ไม่ดี)|งอน(?:อยู่)?(?:ไหม|มั้ย|เหรอ|หรอ|ป่ะ|ปะ)|โกรธ(?:อยู่)?(?:ไหม|มั้ย|เหรอ|หรอ|ป่ะ)|"
            + "ชอบ(?:ฉัน|เรา|ผม|กู|ข้า)(?:ไหม|มั้ย|ป่ะ)|เป็นไงบ้าง|สบายดีไหม|สบายดีมั้ย|how (?:are|r) (?:you|u)(?: feeling)?|how do you feel|are you (?:mad|angry|upset|ok|okay|sad|happy)|"
            + "do you like me|what'?s your mood|your mood)", Pattern.CASE_INSENSITIVE);

    /** What a sentence does to its feelings: praise, thanks, sorry, pet, insult (several may be true). */
    public record Heard(boolean praise, boolean thanks, boolean sorry, boolean pet, boolean insult, boolean please, boolean asksFeeling) {
        public boolean any() {
            return praise || thanks || sorry || pet || insult;
        }
    }

    public static Heard hear(String text) {
        String t = text == null ? "" : text;
        boolean insult = INSULT.matcher(t).find() && !negated(t, INSULT);
        boolean praise = PRAISE.matcher(t).find() && !negated(t, PRAISE);
        return new Heard(praise && !insult, THANKS.matcher(t).find(), SORRY.matcher(t).find(), PET.matcher(t).find(), insult, PLEASE.matcher(t).find(),
                FEELING_Q.matcher(t).find());
    }

    /** "ไม่โง่หรอก" / "not stupid": a no right before the word turns it around. */
    static boolean negated(String t, Pattern word) {
        var m = word.matcher(t);
        if (!m.find()) return false;
        String before = t.substring(Math.max(0, m.start() - 12), m.start());
        return NOT.matcher(before).find();
    }

    // ------------------------------------------------------------------ the numbers
    public static int clamp(int v, int lo, int hi) {
        return Math.max(lo, Math.min(hi, v));
    }

    /** The change in mood for what was heard. */
    public static int moodDelta(Heard h, Trait t, int mood) {
        int d = 0;
        if (h.praise) d += t == Trait.SHY ? 16 : 12;
        if (h.thanks) d += 6;
        if (h.pet) d += t == Trait.CLINGY ? 18 : t == Trait.SHY ? 6 : 10;
        if (h.sorry) d += mood < -10 ? 22 : 4;
        if (h.insult) d -= Math.round(18 * t.touchy);
        return d;
    }

    public static int bondDelta(Heard h) {
        int d = 0;
        if (h.praise || h.pet) d += 1;
        if (h.sorry) d += 1;
        if (h.insult) d -= 2;
        return d;
    }

    /** Once a minute: its mood drifts back to where it settles (higher the more it likes its owner). */
    public static int drift(int mood, Trait t, int bond) {
        int home = clamp(t.base + (bond - 50) / 3, -40, 70);
        if (mood < home) return Math.min(home, mood + 4);
        if (mood > home) return Math.max(home, mood - 3);
        return mood;
    }

    public enum Feel {
        HAPPY("อารมณ์ดี", "happy"), OK("ปกติ", "okay"), MEH("เซ็งๆ", "meh"), SULKY("งอน", "sulking"), ANGRY("โกรธ", "angry");

        public final String th, en;

        Feel(String th, String en) {
            this.th = th;
            this.en = en;
        }
    }

    public static Feel feel(int mood) {
        if (mood >= 35) return Feel.HAPPY;
        if (mood >= 0) return Feel.OK;
        if (mood >= -25) return Feel.MEH;
        if (mood >= -60) return Feel.SULKY;
        return Feel.ANGRY;
    }

    // ------------------------------------------------------------------ doing what it's told
    public enum Answer { DO, GRUMBLE, REFUSE }

    /** Orders that keep the player safe or stop it: always done. */
    public static boolean alwaysDone(String intent) {
        return switch (intent) {
            case "come", "follow", "stay", "cancel", "rescue", "fight", "attack", "recover", "home", "sit", "stand", "hungry", "help", "status", "hello", "thanks",
                    "level", "persona", "chatty", "lang", "trait", "mood", "pranks", "sulk", "unknown", "repeat", "resume", "book", "speed", "name", "remember", "recall", "forget",
                    "whatis", "around", "mods", "locate", "fightback", "outfit" -> true;
            default -> false;
        };
    }

    /**
     * What it does with an order. insisted: the player asked again or said sorry; polite: asked nicely (less likely to
     * be refused); refusedLately: refusals in the last
     * ten minutes (it gives in after two, nobody likes a helper that never works).
     */
    public static Answer decide(String intent, int mood, Trait t, int sulk, boolean insisted, boolean polite, int refusedLately, Random r) {
        if (sulk <= 0) return Answer.DO;
        if (alwaysDone(intent)) return mood < -25 && r.nextFloat() < 0.4f ? Answer.GRUMBLE : Answer.DO;
        float refuse = mood < -60 ? 0.5f : mood < -30 ? 0.3f : mood < -15 ? 0.1f : 0f;
        if (t == Trait.LAZY && mood < -5) refuse += 0.06f;
        refuse = Math.min(0.6f, refuse * t.touchy * SULK_MULT[clamp(sulk, 0, 3)]);
        if (polite) refuse *= 0.4f;
        if (insisted || refusedLately >= 2) refuse = 0;
        if (refuse > 0 && r.nextFloat() < refuse) return Answer.REFUSE;
        float grumble = mood < -15 ? 0.6f : mood < 0 ? 0.3f : t == Trait.LAZY || t == Trait.GRUMPY ? 0.12f : 0.03f;
        if ((insisted || polite) && mood < 0) grumble = Math.max(grumble, 0.8f);
        return r.nextFloat() < grumble ? Answer.GRUMBLE : Answer.DO;
    }

    // ------------------------------------------------------------------ what it says (Thai lines in its plain voice; Persona restyles them)
    static String[] pick(Random r, String[][] a) {
        return a[r.nextInt(a.length)];
    }

    public static String[] refuseLine(Trait t, int mood, Random r) {
        if (t == Trait.LAZY) return pick(r, new String[][] {{"ไม่อยากทำอ่ะ ขี้เกียจ... ขอพักก่อน", "Nah, can't be bothered right now. Break time."},
                {"เดี๋ยวก่อนนะ ยังไม่อยากลุก", "Not now, I'm comfy here."}});
        if (t == Trait.SHY) return pick(r, new String[][] {{"...ไม่ทำ ยังงอนอยู่", "...No. I'm still upset."}, {"ขอไม่ทำได้ไหมครับ ตอนนี้ไม่อยากคุยด้วย", "Can I not? I don't feel like it right now."}});
        if (t == Trait.CLINGY) return pick(r, new String[][] {{"ไม่ทำ! ใจร้ายกับผมก่อนนี่ ง้อก่อนสิ", "No! You were mean first. Say sorry."},
                {"งอนแล้ว ไม่ทำให้หรอก เว้นแต่จะง้อ", "I'm sulking. Not doing it unless you make it up to me."}});
        if (mood < -60) return pick(r, new String[][] {{"ไม่ทำ! ยังโกรธอยู่ ไปทำเองเลย", "No! I'm still mad. Do it yourself."},
                {"ไม่ล่ะครับ ตอนนี้ไม่อยากทำอะไรให้ทั้งนั้น", "Nope. I'm not doing anything for you right now."}});
        return pick(r, new String[][] {{"ไม่อยากทำอ่ะ งอนอยู่", "Don't wanna. I'm sulking."}, {"เหอะ ตอนนี้ไม่ทำหรอก", "Hmph. Not right now."},
                {"ไม่ทำ ขอเวลาอารมณ์ดีก่อน", "No. Give me a minute to cool off."}});
    }

    /** A short hint after a refusal (not every time): how to make it up. */
    public static String[] makeUpHint(Random r) {
        return pick(r, new String[][] {{"(ขอโทษ ให้ของขวัญ หรือขอดีๆ อีกที อาจจะยอม)", "(an apology, a gift, or asking nicely again might help)"},
                {"(ลองง้อดูสิ)", "(try making it up to me)"}, {"(ขอแบบดีๆ อีกทีสิ)", "(ask nicely)"}});
    }

    public static String[] grumbleLine(Trait t, Random r) {
        if (t == Trait.LAZY) return pick(r, new String[][] {{"เฮ้อ... ก็ได้ ทำก็ได้", "Sigh... fine, I'll do it."}, {"งานอีกแล้วเหรอ เหนื่อยนะ", "More work? I'm tired."},
                {"ทำให้ก็ได้ แต่ขอนอนต่อทีหลังนะ", "Fine, but I'm napping after."}});
        if (t == Trait.GRUMPY) return pick(r, new String[][] {{"เออๆ ทำก็ได้ สั่งอยู่นั่นแหละ", "Yeah yeah, always ordering me around."}, {"ทำก็ได้... บ่นก่อนนะ", "Fine... but I'm complaining."},
                {"ไม่เคยถามเลยว่าผมอยากทำไหม", "Nobody ever asks if I want to."}});
        if (t == Trait.SHY) return pick(r, new String[][] {{"...ก็ได้", "...okay."}, {"อืม... ไปทำให้ก็ได้", "Mm... I'll go do it."}});
        return pick(r, new String[][] {{"ก็ได้ๆ ทำก็ได้ แต่ยังงอนอยู่นะ", "Fine, I'll do it. Still mad though."}, {"ทำให้ก็ได้... เพราะขอดีๆ หรอกนะ", "Fine... only because you asked nicely."},
                {"เฮ้อ ไปก็ได้", "Ugh, fine, I'm going."}});
    }

    /** Said now and then while it works in a bad mood. */
    public static String[] workGrumble(Trait t, Random r) {
        return pick(r, new String[][] {{"งานเยอะจังวะวันนี้", "So much work today."}, {"มือจะหักแล้วเนี่ย", "My hands are gonna fall off."},
                {"ไม่มีใครเห็นค่าเลย...", "Nobody appreciates me..."}, {t == Trait.LAZY ? "อยากนอนนน" : "เมื่อไหร่จะเสร็จเนี่ย", t == Trait.LAZY ? "I wanna sleeeep." : "When will this end."}});
    }

    /** Said when it is cheered up from a sulk. */
    public static String[] madeUpLine(Trait t, Random r) {
        if (t == Trait.SHY) return pick(r, new String[][] {{"...อืม หายงอนแล้วก็ได้", "...okay, I'm not mad anymore."}});
        if (t == Trait.CLINGY) return pick(r, new String[][] {{"ฮื่อ ง้อแบบนี้ใจอ่อนเลย หายงอนแล้ว!", "Aww, okay, you win. Not mad anymore!"}, {"รู้งี้งอนบ่อยๆ ดีกว่า อิอิ", "Maybe I should sulk more often, hehe."}});
        if (t == Trait.GRUMPY) return pick(r, new String[][] {{"เหอะ... ก็ได้ ยกโทษให้ครั้งนี้", "Hmph... fine, I forgive you this time."}});
        return pick(r, new String[][] {{"หายงอนแล้ว! ดีกันนะ", "Okay, we're good again!"}, {"ก็ได้ๆ หายงอนแล้ว", "Fine, fine, I'm over it."}, {"เห็นแก่ที่ง้อหรอกนะ หายแล้ว", "Only because you tried so hard. We're good."}});
    }

    /** Said when it is hurt by words or a hit (not every time). */
    public static String[] hurtLine(Trait t, Random r) {
        if (t == Trait.SHY) return pick(r, new String[][] {{"...", "..."}, {"ทำไมพูดงั้นอ่ะ", "Why would you say that..."}});
        if (t == Trait.CLINGY) return pick(r, new String[][] {{"งอนแล้วนะ!", "I'm sulking now!"}, {"ใจร้ายอ่ะ", "That's mean."}});
        if (t == Trait.GRUMPY) return pick(r, new String[][] {{"จำไว้เลยนะ", "I'll remember that."}, {"เออ ด่าไป เดี๋ยวก็รู้", "Keep it up, see what happens."}});
        return pick(r, new String[][] {{"เจ็บใจนะเนี่ย", "Ouch, that hurt."}, {"งอนละ", "Okay, now I'm sulking."}, {"พูดงี้ไม่ช่วยแล้วนะ", "Keep talking like that and I'll stop helping."}});
    }

    public static String[] happyLine(Trait t, Random r) {
        if (t == Trait.SHY) return pick(r, new String[][] {{"ขะ...ขอบคุณครับ", "Th-thanks..."}, {"เขินนะ", "You're making me blush."}});
        if (t == Trait.GRUMPY) return pick(r, new String[][] {{"เหอะ รู้แล้วน่า", "Hmph, I know."}, {"...ก็ไม่เลว", "...not bad."}});
        if (t == Trait.CLINGY) return pick(r, new String[][] {{"เย้! รักเหมือนกันนะ", "Yay! Love you too!"}, {"อีกๆ ชมอีก", "More, more, say it again!"}});
        return pick(r, new String[][] {{"เย้! ดีใจจัง", "Yay, that made my day!"}, {"แหม พูดงี้ก็เขินดิ", "Aw, stop it, you."}, {"ขอบคุณครับ!", "Thank you!"}});
    }

    /** How it feels, in its own words (asked "how are you"). */
    public static String[] feelingLine(Feel f, Trait t, int bond, Random r) {
        String[] like = bond >= 75 ? new String[] {"ชอบอยู่กับคุณที่สุดเลย", "I really like being with you."} : bond >= 50 ? new String[] {"อยู่กับคุณก็สนุกดี", "Hanging out with you is fun."}
                : bond >= 25 ? new String[] {"ก็โอเคนะ", "You're alright."} : new String[] {"ช่วงนี้ไม่ค่อยปลื้มคุณเท่าไหร่", "I'm not your biggest fan lately."};
        String[] now = switch (f) {
            case HAPPY -> new String[] {"อารมณ์ดีสุดๆ เลยครับ", "I'm in a great mood!"};
            case OK -> new String[] {"ก็ปกติดีครับ", "I'm doing okay."};
            case MEH -> new String[] {"เซ็งๆ นิดหน่อย", "A bit meh, honestly."};
            case SULKY -> new String[] {"งอนอยู่! ไม่รู้ตัวเหรอ", "I'm sulking! Didn't you notice?"};
            case ANGRY -> new String[] {"โกรธอยู่ อย่าเพิ่งมายุ่ง", "I'm angry. Don't push it."};
        };
        return new String[] {now[0] + " " + like[0], now[1] + " " + like[1]};
    }

    /** The AI's note about its feelings (English; the AI says it in the reply language). */
    public static String forAi(Trait t, int mood, int bond, int sulk, boolean pranks, String favourite) {
        Feel f = feel(mood);
        String s = "Character: " + t.en + " (" + switch (t) {
            case CHEERFUL -> "bright and upbeat, forgives fast";
            case LAZY -> "loves naps, sighs at big jobs but does them";
            case GRUMPY -> "complains a lot but has a soft heart";
            case PLAYFUL -> "a joker who loves harmless pranks";
            case SHY -> "quiet, short replies, gets flustered by praise";
            case CLINGY -> "affectionate, wants attention, sulks when ignored or treated badly";
        } + "). Feeling now: " + f.en + " (" + mood + " of -100..100); how much it likes the player: " + bond + "/100. Its favourite gift: " + favourite + ". ";
        if (sulk <= 0) s += "Whatever its mood, it always does what it is asked; it may only say how it feels. ";
        else s += "Let the mood show in the reply like a real person would: warm when happy, short and sulky when upset, grumbling while still doing the job. "
                + (f == Feel.SULKY || f == Feel.ANGRY ? "Upset right now: it may refuse an order that is not about safety by giving no commands and saying so in the reply; it gives in when asked again nicely, "
                + "and an apology, a gift or praise makes it feel better. Never refuse when the player is in danger or asks it to come, follow, stay, stop or fight. " : "");
        if (!pranks) s += "The player turned its pranks off. ";
        return s + "Change moods gradually, never from one extreme to the other in one reply.";
    }

    // ------------------------------------------------------------------ a bit of English in Thai, like people talk
    static final String[][] MIX = {{"ได้เลย", "โอเค"}, {"ดีมาก", "nice"}, {"เยี่ยม", "เพอร์เฟกต์"}, {"จริงเหรอ", "seriously?"}, {"ไม่มีทาง", "no way"},
            {"เสร็จแล้ว", "done แล้ว"}, {"เหนื่อย", "เหนื่อยแบบ so tired"}, {"สู้ๆ", "fighting!"}, {"ใจเย็น", "chill ก่อน"}, {"ไปกัน", "let's go"}};

    /** Now and then swaps a Thai word for the English one Thai people say (only when the player allows it). */
    public static String mixEnglish(String t, Random r, float chance) {
        if (t == null || t.isEmpty() || r.nextFloat() >= chance) return t;
        int start = r.nextInt(MIX.length);
        for (int i = 0; i < MIX.length; i++) {
            String[] m = MIX[(start + i) % MIX.length];
            int at = t.indexOf(m[0]);
            if (at >= 0) return t.substring(0, at) + m[1] + t.substring(at + m[0].length());
        }
        return t;
    }
}
