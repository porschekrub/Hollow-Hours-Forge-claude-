package com.fellvein;

import com.mojang.logging.LogUtils;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import org.slf4j.Logger;

/** Fell & Vein: one cut fells the whole tree (and it tips over and crashes down), one hit mines the whole ore vein. */
@Mod(FellVein.MODID)
public class FellVein {
    public static final String MODID = "fellvein";
    public static final Logger LOG = LogUtils.getLogger();

    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, MODID);
    public static final RegistryObject<EntityType<FallingTreeEntity>> FALLING_TREE = ENTITIES.register("falling_tree",
            () -> EntityType.Builder.<FallingTreeEntity>of(FallingTreeEntity::new, MobCategory.MISC)
                    .sized(0.5f, 0.5f).noSummon().fireImmune()
                    .clientTrackingRange(12).updateInterval(40).setShouldReceiveVelocityUpdates(false)
                    .build(MODID + ":falling_tree"));

    public FellVein() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ENTITIES.register(modBus);
        ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON, Config.SPEC);
        MinecraftForge.EVENT_BUS.register(Events.class);
        if (SmokeTest.ENABLED) MinecraftForge.EVENT_BUS.register(SmokeTest.class);
    }
}
