import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.core.BlockPos;
public class ProbeFabrica {
 public static void main(String[] args) {
 SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
 for(String name : new String[]{"minecraft:chiseled_cinnabar","minecraft:cinnabar_bricks","minecraft:polished_cinnabar","minecraft:chiseled_sulfur","minecraft:sulfur_bricks","minecraft:polished_sulfur","minecraft:chiseled_soulshale","minecraft:chiseled_resin_bricks","minecraft:chiseled_red_sandstone","minecraft:smooth_red_sandstone","minecraft:chiseled_quartz_block","minecraft:quartz_bricks","minecraft:smooth_quartz","minecraft:magenta_concrete","minecraft:pink_concrete","minecraft:lime_concrete","minecraft:orange_concrete","minecraft:cyan_concrete","minecraft:green_concrete","minecraft:purple_concrete","minecraft:brown_concrete"}){
 var block=BuiltInRegistries.BLOCK.getValue(Identifier.parse(name)); var s=block.defaultBlockState();
 if(s.isAir() || block.getStateDefinition().getPossibleStates().size()!=1 || !s.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE,BlockPos.ZERO) || s.getLightEmission()!=0) throw new AssertionError(name);
 }
 new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out),true).println("PASS: 21 full-collision native blocks, non-emissive.");
 }
}