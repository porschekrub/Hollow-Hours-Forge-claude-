package com.fellvein;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.entity.IEntityAdditionalSpawnData;
import net.minecraftforge.network.NetworkHooks;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * A felled tree on its way down. It holds the tree's blocks (taken out of the world), turns them about the foot of the
 * trunk until they lie on the ground, bounces once, then drops what the blocks would have dropped where they landed.
 * The entity's position is the hinge: the top of the cut, on the side it falls to. The tree tips over that edge at once,
 * so the gap the cut log left stays plain to see, and comes down the one block to the ground as it falls.
 */
public class FallingTreeEntity extends Entity implements IEntityAdditionalSpawnData {
    public static final int BOUNCE = 8;
    static final int MAX_BLOCKS = 4000;

    private final List<BlockState> states = new ArrayList<>();
    private final List<BlockPos> rel = new ArrayList<>();   // each block, relative to the cut log
    private BlockPos origin = BlockPos.ZERO;                // the cut log
    private Direction fall = Direction.NORTH;
    private int fallTicks = 20;
    private ItemStack tool = ItemStack.EMPTY;
    private UUID owner;
    private boolean landed;

    public FallingTreeEntity(EntityType<? extends FallingTreeEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.noCulling = true;
    }

    static FallingTreeEntity spawn(ServerLevel level, BlockPos origin, Vec3 pivot, Direction fall, List<BlockPos> positions,
                                   List<BlockState> blockStates, ItemStack tool, Player owner, int height) {
        FallingTreeEntity e = new FallingTreeEntity(FellVein.FALLING_TREE.get(), level);
        e.setPos(pivot);
        e.origin = origin.immutable();
        e.fall = fall;
        e.tool = tool;
        e.owner = owner.getUUID();
        e.fallTicks = Mth.clamp((int) Math.round(8 + 4.2 * Math.sqrt(Math.max(1, height))), 14, 40);
        for (int i = 0; i < positions.size() && i < MAX_BLOCKS; i++) {
            BlockPos r = positions.get(i).subtract(origin);
            if (Math.abs(r.getX()) > 127 || Math.abs(r.getY()) > 127 || Math.abs(r.getZ()) > 127) {
                dropBlock(level, blockStates.get(i), positions.get(i), positions.get(i), owner, tool);
                continue;
            }
            e.rel.add(r);
            e.states.add(blockStates.get(i));
        }
        level.addFreshEntity(e);
        level.playSound(null, pivot.x, pivot.y + 1, pivot.z, SoundEvents.WOOD_BREAK, SoundSource.BLOCKS, 1.6f, 0.55f);
        level.playSound(null, pivot.x, pivot.y + 3, pivot.z, SoundEvents.AZALEA_LEAVES_BREAK, SoundSource.BLOCKS, 1.0f, 0.7f);
        return e;
    }

    // ------------------------------------------------------------------ motion

    /** How far the tree has turned, in degrees (0 = standing, 90 = lying on the ground). */
    public float angle(float partialTick) {
        float t = tickCount + partialTick;
        if (t <= fallTicks) {
            float f = t / fallTicks;
            return 90f * (0.12f * f + 0.88f * f * f); // tips at once, then speeds up like a real falling trunk
        }
        float b = Math.min(1f, (t - fallTicks) / BOUNCE);
        return 90f - 7f * Mth.sin(b * Mth.PI) * (1f - b); // one small bounce off the ground
    }

    /** How far the hinge has come down from the top of the cut towards the ground, in blocks (0 to 1). */
    public float sink(float partialTick) {
        if (tickCount + partialTick >= fallTicks) return 1f;
        return Mth.sin(angle(partialTick) * Mth.DEG_TO_RAD); // never lower than the ground: see the class comment
    }

    public Quaternionf rotation(float partialTick) {
        return turn(angle(partialTick));
    }

    private Quaternionf turn(float degrees) {
        // turns "up" towards the fall direction: the axis is up x fall
        return new Quaternionf().rotationAxis((float) Math.toRadians(degrees), fall.getStepZ(), 0, -fall.getStepX());
    }

    public int blockCount() { return states.size(); }
    public BlockState blockState(int i) { return states.get(i); }

    /** The block's lower corner, measured from the hinge (this entity's position). */
    public Vector3f blockOffset(int i) {
        BlockPos r = rel.get(i);
        return new Vector3f((float) (origin.getX() + r.getX() - getX()), (float) (origin.getY() + r.getY() - getY()),
                (float) (origin.getZ() + r.getZ() - getZ()));
    }

    @Override
    public void tick() {
        if (level().isClientSide) return;
        if (states.isEmpty() || tickCount > 400) {
            discard();
            return;
        }
        if (!landed && tickCount >= fallTicks) {
            landed = true;
            land();
        }
        if (tickCount >= fallTicks + BOUNCE) {
            dropAll();
            discard();
        }
    }

    private void land() {
        ServerLevel sl = (ServerLevel) level();
        Quaternionf q = turn(90);
        Vec3 tip = landingCentre(q, farthest(q));
        sl.playSound(null, getX(), getY() - 0.5, getZ(), SoundEvents.WOOD_BREAK, SoundSource.BLOCKS, 2.0f, 0.4f);
        sl.playSound(null, tip.x, tip.y, tip.z, SoundEvents.GRASS_BREAK, SoundSource.BLOCKS, 2.0f, 0.5f);
        sl.playSound(null, tip.x, tip.y, tip.z, SoundEvents.AZALEA_LEAVES_BREAK, SoundSource.BLOCKS, 2.0f, 0.6f);
        // a cloud of bark and leaves along the trunk
        int step = Math.max(1, states.size() / 40);
        for (int i = 0; i < states.size(); i += step) {
            Vec3 c = landingCentre(q, i);
            sl.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, states.get(i)), c.x, c.y, c.z, 6, 0.4, 0.3, 0.4, 0.1);
        }
    }

    private int farthest(Quaternionf q) {
        int best = 0;
        double far = -1;
        for (int i = 0; i < states.size(); i++) {
            double d = landingCentre(q, i).distanceToSqr(position());
            if (d > far) { far = d; best = i; }
        }
        return best;
    }

    private Vec3 landingCentre(Quaternionf q, int i) {
        Vector3f c = blockOffset(i).add(0.5f, 0.5f, 0.5f);
        q.transform(c);
        return new Vec3(getX() + c.x, getY() - 1 + c.y, getZ() + c.z); // by then it has dropped the one block
    }

    private void dropAll() {
        ServerLevel sl = (ServerLevel) level();
        Player p = owner == null ? null : sl.getPlayerByUUID(owner);
        Quaternionf q = turn(90);
        for (int i = 0; i < states.size(); i++) {
            BlockPos was = origin.offset(rel.get(i));
            dropBlock(sl, states.get(i), was, BlockPos.containing(landingCentre(q, i)), p, tool);
        }
        states.clear();
        rel.clear();
    }

    /** Drops what the block gives for this tool (logs, saplings, sticks, apples...) at a free spot near {@code at}. */
    static void dropBlock(ServerLevel level, BlockState state, BlockPos was, BlockPos at, Player player, ItemStack tool) {
        BlockPos spot = freeSpot(level, at);
        for (ItemStack stack : Block.getDrops(state, level, was, null, player, tool)) {
            if (stack.isEmpty()) continue;
            Block.popResource(level, spot, stack);
        }
    }

    private static BlockPos freeSpot(ServerLevel level, BlockPos at) {
        if (!level.isLoaded(at)) return at;
        BlockPos p = at;
        for (int i = 0; i < 8; i++) {
            if (level.getBlockState(p).getCollisionShape(level, p).isEmpty()) return p;
            p = p.above();
        }
        return level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at);
    }

    // ------------------------------------------------------------------ saving and syncing

    @Override
    protected void defineSynchedData() {}

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        origin = BlockPos.of(tag.getLong("Origin"));
        fall = Direction.from3DDataValue(tag.getInt("Fall"));
        fallTicks = tag.getInt("FallTicks");
        tool = ItemStack.of(tag.getCompound("Tool"));
        if (tag.hasUUID("Owner")) owner = tag.getUUID("Owner");
        int[] ids = tag.getIntArray("States");
        long[] pos = tag.getLongArray("Rel");
        states.clear();
        rel.clear();
        for (int i = 0; i < ids.length && i < pos.length; i++) {
            states.add(Block.stateById(ids[i]));
            rel.add(BlockPos.of(pos[i]));
        }
        tickCount = Math.min(tag.getInt("Age"), fallTicks + BOUNCE);
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        tag.putLong("Origin", origin.asLong());
        tag.putInt("Fall", fall.get3DDataValue());
        tag.putInt("FallTicks", fallTicks);
        tag.put("Tool", tool.save(new CompoundTag()));
        if (owner != null) tag.putUUID("Owner", owner);
        tag.putIntArray("States", states.stream().mapToInt(Block::getId).toArray());
        tag.putLongArray("Rel", rel.stream().mapToLong(BlockPos::asLong).toArray());
        tag.putInt("Age", tickCount);
    }

    @Override
    public void writeSpawnData(FriendlyByteBuf buf) {
        buf.writeBlockPos(origin);
        buf.writeByte(fall.get3DDataValue());
        buf.writeVarInt(fallTicks);
        buf.writeVarInt(tickCount);
        buf.writeVarInt(states.size());
        for (int i = 0; i < states.size(); i++) {
            BlockPos r = rel.get(i);
            buf.writeByte(r.getX());
            buf.writeByte(r.getY());
            buf.writeByte(r.getZ());
            buf.writeVarInt(Block.getId(states.get(i)));
        }
    }

    @Override
    public void readSpawnData(FriendlyByteBuf buf) {
        origin = buf.readBlockPos();
        fall = Direction.from3DDataValue(buf.readByte());
        fallTicks = buf.readVarInt();
        tickCount = buf.readVarInt();
        int n = buf.readVarInt();
        states.clear();
        rel.clear();
        for (int i = 0; i < n; i++) {
            rel.add(new BlockPos(buf.readByte(), buf.readByte(), buf.readByte()));
            states.add(Block.stateById(buf.readVarInt()));
        }
    }

    @Override
    public Packet<ClientGamePacketListener> getAddEntityPacket() {
        return NetworkHooks.getEntitySpawningPacket(this);
    }

    @Override
    public boolean isPickable() { return false; }

    @Override
    public boolean isPushable() { return false; }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) { return distance < 160 * 160; }
}
