package com.fellvein;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;

public final class Events {
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onBreak(BlockEvent.BreakEvent e) {
        if (VeinMiner.BUSY.get()) return; // a block our vein miner breaks itself
        if (!(e.getLevel() instanceof ServerLevel level) || !(e.getPlayer() instanceof ServerPlayer p)) return;
        if (p instanceof FakePlayer && !SmokeTest.isTestPlayer(p)) return; // machines from other mods
        if (p.isCreative() || p.isSpectator()) return;
        try {
            if (TreeFeller.tryFell(level, p, e.getPos(), e.getState())) return;
            VeinMiner.tryStart(level, p, e.getPos(), e.getState());
        } catch (RuntimeException ex) {
            FellVein.LOG.error("Fell & Vein: could not handle a broken block at {}", e.getPos(), ex);
        }
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent e) {
        if (e.phase == TickEvent.Phase.END) VeinMiner.tick();
    }

    @SubscribeEvent
    public static void onStopping(ServerStoppingEvent e) {
        VeinMiner.clear();
    }

    private Events() {}
}
