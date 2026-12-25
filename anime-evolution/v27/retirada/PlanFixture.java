package nekomc.retirada;
import java.util.*;
public final class PlanFixture {
 private static int checked;
 static void expect(boolean v,String explanation){if(!v)throw new AssertionError(explanation);checked++;}
 static void reject(String... lines){try{Plan.parse(List.of(lines));throw new AssertionError("invalid plan accepted");}catch(IllegalArgumentException ex){checked++;}}
 public static void main(String[] args){
  String header="H\tfixture_world\t0\t0\t0\t2\t2\t2";
  String first="F\tfixture_chair\t0\t1\t1\t0";
  String second="F\tfixture_lamp\t2\t2\t2\t3";
  Plan plan=Plan.parse(List.of("# synthetic",header,first,"",second));
  expect(plan.pieces().size()==2,"count");expect(plan.world().equals("fixture_world"),"world");expect(plan.contains(new Pos(0,0,0)),"lower inclusive");expect(plan.contains(new Pos(2,2,2)),"upper inclusive");expect(!plan.contains(new Pos(-1,0,0)),"outside");
  reject(header,first,first);reject(header,"F\tfixture\t3\t0\t0\t0");reject(header,"F\tfixture\t0\t0\t0\t4");reject(header,"F\t../bad\t0\t0\t0\t0");reject(header);reject(first);reject(header,"B\t0\t0\t0\tair");reject(header,header,first);reject("H\tw\t3\t0\t0\t2\t2\t2",first);reject("H\tw\t0\t0\t0\t129\t2\t2",first);reject(header,"F\tfixture\tfoo\t0\t0\t0");
  Map<Pos,String> observed=new HashMap<>();plan.pieces().forEach((a,b)->observed.put(a,b.id()));List<String> errors=new ArrayList<>();Plan.compare(plan.pieces(),observed,errors);expect(errors.isEmpty(),"exact accepted");
  for(Piece piece:plan.pieces().values()){for(boolean absent:new boolean[]{true,false}){var bad=new HashMap<>(observed);if(absent)bad.remove(piece.pos());else bad.put(piece.pos(),"wrong");errors.clear();Plan.compare(plan.pieces(),bad,errors);expect(errors.size()==1,"missing or mismatched root blocks apply");}}
  for(int x=0;x<3;x++)for(int y=0;y<3;y++)for(int z=0;z<3;z++){Pos extra=new Pos(x,y,z);if(!observed.containsKey(extra)){var bad=new HashMap<>(observed);bad.put(extra,"extra");errors.clear();Plan.compare(plan.pieces(),bad,errors);expect(errors.size()==1,"extra blocks apply");}}
  expect(Plan.token(List.of("synthetic-1","synthetic-2")).equals(Plan.token(List.of("synthetic-2","synthetic-1"))),"order stable");expect(!Plan.token(List.of("synthetic-1","synthetic-2")).equals(Plan.token(List.of("synthetic-1","synthetic-3"))),"changed identity invalidates token");
  System.out.println("PASS generic synthetic assertions="+checked);
 }
}
