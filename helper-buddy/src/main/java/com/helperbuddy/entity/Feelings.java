package com.helperbuddy.entity;

import com.helperbuddy.talk.MoodCore;
import net.minecraft.nbt.CompoundTag;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Random;

/** What a helper feels, saved with it: its character, its mood, how much it likes its owner, and the player's settings for it. */
public final class Feelings {
    /** gifts it might love most (one is picked when it is born) */
    public static final String[] FAVOURITES = {"minecraft:cake", "minecraft:cookie", "minecraft:sweet_berries", "minecraft:poppy", "minecraft:dandelion", "minecraft:sunflower",
            "minecraft:diamond", "minecraft:emerald", "minecraft:gold_ingot", "minecraft:amethyst_shard", "minecraft:honey_bottle", "minecraft:pumpkin_pie", "minecraft:apple",
            "minecraft:glow_berries", "minecraft:music_disc_cat"};

    public MoodCore.Trait trait;
    /** -100 (furious) .. 100 (over the moon) */
    public int mood;
    /** 0 .. 100: how much it likes its owner (moves slowly) */
    public int bond = 50;
    /** how easily it sulks, 0 (never) .. 3 */
    public int sulk = 2;
    public boolean pranks = true;
    public String favourite = FAVOURITES[0];
    /** the player chose its character (else it was born with a random one) */
    public boolean chosen;
    /** game times of its recent refusals */
    public final Deque<Long> refusals = new ArrayDeque<>();
    /** the last order it turned down, and when (asking again = insisting) */
    public String refusedText = "";
    public long refusedAt = -1;

    public Feelings() {}

    public void born(Random r) {
        if (trait != null) return;
        trait = MoodCore.Trait.random(r);
        mood = trait.base;
        favourite = FAVOURITES[r.nextInt(FAVOURITES.length)];
        // the game's own tests need helpers that do as they're told (the mood tests switch it on themselves)
        if (Boolean.getBoolean("helperbuddy.smoketest") || Boolean.getBoolean("helperbuddy.clientsmoke")) {
            sulk = 0;
            pranks = false;
        }
    }

    public MoodCore.Trait trait() {
        return trait == null ? MoodCore.Trait.CHEERFUL : trait;
    }

    public MoodCore.Feel feel() {
        return MoodCore.feel(mood);
    }

    public void add(int moodDelta, int bondDelta) {
        mood = MoodCore.clamp(mood + moodDelta, -100, 100);
        bond = MoodCore.clamp(bond + bondDelta, 0, 100);
    }

    public int refusedSince(long since) {
        while (!refusals.isEmpty() && refusals.peekFirst() < since) refusals.pollFirst();
        return refusals.size();
    }

    public CompoundTag save() {
        CompoundTag t = new CompoundTag();
        t.putString("trait", trait().id());
        t.putInt("mood", mood);
        t.putInt("bond", bond);
        t.putInt("sulk", sulk);
        t.putBoolean("pranks", pranks);
        t.putString("fav", favourite);
        t.putBoolean("chosen", chosen);
        return t;
    }

    public void load(CompoundTag t) {
        if (!t.contains("trait")) return;
        trait = MoodCore.Trait.of(t.getString("trait"));
        mood = MoodCore.clamp(t.getInt("mood"), -100, 100);
        bond = MoodCore.clamp(t.getInt("bond"), 0, 100);
        sulk = MoodCore.clamp(t.getInt("sulk"), 0, 3);
        pranks = t.getBoolean("pranks");
        if (!t.getString("fav").isEmpty()) favourite = t.getString("fav");
        chosen = t.getBoolean("chosen");
    }
}
