
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.properties.*;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.core.BlockPos;
public class ProbeAceroFeria {
 static Block block(String id){return BuiltInRegistries.BLOCK.getValue(Identifier.parse("minecraft:"+id));}
 static boolean full(net.minecraft.world.level.block.state.BlockState b){return b.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE,BlockPos.ZERO);}
 public static void main(String[] args) {
  SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
  var solid=block("resin_bricks");
  var stairs=block("resin_brick_stairs");
  var slab=block("resin_brick_slab");
  var fence=block("crimson_fence");
  if(!full(solid.defaultBlockState()) || !(stairs instanceof StairBlock) || full(stairs.defaultBlockState())
    || !(slab instanceof SlabBlock) || full(slab.defaultBlockState())
    || !full(slab.defaultBlockState().setValue(SlabBlock.TYPE,SlabType.DOUBLE))
    || !(fence instanceof FenceBlock)
    || !fence.defaultBlockState().setValue(FenceBlock.EAST,true).setValue(FenceBlock.WEST,true).getValue(FenceBlock.WEST)
    || stairs.getStateDefinition().getPossibleStates().size()!=80)
   throw new AssertionError("Unexpected native shape / state");
  new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out),true).println("PASS: native full block, stairs, bottom+double slab, fence connections and collisions.");
 }
}
