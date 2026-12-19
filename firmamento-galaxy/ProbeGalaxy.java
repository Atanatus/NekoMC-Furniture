
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.core.BlockPos;
public class ProbeGalaxy {
 public static void main(String[] args) {
  SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
  var block=BuiltInRegistries.BLOCK.getValue(Identifier.parse("minecraft:cut_red_sandstone"));
  var s=block.defaultBlockState();
  if(s.isAir()||block.getStateDefinition().getPossibleStates().size()!=1||!s.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE,BlockPos.ZERO)||s.getLightEmission()!=0)throw new AssertionError("Unexpected carrier");
  new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out),true).println("PASS: native full block; zero emitted world light.");
 }
}
