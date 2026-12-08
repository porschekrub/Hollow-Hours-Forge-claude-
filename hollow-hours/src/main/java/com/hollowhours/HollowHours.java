package com.hollowhours;

import com.hollowhours.command.HHCommands;
import com.hollowhours.config.HHClientConfig;
import com.hollowhours.config.HHConfig;
import com.hollowhours.entity.GhostEntity;
import com.hollowhours.entity.StalkerEntity;
import com.hollowhours.ghost.GhostEvents;
import com.hollowhours.net.HHNet;
import com.hollowhours.registry.HHEntities;
import com.hollowhours.registry.HHItems;
import com.hollowhours.registry.HHSounds;
import com.hollowhours.registry.HHTabs;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Hollow Hours (Java / Forge 1.20.1).
 * Five ghosts hunt the players. They stalk, chase, search hiding spots, smash doors and windows,
 * talk back, hand out cursed items... and when they catch you, they make sure you see it.
 */
@Mod(HollowHours.MODID)
public class HollowHours {
    public static final String MODID = "hollowhours";
    public static final Logger LOG = LoggerFactory.getLogger("HollowHours");

    //#if NEOFORGE
    //$$ public HollowHours(IEventBus modBus, net.neoforged.fml.ModContainer container) {
    //$$     HHNet.register(modBus);
    //#else
    @SuppressWarnings("removal")
    public HollowHours() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
    //#endif
        HHSounds.SOUNDS.register(modBus);
        HHEntities.ENTITIES.register(modBus);
        com.hollowhours.registry.HHBlocks.BLOCKS.register(modBus);
        com.hollowhours.registry.HHBlocks.BLOCK_ENTITIES.register(modBus);
        HHItems.ITEMS.register(modBus);
        HHTabs.TABS.register(modBus);
        com.hollowhours.registry.HHParticles.PARTICLES.register(modBus);

        modBus.addListener(this::commonSetup);
        modBus.addListener(this::attributes);

        //#if NEOFORGE
        //$$ container.registerConfig(ModConfig.Type.COMMON, HHConfig.SPEC, "hollowhours-common.toml");
        //$$ container.registerConfig(ModConfig.Type.CLIENT, HHClientConfig.SPEC, "hollowhours-client.toml");
        //#else
        ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON, HHConfig.SPEC, "hollowhours-common.toml");
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, HHClientConfig.SPEC, "hollowhours-client.toml");
        //#endif
        modBus.addListener(com.hollowhours.config.HHClientConfig::onLoad);
        //#if FORGE && MC<12100
        // Mods -> Hollow Hours -> Config opens the settings screen
        if (net.minecraftforge.fml.loading.FMLEnvironment.dist.isClient()) com.hollowhours.client.SettingsScreen.registerConfigButton();
        //#endif

        GhostEvents.register(MinecraftForge.EVENT_BUS);
        com.hollowhours.combat.Combat.register(MinecraftForge.EVENT_BUS);
        MinecraftForge.EVENT_BUS.addListener(this::commands);
    }

    private void commonSetup(FMLCommonSetupEvent event) {
        //#if MC>=12100
        //$$ event.enqueueWork(() -> HHNet.register());
        //#else
        event.enqueueWork(HHNet::register);
        //#endif
    }

    private void attributes(EntityAttributeCreationEvent event) {
        AttributeSupplier ghost = GhostEntity.createAttributes().build();
        HHEntities.GHOSTS.forEach(t -> event.put(t.get(), ghost));
        AttributeSupplier stalker = StalkerEntity.createAttributes().build();
        HHEntities.STALKERS.forEach(t -> event.put(t.get(), stalker));
        event.put(HHEntities.WEEPING.get(), com.hollowhours.endgame.WeepingEntity.createAttributes().build());
    }

    private void commands(RegisterCommandsEvent event) {
        HHCommands.register(event.getDispatcher());
    }

    public static ResourceLocation id(String path) {
        return rl(MODID, path);
    }

    /** "namespace:path" (no namespace: minecraft). */
    public static ResourceLocation rl(String id) {
        //#if MC>=12100
        //$$ return ResourceLocation.parse(id);
        //#else
        return new ResourceLocation(id);
        //#endif
    }

    public static ResourceLocation rl(String namespace, String path) {
        //#if MC>=12100
        //$$ return ResourceLocation.fromNamespaceAndPath(namespace, path);
        //#else
        return new ResourceLocation(namespace, path);
        //#endif
    }
}
