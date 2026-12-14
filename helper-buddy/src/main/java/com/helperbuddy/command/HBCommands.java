package com.helperbuddy.command;

import com.helperbuddy.net.Menus;
import com.helperbuddy.Helpers;
import com.helperbuddy.brain.HouseCooldown;
import com.helperbuddy.config.HBConfig;
import com.helperbuddy.entity.HelperEntity;
import com.helperbuddy.item.CommandBookItem;
import com.helperbuddy.net.HBNet;
import com.helperbuddy.talk.Say;
import com.helperbuddy.talk.Talk;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;

/** /helper <anything you would say> (also /hb), /helper list, /helper book. */
public final class HBCommands {
    private HBCommands() {}

    public static void register(CommandDispatcher<CommandSourceStack> d) {
        for (String root : new String[] {"helper", "hb"}) {
            LiteralArgumentBuilder<CommandSourceStack> b = Commands.literal(root)
                    .executes(c -> {
                        Talk.help(c.getSource().getPlayerOrException());
                        return 1;
                    })
                    .then(Commands.literal("list").executes(c -> list(c.getSource().getPlayerOrException())))
                    .then(Commands.literal("book").executes(c -> {
                        ServerPlayer p = c.getSource().getPlayerOrException();
                        CommandBookItem.give(p);
                        Menus.openBook(p);
                        return 1;
                    }))
                    .then(Commands.literal("cooldown")
                            .executes(c -> cooldown(c.getSource(), null, null))
                            .then(Commands.argument("minutes", IntegerArgumentType.integer(0, 1440))
                                    .executes(c -> cooldown(c.getSource(), IntegerArgumentType.getInteger(c, "minutes"), null))
                                    .then(Commands.argument("busyMinutes", IntegerArgumentType.integer(0, 1440))
                                            .executes(c -> cooldown(c.getSource(), IntegerArgumentType.getInteger(c, "minutes"), IntegerArgumentType.getInteger(c, "busyMinutes"))))))
                    .then(Commands.argument("text", StringArgumentType.greedyString()).executes(c -> {
                        Talk.command(c.getSource().getPlayerOrException(), StringArgumentType.getString(c, "text"));
                        return 1;
                    }));
            d.register(b);
        }
    }

    /** /helper cooldown: shows the wait between houses; with numbers (operators, or the owner of a single player world) sets it. */
    static int cooldown(CommandSourceStack src, Integer minutes, Integer busy) {
        ServerPlayer p = src.getPlayer();
        boolean th = p == null || Say.thai(p);
        if (minutes != null) {
            boolean may = src.hasPermission(2) || p != null && src.getServer().isSingleplayerOwner(p.getGameProfile());
            if (!may) {
                src.sendFailure(Component.literal(th ? "ต้องเป็นแอดมิน (op) ถึงจะเปลี่ยนคูลดาวน์ได้" : "Only operators can change the cooldown"));
                return 0;
            }
            HBConfig.HOUSE_COOLDOWN.set(minutes);
            HBConfig.HOUSE_COOLDOWN.save();
            if (busy != null) {
                HBConfig.BUSY_COOLDOWN.set(busy);
                HBConfig.BUSY_COOLDOWN.save();
            }
            HouseCooldown.reset();
        }
        int m = HBConfig.HOUSE_COOLDOWN.get(), b = HBConfig.BUSY_COOLDOWN.get(), n = HBConfig.BUSY_HOUSES.get(), w = HBConfig.BUSY_WINDOW.get();
        String msg = th
                ? "§6[ผู้ช่วย]§r คูลดาวน์สร้างบ้าน: §e" + (m == 0 ? "ปิด" : m + " นาที") + "§r, ถ้าสร้าง " + n + " หลังใน " + w + " นาที เป็น §e" + (b == 0 ? "ปิด" : b + " นาที")
                        + "§r\n§7เปลี่ยน: /helper cooldown <นาที> <นาทีตอนสร้างบ่อย> (0 = ไม่มีคูลดาวน์)"
                : "§6[Helper]§r House cooldown: §e" + (m == 0 ? "off" : m + " min") + "§r, after " + n + " houses in " + w + " min: §e" + (b == 0 ? "off" : b + " min")
                        + "§r\n§7Change it: /helper cooldown <minutes> <busy minutes> (0 = none)";
        if (p != null) {
            long left = HouseCooldown.left(p);
            if (left > 0) msg += th ? "\n§7คุณสร้างหลังต่อไปได้ในอีก " + HouseCooldown.clock(left) : "\n§7Your next house in " + HouseCooldown.clock(left);
        }
        String out = msg;
        src.sendSuccess(() -> Component.literal(out), false);
        return 1;
    }

    static int list(ServerPlayer p) {
        List<HelperEntity> mine = Helpers.owned(p);
        if (mine.isEmpty()) {
            p.sendSystemMessage(Component.literal(Say.t(p, "§6[ผู้ช่วย]§r คุณยังไม่มีผู้ช่วย (หรืออยู่ในพื้นที่ที่ยังไม่โหลด)", "§6[Helper]§r You have no helpers (or they are in unloaded areas)")));
            return 0;
        }
        StringBuilder sb = new StringBuilder(Say.t(p, "§6ผู้ช่วยของคุณ:", "§6Your helpers:"));
        for (HelperEntity h : mine)
            sb.append("\n§e").append(h.helperName()).append("§r - ").append(h.mode().label(Say.thai(p))).append(" §7(").append(h.blockPosition().toShortString()).append(", ")
                    .append(h.level().dimension().location().getPath()).append(") ").append((int) Math.ceil(h.shownHp())).append("/").append(h.maxHp());
        p.sendSystemMessage(Component.literal(sb.toString()));
        return mine.size();
    }
}
