package com.helperbuddy.brain;

import com.helperbuddy.config.HBConfig;
import com.helperbuddy.gen.Gen;
import net.minecraft.server.level.ServerPlayer;

import javax.annotation.Nullable;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * The wait between two houses a player orders: houseCooldown.minutes after each one, busyMinutes when they built
 * busyHouses within busyWindowMinutes. Machines (doors, farms, smelters...) and the nether portal don't count.
 */
public final class HouseCooldown {
    private HouseCooldown() {}

    static final Set<String> FREE = Set.of("autodoor", "smelter", "lamp", "canefarm", "supersmelter", "music", "fruitfarm", "cobblegen", "flyingmachine", "sorter", "ironfarm", "mobfarm", "cropfarm", "chickencooker", "tradinghall", "honeyfarm", "bamboofarm", "cactusfarm", "portal", "statue", "elevator");
    static final Map<UUID, Deque<Long>> BUILT = new HashMap<>();
    static final Map<UUID, Long> NEXT = new HashMap<>();

    public static boolean counts(@Nullable Gen.Opts o) {
        return o != null && !FREE.contains(o.type == null ? "standard" : o.type);
    }

    /** Milliseconds left before this player may order the next house (0: now). */
    public static synchronized long left(ServerPlayer p) {
        Long n = NEXT.get(p.getUUID());
        return n == null ? 0 : Math.max(0, n - System.currentTimeMillis());
    }

    /** A house was started: the wait begins. Returns its length in minutes (0: no waiting). */
    public static synchronized int used(ServerPlayer p) {
        long now = System.currentTimeMillis();
        Deque<Long> d = BUILT.computeIfAbsent(p.getUUID(), k -> new ArrayDeque<>());
        d.addLast(now);
        long window = HBConfig.BUSY_WINDOW.get() * 60_000L;
        while (!d.isEmpty() && now - d.peekFirst() > window) d.removeFirst();
        int min = d.size() >= HBConfig.BUSY_HOUSES.get() ? Math.max(HBConfig.BUSY_COOLDOWN.get(), HBConfig.HOUSE_COOLDOWN.get()) : HBConfig.HOUSE_COOLDOWN.get();
        if (min <= 0) NEXT.remove(p.getUUID());
        else NEXT.put(p.getUUID(), now + min * 60_000L);
        return min;
    }

    /** True when this player built a lot lately (the longer wait applies). */
    public static synchronized boolean busy(ServerPlayer p) {
        Deque<Long> d = BUILT.get(p.getUUID());
        return d != null && d.size() >= HBConfig.BUSY_HOUSES.get() && HBConfig.BUSY_COOLDOWN.get() > HBConfig.HOUSE_COOLDOWN.get();
    }

    public static synchronized void reset() {
        NEXT.clear();
        BUILT.clear();
    }

    /** "4:05" */
    public static String clock(long ms) {
        long s = (ms + 999) / 1000;
        return s / 60 + ":" + (s % 60 < 10 ? "0" : "") + s % 60;
    }

    /** What the helper says when the player has to wait: {thai, english}, or null when they don't. */
    @Nullable
    public static String[] waitText(ServerPlayer p, @Nullable Gen.Opts o) {
        if (!counts(o)) return null;
        long ms = left(p);
        if (ms <= 0) return null;
        String c = clock(ms);
        return new String[] {"ขอพักแป๊บนะ สร้างบ้านหลังต่อไปได้อีกใน §e" + c + "§r นาที" + (busy(p) ? " (สร้างถี่เลยคูลดาวน์เลยยาวขึ้น)" : ""),
                "Give me a short break: the next house in §e" + c + "§r" + (busy(p) ? " (lots of houses lately, so the wait is longer)" : "")};
    }
}
