
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.GlazedTerracottaBlock;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
public class ProbeBifaz {
 public static void main(String[] args) {
  SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
  var block=BuiltInRegistries.BLOCK.getValue(Identifier.parse("minecraft:magenta_glazed_terracotta"));
  if(!(block instanceof GlazedTerracottaBlock)||block.getStateDefinition().getPossibleStates().size()!=4)throw new AssertionError("Unexpected carrier");
  for(var face:new Direction[]{Direction.NORTH,Direction.EAST,Direction.SOUTH,Direction.WEST}) {
    var s=block.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING,face);
    if(s.getValue(BlockStateProperties.HORIZONTAL_FACING)!=face||!s.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE,BlockPos.ZERO))throw new AssertionError(face);
  }
  new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out),true).println("PASS: native full block and all four compass orientations");
 }
}
