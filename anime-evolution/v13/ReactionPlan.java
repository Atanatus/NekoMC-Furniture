package nekomc.vida;
import java.util.*;
import static nekomc.vida.RoutePlan.*;
final class ReactionPlan {
    enum Temperament { HUIDA, DEFENSA, ARMADO }
    static final int WINDOW=200, MAX_WINDOW=300, MAX_STRIKES=4, STRIKE_INTERVAL=25, HIT_INTERVAL=10;
    static final double MAX_PURSUIT=9, REACH=2.35;
    static Temperament choose(Role role,int roll){
        if(roll<0||roll>=100)throw new IllegalArgumentException("roll");
        int flee=switch(role){case PEATON->60;case OCIO->65;case EMPLEADO,COMERCIO->80;case SEGURIDAD->15;};
        int armed=switch(role){case PEATON->10;case OCIO->5;case EMPLEADO,COMERCIO->2;case SEGURIDAD->35;};
        return roll<flee?Temperament.HUIDA:roll>=100-armed?Temperament.ARMADO:Temperament.DEFENSA;
    }
    static Cell next(Route route, Cell self, Cell attacker, boolean flee) {
        int i=route.cells().indexOf(self);
        if(i<0)return self;
        Cell best=self;double score=self.dist2(attacker);
        for(int j: new int[]{i-1,i+1}){
            if(j<0||j>=route.cells().size())continue;
            Cell c=route.cells().get(j);double s=c.dist2(attacker);
            if(flee?s>score:s<score){best=c;score=s;}
        }
        return best;
    }
    static final class Session {
        final UUID target;final long started;long until,lastHit,nextStrike;int strikes;
        Session(UUID target,long now){this.target=target;started=now;until=now+WINDOW;lastHit=now;nextStrike=now+15;}
        boolean refresh(UUID attacker,long now){
            if(!target.equals(attacker)||now-lastHit<HIT_INTERVAL||!active(now))return false;
            lastHit=now;until=Math.min(started+MAX_WINDOW,now+WINDOW);return true;
        }
        boolean active(long now){return now<until;}
        boolean canStrike(long now,double distance,boolean visible){
            return active(now)&&strikes<MAX_STRIKES&&now>=nextStrike&&distance<=REACH&&visible;
        }
        boolean strike(long now,double distance,boolean visible){
            if(!canStrike(now,distance,visible))return false;
            strikes++;nextStrike=now+STRIKE_INTERVAL;return true;
        }
    }
}
