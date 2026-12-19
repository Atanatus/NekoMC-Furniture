import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.core.BlockPos;
public class ProbeEclipse {
 public static void main(String[] args) {
  SharedConstants.tryDetectVersion();
  Bootstrap.bootStrap();
  var state=BuiltInRegistries.BLOCK.getValue(Identifier.parse("minecraft:waxed_exposed_cut_copper_slab")).defaultBlockState();
  var floor=state.setValue(SlabBlock.TYPE, SlabType.DOUBLE).setValue(SlabBlock.WATERLOGGED, false);
  if(!floor.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE,BlockPos.ZERO)
    ||state.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE,BlockPos.ZERO))
    throw new AssertionError("Unexpected slab collision");
  System.out.println("PASS: native dry double state and full block collision: "+floor);
 }
}

