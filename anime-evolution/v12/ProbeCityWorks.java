package nekomc.furniture;
import java.nio.file.*;
public class ProbeCityWorks {
 public static void main(String[] args)throws Exception{
  Path d=Files.createTempDirectory("cityworks-probe-");Path p=d.resolve("one.tsv");
  String head="H\tworld\t0\t0\t0\t10\t10\t10\n";
  Files.writeString(p,head+"B\t1\t2\t3\tminecraft:air\tminecraft:stone\nF\tmetro_ceo_chair\t2\t3\t4\t1\n");
  var plan=CityWorksPlan.read(p);if(plan.edits().size()!=1||plan.pieces().size()!=1)throw new AssertionError();
  for(String row:new String[]{"B\t11\t2\t3\tminecraft:air\tminecraft:stone\n","F\t../../file\t2\t3\t4\t1\n","F\tchair\t2\t3\t4\t5\n","B\t1\t2\t3\tminecraft:air\tminecraft:stone\nB\t1\t2\t3\tminecraft:stone\tminecraft:air\n"}){
   Files.writeString(p,head+row);boolean failed=false;try{CityWorksPlan.read(p);}catch(IllegalArgumentException e){failed=true;}if(!failed)throw new AssertionError(row);
  }
  Files.delete(p);Files.delete(d);System.out.println("PASS: plan bounds, invalid path, rotations and duplicate edits");
 }
}