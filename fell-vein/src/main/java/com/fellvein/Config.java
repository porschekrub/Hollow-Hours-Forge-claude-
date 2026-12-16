package com.fellvein;

import net.minecraft.world.entity.player.Player;
import net.minecraftforge.common.ForgeConfigSpec;

import java.util.List;

public final class Config {
    public enum Mode { ALWAYS, UNLESS_SNEAKING, ONLY_SNEAKING }

    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue TREES, TREE_ANIMATION, TREE_NEED_LEAVES, TREE_TAKE_LEAVES, TREE_PROTECT_TOOL;
    public static final ForgeConfigSpec.EnumValue<Mode> TREE_MODE, VEIN_MODE;
    public static final ForgeConfigSpec.IntValue TREE_MAX_LOGS, VEIN_MAX_BLOCKS, VEIN_BLOCKS_PER_TICK;
    public static final ForgeConfigSpec.BooleanValue VEINS, VEIN_PROTECT_TOOL, VEIN_DROPS_TOGETHER;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> VEIN_EXTRA_BLOCKS;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("Tree felling: break a log with an axe and the whole tree falls over.").push("trees");
        TREES = b.comment("Turn tree felling on or off").define("enabled", true);
        TREE_MODE = b.comment("When it works: ALWAYS, UNLESS_SNEAKING (hold sneak to cut one log), ONLY_SNEAKING")
                .defineEnum("mode", Mode.UNLESS_SNEAKING);
        TREE_ANIMATION = b.comment("Show the tree tipping over and crashing down (false = it just drops)").define("animation", true);
        TREE_MAX_LOGS = b.comment("Most logs felled at once").defineInRange("maxLogs", 256, 2, 2048);
        TREE_NEED_LEAVES = b.comment("Only fell real trees (logs with natural leaves), so log houses are safe").define("needLeaves", true);
        TREE_TAKE_LEAVES = b.comment("The leaves fall with the tree and drop saplings, sticks and apples").define("takeLeaves", true);
        TREE_PROTECT_TOOL = b.comment("Don't fell when the axe would break doing it").define("protectTool", true);
        b.pop();

        b.comment("Vein mining: mine one ore with a pickaxe and the whole connected vein comes out.").push("veins");
        VEINS = b.comment("Turn vein mining on or off").define("enabled", true);
        VEIN_MODE = b.comment("When it works: ALWAYS, UNLESS_SNEAKING (hold sneak to mine one block), ONLY_SNEAKING")
                .defineEnum("mode", Mode.UNLESS_SNEAKING);
        // a new key, so the old "maxBlocks = 64" in existing config files no longer caps the vein
        VEIN_MAX_BLOCKS = b.comment("Most blocks mined at once (0 = no limit, the whole connected vein)").defineInRange("limit", 0, 0, 1_000_000);
        VEIN_BLOCKS_PER_TICK = b.comment("How fast the vein breaks (blocks per tick, 20 ticks = 1 second)").defineInRange("blocksPerTick", 3, 1, 64);
        VEIN_DROPS_TOGETHER = b.comment("Bring all the drops and experience to the block you mined").define("dropsTogether", true);
        VEIN_PROTECT_TOOL = b.comment("Stop before the pickaxe breaks").define("protectTool", true);
        VEIN_EXTRA_BLOCKS = b.comment("Extra blocks that count as a vein (ids like \"minecraft:glowstone\"). Ores are found automatically.")
                .defineListAllowEmpty("extraBlocks", List.of("minecraft:glowstone", "minecraft:amethyst_cluster"), o -> o instanceof String);
        b.pop();
        SPEC = b.build();
    }

    static boolean active(Mode mode, Player p) {
        return switch (mode) {
            case ALWAYS -> true;
            case UNLESS_SNEAKING -> !p.isShiftKeyDown();
            case ONLY_SNEAKING -> p.isShiftKeyDown();
        };
    }

    private Config() {}
}
