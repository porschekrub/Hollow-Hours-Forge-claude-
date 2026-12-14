package com.helperbuddy.client;

import com.helperbuddy.config.HBConfig;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractSliderButton;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.CycleButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Helper Buddy settings, in the game: Mods -> Helper Buddy -> Config. The house cooldown (minutes, the longer wait when
 * someone builds a lot), build speed, free building and the other switches of config/helperbuddy-common.toml.
 * Changes are saved at once. They count for single player and for worlds this computer hosts; a server uses its own file
 * (or /helper cooldown there).
 */
public class SettingsScreen extends Screen {
    private final Screen parent;

    //#if FORGE && MC<12100
    @SuppressWarnings("removal")
    public static void registerConfigButton() {
        net.minecraftforge.fml.ModLoadingContext.get().registerExtensionPoint(net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory.class,
                () -> new net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory((mc, parent) -> new SettingsScreen(parent)));
    }
    //#endif

    public SettingsScreen(Screen parent) {
        super(Component.literal("Helper Buddy"));
        this.parent = parent;
    }

    static boolean th() {
        Minecraft mc = Minecraft.getInstance();
        return mc != null && mc.options != null && mc.options.languageCode != null && mc.options.languageCode.startsWith("th");
    }

    static String t(String thai, String en) {
        return th() ? thai : en;
    }

    int top() {
        return Math.max(32, height / 2 - 112);
    }

    @Override
    protected void init() {
        int w = 304, x = width / 2 - w / 2, half = 150, y = top();
        addRenderableWidget(new IntSlider(x, y, w, t("คูลดาวน์สร้างบ้าน", "House cooldown"), HBConfig.HOUSE_COOLDOWN, 0, 120, true,
                t("ต้องรอกี่นาทีก่อนสั่งบ้านหลังต่อไป (0 = ไม่ต้องรอ)", "Minutes before the next house can be ordered (0 = no waiting)")));
        addRenderableWidget(new IntSlider(x, y + 24, w, t("คูลดาวน์ตอนสร้างบ่อย", "Cooldown when building a lot"), HBConfig.BUSY_COOLDOWN, 0, 120, true,
                t("รอนานขึ้นเท่านี้เมื่อสร้างบ้านติดๆ กันหลายหลัง", "The longer wait when someone builds many houses in a row")));
        addRenderableWidget(new IntSlider(x, y + 48, half, t("นับว่าบ่อยเมื่อ", "A lot is"), HBConfig.BUSY_HOUSES, 1, 20, false,
                t("สร้างบ้านกี่หลังในช่วงเวลาที่ตั้งไว้ ถึงนับว่าสร้างบ่อย", "How many houses in the time window count as a lot")));
        addRenderableWidget(new IntSlider(x + w - half, y + 48, half, t("ในช่วง", "Within"), HBConfig.BUSY_WINDOW, 1, 120, true,
                t("ช่วงเวลา (นาที) ที่ใช้นับจำนวนบ้าน", "The time (minutes) the houses are counted in")));

        String[] speeds = {t("ช้า", "slow"), t("ปกติ", "normal"), t("เร็ว", "fast"), t("เร็วมาก", "very fast")};
        int sp = Math.max(0, Math.min(3, HBConfig.BUILD_SPEED_DEFAULT.get()));
        addRenderableWidget(CycleButton.<Integer>builder(i -> Component.literal(speeds[i]))
                .withValues(0, 1, 2, 3).withInitialValue(sp)
                .withTooltip(v -> Tooltip.create(Component.literal(t("ความเร็วสร้างตอนเริ่ม: 5 / 10 / 20 / 40 บล็อกต่อวินาที", "Default building speed: 5 / 10 / 20 / 40 blocks a second"))))
                .create(x, y + 80, half, 20, Component.literal(t("ความเร็วสร้าง", "Build speed")), (b, v) -> {
                    HBConfig.BUILD_SPEED_DEFAULT.set(v);
                    HBConfig.SPEC.save();
                }));
        toggle(x + w - half, y + 80, half, t("สร้างฟรี ไม่ใช้บล็อก", "Free building"), HBConfig.FREE_BUILD,
                t("บ้านสร้างได้โดยไม่ต้องใช้บล็อกจริง", "Houses are built without using blocks"));
        toggle(x, y + 104, half, t("วาร์ปตามเจ้าของ", "Teleport to owner"), HBConfig.TELEPORT_TO_OWNER,
                t("ผู้ช่วยวาร์ปตามเมื่อตามไม่ทันหรือเปลี่ยนมิติ", "A following helper teleports when it falls far behind"));
        toggle(x + w - half, y + 104, half, t("สู้กลับผู้เล่น", "Fight back players"), HBConfig.ALLOW_PVP_FIGHT_BACK,
                t("สู้กลับผู้เล่นคนอื่นด้วย (เมื่อเซิร์ฟเปิด PvP)", "Helpers also fight back against players (when PvP is on)"));
        toggle(x, y + 128, half, t("เก็บหนังสือตอนตาย", "Keep book on death"), HBConfig.KEEP_BOOK,
                t("หนังสือคำสั่งอยู่กับคุณเมื่อตาย", "The command book stays with you when you die"));
        toggle(x + w - half, y + 128, half, t("ทำงานตอนอยู่ไกล", "Work when far away"), HBConfig.KEEP_LOADED,
                t("ผู้ช่วยโหลดชังก์รอบตัวเอง ทำงานต่อได้แม้คุณอยู่ไกล", "A working helper keeps its chunks loaded"));
        toggle(x, y + 152, half, t("เดินไปหาไกลขึ้น", "Explore further"), HBConfig.EXPLORE,
                t("ของรอบๆ หมดแล้วเดินไปหาต่อที่ไกลขึ้น", "When nothing is left nearby, it walks on to look further"));
        toggle(x + w - half, y + 152, half, t("แจกสัญญาตอนเข้าเกม", "Contract on first join"), HBConfig.GIVE_CONTRACT_ON_JOIN,
                t("ผู้เล่นได้สัญญาผู้ช่วย 1 ใบตอนเข้าเกมครั้งแรก", "Every player gets one contract the first time they join"));
        toggle(x, y + 176, half, t("แกล้งเล่น", "Pranks"), HBConfig.TROLLING,
                t("ผู้ช่วยแอบแกล้งบ้างเวลาว่าง: แอบแล้วโผล่มาหลอก แอบกินเค้ก แอบหยิบขนม (ไม่พังของที่สร้างไว้)", "Helpers play harmless tricks when idle: hide and jump out, nibble cake, pinch a snack (never break builds)"));
        toggle(x + w - half, y + 176, half, t("พูดไทยปนอังกฤษ", "Mix in English"), HBConfig.MIX_ENGLISH,
                t("เวลาพูดไทย แทรกคำอังกฤษบ้างแบบที่คนพูดกัน", "When speaking Thai, mix in a few English words like people do"));
        addRenderableWidget(Button.builder(Component.literal(t("AI สั่งงาน + ออกแบบ...", "AI orders + designs...")), b -> {
            if (minecraft != null) minecraft.setScreen(new AiSettingsScreen(this));
        }).tooltip(Tooltip.create(Component.literal(t("ให้ AI คิดทุกคำสั่งและออกแบบของที่ไม่มีแบบแปลน เลือกได้ Claude, Gemini, OpenAI หรือ Ollama", "Let an AI understand every order and design builds with no plan: Claude, Gemini, OpenAI or Ollama"))))
                .bounds(x, y + 204, half, 20).build());
        addRenderableWidget(Button.builder(CommonComponents.GUI_DONE, b -> onClose()).bounds(x + w - half, y + 204, half, 20).build());
    }

    void toggle(int x, int y, int w, String name, ForgeConfigSpec.BooleanValue v, String tip) {
        addRenderableWidget(CycleButton.onOffBuilder(v.get())
                .withTooltip(on -> Tooltip.create(Component.literal(tip)))
                .create(x, y, w, 20, Component.literal(name), (b, on) -> {
                    v.set(on);
                    HBConfig.SPEC.save();
                }));
    }

    /** A whole number slider, saved when it moves. Minutes show 0 as "off". */
    static final class IntSlider extends AbstractSliderButton {
        private final String name;
        private final ForgeConfigSpec.IntValue cfg;
        private final int min, max;
        private final java.util.function.IntFunction<String> fmt;

        IntSlider(int x, int y, int w, String name, ForgeConfigSpec.IntValue value, int min, int max, boolean minutes, String tip) {
            this(x, y, w, name, value, min, max, n -> !minutes ? n + t(" หลัง", " houses") : n == 0 ? t("ปิด", "off") : n + t(" นาที", " min"), tip);
        }

        IntSlider(int x, int y, int w, String name, ForgeConfigSpec.IntValue value, int min, int max, java.util.function.IntFunction<String> fmt, String tip) {
            super(x, y, w, 20, Component.empty(), (Math.max(min, Math.min(max, value.get())) - min) / (double) (max - min));
            this.name = name;
            this.cfg = value;
            this.min = min;
            this.max = max;
            this.fmt = fmt;
            setTooltip(Tooltip.create(Component.literal(tip)));
            updateMessage();
        }

        int current() {
            return min + (int) Math.round(this.value * (max - min));
        }

        @Override
        protected void updateMessage() {
            setMessage(Component.literal(name + ": " + fmt.apply(current())));
        }

        @Override
        protected void applyValue() {
            cfg.set(current());
            HBConfig.SPEC.save();
        }
    }

    @Override
    public void onClose() {
        if (minecraft != null) minecraft.setScreen(parent);
    }

    //#if MC>=12100
    //$$ @Override
    //$$ public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partial) {} // drawn once, by render()
    //$$
    //#endif
    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        //#if MC>=12100
        //$$ renderTransparentBackground(g);
        //#else
        renderBackground(g);
        //#endif
        int y = top();
        g.drawCenteredString(font, title, width / 2, y - 22, 0xFF55AAFF);
        g.drawCenteredString(font, Component.literal(t("ใช้กับโลกเล่นคนเดียวและโลกที่เครื่องนี้เปิด เซิร์ฟใช้ /helper cooldown",
                "For single player and worlds this computer hosts. On a server: /helper cooldown")), width / 2, y + 180, 0xFF888888);
        super.render(g, mouseX, mouseY, partial);
    }
}
