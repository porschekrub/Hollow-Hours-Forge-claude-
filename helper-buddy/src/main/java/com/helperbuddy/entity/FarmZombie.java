package com.helperbuddy.entity;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;

/**
 * The zombie that keeps an iron farm's villagers scared. It is an ordinary zombie (same type, so villagers still fear it,
 * and it saves as a plain zombie) except that a Peaceful world does not remove it. A saved farm zombie comes back from
 * disk as a plain zombie, so {@link #swap} turns it into this one again before its first tick (see HBEvents.farmZombie).
 */
public class FarmZombie extends Zombie {
    public FarmZombie(Level level) {
        super(EntityType.ZOMBIE, level);
    }

    @Override
    protected boolean shouldDespawnInPeaceful() {
        return false;
    }

    /** A farm zombie with everything the old one had (position, name, tags, health), ready to add to the level. */
    public static FarmZombie swap(ServerLevel level, Zombie old) {
        FarmZombie z = new FarmZombie(level);
        CompoundTag t = new CompoundTag();
        old.saveWithoutId(t);
        z.load(t);
        z.setPersistenceRequired();
        return z;
    }
}
