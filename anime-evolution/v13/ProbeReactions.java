package nekomc.vida;
import java.util.*;
import static nekomc.vida.RoutePlan.*;
import static nekomc.vida.ReactionPlan.*;
public final class ProbeReactions {
 static int n;
 static void check(boolean b){n++;if(!b)throw new AssertionError("reaction "+n);}
 public static void main(String[] args){
  for(Role role:Role.values()){
    EnumMap<Temperament,Integer> count=new EnumMap<>(Temperament.class);
    for(int i=0;i<100;i++)count.merge(choose(role,i),1,Integer::sum);
    check(count.size()==3);check(count.values().stream().mapToInt(Integer::intValue).sum()==100);
    check(count.get(Temperament.HUIDA)>count.get(Temperament.ARMADO)||role==Role.SEGURIDAD);
    if(role==Role.PEATON){check(count.get(Temperament.HUIDA)==60);check(count.get(Temperament.DEFENSA)==30);check(count.get(Temperament.ARMADO)==10);}
  }
  Cell a=new Cell(0,63,0),b=new Cell(8,63,0),c=new Cell(8,63,5);
  Route r=new Route("test","world",Role.PEATON,Mode.WALK,0,List.of(a,b,c));
  Cell p=new Cell(4,63,0),q=new Cell(2,63,0);
  check(next(r,p,q,true).equals(new Cell(5,63,0)));check(next(r,p,q,false).equals(new Cell(3,63,0)));
  check(next(r,b,new Cell(5,63,0),true).equals(new Cell(8,63,1)));
  check(next(r,c,a,true).equals(c));check(r.contains(next(r,c,a,false)));
  Route post=new Route("post","world",Role.SEGURIDAD,Mode.POST,0,List.of(a));check(next(post,a,b,true).equals(a));
  UUID owner=UUID.randomUUID(),other=UUID.randomUUID();Session s=new Session(owner,0);
  check(!s.refresh(other,12));check(!s.refresh(owner,5));check(s.refresh(owner,12));
  check(!s.strike(14,1,true));check(!s.strike(15,3,true));check(!s.strike(15,1,false));
  for(int t=15;t<=90;t+=25)check(s.strike(t,2,true));
  check(!s.strike(115,1,true));check(s.strikes==4);
  check(s.refresh(owner,190));check(s.until==300);check(!s.active(300));check(!s.refresh(owner,301));
  System.out.println("PASS "+n+" checks: temperament, verified adjacent route, stationary fallback, target isolation, range, cooldown, duration, attack cap");
 }
}
