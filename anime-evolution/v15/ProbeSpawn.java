package nekomc.vida;
import java.util.*;
import static nekomc.vida.RoutePlan.*;
import static nekomc.vida.SpawnPlan.*;
public final class ProbeSpawn{
 static int n;
 static void ok(boolean b){if(!b)throw new AssertionError("check "+(n+1));n++;}
 static Point p(String w,double x,double z){return new Point(w,x+.5,63,z+.5);}
 static Route line(int from,int to){return new Route("sample","public_test",Role.PEATON,Mode.WALK,0,List.of(new Cell(from,63,0),new Cell(to,63,0)));}
 public static void main(String[] args){
  Route r=line(0,63);
  // Midpoint 32 is over 44 blocks away, endpoint within 44.
  var c=choose(r,List.of(p("public_test",-18,0)),List.of()).orElseThrow();
  ok(c.cell().x()==0);ok(c.distance2()==324);ok(r.contains(c.cell()));ok(r.spawn().dist2(new Cell(-18,63,0))>RADIUS*RADIUS);
  c=choose(r,List.of(p("public_test",32,0)),List.of()).orElseThrow();
  ok(c.distance2()==144);ok(c.cell().x()==20); // midpoint cannot spawn atop observer
  c=choose(r,List.of(p("public_test",32,0)),List.of(p("public_test",20,0))).orElseThrow();
  ok(c.cell().x()==44);ok(c.distance2()==144);
  c=choose(r,List.of(p("public_test",32,0)),List.of(p("another_world",20,0))).orElseThrow();
  ok(c.cell().x()==20);
  ok(choose(r,List.of(p("another_world",32,0)),List.of()).isEmpty());
  ok(choose(r,List.of(),List.of()).isEmpty());
  ok(choose(r,List.of(p("public_test",-45,0)),List.of()).isEmpty());
  ok(choose(r,List.of(p("public_test",-44,0)),List.of()).isPresent());
  Route post=new Route("post","public_test",Role.EMPLEADO,Mode.POST,0,List.of(new Cell(0,63,0)));
  ok(choose(post,List.of(p("public_test",0,0)),List.of()).isEmpty());
  ok(choose(post,List.of(p("public_test",3,0)),List.of()).isPresent());
  ok(choose(post,List.of(p("public_test",12,0)),List.of(p("public_test",6,0))).isEmpty());
  ok(choose(post,List.of(p("public_test",12,0)),List.of(p("public_test",7,0))).isPresent());
  ok(choose(post,List.of(p("public_test",12,0)),List.of(p("another_world",0,0))).isPresent());
  ok(choose(post,List.of(new Point("public_test",.5,120,.5)),List.of()).isEmpty());
  Route corner=new Route("corner","public_test",Role.PEATON,Mode.WALK,0,List.of(new Cell(0,63,0),new Cell(10,63,0),new Cell(10,63,10)));
  Random random=new Random(42);
  for(int i=0;i<200;i++){
    Point user=p("public_test",random.nextInt(90)-40,random.nextInt(90)-40);
    Point npc=p("public_test",random.nextInt(20),random.nextInt(20));
    var chosen=choose(corner,List.of(user),List.of(npc));
    if(chosen.isPresent()){
      Choice x=chosen.get();ok(corner.contains(x.cell()));ok(x.distance2()>=9&&x.distance2()<=RADIUS*RADIUS);ok(npc.distance2(corner.world(),x.cell())>=SEPARATION*SEPARATION);
      ok(chosen.equals(choose(corner,List.of(user),List.of(npc))));
      // No eligible cell has a better score.
      for(Cell q:corner.cells()){double dist=user.distance2(corner.world(),q);if(dist>=9&&dist<=RADIUS*RADIUS&&npc.distance2(corner.world(),q)>=SEPARATION*SEPARATION)ok(x.score()<=Math.abs(Math.sqrt(dist)-PREFERRED)+1e-10);}
    }
  }
  ok(canAdd(9,4,Role.PEATON));ok(!canAdd(10,0,Role.OCIO));ok(!canAdd(4,5,Role.PEATON));
  System.out.println("PASS spawn geometry "+n+" checks");
 }
}

