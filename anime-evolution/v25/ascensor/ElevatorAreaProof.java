package nekomc.elevator;
import java.util.*;
import org.bukkit.util.BoundingBox;
public final class ElevatorAreaProof {
 static int n;
 static void ok(boolean b){n++;if(!b)throw new AssertionError("case "+n);}
 static void bad(Runnable r){n++;try{r.run();throw new AssertionError("Expected validation");}catch(IllegalArgumentException ex){}}
 public static void main(String[] args){
  var legacy=new Elevator.Area(0,100,0,Elevator.Side.NORTE,3);
  ok(legacy.levels().equals(List.of(100,104,108)));ok(legacy.journeyTicks(0,1)==44);ok(legacy.journeyTicks(0,2)==70);
  var a=Elevator.Area.explicit(100,200,Elevator.Side.SUR,"0,8,15,22,29");
  ok(a.stops()==5&&a.width()==4&&a.depth()==6&&a.top()==32);
  ok(a.levels().equals(List.of(0,8,15,22,29)));ok(a.floor(4)==29);ok(a.gx()==100&&a.gz()==206&&a.gw()==4&&a.gd()==1);
  for(int i=0;i<a.stops();i++){var cells=new ArrayList<Elevator.Pos>();a.gate(i,cells::add);ok(cells.size()==12);for(var p:cells)ok(p.y()>=a.floor(i)+1&&p.y()<=a.floor(i)+3&&p.z()==206);}
  ok(a.landing(15)&&!a.landing(16));ok(a.validWorld(-64,320)&&!a.validWorld(1,320));ok(a.journeyTicks(0,4)>a.journeyTicks(0,1));
  ok(a.sameSpace(new Elevator.Area(100,16,200,Elevator.Side.SUR,2)));ok(!a.sameSpace(new Elevator.Area(110,16,200,Elevator.Side.SUR,2)));
  for(String list:List.of("54","54,55","54,54","54,70,60","54,71","54,62,69,76,83,90,96","54,62,","54,abc","54, 62","99999,100000"))bad(()->Elevator.Area.explicit(100,200,Elevator.Side.SUR,list));
  var l=new Elevator.Lift("fixture",UUID.randomUUID(),a,0);ok(l.buttons.length==6&&l.cabin.length==6&&l.hall.length==6);
  for(int from=0;from<a.stops();from++)for(int to=0;to<a.stops();to++){int duration=a.journeyTicks(from,to);ok(duration>=44&&duration<=600);double last=a.floor(from);for(int i=1;i<=duration;i++){double p=a.floor(from)+(a.floor(to)-a.floor(from))*Elevator.progress((double)i/duration);ok(Double.isFinite(p));ok(to>=from?p>=last-1e-8:p<=last+1e-8);last=p;}ok(Math.abs(last-a.floor(to))<.0001);}
  System.out.println("PASS "+n+" geometry, legacy and progressive movement checks; no Paper runtime");
 }
}
