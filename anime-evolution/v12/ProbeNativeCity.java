package nekomc.furniture;
import java.nio.file.*;
import java.util.*;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
public final class ProbeNativeCity {
 public static void main(String[] args)throws Exception{
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  Set<String> states=new TreeSet<>();
  int plans=0,blocks=0,pieces=0;
  if(args.length>0){
   try(var paths=Files.list(Path.of(args[0]))){
    for(Path p:paths.filter(x->x.getFileName().toString().endsWith(".tsv")).sorted().toList()){
     var plan=CityWorksPlan.read(p);plans++;blocks+=plan.edits().size();pieces+=plan.pieces().size();
     for(var e:plan.edits()){states.add(e.expected());states.add(e.next());}
    }
   }
  }else{
   states.addAll(List.of("minecraft:air","minecraft:polished_deepslate_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]","minecraft:polished_deepslate_wall[waterlogged=true]"));
  }
  for(String s:states)BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK,s,false);
  Bootstrap.realStdoutPrintln("PASS: "+plans+" plans; "+blocks+" edits; "+pieces+" pieces; "+states.size()+" distinct native states parsed by Paper registry");
 }
}
