package com.helperbuddy.brain;

import com.helperbuddy.HelperBuddy;
import com.helperbuddy.config.HBConfig;
import com.helperbuddy.entity.Feelings;
import com.helperbuddy.entity.HelperEntity;
import com.helperbuddy.entity.Mode;
import com.helperbuddy.talk.MoodCore;
import com.helperbuddy.talk.Say;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CakeBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.Set;

/**
 * Its moods in the world: it drifts back to its usual self over time, grumbles while it works in a bad mood, is
 * cheered up by gifts, and when it is in a good mood and has nothing to do it plays tricks on its owner: hides and
 * jumps out, sneaks up looking spooky, nibbles a cake that is lying around, pinches a snack from the owner and gives
 * it back (or not), begs for its favourite thing, puts on another outfit. Nothing it does breaks a build: the only
 * blocks it touches are cake slices.
 */
public final class Pranks {
    final Brain b;
    final HelperEntity h;

    enum Kind { NONE, HIDE, SPOOK, CAKE, SNACK }

    Kind doing = Kind.NONE;
    long until, step;
    @Nullable
    BlockPos spot;
    @Nullable
    ItemStack pinched;
    long giveBackAt;
    /** the last time the owner talked to it */
    long lastTalk;
    long scaryUntil = -1;
    int hits;

    Pranks(Brain b) {
        this.b = b;
        this.h = b.h;
    }

    Feelings f() {
        return h.feelings();
    }

    public boolean busy() {
        return doing != Kind.NONE;
    }

    /** It is holding a snack it pinched from its owner. */
    public boolean holdingSnack() {
        return pinched != null;
    }

    /** Gives the pinched snack back (or eats it) now instead of in a minute (for the tests). */
    public void giveBackNow() {
        if (pinched != null) giveBack();
    }

    // ------------------------------------------------------------------ words, gifts, hits
    /** Something the owner said to it: kind words cheer it up, insults hurt. @return true when it answered */
    public boolean hear(ServerPlayer p, MoodCore.Heard heard, boolean speak) {
        lastTalk = h.level().getGameTime();
        if (!heard.any()) return false;
        Feelings f = f();
        MoodCore.Feel before = f.feel();
        f.add(MoodCore.moodDelta(heard, f.trait(), f.mood), MoodCore.bondDelta(heard));
        MoodCore.Feel after = f.feel();
        if (!speak || !h.settings.get("chatty")) return false;
        boolean wasDown = before == MoodCore.Feel.SULKY || before == MoodCore.Feel.ANGRY;
        boolean isDown = after == MoodCore.Feel.SULKY || after == MoodCore.Feel.ANGRY;
        if (wasDown && !isDown && (heard.sorry() || heard.praise() || heard.pet())) return say(p, MoodCore.madeUpLine(f.trait(), rnd()));
        if (heard.insult() && b.cooldown("hurtLine", 20 * 20)) {
            h.act("sulk");
            return say(p, MoodCore.hurtLine(f.trait(), rnd()));
        }
        if ((heard.praise() || heard.pet()) && !heard.insult() && b.cooldown("happyLine", 20 * 30)) {
            h.act(rnd().nextInt(3) == 0 ? "flex" : "cheer");
            return say(p, MoodCore.happyLine(f.trait(), rnd()));
        }
        if (heard.sorry() && !wasDown && b.cooldown("sorryLine", 20 * 20))
            return say(p, new String[] {"ไม่เป็นไรหรอก ไม่ได้โกรธอะไรเลย", "No worries, I'm not mad at all."});
        return false;
    }

    static java.util.Random rnd() {
        return com.helperbuddy.talk.Persona.R;
    }

    boolean say(ServerPlayer p, String[] line) {
        Say.to(p, h, line[0], line[1]);
        return true;
    }

    /** The owner hit it (no damage, it's a poke): a little annoyed each time. */
    public void hitByOwner(boolean mayTalk) {
        Feelings f = f();
        hits++;
        f.add(-Math.round(5 * f.trait().touchy), hits % 3 == 0 ? -1 : 0);
        ServerPlayer o = h.owner();
        if (mayTalk && o != null && f.mood < -25 && b.cooldown("hurtLine", 20 * 20) && h.settings.get("chatty")) say(o, MoodCore.hurtLine(f.trait(), rnd()));
    }

    static final Set<Item> GIFTS = Set.of(Items.CAKE, Items.COOKIE, Items.PUMPKIN_PIE, Items.SWEET_BERRIES, Items.GLOW_BERRIES, Items.HONEY_BOTTLE, Items.GOLDEN_APPLE,
            Items.DIAMOND, Items.EMERALD, Items.GOLD_INGOT, Items.AMETHYST_SHARD, Items.APPLE);

    public static boolean giftable(ItemStack s) {
        if (s.isEmpty()) return false;
        boolean flower = s.is(ItemTags.SMALL_FLOWERS) || s.is(Items.SUNFLOWER) || s.is(Items.PEONY) || s.is(Items.ROSE_BUSH) || s.is(Items.LILAC);
        return flower || GIFTS.contains(s.getItem()) || s.is(ItemTags.MUSIC_DISCS);
    }

    /** Right-clicked with something nice in hand: it's a gift (one goes into its bag). @return true when taken */
    public boolean gift(ServerPlayer p, ItemStack held) {
        if (!giftable(held)) return false;
        Feelings f = f();
        String id = BuiltInRegistries.ITEM.getKey(held.getItem()).toString();
        boolean fav = id.equals(f.favourite);
        boolean wasDown = f.mood < -25;
        ItemStack one = held.copy();
        one.setCount(1);
        ItemStack left = h.bag.addItem(one);
        if (!left.isEmpty()) {
            Say.to(p, h, "อยากรับนะ แต่กระเป๋าเต็มแล้วอ่ะ", "I'd love it, but my bag is full");
            return true;
        }
        if (!p.getAbilities().instabuild) held.shrink(1);
        f.add(fav ? 40 : 20, fav ? 4 : 2);
        h.act("gift");
        if (h.level() instanceof ServerLevel sl) sl.sendParticles(ParticleTypes.HEART, h.getX(), h.getY() + 1.4, h.getZ(), fav ? 6 : 3, 0.3, 0.2, 0.3, 0);
        String name = one.getHoverName().getString();
        if (wasDown && f.mood >= -25) say(p, MoodCore.madeUpLine(f.trait(), rnd()));
        else if (fav) Say.to(p, h, "ห๊ะ! " + name + " ของโปรดผมเลย! รักที่สุด", "No way, " + name + "! That's my favourite! You're the best");
        else Say.to(p, h, "ให้ผมเหรอ? ขอบคุณครับ! " + name + " สวยดี", "For me? Thanks! I like this " + name);
        return true;
    }

    /** An order: it might grumble or (in a bad mood) not do it. @return false when it won't */
    public boolean order(ServerPlayer p, String intent, String text, MoodCore.Heard heard) {
        cancel(false);
        lastTalk = h.level().getGameTime();
        Feelings f = f();
        long now = h.level().getGameTime();
        boolean insisted = heard.sorry() || f.refusedAt >= 0 && now - f.refusedAt < 20 * 120 && (sameOrder(text, f.refusedText) || f.refusedText.isEmpty());
        int recent = f.refusedSince(now - 20 * 60 * 10);
        MoodCore.Answer a = MoodCore.decide(intent, f.mood, f.trait(), f.sulk, insisted, heard.please(), recent, rnd());
        if (a == MoodCore.Answer.REFUSE) {
            f.refusals.addLast(now);
            f.refusedText = text;
            f.refusedAt = now;
            h.act("refuse");
            say(p, MoodCore.refuseLine(f.trait(), f.mood, rnd()));
            if (recent == 0 || rnd().nextInt(3) == 0) {
                String[] hint = MoodCore.makeUpHint(rnd());
                p.sendSystemMessage(net.minecraft.network.chat.Component.literal("§7" + Say.t(p, hint[0], hint[1])));
            }
            return false;
        }
        f.refusedAt = -1;
        f.refusedText = "";
        if (a == MoodCore.Answer.GRUMBLE) h.act("grumble");
        else if (rnd().nextInt(3) == 0) h.act("yes");
        if (a == MoodCore.Answer.GRUMBLE && h.settings.get("chatty")) say(p, MoodCore.grumbleLine(f.trait(), rnd()));
        // asking nicely while it sulks softens it a bit
        if ((insisted || heard.please()) && f.mood < 0) f.add(6, 0);
        return true;
    }

    static boolean sameOrder(String a, String b) {
        String x = a.replaceAll("[\\s!.,?]|นะ|ครับ|ค่ะ|หน่อย|ที|please|pls", "").toLowerCase(), y = b.replaceAll("[\\s!.,?]|นะ|ครับ|ค่ะ|หน่อย|ที|please|pls", "").toLowerCase();
        return !x.isEmpty() && (x.equals(y) || x.contains(y) || y.contains(x));
    }

    // ------------------------------------------------------------------ each tick
    /** @return true while a trick needs its body (the rest of the brain waits) */
    boolean tick() {
        long now = h.level().getGameTime();
        if (scaryUntil >= 0 && now >= scaryUntil) {
            h.setScary(false);
            scaryUntil = -1;
        }
        if (pinched != null && now >= giveBackAt) giveBack();
        if (b.t % 1200 == 11) minute(now);
        if (doing != Kind.NONE) {
            ServerPlayer o = h.owner();
            if (o == null || o.level() != h.level() || h.isKO() || b.combat().fighting() || h.mode() != Mode.FOLLOW && h.mode() != Mode.STAY) {
                cancel(true);
                return false;
            }
            switch (doing) {
                case HIDE -> tickHide(o, now);
                case SPOOK -> tickSpook(o, now);
                case CAKE -> tickCake(o, now);
                default -> doing = Kind.NONE;
            }
            return doing != Kind.NONE;
        }
        return false;
    }

    void minute(long now) {
        Feelings f = f();
        f.mood = MoodCore.drift(f.mood, f.trait(), f.bond);
        ServerPlayer o = h.owner();
        if (o == null) return;
        boolean near = o.level() == h.level() && o.distanceTo(h) < 24;
        // a clingy helper that nobody talks to gets lonely; any helper slowly warms to an owner who keeps it around
        if (near && lastTalk > 0 && now - lastTalk > 20 * 60 * 20) {
            if (f.trait() == MoodCore.Trait.CLINGY) {
                f.add(-3, 0);
                if (h.settings.get("chatty") && b.cooldown("lonely", 20 * 60 * 15))
                    say(o, rnd().nextBoolean() ? new String[] {"เหงาอ่ะ คุยกับผมหน่อยสิ", "I'm lonely... talk to me?"} : new String[] {"ไม่สนใจผมเลยนะ งอนแล้ว", "You're ignoring me. Hmph."});
            }
        } else if (near && b.t % 6000 == 11) f.add(0, 1);
        // grumbling while it works in a bad mood
        boolean working = h.mode() != Mode.FOLLOW && h.mode() != Mode.STAY && h.mode() != Mode.GUARD;
        if (working && f.mood < -10 && f.sulk > 0 && near && h.settings.get("chatty") && rnd().nextInt(3) == 0 && b.cooldown("workGrumble", 20 * 60 * 4))
            say(o, MoodCore.workGrumble(f.trait(), rnd()));
        if (working && f.trait() == MoodCore.Trait.LAZY) f.add(-1, 0);
        // a trick, now and then
        maybePrank(o, now, near);
    }

    boolean canPrank(ServerPlayer o, boolean near) {
        Feelings f = f();
        return f.pranks && HBConfig.TROLLING.get() && near && f.mood >= -10 && !h.isKO() && !h.isPassenger() && !b.combat().fighting() && !b.antics.hiding()
                && (h.mode() == Mode.FOLLOW || h.mode() == Mode.STAY) && !b.plan.active() && o.getHealth() > 10;
    }

    void maybePrank(ServerPlayer o, long now, boolean near) {
        if (!canPrank(o, near)) return;
        float chance = (float) (HBConfig.TROLL_CHANCE.get() * f().trait().pranky * (f().mood > 40 ? 1.4 : 1));
        if (rnd().nextFloat() >= chance || !b.cooldown("prank", 20 * 60 * 6)) return;
        startPrank(o, rnd().nextInt(6));
    }

    /** Starts a trick (0 hide, 1 spook, 2 cake, 3 snack, 4 beg, 5 outfit). @return true if it could */
    public boolean startPrank(ServerPlayer o, int which) {
        return switch (which) {
            case 0 -> startHide(o);
            case 1 -> startSpook(o);
            case 2 -> startCake(o) || startSnack(o);
            case 3 -> startSnack(o);
            case 4 -> beg(o);
            default -> newOutfit(o);
        };
    }

    public void cancel(boolean quietly) {
        if (doing == Kind.NONE) return;
        doing = Kind.NONE;
        spot = null;
        h.setShiftKeyDown(false);
        b.mover().stop();
    }

    // ------------------------------------------------------------------ hide and jump out
    boolean startHide(ServerPlayer o) {
        if (!(h.level() instanceof ServerLevel sl)) return false;
        // somewhere behind the owner, out of the way
        Vec3 back = o.getLookAngle().multiply(-1, 0, -1).normalize();
        for (int d = 10; d >= 5; d--) {
            double side = rnd().nextBoolean() ? 3 : -3;
            BlockPos land = Mover.landNear(sl, (int) Math.floor(o.getX() + back.x * d + back.z * side), (int) Math.floor(o.getZ() + back.z * d - back.x * side), o.blockPosition().getY());
            if (land != null && Math.abs(land.getY() - o.getY()) < 4) {
                spot = land;
                doing = Kind.HIDE;
                step = 0;
                until = h.level().getGameTime() + 20 * 90;
                h.setStatus(Say.t(o, "แอบอยู่ อย่าบอกใครนะ", "hiding, shh"));
                return true;
            }
        }
        return false;
    }

    void tickHide(ServerPlayer o, long now) {
        if (step == 0) {
            if (b.mover().moveTo(Vec3.atBottomCenterOf(spot), 1.0, 1.0) == Mover.Res.MOVING && now < until - 20 * 60) return;
            step = 1;
            h.setShiftKeyDown(true);
            b.mover().stop();
        }
        if (o.distanceTo(h) < 3.5) {
            jumpScare(o, true);
            doing = Kind.NONE;
            return;
        }
        if (now >= until) {
            h.setShiftKeyDown(false);
            h.act("sulk");
            say(o, new String[] {"ไม่มาหาผมเลยอ่ะ แอบตั้งนาน เบื่อละ", "You never came looking for me. Boring!"});
            doing = Kind.NONE;
        }
    }

    // ------------------------------------------------------------------ sneaking up looking spooky
    boolean startSpook(ServerPlayer o) {
        doing = Kind.SPOOK;
        step = 0;
        until = h.level().getGameTime() + 20 * 40;
        return true;
    }

    void tickSpook(ServerPlayer o, long now) {
        Vec3 behind = o.position().add(o.getLookAngle().multiply(-1.6, 0, -1.6));
        if (step == 0) {
            h.setShiftKeyDown(true);
            if (b.mover().moveTo(behind, 0.7, 1.2) == Mover.Res.MOVING && now < until && h.distanceTo(o) > 2.2) return;
            step = 1;
        }
        jumpScare(o, false);
        doing = Kind.NONE;
    }

    void jumpScare(ServerPlayer o, boolean popOut) {
        h.setShiftKeyDown(false);
        h.setScary(true);
        scaryUntil = h.level().getGameTime() + 20 * 3;
        if (h.onGround()) h.setDeltaMovement(h.getDeltaMovement().add(0, 0.42, 0));
        b.mover().look(o.getEyePosition());
        h.act("boo");
        h.level().playSound(null, h.blockPosition(), SoundEvents.ZOMBIE_AMBIENT, SoundSource.NEUTRAL, 1.2f, 0.6f);
        h.level().playSound(null, h.blockPosition(), SoundEvents.ENDERMAN_STARE, SoundSource.NEUTRAL, 0.6f, 1.4f);
        if (h.level() instanceof ServerLevel sl) sl.sendParticles(ParticleTypes.SQUID_INK, h.getX(), h.getY() + 1, h.getZ(), 12, 0.3, 0.4, 0.3, 0.02);
        say(o, popOut ? rnd().nextBoolean() ? new String[] {"แฮ่!!! ตกใจมั้ย 555", "BOO!!! Got you, haha"} : new String[] {"เจอแล้วเหรอ? แฮ่!!!", "Found me? RAAAH!"}
                : rnd().nextBoolean() ? new String[] {"บู้!!! 555 หน้าเหวอเลย", "BOO! Haha, your face!"} : new String[] {"ข้างหลังนะ!!! ล้อเล่น 555", "BEHIND YOU! Just kidding, haha"});
        f().add(5, 0);
        Prank.last = "scare";
    }

    // ------------------------------------------------------------------ the cake
    boolean startCake(ServerPlayer o) {
        BlockPos c = findCake();
        if (c == null) return false;
        spot = c;
        doing = Kind.CAKE;
        step = 0;
        until = h.level().getGameTime() + 20 * 45;
        return true;
    }

    @Nullable
    BlockPos findCake() {
        BlockPos at = h.blockPosition();
        BlockPos best = null;
        double bd = 1e9;
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-14, -3, -14), at.offset(14, 3, 14))) {
            BlockState s = h.level().getBlockState(p);
            if (s.getBlock() instanceof CakeBlock && s.is(Blocks.CAKE)) {
                double d = p.distSqr(at);
                if (d < bd) {
                    bd = d;
                    best = p.immutable();
                }
            }
        }
        return best;
    }

    void tickCake(ServerPlayer o, long now) {
        BlockState s = h.level().getBlockState(spot);
        if (!s.is(Blocks.CAKE)) {
            doing = Kind.NONE;
            return;
        }
        if (b.mover().moveTo(Vec3.atBottomCenterOf(spot), 1.0, 1.6) == Mover.Res.MOVING && now < until) return;
        if (h.position().distanceTo(Vec3.atCenterOf(spot)) > 3) {
            doing = Kind.NONE;
            return;
        }
        // as many slices as it feels like: more when it's in a mood (comfort food) or just greedy
        int want = 1 + rnd().nextInt(f().mood < 10 || f().trait() == MoodCore.Trait.LAZY ? 4 : 2);
        int ate = eatCake(spot, want);
        b.mover().look(spot);
        h.heal(ate);
        f().add(4 * ate, 0);
        Prank.last = "cake " + ate;
        h.act(ate >= 3 ? "laugh" : "eat");
        if (h.settings.get("chatty")) say(o, ate >= 3 ? new String[] {"(ปากเลอะครีม) ...เค้กอะไร? ไม่เห็นมีเลย", "(cream all over its face) ...what cake? Never saw one."}
                : new String[] {"ขอชิมเค้กนิดนึงนะ อร่อยมาก อิอิ", "Just a tiny bite of cake, hehe. So good."});
        doing = Kind.NONE;
    }

    /** Eats up to n slices; the last slice takes the cake away. @return slices eaten */
    int eatCake(BlockPos p, int n) {
        int ate = 0;
        for (int i = 0; i < n; i++) {
            BlockState s = h.level().getBlockState(p);
            if (!s.is(Blocks.CAKE)) break;
            int bites = s.getValue(CakeBlock.BITES);
            if (bites < 6) h.level().setBlock(p, s.setValue(CakeBlock.BITES, bites + 1), 3);
            else h.level().removeBlock(p, false);
            h.level().playSound(null, p, SoundEvents.GENERIC_EAT, SoundSource.NEUTRAL, 0.8f, 1f);
            ate++;
        }
        return ate;
    }

    // ------------------------------------------------------------------ a snack from the owner's pocket
    boolean startSnack(ServerPlayer o) {
        if (pinched != null || o.distanceTo(h) > 6) return false;
        var inv = o.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (s.isEmpty() || Care.foodValue(s) <= 0 || Care.PRECIOUS.contains(s.getItem()) || i == inv.selected) continue;
            pinched = s.split(1);
            giveBackAt = h.level().getGameTime() + 20 * (40 + rnd().nextInt(40));
            o.level().playSound(null, o.blockPosition(), SoundEvents.ITEM_PICKUP, SoundSource.PLAYERS, 0.5f, 1.6f);
            Prank.last = "snack";
            if (h.settings.get("chatty")) say(o, new String[] {"(แอบหยิบ " + pinched.getHoverName().getString() + " ไปชิ้นนึง) ...ไม่ได้ทำอะไรนะ", "(quietly pockets your " + pinched.getHoverName().getString() + ") ...what? Nothing."});
            return true;
        }
        return false;
    }

    void giveBack() {
        ItemStack s = pinched;
        pinched = null;
        ServerPlayer o = h.owner();
        if (s == null) return;
        // a greedy or sulky helper eats it; most give it back
        boolean eat = f().mood < 0 || f().trait() == MoodCore.Trait.LAZY && rnd().nextBoolean() || rnd().nextInt(4) == 0;
        if (o == null || eat) {
            h.level().playSound(null, h.blockPosition(), SoundEvents.GENERIC_EAT, SoundSource.NEUTRAL, 0.8f, 1f);
            h.heal(2);
            if (o != null && h.settings.get("chatty")) say(o, new String[] {"กิน " + s.getHoverName().getString() + " ที่หยิบมาไปแล้ว อร่อยดี ขอบใจนะ 555", "Ate the " + s.getHoverName().getString() + " I pinched. Tasty, thanks, haha"});
            return;
        }
        if (!o.getInventory().add(s)) o.drop(s, false);
        if (h.settings.get("chatty")) say(o, new String[] {"เอ้า คืนให้ " + s.getHoverName().getString() + " แอบหยิบไปเมื่อกี้ ล้อเล่นน่า", "Here, your " + s.getHoverName().getString() + ". I took it earlier, just messing with you"});
    }

    // ------------------------------------------------------------------ begging, new clothes
    boolean beg(ServerPlayer o) {
        Item fav = BuiltInRegistries.ITEM.get(HelperBuddy.rl(f().favourite));
        String name = new ItemStack(fav).getHoverName().getString();
        Prank.last = "beg";
        h.act("beg");
        if (!h.settings.get("chatty")) return true;
        return say(o, rnd().nextBoolean() ? new String[] {"ขอ " + name + " หน่อยได้ไหม นะๆๆ (ถือไว้แล้วคลิกขวาที่ผมเลย)", "Can I have a " + name + "? Pleeease? (hold it and right-click me)"}
                : new String[] {"อยากได้ " + name + " จัง... ใครใจดีให้หน่อย", "I really want a " + name + "... anyone kind enough?"});
    }

    boolean newOutfit(ServerPlayer o) {
        int was = h.skin();
        int now = Math.floorMod(was + 1 + rnd().nextInt(HelperEntity.SKINS - 1), HelperEntity.SKINS);
        h.setSkin(now);
        Prank.last = "outfit";
        h.act("spin");
        if (h.level() instanceof ServerLevel sl) sl.sendParticles(ParticleTypes.POOF, h.getX(), h.getY() + 1, h.getZ(), 10, 0.3, 0.5, 0.3, 0.02);
        if (h.settings.get("chatty")) say(o, new String[] {"เปลี่ยนชุดใหม่เป็น" + h.outfitName(true) + " สวยไหม?", "New look: " + h.outfitName(false) + ". Cute, right?"});
        return true;
    }

    /** What the last trick was (for the tests). */
    public static final class Prank {
        public static String last = "";
    }
}
