package com.hollowhours.client;

import com.hollowhours.config.HHClientConfig;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractSliderButton;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.CycleButton;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Hollow Hours settings, in the game: the horror shader (on/off, how strong), the scared player animations (on/off) and
 * the first-person sway. Opened from the pause menu (the "Hollow Hours" button) or Mods -> Hollow Hours -> Config.
 * Changes apply at once and are saved to config/hollowhours-client.toml.
 */
public class SettingsScreen extends Screen {
    private final Screen parent;
    private AbstractSliderButton strength;

    //#if FORGE && MC<12100
    @SuppressWarnings("removal")
    public static void registerConfigButton() {
        net.minecraftforge.fml.ModLoadingContext.get().registerExtensionPoint(net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory.class,
                () -> new net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory((mc, parent) -> new SettingsScreen(parent)));
    }
    //#endif

    public SettingsScreen(Screen parent) {
        super(Component.translatable("hollowhours.settings.title"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        int w = 260, x = width / 2 - w / 2, y = Math.max(40, height / 2 - 78);
        addRenderableWidget(CycleButton.onOffBuilder(HHClientConfig.SHADER.get())
                .withTooltip(v -> net.minecraft.client.gui.components.Tooltip.create(Component.translatable("hollowhours.settings.shader.tip")))
                .create(x, y, w, 20, Component.translatable("hollowhours.settings.shader"), (b, v) -> {
                    set(HHClientConfig.SHADER, v);
                    strength.active = v;
                }));
        strength = addRenderableWidget(new Slider(x, y + 24, w, "hollowhours.settings.shader_strength", HHClientConfig.SHADER_STRENGTH, 1.5));
        strength.active = HHClientConfig.SHADER.get();
        addRenderableWidget(CycleButton.onOffBuilder(HHClientConfig.PLAYER_ANIMS.get())
                .withTooltip(v -> net.minecraft.client.gui.components.Tooltip.create(Component.translatable("hollowhours.settings.anims.tip")))
                .create(x, y + 56, w, 20, Component.translatable("hollowhours.settings.anims"), (b, v) -> set(HHClientConfig.PLAYER_ANIMS, v)));
        addRenderableWidget(new Slider(x, y + 80, w, "hollowhours.settings.sway", HHClientConfig.CAMERA_SWAY, 2.0));
        addRenderableWidget(Button.builder(CommonComponents.GUI_DONE, b -> onClose()).bounds(width / 2 - 100, y + 128, 200, 20).build());
    }

    private static void set(ForgeConfigSpec.BooleanValue v, boolean on) {
        v.set(on);
        HHClientConfig.SPEC.save();
    }

    /** A 0..max slider shown as a percentage, saved when it moves. */
    static final class Slider extends AbstractSliderButton {
        private final String key;
        private final ForgeConfigSpec.DoubleValue value;
        private final double max;

        Slider(int x, int y, int w, String key, ForgeConfigSpec.DoubleValue value, double max) {
            super(x, y, w, 20, Component.empty(), Math.max(0, Math.min(1, value.get() / max)));
            this.key = key;
            this.value = value;
            this.max = max;
            updateMessage();
        }

        @Override
        protected void updateMessage() {
            setMessage(Component.translatable(key, Math.round(this.value * max * 100) + "%"));
        }

        @Override
        protected void applyValue() {
            value.set(Math.round(this.value * max * 100) / 100.0);
            HHClientConfig.SPEC.save();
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
        int y = Math.max(40, height / 2 - 78);
        g.drawCenteredString(font, title, width / 2, y - 26, 0xFFCC2222);
        if (HorrorShader.shaderPackLoader())
            g.drawCenteredString(font, Component.translatable("hollowhours.settings.shaderpack"), width / 2, y + 108, 0xFFAAAAAA);
        else
            g.drawCenteredString(font, Component.translatable("hollowhours.settings.note"), width / 2, y + 108, 0xFF888888);
        super.render(g, mouseX, mouseY, partial);
    }
}
