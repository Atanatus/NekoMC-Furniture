package nekomc.elevator;

import org.bukkit.*;
import org.bukkit.entity.*;
import java.util.*;

public final class ElevatorIntegration extends Elevator {
    World w;
    Lift lift;
    void need(boolean b,String why){if(!b)throw new IllegalStateException(why);}
    void checked(Runnable r){
        try{r.run();}catch(Throwable e){getLogger().severe("ELEVATOR_FIXTURE_FAIL "+e);e.printStackTrace();Bukkit.shutdown();}
    }
    void later(long n,Runnable r){Bukkit.getScheduler().runTaskLater(this,()->checked(r),n);}
    @Override public void onEnable(){super.onEnable();later(5,this::setup);}
    void setup(){
        w=Bukkit.getWorlds().getFirst();var a=new Area(44,100,44,Side.NORTE);
        need(a.width()==4&&a.depth()==6&&new Area(0,0,0,Side.OESTE).width()==6,"4x6 orientation");
        need(a.floor(1)-a.floor(0)==4,"rise");
        need(progress(0)==0&&progress(.5)==.5&&progress(1)==1,"interpolation");
        for(long k:chunks(a))w.getChunkAt(cx(k),cz(k));
        for(int cy=100;cy<=107;cy++)a.plane(cy,p->p.block(w).setType(Material.AIR,false));
        a.gate(0,p->p.block(w).setType(Material.AIR,false));a.gate(1,p->p.block(w).setType(Material.AIR,false));
        var b=w.getBlockAt(45,102,45);
        b.setType(Material.STONE,false);need(obstruction(w,a,false)!=null,"reject obstruction");b.setType(Material.AIR,false);
        lift=new Lift("fixture",w.getUID(),a,0);lifts.put(lift.id,lift);
        need(save()&&initialize(lift,w),"create");checkStop(0);
        need(!start(lift,0,Bukkit.getConsoleSender()),"ignore same stop");
        need(start(lift,1,Bukkit.getConsoleSender()),"go up");
        later(20,()->{
            need(lift.moving()&&lift.display!=null&&lift.display.isValid(),"animated display");
            need(lift.display.getLocation().getY()>100&&lift.display.getLocation().getY()<104,"animated between floors");
            need(w.getBlockAt(44,100,44).isEmpty()&&w.getBlockAt(44,104,44).isEmpty(),"both floors clear in motion");
            for(int i=0;i<2;i++)lift.a.gate(i,p->need(p.block(w).getType()==GATE,"gates close in travel"));
        });
        later(49,()->{checkStop(1);need(lift.tickets.isEmpty()&&ticketRefs.isEmpty(),"released chunks");need(start(lift,0,Bukkit.getConsoleSender()),"go down");
            later(49,()->{checkStop(0);need(start(lift,1,Bukkit.getConsoleSender()),"test abort");later(12,()->{
                finish(lift,true);checkStop(0);
                need(w.getBlockAt(43,106,43).isEmpty(),"surroundings unchanged");
                getLogger().info("ELEVATOR_FIXTURE_PASS stops gates travel timing abort chunks");
                Bukkit.shutdown();
            });});
        });
    }
    void checkStop(int s){
        need(lift.stop==s&&!lift.moving()&&lift.display==null,"state "+s+" actual "+lift.stop);
        for(int i=0;i<2;i++){
            boolean here=i==s;
            lift.a.plane(lift.a.floor(i),p->need(p.block(w).getType()==(here?FLOOR:Material.AIR),"floor "+p+" stop "+s));
            lift.a.gate(i,p->need(p.block(w).getType()==(here?Material.AIR:GATE),"gate "+p+" stop "+s));
        }
    }
}