package nekomc.vida;

import java.io.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.plugin.java.JavaPlugin;
import io.papermc.paper.event.entity.EntityMoveEvent;

public final class Vida extends JavaPlugin implements Listener {
    static final int CAP=10, RADIUS=48, LEAVE=62, SEPARATION=9;
    static final String WORLD="world_20261213_171300";
    static final int Y=63;
    enum Zone {
        puerto(5,Set.of(Material.GRAY_CONCRETE_POWDER,Material.GRAY_CONCRETE,Material.LIGHT_GRAY_CONCRETE)),
        faro(2,Set.of(Material.GRAY_CONCRETE)),
        barrio(4,Set.of(Material.GRAY_CONCRETE,Material.SMOOTH_STONE)),
        puente(2,Set.of(Material.STONE_BRICKS,Material.SMOOTH_STONE));
        final int cap;
        final Set<Material> floor;
        Zone(int cap,Set<Material> floor){this.cap=cap;this.floor=floor;}
    }
    record Route(Zone zone,int x1,int z1,int x2,int z2) {
        Route {
            if(x1>x2||z1>z2||(x1!=x2&&z1!=z2)||x2-x1+z2-z1<8||x2-x1+z2-z1>16)
                throw new IllegalArgumentException("Invalid route");
        }
        boolean contains(int x,int y,int z){return y==Y&&x>=x1&&x<=x2&&z>=z1&&z<=z2;}
        Location point(World w,int i){return new Location(w,x1+.5+(x1==x2?0:i),Y,z1+.5+(z1==z2?0:i));}
        int len(){return x2-x1+z2-z1;}
        Location end(World w, boolean forward){return point(w,forward?len():0);}
    }
    static class Walker {
        final Villager villager; final Route route;
        boolean forward; int stuck; double lastX,lastZ; int pause;
        Walker(Villager v,Route r, boolean forward){this.villager=v;this.route=r;this.forward=forward;lastX=v.getX();lastZ=v.getZ();}
    }
    final Map<UUID,Walker> walkers=new HashMap<>();
    final Map<Route,Long> cooldown=new HashMap<>();
    final Random random=new Random();
    List<Route> routes=List.of();
    boolean enabled;
    long step;

    static List<Route> parse(InputStream input) throws IOException {
        if(input==null)throw new IOException("Missing routes.csv");
        List<Route> all=new ArrayList<>();
        try(BufferedReader reader=new BufferedReader(new InputStreamReader(input,java.nio.charset.StandardCharsets.UTF_8))){
            for(String s;(s=reader.readLine())!=null;){
                if(s.isBlank()||s.startsWith("#"))continue;
                String[] a=s.split(",");
                if(a.length!=5)throw new IOException("Invalid route: "+s);
                all.add(new Route(Zone.valueOf(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]),Integer.parseInt(a[3]),Integer.parseInt(a[4])));
            }
        }
        if(all.isEmpty()||new HashSet<>(all).size()!=all.size())throw new IOException("Empty or duplicate routes");
        return List.copyOf(all);
    }
    @Override public void onEnable() {
        try{routes=parse(getResource("routes.csv"));}catch(Exception e){
            getLogger().severe("Rutas no cargadas: "+e.getMessage());getServer().getPluginManager().disablePlugin(this);return;
        }
        enabled=getConfig().getBoolean("enabled",true);
        getServer().getPluginManager().registerEvents(this,this);
        getServer().getScheduler().runTaskTimer(this,this::tick,40,40);
        getLogger().info("NekoMC Vida: "+routes.size()+" rutas peatonales; mundo "+WORLD);
    }
    @Override public void onDisable(){clear();}
    void clear(){walkers.values().forEach(w->w.villager.remove());walkers.clear();}
    static double distance2(Location a, Location b){
        double x=a.getX()-b.getX(), y=a.getY()-b.getY(), z=a.getZ()-b.getZ();return x*x+y*y+z*z;
    }
    static double closest(Location a,List<Location> users){return users.stream().mapToDouble(u->distance2(a,u)).min().orElse(Double.POSITIVE_INFINITY);}
    static boolean safe(Route r, Location l){
        World w=l.getWorld(); int x=l.getBlockX(), y=l.getBlockY(), z=l.getBlockZ();
        if(!r.contains(x,y,z)||!w.isChunkLoaded(x>>4,z>>4))return false;
        Block floor=w.getBlockAt(x,y-1,z);
        return r.zone.floor.contains(floor.getType())&&w.getBlockAt(x,y,z).getType().isAir()&&w.getBlockAt(x,y+1,z).getType().isAir();
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void move(EntityMoveEvent e){
        Walker walker=walkers.get(e.getEntity().getUniqueId());
        if(walker!=null&&e.hasChangedBlock()&&!safe(walker.route,e.getTo()))e.setCancelled(true);
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void interact(PlayerInteractEntityEvent e){if(walkers.containsKey(e.getRightClicked().getUniqueId()))e.setCancelled(true);}

    private void tick(){
        step++;
        World world=Bukkit.getWorld(WORLD);
        if(!enabled||world==null){if(!walkers.isEmpty())clear();return;}
        List<Location> users=world.getPlayers().stream().filter(p->p.getGameMode()!=GameMode.SPECTATOR).map(Player::getLocation).toList();
        EnumMap<Zone,Integer> count=new EnumMap<>(Zone.class);
        Set<Route> used=new HashSet<>();
        for(Iterator<Walker> it=walkers.values().iterator();it.hasNext();){
            Walker a=it.next(); Villager v=a.villager; Route r=a.route;
            Location here=v.getLocation();
            if(!v.isValid()||closest(here,users)>LEAVE*LEAVE||!safe(r,here)||a.stuck>=4){
                v.remove();it.remove();cooldown.put(r,step+8);continue;
            }
            used.add(r);count.merge(r.zone,1,Integer::sum);
            double diff=(here.getX()-a.lastX)*(here.getX()-a.lastX)+(here.getZ()-a.lastZ)*(here.getZ()-a.lastZ);
            a.lastX=here.getX();a.lastZ=here.getZ();
            Location target=r.end(world,a.forward);
            if(distance2(here,target)<1.7){
                a.forward=!a.forward;v.getPathfinder().stopPathfinding();a.pause=random.nextInt(2);a.stuck=0;continue;
            }
            if(a.pause>0){a.pause--;continue;}
            if(diff<.12)a.stuck++;else a.stuck=0;
            if(safe(r,target)&&!v.getPathfinder().hasPath())v.getPathfinder().moveTo(target,.66);
        }
        if(walkers.size()>=CAP||users.isEmpty())return;
        List<Route> candidates=routes.stream().filter(r->!used.contains(r)&&count.getOrDefault(r.zone,0)<r.zone.cap)
            .filter(r->cooldown.getOrDefault(r,0L)<=step).filter(r->closest(r.point(world,r.len()/2),users)<=RADIUS*RADIUS)
            .sorted(Comparator.comparingDouble(r->closest(r.point(world,r.len()/2),users))).toList();
        int inspected=0;
        for(Route r:candidates){
            Location spawn=r.point(world,r.len()/2);
            if(closest(spawn,users)<16||walkers.values().stream().anyMatch(a->distance2(a.villager.getLocation(),spawn)<SEPARATION*SEPARATION))continue;
            if(++inspected>8)break;
            boolean ok=true;
            for(int i=0;i<=r.len();i++)if(!safe(r,r.point(world,i))){ok=false;break;}
            if(!ok){cooldown.put(r,step+10);continue;}
            Villager v=world.spawn(spawn,Villager.class,x->{
                x.setPersistent(false);x.setInvulnerable(true);x.setCollidable(false);x.setCanPickupItems(false);
                x.setRemoveWhenFarAway(false);
                x.setVillagerType(random.nextBoolean()?Villager.Type.PLAINS:Villager.Type.SAVANNA);
                Villager.Profession[] looks=switch(r.zone){
                    case puerto,puente->new Villager.Profession[]{Villager.Profession.TOOLSMITH,Villager.Profession.MASON,Villager.Profession.FISHERMAN};
                    case faro,barrio->new Villager.Profession[]{Villager.Profession.CARTOGRAPHER,Villager.Profession.SHEPHERD,Villager.Profession.NITWIT};
                };
                x.setProfession(looks[random.nextInt(looks.length)]);
                x.getPathfinder().setCanOpenDoors(false);x.getPathfinder().setCanPassDoors(false);x.getPathfinder().setCanFloat(false);
            });
            if(v.isValid())walkers.put(v.getUniqueId(),new Walker(v,r,random.nextBoolean()));
            break; // At most one new entity every two seconds across the entire server.
        }
    }
    @Override public boolean onCommand(CommandSender who,Command c,String label,String[] args){
        if(!who.hasPermission("nekomc.vida.admin"))return true;
        if(args.length==1&&(args[0].equalsIgnoreCase("on")||args[0].equalsIgnoreCase("off"))){
            enabled=args[0].equalsIgnoreCase("on");getConfig().set("enabled",enabled);saveConfig();
            if(!enabled)clear();
        }else if(args.length!=0&&!(args.length==1&&args[0].equalsIgnoreCase("estado"))){
            who.sendMessage("/vidaurbana [estado|on|off]");return true;
        }
        who.sendMessage("Vida urbana "+(enabled?"activa":"apagada")+": "+walkers.size()+"/"+CAP+" peatones, "+routes.size()+" rutas.");
        for(Zone z:Zone.values())who.sendMessage(z.name()+": "+walkers.values().stream().filter(a->a.route.zone==z).count()+"/"+z.cap);
        return true;
    }
}

