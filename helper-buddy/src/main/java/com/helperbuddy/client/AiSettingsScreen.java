package com.helperbuddy.client;

import com.helperbuddy.config.HBConfig;
import com.helperbuddy.talk.AiBridge;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.CycleButton;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.util.FormattedCharSequence;
import net.minecraftforge.common.ForgeConfigSpec;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

import static com.helperbuddy.client.SettingsScreen.t;

/**
 * Mods -> Helper Buddy -> Config -> AI designs: which AI designs the builds the helper has no plan for (Claude, Gemini,
 * OpenAI, or Ollama on this computer, which needs no key), its key and model, and how many designs a player may ask for
 * in a day. The key stays in config/helperbuddy-common.toml on this computer and is shown as dots.
 */
public class AiSettingsScreen extends Screen {
    private final Screen parent;
    private EditBox key, model, url;

    public AiSettingsScreen(Screen parent) {
        super(Component.literal(t("AI ของผู้ช่วย (สั่งงาน + ออกแบบ)", "Helper AI (orders + designs)")));
        this.parent = parent;
    }

    static String provider() {
        String p = HBConfig.AI_PROVIDER.get().trim().toLowerCase(Locale.ROOT);
        return switch (p) {
            case "claude" -> "anthropic";
            case "google" -> "gemini";
            case "chatgpt", "gpt" -> "openai";
            default -> p.isEmpty() ? "gemini" : p;
        };
    }

    static String label(String p) {
        return switch (p) {
            case "anthropic" -> "Claude";
            case "gemini" -> "Gemini";
            case "openai" -> "OpenAI (ChatGPT)";
            case "ollama" -> t("Ollama (ในเครื่อง ไม่ต้องใช้ key)", "Ollama (this computer, no key)");
            case "openrouter" -> "OpenRouter";
            case "groq" -> "Groq";
            case "custom" -> t("อื่นๆ (ใส่ URL เอง)", "Other (own URL)");
            default -> p;
        };
    }

    static boolean local(String p) {
        return p.equals("ollama") || p.equals("custom");
    }

    int top() {
        return Math.max(32, height / 2 - 100);
    }

    @Override
    protected void init() {
        int w = 304, x = width / 2 - w / 2, half = 150, y = top();
        toggle(x, y, half, t("ใช้ AI", "Use AI"), HBConfig.AI_ENABLED, t("เปิด AI ของผู้ช่วย (ต้องมี key ยกเว้น Ollama)", "Turn the helper's AI on (needs a key, except Ollama)"));
        toggle(x + w - half, y, half, t("AI ออกแบบ", "AI designs"), HBConfig.AI_FOR_BUILDING,
                t("สั่งสร้างของที่ไม่มีแบบแปลน (เช่น ปราสาทมีสะพานชัก) แล้วให้ AI ออกแบบให้", "Builds with no plan (\"a castle with a drawbridge\") are designed by the AI"));

        String cur = provider();
        List<String> ps = new ArrayList<>(List.of("anthropic", "gemini", "openai", "ollama"));
        if (!ps.contains(cur)) ps.add(cur);
        addRenderableWidget(CycleButton.<String>builder(p -> Component.literal(label(p))).withValues(ps).withInitialValue(cur)
                .withTooltip(p -> Tooltip.create(Component.literal(t("AI ที่ใช้ออกแบบ เปลี่ยนแล้วต้องใส่ key ของเจ้านั้นใหม่", "The AI that designs; a new one needs its own key"))))
                .create(x, y + 24, w, 20, Component.literal(t("AI ที่ใช้", "AI")), (b, p) -> {
                    if (p.equals(provider())) return;
                    HBConfig.AI_PROVIDER.set(p);
                    HBConfig.AI_KEY.set("");
                    HBConfig.AI_MODEL.set("");
                    HBConfig.AI_URL.set("");
                    HBConfig.SPEC.save();
                    com.helperbuddy.talk.Talk.aiChanged();
                    clearWidgets();
                    init();
                }));

        key = url = null;
        if (local(cur)) {
            url = new EditBox(font, x, y + 52, w, 20, Component.literal("URL"));
            url.setMaxLength(300);
            url.setValue(HBConfig.AI_URL.get());
            url.setHint(Component.literal(cur.equals("ollama") ? "http://localhost:11434" : t("URL ของ AI (แบบ OpenAI)", "AI URL (OpenAI style)")));
            url.setResponder(v -> HBConfig.AI_URL.set(v.trim()));
            url.setTooltip(Tooltip.create(Component.literal(t("ที่อยู่ของ Ollama ว่างไว้ = เครื่องนี้", "Where Ollama runs; empty = this computer"))));
            addRenderableWidget(url);
        } else {
            key = new EditBox(font, x, y + 52, w, 20, Component.literal("API key"));
            key.setMaxLength(300);
            key.setValue(HBConfig.AI_KEY.get());
            key.setHint(Component.literal(t("ใส่ API key ของ ", "API key for ") + label(cur)));
            key.setFormatter((s, pos) -> FormattedCharSequence.forward("•".repeat(s.length()), Style.EMPTY));
            key.setResponder(v -> HBConfig.AI_KEY.set(v.trim()));
            key.setTooltip(Tooltip.create(Component.literal(t("เก็บไว้ในไฟล์ config บนเครื่องนี้เท่านั้น", "Kept in the config file on this computer only"))));
            addRenderableWidget(key);
        }
        model = new EditBox(font, x, y + 76, w, 20, Component.literal("Model"));
        model.setMaxLength(120);
        model.setValue(HBConfig.AI_MODEL.get());
        model.setHint(Component.literal(t("รุ่น (ว่าง = ", "Model (empty = ") + AiBridge.modelName() + ")"));
        model.setResponder(v -> HBConfig.AI_MODEL.set(v.trim()));
        addRenderableWidget(model);

        toggle(x, y + 104, half, t("AI สั่งงาน", "AI orders"), HBConfig.AI_FOR_COMMANDS,
                t("ทุกคำสั่งที่พิมพ์ส่งให้ AI คิดก่อน (ปลูกต้นไม้ รื้อบ้าน ทุบบล็อก หาของ สร้าง ...) ถ้า AI ไม่ตอบ ใช้สมองในตัวแทน",
                        "Every typed order goes to the AI first (plant trees, tear down, break blocks, get things, build ...); the built-in brain answers when the AI can't"));
        addRenderableWidget(new SettingsScreen.IntSlider(x + w - half, y + 104, half, t("สั่งงาน/วัน", "Orders/day"), HBConfig.AI_COMMANDS_PER_DAY, 0, 500,
                n -> n == 0 ? t("ไม่จำกัด", "no limit") : n + t(" ครั้ง", ""),
                t("ผู้เล่นแต่ละคนส่งคำสั่งให้ AI ได้กี่ครั้งต่อวัน เลื่อนไปซ้ายสุด = ไม่จำกัด ครบแล้วใช้สมองในตัวแทน", "Orders each player may send to the AI in a day; all the way left = no limit. After that the built-in brain answers")));
        addRenderableWidget(new SettingsScreen.IntSlider(x, y + 128, half, t("ออกแบบ/วัน", "Designs/day"), HBConfig.AI_BUILDS_PER_DAY, 0, 100,
                n -> n == 0 ? t("ไม่จำกัด", "no limit") : n + t(" ครั้ง", " designs"),
                t("ผู้เล่นแต่ละคนให้ AI ออกแบบได้กี่ครั้งต่อวัน เลื่อนไปซ้ายสุด = ไม่จำกัด (AI ส่วนใหญ่คิดเงินทุกครั้ง)", "AI designs each player may ask for in a day; all the way left = no limit (most AIs charge for each)")));
        addRenderableWidget(new SettingsScreen.IntSlider(x + w - half, y + 128, half, t("ใหญ่สุด", "Largest"), HBConfig.AI_MAX_BUILD, 8, 64,
                n -> n + t(" บล็อก", " blocks"), t("ขนาดใหญ่สุดของแบบ (บล็อกต่อด้าน)", "Largest design (blocks per side)")));
        addRenderableWidget(new SettingsScreen.IntSlider(x, y + 152, half, t("รอคำตอบ", "Wait"), HBConfig.AI_TIMEOUT, 5, 120,
                n -> n + t(" วินาที", " s"), t("รอ AI ตอบนานสุดกี่วินาที", "Seconds to wait for the AI")));
        addRenderableWidget(Button.builder(CommonComponents.GUI_DONE, b -> onClose()).bounds(x + w - half, y + 152, half, 20).build());
    }

    void toggle(int x, int y, int w, String name, ForgeConfigSpec.BooleanValue v, String tip) {
        addRenderableWidget(CycleButton.onOffBuilder(v.get())
                .withTooltip(on -> Tooltip.create(Component.literal(tip)))
                .create(x, y, w, 20, Component.literal(name), (b, on) -> {
                    v.set(on);
                    HBConfig.SPEC.save();
                }));
    }

    @Override
    public void removed() {
        HBConfig.SPEC.save();
        // a new key, model or address: the next failure is told again, and what was learnt about the old AI is forgotten
        com.helperbuddy.talk.Talk.aiChanged();
        super.removed();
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
        String note = local(provider()) ? t("เปิด Ollama ไว้ในเครื่องตอนเล่นด้วยนะ", "Keep Ollama running while you play")
                : t("key เก็บอยู่ในไฟล์ config บนเครื่องนี้ ไม่ส่งไปที่อื่นนอกจาก AI ที่เลือก", "The key stays in the config file here and only goes to the AI you picked");
        g.drawCenteredString(font, Component.literal(note), width / 2, y + 178, 0xFF888888);
        super.render(g, mouseX, mouseY, partial);
    }
}
