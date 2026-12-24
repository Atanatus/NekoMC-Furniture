package nekomc.vida;
import java.io.*;
import java.util.*;
import static nekomc.vida.RoutePlan.*;
public final class ProbeRoutes{
 static int n;
 static void check(boolean t){n++;if(!t)throw new AssertionError("check "+n);}
 static void reject(Runnable r){boolean bad=false;try{r.run();}catch(IllegalArgumentException e){bad=true;}check(bad);}
 static Route walk(List<Cell> p){return new Route("route_test","test_world",Role.PEATON,Mode.WALK,0,p);}
 static List<Route> parse(String text)throws IOException{return RoutePlan.parse(new ByteArrayInputStream(text.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 public static void main(String[] args)throws Exception{
    Cell a=new Cell(0,63,0),b=new Cell(8,63,0),c=new Cell(8,63,6);
    Route r=walk(List.of(a,b,c));
    check(r.cells().size()==15);check(r.contains(b));check(!r.contains(new Cell(7,63,1)));check(!r.contains(new Cell(8,64,0)));
    check(r.targets().contains(b));check(r.targets().getFirst().equals(a));check(r.targets().getLast().equals(c));
    for(int i=1;i<r.targets().size();i++)check(r.cells().indexOf(r.targets().get(i))-r.cells().indexOf(r.targets().get(i-1))<=5);
    Cell beforeTurn=new Cell(7,63,0);check(r.targets().get(nextTarget(r,beforeTurn,true)).equals(b));
    Cell afterTurn=new Cell(8,63,1);check(r.targets().get(nextTarget(r,afterTurn,false)).equals(b));
    Route post=new Route("post_test","test_world",Role.EMPLEADO,Mode.POST,90,List.of(c));check(post.cells().size()==1);check(post.spawn().equals(c));
    check(parse("# empty\n").isEmpty());check(parse(r.csv()+"\n"+post.csv()).size()==2);
    boolean duplicate=false;try{parse(r.csv()+"\n"+r.csv());}catch(IOException e){duplicate=true;}check(duplicate);
    reject(()->walk(List.of(a,new Cell(3,63,3))));
    reject(()->walk(List.of(a,new Cell(3,64,0))));
    reject(()->walk(List.of(a,new Cell(2,63,0))));
    reject(()->walk(List.of(a,new Cell(100,63,0))));
    reject(()->walk(List.of(a,b,a)));reject(()->new Route("bad id","world",Role.PEATON,Mode.WALK,0,List.of(a,b)));
    reject(()->new Route("post_test","world",Role.EMPLEADO,Mode.POST,0,List.of(a,b)));
    check(!allowedFloor("GRAY_CONCRETE"));check(!allowedFloor("WHITE_CONCRETE"));check(!allowedFloor("WATER"));check(!allowedFloor("PETRIFIED_OAK_SLAB"));check(allowedFloor("SMOOTH_STONE"));
    check(CAP==10);check(canAdd(9,4,Role.PEATON));check(!canAdd(10,0,Role.PEATON));check(!canAdd(4,5,Role.PEATON));check(!canAdd(3,2,Role.SEGURIDAD));
    check(RADIUS<LEAVE);check(MAX_ROUTES==96);check(MAX_CELLS==64);
    if(args.length==1){List<Route> local=RoutePlan.parse(new FileInputStream(args[0]));check(!local.isEmpty());check(local.size()<=MAX_ROUTES);System.out.println("PASS local route CSV: "+local.size()+" routes");}
    System.out.println("PASS "+n+" checks: routes, corners, posts, caps, CSV, invalid geometry, sidewalk-only policy");
 }
}
