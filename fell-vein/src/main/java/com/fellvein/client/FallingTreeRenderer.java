package com.fellvein.client;

import com.fellvein.FallingTreeEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.InventoryMenu;
import org.joml.Vector3f;

/** Draws the tree's blocks turned about the hinge at the foot of the trunk. */
public class FallingTreeRenderer extends EntityRenderer<FallingTreeEntity> {
    private final BlockRenderDispatcher blocks;

    public FallingTreeRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.blocks = ctx.getBlockRenderDispatcher();
        this.shadowRadius = 0f;
    }

    @Override
    public void render(FallingTreeEntity tree, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.pushPose();
        pose.translate(0, -tree.sink(partialTick), 0);
        pose.mulPose(tree.rotation(partialTick));
        for (int i = 0; i < tree.blockCount(); i++) {
            Vector3f o = tree.blockOffset(i);
            pose.pushPose();
            pose.translate(o.x, o.y, o.z);
            blocks.renderSingleBlock(tree.blockState(i), pose, buffers, light, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
        pose.popPose();
        super.render(tree, yaw, partialTick, pose, buffers, light);
    }

    @Override
    public boolean shouldRender(FallingTreeEntity tree, Frustum frustum, double x, double y, double z) {
        return true;
    }

    @Override
    public ResourceLocation getTextureLocation(FallingTreeEntity tree) {
        return InventoryMenu.BLOCK_ATLAS;
    }
}
