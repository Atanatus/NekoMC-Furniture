package nekomc.vida;
import java.util.*;
import static nekomc.vida.RoutePlan.*;

/** Geometry only. Does not access Bukkit or load chunks. */
final class SpawnPlan {
    static final double MIN=3, PREFERRED=12;
    record Point(String world,double x,double y,double z){
        Point {Objects.requireNonNull(world);if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z))throw new IllegalArgumentException("Invalid location");}
        double distance2(String w,Cell c){
            if(!world.equals(w))return Double.POSITIVE_INFINITY;
            double dx=x-(c.x()+.5),dy=y-c.y(),dz=z-(c.z()+.5);
            return dx*dx+dy*dy+dz*dz;
        }
    }
    record Choice(Cell cell,double distance2,double score,int midpointOffset){}
    static Optional<Choice> choose(Route route,List<Point> users,List<Point> occupied){
        if(users.isEmpty())return Optional.empty();
        Choice best=null;List<Cell> cells=route.cells();int mid=cells.size()/2;
        for(int i=0;i<cells.size();i++){
            Cell c=cells.get(i);double d=Double.POSITIVE_INFINITY;
            for(Point p:users)d=Math.min(d,p.distance2(route.world(),c));
            if(d<MIN*MIN||d>RADIUS*RADIUS)continue;
            boolean separated=true;
            for(Point p:occupied)if(p.distance2(route.world(),c)<SEPARATION*SEPARATION){separated=false;break;}
            if(!separated)continue;
            double score=Math.abs(Math.sqrt(d)-PREFERRED);
            Choice next=new Choice(c,d,score,Math.abs(i-mid));
            if(best==null||Comparator.comparingDouble(Choice::score).thenComparingInt(Choice::midpointOffset).compare(next,best)<0)best=next;
        }
        return Optional.ofNullable(best);
    }
}

