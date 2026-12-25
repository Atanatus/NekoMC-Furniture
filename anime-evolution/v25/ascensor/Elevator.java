package nekomc.elevator;

import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Transformation;
import org.bukkit.util.Vector;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.function.Consumer;

public class Elevator extends JavaPlugin implements Listener {
    static final int RISE=4, TICKS=44, CLEAR=3, MAX_STOPS=6;
    static final Material FLOOR=Material.IRON_BLOCK, GATE=Material.TINTED_GLASS;
    final Map<String,Lift> lifts=new LinkedHashMap<>();
    final Map<UUID,Lift> riders=new HashMap<>();
    final Set<UUID> internal=new HashSet<>();
    Path file;
    static final String TEMP_GRAVITY_TAG="nekomc_ascensor_restore_gravity";
    record Ride(double x,double z,boolean restoreGravity) {}

    record Ticket(UUID world,long chunk) {}
    final Map<Ticket,Integer> ticketRefs=new HashMap<>();
    enum Side {
        NORTE(0,-1), SUR(0,1), ESTE(1,0), OESTE(-1,0);
        final int dx,dz;
        Side(int dx,int dz){this.dx=dx;this.dz=dz;}
    }
    record Pos(int x,int y,int z) {
        Block block(World w){return w.getBlockAt(x,y,z);}
        String encode(){ return x+","+y+","+z; }
        static Pos read(String s) {var a=s.split(",");if(a.length!=3)throw new IllegalArgumentException("coordenadas");return new Pos(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]));}
    }
    record Area(int x,int y,int z, Side side,int stops,List<Integer> levels) {
        Area {
            levels=List.copyOf(levels);
            if(side==null||stops<2||stops>MAX_STOPS||levels.size()!=stops||levels.getFirst()!=y
                    || Math.abs((long)x)>29_999_980L || Math.abs((long)z)>29_999_980L)throw new IllegalArgumentException("Invalid area");
            for(int i=1;i<levels.size();i++){long d=(long)levels.get(i)-levels.get(i-1);if(d<4||d>16)throw new IllegalArgumentException("Stop gap must be 4..16");}
            if((long)levels.getLast()-y>80||levels.getLast()>Integer.MAX_VALUE-CLEAR-1)throw new IllegalArgumentException("Shaft too tall");
        }
        Area(int x,int y,int z,Side side,int stops){this(x,y,z,side,stops,legacyLevels(y,stops));}
        Area(int x,int y,int z,Side side){this(x,y,z,side,2);}
        static List<Integer> legacyLevels(int y,int stops){
            if(stops<2||stops>MAX_STOPS)throw new IllegalArgumentException("Stop count");
            var list=new ArrayList<Integer>();for(int i=0;i<stops;i++)list.add(Math.addExact(y,RISE*i));return list;
        }
        boolean landing(int yy){return levels.contains(yy);}
        int journeyTicks(int from,int to){return Math.max(TICKS,18+(int)Math.round(Math.abs(floor(to)-floor(from))*6.5));}
        boolean validWorld(int min,int max){return y>=min&&top()<max;}
        static Area explicit(int x,int z,Side side,String csv){
            var parts=csv.split(",",-1);if(parts.length<2||parts.length>MAX_STOPS)throw new IllegalArgumentException("2..6 stops");
            var list=new ArrayList<Integer>();for(var part:parts){if(!part.matches("-?[0-9]{1,4}"))throw new IllegalArgumentException("Y");list.add(Integer.parseInt(part));}
            return new Area(x,list.getFirst(),z,side,list.size(),list);
        }
        int top(){return floor(stops-1)+CLEAR;}
        int next(int current){return (current+1)%stops;}
        // Four across the doorway, six along the direction of travel into the room.
        int width(){return side.dx==0?4:6;}
        int depth(){return side.dx==0?6:4;}
        int floor(int stop){return levels.get(stop);}
        boolean inside(double px,double pz){return px>=x && px<x+width() && pz>=z && pz<z+depth();}
        boolean contained(Pos p){return inside(p.x(),p.z())&&p.y()>=y&&p.y()<=top();}
        int gx(){return side.dx<0?x-1:side.dx>0?x+width():x;}
        int gz(){return side.dz<0?z-1:side.dz>0?z+depth():z;}
        int gw(){return side.dx==0?width():1;}
        int gd(){return side.dz==0?depth():1;}
        BoundingBox gateBox(int stop){int f=floor(stop)+1;return new BoundingBox(gx(),f,gz(),gx()+gw(),f+CLEAR,gz()+gd());}
        BoundingBox shaft(){return new BoundingBox(x,y,z,x+width(),top()+1,z+depth());}
        boolean sameSpace(Area other){return footprint().overlaps(other.footprint());}
        BoundingBox footprint(){return shaft().union(gateBox(0)).union(gateBox(stops-1));}
        void plane(int level,Consumer<Pos> each){for(int i=x;i<x+width();i++)for(int j=z;j<z+depth();j++)each.accept(new Pos(i,level,j));}
        void gate(int stop,Consumer<Pos> each){int f=floor(stop)+1;for(int a=gx();a<gx()+gw();a++)for(int b=gz();b<gz()+gd();b++)for(int k=f;k<f+CLEAR;k++)each.accept(new Pos(a,k,b));}
        boolean gateContains(Pos p,int stop){return gateBox(stop).contains(p.x(),p.y(),p.z());}
        boolean nearButton(Pos p,int stop){int h=p.y()-floor(stop);return h>=1&&h<=3&&p.x()>=gx()-1&&p.x()<=gx()+gw()&&p.z()>=gz()-1&&p.z()<=gz()+gd()&&!contained(p)&&!gateContains(p,stop);}
    }
    static double progress(double t){t=Math.max(0,Math.min(1,t));return t*t*(3-2*t);}
    static final class Lift {
        final String id; final UUID world; Area a;
        final Pos[] buttons=new Pos[MAX_STOPS];
        final Key[] cabin=new Key[MAX_STOPS], hall=new Key[MAX_STOPS];
        final Map<Integer,Visual> visuals=new HashMap<>();
        int stop, tick, target=-1;
        boolean ready, broken;
        BlockDisplay display;
        final List<Long> tickets=new ArrayList<>();
        final Map<UUID,Ride> occupants=new LinkedHashMap<>();
        double feet;
        Lift(String id,UUID world,Area a,int stop){this.id=id;this.world=world;this.a=a;this.stop=stop;}
        boolean moving(){return target>=0;}
    }
    @Override public void onEnable(){
        file=getDataFolder().toPath().resolve("ascensores.yml");
        try{
            if(Files.exists(file)){
                var yaml=new YamlConfiguration();yaml.load(file.toFile());var root=yaml.getConfigurationSection("ascensores");
                if(root!=null)for(String id:root.getKeys(false)){
                    var s=root.getConfigurationSection(id); if(s==null) continue;
                    var pos=Pos.read(s.getString("origen",""));
                    int count=s.getInt("plantas",2);
                    var side=Side.valueOf(s.getString("lado",""));
                    Area a;
                    if(s.contains("niveles")){
                        if(!s.isList("niveles"))throw new IllegalArgumentException("niveles invalid");
                        var raw=s.getList("niveles");if(raw==null||raw.stream().anyMatch(x->!(x instanceof Integer)))throw new IllegalArgumentException("niveles invalid");
                        var ys=s.getIntegerList("niveles");
                        a=new Area(pos.x(),pos.y(),pos.z(),side,count,ys);
                    }else{if(count!=2&&count!=3)throw new IllegalArgumentException("Legacy stop count");a=new Area(pos.x(),pos.y(),pos.z(),side,count);}
                    World actual=Bukkit.getWorld(UUID.fromString(s.getString("mundo","")));
                    if(actual!=null&&!a.validWorld(actual.getMinHeight(),actual.getMaxHeight()))throw new IllegalArgumentException("Shaft out of world");
                    var l=new Lift(id,UUID.fromString(s.getString("mundo","")),a,Math.clamp(s.getInt("parada"),0,a.stops-1));
                    for(int i=0;i<a.stops;i++){
                        var b=s.getString("boton"+i);if(b!=null)l.buttons[i]=Pos.read(b);
                        var in=s.getString("interior"+i);if(in!=null)l.cabin[i]=Key.read(in);
                        var out=s.getString("exterior"+i);if(out!=null)l.hall[i]=Key.read(out);
                    }
                    lifts.put(id,l);
                }
            }
        }catch(Exception e){getLogger().severe("No se pudo leer ascensores.yml; desactivado sin tocar bloques: "+e);getServer().getPluginManager().disablePlugin(this);return;}
        getServer().getPluginManager().registerEvents(this,this);
        getServer().getScheduler().runTaskTimer(this,this::step,1L,1L);
    }
    @Override public void onDisable(){for(var l:lifts.values()){if(l.moving())finish(l,true);clearKeys(l);}}
    boolean save(){
        try{
            Files.createDirectories(file.getParent());var yaml=new YamlConfiguration();
            for(var l:lifts.values()){
                var s=yaml.createSection("ascensores."+l.id);
                s.set("mundo",l.world.toString());s.set("origen",new Pos(l.a.x,l.a.y,l.a.z).encode());s.set("lado",l.a.side.name());
                s.set("parada",l.stop);
                s.set("plantas",l.a.stops);s.set("niveles",l.a.levels);
                for(int i=0;i<l.a.stops;i++){
                    if(l.buttons[i]!=null)s.set("boton"+i,l.buttons[i].encode());
                    if(l.cabin[i]!=null)s.set("interior"+i,l.cabin[i].encode());
                    if(l.hall[i]!=null)s.set("exterior"+i,l.hall[i].encode());
                }
            }
            Path tmp=file.resolveSibling("ascensores.yml.tmp");
            yaml.save(tmp.toFile());
            try{Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}
            catch(AtomicMoveNotSupportedException e){Files.move(tmp,file,StandardCopyOption.REPLACE_EXISTING);}
            return true;
        }catch(IOException e){getLogger().severe("No se pudieron guardar ascensores: "+e);return false;}
    }
    List<Long> chunks(Area a){
        var b=a.footprint();var keys=new ArrayList<Long>();
        for(int x=((int)b.getMinX())>>4;x<=(((int)b.getMaxX()-1)>>4);x++)
            for(int z=((int)b.getMinZ())>>4;z<=(((int)b.getMaxZ()-1)>>4);z++) keys.add(Chunk.getChunkKey(x,z));
        return keys;
    }
    static int cx(long k){return (int)k;}
    static int cz(long k){return (int)(k>>32);}
    boolean loaded(World w, Area a){for(long k:chunks(a)) if(!w.isChunkLoaded(cx(k),cz(k)))return false;return true;}
    // Lift changes only registered grid cells, never walls or landings.
    List<Pos> owned(Area a){var p=new ArrayList<Pos>();for(int s=0;s<a.stops;s++){a.plane(a.floor(s),p::add);a.gate(s,p::add);}return p;}
    Pos obstruction(World w, Area a,boolean existing){
        for(int i=a.x;i<a.x+a.width();i++) for(int z=a.z;z<a.z+a.depth();z++)for(int y=a.y;y<=a.top();y++){
            var p=new Pos(i,y,z); Material m=p.block(w).getType();
            if(!m.isAir()&&!(existing&&m==FLOOR&&a.landing(y)))return p;
        }
        for(int s=0;s<a.stops;s++){
            var positions=new ArrayList<Pos>();a.gate(s,positions::add);
            for(var p:positions){var m=p.block(w).getType();if(!m.isAir()&&!(existing&&m==GATE))return p;}
        }
        return null;
    }
    void apply(Area a, int stop, World w){
        for(int s=0;s<a.stops;s++){final boolean here=s==stop;
            a.plane(a.floor(s),p->p.block(w).setType(here?FLOOR:Material.AIR,false));
            a.gate(s,p->p.block(w).setType(here?Material.AIR:GATE,false));
        }
    }
    boolean initialize(Lift l,World w){
        if(!loaded(w,l.a)||l.broken)return false;
        if(l.ready)return true;
        if(obstruction(w,l.a,true)!=null){l.broken=true;getLogger().warning("Hueco bloqueado para "+l.id+". No se han tocado los bloques.");return false;}
        for(int i=0;i<l.a.stops;i++)if(i!=l.stop&&!w.getNearbyEntities(l.a.gateBox(i),this::solidEntity).isEmpty())return false;
        if(!w.getNearbyEntities(floorBox(l.a,l.stop),this::solidEntity).isEmpty())return false;
        apply(l.a,l.stop,w);l.ready=true;return true;
    }
    static BoundingBox floorBox(Area a,int stop){return new BoundingBox(a.x,a.floor(stop),a.z,a.x+a.width(),a.floor(stop)+1,a.z+a.depth());}
    boolean solidEntity(Entity e){return (e instanceof LivingEntity||e instanceof Vehicle)&&(!(e instanceof Player p)||p.getGameMode()!=GameMode.SPECTATOR);}
    boolean onPlatform(Lift l,Location pos){
        return l.a.inside(pos.getX(),pos.getZ())&&Math.abs(pos.getY()-l.a.floor(l.stop)-1)<0.26;
    }
    boolean start(Lift l, int stop,CommandSender who){
        World w=Bukkit.getWorld(l.world);
        if(l.moving()){ who.sendMessage("El ascensor ya está en marcha.");return false; }
        if(w==null||!initialize(l,w)){who.sendMessage("Ascensor no disponible. Revisa el hueco y las puertas.");return false;}
        if(stop<0||stop>=l.a.stops)return false;
        if(stop==l.stop){who.sendMessage("El ascensor ya está aquí.");return false;}
        var problem=obstruction(w,l.a,true);
        if(problem!=null){who.sendMessage("Obstáculo en "+problem.encode()+".");return false;}
        var platformBox=new BoundingBox(l.a.x,l.a.floor(l.stop)+0.99,l.a.z,l.a.x+l.a.width(),l.a.floor(l.stop)+3,l.a.z+l.a.depth());
        // Use the world's player roster, not the nearby-entity index: the player
        // operating the floor control must always be explicitly taken aboard.
        var passengers=new LinkedHashSet<Player>();
        if(who instanceof Player p&&p.getWorld().equals(w)&&onPlatform(l,p.getLocation())){
            if(!solidEntity(p)||!boardable(p)){who.sendMessage("Ponte de pie sobre la plataforma, sin volar ni montar.");return false;}
            passengers.add(p);
        }
        for(Player p:w.getPlayers()){
            if(solidEntity(p)&&onPlatform(l,p.getLocation())){
                if(!boardable(p)){who.sendMessage("Hay un pasajero montado o volando sobre el suelo.");return false;}
                passengers.add(p);
            }
        }
        for(Entity e:w.getNearbyEntities(platformBox,this::solidEntity)){
            if(!passengers.contains(e)){who.sendMessage("Despeja la plataforma antes de moverla.");return false;}
        }
        for(int s=0;s<l.a.stops;s++)if(!w.getNearbyEntities(l.a.gateBox(s),this::solidEntity).isEmpty()){who.sendMessage("Despeja la puerta antes de mover la plataforma.");return false;}
        var trips=l.a.shaft();
        for(Entity e:w.getNearbyEntities(trips,this::solidEntity))if(!passengers.contains(e)){who.sendMessage("Hay una entidad en el hueco del ascensor.");return false;}
        for(long k:chunks(l.a)) {
            var key=new Ticket(l.world,k);
            if(ticketRefs.merge(key,1,Integer::sum)==1)w.addPluginChunkTicket(cx(k),cz(k),this);
            l.tickets.add(k);
        }
        l.target=stop;l.tick=0;l.feet=l.a.floor(l.stop)+1;
        try{
            for(var p:passengers)board(l,p);
            for(int s=0;s<l.a.stops;s++)l.a.gate(s,p->p.block(w).setType(GATE,false));
            l.display=w.spawn(new Location(w,l.a.x,l.a.floor(l.stop),l.a.z),BlockDisplay.class,d->{
                d.setBlock(FLOOR.createBlockData());d.setPersistent(false);d.setGravity(false);d.setTeleportDuration(2);
                d.setDisplayWidth(l.a.width()+1);d.setDisplayHeight(2);
                d.setTransformation(new Transformation(new Vector3f(),new Quaternionf(),new Vector3f(l.a.width(),1,l.a.depth()),new Quaternionf()));
            });
            l.a.plane(l.a.floor(l.stop),p->p.block(w).setType(Material.AIR,false));
            w.playSound(new Location(w,l.a.x+2,l.a.floor(l.stop)+1,l.a.z+2),Sound.BLOCK_IRON_DOOR_CLOSE,.65f,.85f);
            return true;
        }catch(RuntimeException e){getLogger().warning("Movimiento abortado: "+e);finish(l,true);return false;}
    }
    void step(){
        for(var l:lifts.values()) {
            World w=Bukkit.getWorld(l.world); if(w==null)continue;
            if(!l.moving()){
                if(Bukkit.getCurrentTick()%20==0){
                    if(!l.ready&&!l.broken)initialize(l,w);
                    if(l.ready&&!l.broken)syncKeys(l,w);
                }
                continue;
            }
            int duration=l.a.journeyTicks(l.stop,l.target);
            double y=l.a.floor(l.stop)+(l.a.floor(l.target)-l.a.floor(l.stop))*progress((double)++l.tick/duration);
            l.feet=y+1;
            if(l.display!=null) l.display.teleport(new Location(w,l.a.x,y,l.a.z));
            moveKeys(l,w,y);
            boolean rejected=false;
            for(var id:List.copyOf(l.occupants.keySet())){
                Player p=Bukkit.getPlayer(id);
                if(p==null||!p.isOnline()||p.isDead()||!p.getWorld().equals(w)){release(l,id,p);continue;}
                if(!ride(p,l.occupants.get(id),l.feet)){
                    p.sendMessage("Otro plugin ha impedido el movimiento del ascensor. Volviendo a la parada.");
                    rejected=true;break;
                }
            }
            if(rejected)finish(l,true);
            else if(l.tick>=duration)finish(l,false);
        }
    }
    boolean boardable(Player p){return !p.isInsideVehicle()&&!p.isFlying()&&!p.isGliding()&&!p.isDead();}
    void board(Lift l,Player p){
        var at=p.getLocation();
        // Keep the entire hitbox within the moving floor, even at its edges.
        double x=Math.clamp(at.getX(),l.a.x+.31,l.a.x+l.a.width()-.31);
        double z=Math.clamp(at.getZ(),l.a.z+.31,l.a.z+l.a.depth()-.31);
        boolean gravity=p.hasGravity();
        l.occupants.put(p.getUniqueId(),new Ride(x,z,gravity));
        riders.put(p.getUniqueId(),l);
        if(gravity){p.addScoreboardTag(TEMP_GRAVITY_TAG);p.setGravity(false);}
        p.setFallDistance(0);p.setVelocity(new Vector(0,0,0));
    }
    boolean ride(Player p,Ride rider,double y){
        var loc=p.getLocation();
        if(Math.abs(loc.getY()-y)<0.002&&Math.abs(loc.getX()-rider.x)<0.002&&Math.abs(loc.getZ()-rider.z)<0.002)return true;
        loc.setX(rider.x);loc.setY(y);loc.setZ(rider.z);
        internal.add(p.getUniqueId());
        try{
            boolean moved=p.teleport(loc,PlayerTeleportEvent.TeleportCause.PLUGIN);
            p.setFallDistance(0);
            return moved&&p.getLocation().distanceSquared(loc)<0.01;
        }finally{internal.remove(p.getUniqueId());}
    }
    void release(Lift l,UUID id,Player p){
        var rider=l.occupants.remove(id);riders.remove(id,l);
        if(rider!=null&&p!=null&&rider.restoreGravity){p.setGravity(true);p.removeScoreboardTag(TEMP_GRAVITY_TAG);}
    }
    void recoverGravity(Player p){if(p.getScoreboardTags().contains(TEMP_GRAVITY_TAG)){p.setGravity(true);p.removeScoreboardTag(TEMP_GRAVITY_TAG);p.setFallDistance(0);}}
    @EventHandler public void join(PlayerJoinEvent e){recoverGravity(e.getPlayer());}
    @EventHandler public void respawn(PlayerRespawnEvent e){recoverGravity(e.getPlayer());}
    void finish(Lift l,boolean abort){
        World w=Bukkit.getWorld(l.world);if(w==null)return;
        int previous=l.stop;
        int dest=abort?l.stop:l.target;l.stop=dest;
        if(!save()){l.stop=previous;dest=previous;}
        var problem=obstruction(w,l.a,true);
        if(problem==null)apply(l.a,dest,w);
        else{l.ready=false;l.broken=true;getLogger().severe("Ascensor "+l.id+" bloqueado en "+problem.encode()+"; no se han sobrescrito bloques. Ejecuta /ascensor revisar "+l.id+" tras despejarlo.");}
        if(l.display!=null){l.display.remove();l.display=null;}
        for(var id:List.copyOf(l.occupants.keySet())){
            Player p=Bukkit.getPlayer(id);
            if(p!=null&&p.isOnline()&&p.getWorld().equals(w)){
                if(problem==null){
                    if(!ride(p,l.occupants.get(id),l.a.floor(dest)+1))p.sendMessage("No se pudo ajustar tu posición al llegar.");
                }else p.sendMessage("Ascensor bloqueado. Sal por una de las plantas antes de reactivarlo.");
            }
            release(l,id,p);
        }
        l.target=-1;
        if(!l.broken){moveKeys(l,w,l.a.floor(dest));syncKeys(l,w);}
        for(long k:l.tickets){var key=new Ticket(l.world,k);int left=ticketRefs.getOrDefault(key,1)-1;if(left<=0){ticketRefs.remove(key);w.removePluginChunkTicket(cx(k),cz(k),this);}else ticketRefs.put(key,left);}
        l.tickets.clear();
        if(problem==null)w.playSound(new Location(w,l.a.x+2,l.a.floor(dest)+1,l.a.z+2),Sound.BLOCK_IRON_DOOR_OPEN,.65f,.85f);
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void move(PlayerMoveEvent e){
        var from=e.getFrom();var to=e.getTo();var p=e.getPlayer();
        if(!e.hasChangedPosition()||p.getGameMode()==GameMode.SPECTATOR||internal.contains(p.getUniqueId()))return;
        if(e instanceof PlayerTeleportEvent)return;
        Lift rider=riders.get(p.getUniqueId());
        if(rider!=null&&rider.moving()){
            // Paper turns setTo() into an additional PLUGIN teleport. Leave
            // input alone here: the cabin tick alone owns passenger positioning.
            return;
        }
        for(var l:lifts.values()){
            if(!l.world.equals(p.getWorld().getUID())||!l.a.inside(to.getX(),to.getZ()))continue;
            if(to.getY()<l.a.y+.95||to.getY()>l.a.top()+1)continue;
            if(l.moving()||!l.ready||l.broken||to.getY()<l.a.floor(l.stop)+.96){
                if(!l.a.inside(from.getX(),from.getZ())||from.getY()>=l.a.top()+1)e.setTo(from.clone().setDirection(to.getDirection()));
                continue;
            }
            // Prevent walking into the empty upper landing or dropping through it.
            for(int i=l.stop+1;i<l.a.stops;i++){
                double edge=l.a.floor(i)+.85;
                if(to.getY()>=edge&&(!l.a.inside(from.getX(),from.getZ())||from.getY()>=edge)){
                    e.setTo(from.clone().setDirection(to.getDirection()));break;
                }
            }
        }
    }
    @EventHandler public void quit(PlayerQuitEvent e){
        var p=e.getPlayer();var l=riders.get(p.getUniqueId());
        if(l!=null){
            var seat=l.occupants.get(p.getUniqueId());
            finish(l,true);
            if(seat!=null)ride(p,seat,l.a.floor(l.stop)+1);
            release(l,p.getUniqueId(),p);
        }
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void teleport(PlayerTeleportEvent e){
        if(internal.contains(e.getPlayer().getUniqueId()))return;
        Lift l=riders.get(e.getPlayer().getUniqueId());if(l!=null)release(l,e.getPlayer().getUniqueId(),e.getPlayer());
    }
    @EventHandler(priority=EventPriority.HIGHEST)
    public void interact(PlayerInteractEvent e){
        if(e.getHand()!=EquipmentSlot.HAND||e.getAction()!=Action.RIGHT_CLICK_BLOCK)return;
        var b=e.getClickedBlock();if(b==null)return;var p=e.getPlayer();
        var pos=new Pos(b.getX(),b.getY(),b.getZ());
        for(var l:lifts.values()){
            if(!b.getWorld().getUID().equals(l.world))continue;
            for(int i=0;i<l.a.stops;i++)if(pos.equals(l.buttons[i])){
                e.setCancelled(true);if(p.hasPermission("nekomc.ascensor.use"))start(l,i,p);return;
            }
            if(b.getType()==FLOOR&&pos.y==l.a.floor(l.stop)&&l.a.inside(pos.x,pos.z)&&onPlatform(l,p.getLocation())&&p.getInventory().getItemInMainHand().getType().isAir()){
                e.setCancelled(true);if(p.hasPermission("nekomc.ascensor.use")){if(l.a.stops==2)start(l,l.a.next(l.stop),p);else p.sendMessage("Elige 1, 2 o 3 en el panel o con /ascensor ir <planta>.");}return;
            }
        }
    }
    boolean protectedCell(Block b){
        var p=new Pos(b.getX(),b.getY(),b.getZ());
        for(var l:lifts.values())if(l.world.equals(b.getWorld().getUID())){
            if(l.a.contained(p))return true;
            for(int i=0;i<l.a.stops;i++)if(l.a.gateContains(p,i)||p.equals(l.buttons[i]))return true;
        }
        return false;
    }
    @EventHandler(ignoreCancelled=true) public void place(BlockPlaceEvent e){if(protectedCell(e.getBlock())){e.setCancelled(true);e.getPlayer().sendMessage("Hueco protegido por /ascensor.");}}
    @EventHandler(ignoreCancelled=true) public void breakBlock(BlockBreakEvent e){if(protectedCell(e.getBlock())){e.setCancelled(true);e.getPlayer().sendMessage("Retira primero el ascensor o cambia el botón vinculado.");}}
    @EventHandler(ignoreCancelled=true) public void flow(BlockFromToEvent e){if(protectedCell(e.getToBlock()))e.setCancelled(true);}
    @EventHandler(ignoreCancelled=true) public void explode(EntityExplodeEvent e){e.blockList().removeIf(this::protectedCell);}
    @EventHandler(ignoreCancelled=true) public void explodeBlock(BlockExplodeEvent e){e.blockList().removeIf(this::protectedCell);}
    @EventHandler(ignoreCancelled=true) public void piston(BlockPistonExtendEvent e){if(e.getBlocks().stream().anyMatch(b->protectedCell(b)||protectedCell(b.getRelative(e.getDirection())))||protectedCell(e.getBlock().getRelative(e.getDirection())))e.setCancelled(true);}
    @EventHandler(ignoreCancelled=true) public void retract(BlockPistonRetractEvent e){if(e.getBlocks().stream().anyMatch(b->protectedCell(b)||protectedCell(b.getRelative(e.getDirection().getOppositeFace()))||protectedCell(b.getRelative(e.getDirection()))))e.setCancelled(true);}

    final Map<UUID,KeyHit> keyHits=new HashMap<>();
    record Key(double x,double y,double z,org.bukkit.block.BlockFace face) {
        String encode(){return x+","+y+","+z+","+face.name();}
        static Key read(String value){
            String[] t=value.split(",");
            if(t.length!=4)throw new IllegalArgumentException("tecla");
            double x=Double.parseDouble(t[0]),y=Double.parseDouble(t[1]),z=Double.parseDouble(t[2]);
            if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z))throw new IllegalArgumentException("tecla");
            return new Key(x,y,z,org.bukkit.block.BlockFace.valueOf(t[3]));
        }
        Location location(World w,double base){
            var l=new Location(w,x,y+base,z);
            var v=face.getDirection();
            if(face==org.bukkit.block.BlockFace.UP)l.setPitch(-90);
            else if(face==org.bukkit.block.BlockFace.DOWN)l.setPitch(90);
            else l.setDirection(v);
            return l;
        }
    }
    record KeyHit(Lift lift,int index,boolean inside) {}
    record Visual(TextDisplay plate,Interaction hit) {}
    Pos extensionObstacle(World w, Area a){
        for(int y=a.floor(2);y<=a.top();y++)for(int x=a.x;x<a.x+a.width();x++)for(int z=a.z;z<a.z+a.depth();z++){
            var p=new Pos(x,y,z);if(!p.block(w).getType().isAir())return p;
        }
        var gate=new ArrayList<Pos>();a.gate(2,gate::add);
        for(var p:gate)if(!p.block(w).getType().isAir())return p;
        return null;
    }
    void configKey(Lift l,World w,Player p,String mode,String number){
        boolean inside=mode.equals("dentro")||mode.equals("quitardentro");
        if(!(inside||mode.equals("fuera")||mode.equals("quitarfuera"))||!number.matches("[1-6]")){
            p.sendMessage("/ascensor tecla "+l.id+" dentro|fuera|quitardentro|quitarfuera 1..6");return;
        }
        int i=Integer.parseInt(number)-1;
        if(l.moving()||!l.ready||l.broken||i>=l.a.stops){p.sendMessage("Espera a que pare y verifica que esa planta esté activa.");return;}
        Key[] set=inside?l.cabin:l.hall;
        var previous=set[i];
        if(mode.startsWith("quitar"))set[i]=null;
        else{
            if(inside&&!onPlatform(l,p.getLocation())){p.sendMessage("Ponte de pie en la cabina para colocar una tecla interior.");return;}
            var ray=p.rayTraceBlocks(5);
            if(ray==null||ray.getHitBlock()==null||ray.getHitBlockFace()==null){p.sendMessage("Apunta a una superficie sólida a menos de cinco bloques.");return;}
            var b=ray.getHitBlock();var f=ray.getHitBlockFace();
            if(!b.getType().isSolid()||b.getType()==GATE||f==org.bukkit.block.BlockFace.DOWN){p.sendMessage("Usa una pared sólida o la cara superior del suelo.");return;}
            var v=b.getLocation().add(.5,.5,.5).toVector().add(f.getDirection().multiply(.69));
            double base=inside?l.a.floor(l.stop):0;
            if(inside){
                if(!l.a.inside(v.getX(),v.getZ())||v.getY()-base<1||v.getY()-base>2.8){
                    p.sendMessage("Apunta a la cara de una pared que da a la cabina, o al suelo de la plataforma.");return;
                }
            }else{
                double dx=v.getX()-(l.a.gx()+l.a.gw()/2.0),dz=v.getZ()-(l.a.gz()+l.a.gd()/2.0);
                if(l.a.inside(v.getX(),v.getZ())||dx*dx+dz*dz>256||v.getY()<l.a.floor(i)+1||v.getY()>l.a.floor(i)+3.6){
                    p.sendMessage("Pon el llamador en la planta "+(i+1)+", fuera de la cabina y a menos de 16 bloques de su puerta.");return;
                }
                if(l.a.gateContains(new Pos(v.getBlockX(),v.getBlockY(),v.getBlockZ()),i)){
                    p.sendMessage("Elige una pared a un lado de la puerta, no su hueco.");return;
                }
            }
            var key=new Key(v.getX(),v.getY()-base,v.getZ(),f);
            for(int j=0;j<l.a.stops;j++)if(j!=i&&set[j]!=null){
                var k=set[j];if(Math.abs(k.x-key.x)<.65&&Math.abs(k.y-key.y)<.65&&Math.abs(k.z-key.z)<.65){
                    p.sendMessage("Deja un bloque entre teclas.");return;
                }
            }
            set[i]=key;
        }
        if(!save()){set[i]=previous;p.sendMessage("No se guardó el cambio.");return;}
        dropKey(l,inside?i:i+MAX_STOPS);
        syncKeys(l,w);
        p.sendMessage(set[i]==null?"Tecla retirada.":"Tecla "+(i+1)+(inside?" instalada en la cabina.":" vinculada para llamar a esta planta."));
    }
    void syncKeys(Lift l, World w){
        for(int i=0;i<l.a.stops;i++){
            syncKey(l,w,i,true,l.cabin[i],l.a.floor(l.stop));
            syncKey(l,w,i,false,l.hall[i],0);
        }
    }
    void syncKey(Lift l,World w,int i,boolean inside,Key key,double base){
        int slot=inside?i:i+MAX_STOPS;
        var old=l.visuals.get(slot);
        if(key==null){dropKey(l,slot);return;}
        var loc=key.location(w,base);
        if(!w.isChunkLoaded(loc.getBlockX()>>4,loc.getBlockZ()>>4)){dropKey(l,slot);return;}
        if(old!=null&&old.plate.isValid()&&old.hit.isValid())return;
        dropKey(l,slot);
        var plate=w.spawn(loc,TextDisplay.class,t->{
            t.setPersistent(false);t.setGravity(false);t.setBillboard(Display.Billboard.FIXED);t.setTeleportDuration(2);
            t.text(net.kyori.adventure.text.Component.text(""+(i+1))
                .color(net.kyori.adventure.text.format.NamedTextColor.GOLD)
                .decorate(net.kyori.adventure.text.format.TextDecoration.BOLD));
            t.setDefaultBackground(false);t.setBackgroundColor(Color.fromARGB(225,26,27,33));t.setShadowed(false);
            t.setBrightness(new Display.Brightness(13,13));
        });
        Interaction hit;
        try{
            hit=w.spawn(hitLocation(loc,key),Interaction.class,t->{
                t.setPersistent(false);t.setGravity(false);t.setInteractionWidth(.48f);
                t.setInteractionHeight(.44f);t.setResponsive(true);
            });
        }catch(RuntimeException e){plate.remove();throw e;}
        l.visuals.put(slot,new Visual(plate,hit));keyHits.put(hit.getUniqueId(),new KeyHit(l,i,inside));
    }
    static Location hitLocation(Location text,Key key){
        return text.clone().add(0,key.face==org.bukkit.block.BlockFace.UP?-.08:-.02,0);
    }
    void moveKeys(Lift l,World w,double base){
        for(int i=0;i<l.a.stops;i++){
            var v=l.visuals.get(i);var k=l.cabin[i];if(v==null||k==null)continue;
            var at=k.location(w,base);v.plate.teleport(at);v.hit.teleport(hitLocation(at,k));
        }
    }
    void dropKey(Lift l,int index){
        var v=l.visuals.remove(index);if(v==null)return;
        keyHits.remove(v.hit.getUniqueId());v.hit.remove();v.plate.remove();
    }
    void clearKeys(Lift l){for(int i:List.copyOf(l.visuals.keySet()))dropKey(l,i);}
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void pressKeyAt(PlayerInteractAtEntityEvent e){handleKey(e);}
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void pressKey(PlayerInteractEntityEvent e){handleKey(e);}
    private void handleKey(PlayerInteractEntityEvent e){
        if(e.getHand()!=EquipmentSlot.HAND)return;
        var k=keyHits.get(e.getRightClicked().getUniqueId());if(k==null)return;
        e.setCancelled(true);var p=e.getPlayer();
        if(!p.hasPermission("nekomc.ascensor.use")||p.getLocation().distanceSquared(e.getRightClicked().getLocation())>25)return;
        if(k.inside&&!onPlatform(k.lift,p.getLocation())){p.sendMessage("Ponte en la plataforma para elegir planta.");return;}
        if(k.index==k.lift.stop&&!k.lift.moving()){p.sendMessage("El ascensor ya está en esta planta.");return;}
        start(k.lift,k.index,p);
    }
    String help(){
        return "/ascensor crearplantas <id> <x> <z> <lado> <Y1,Y2,...> confirmar | /ascensor crear <id> <x> <y> <z> <norte|sur|este|oeste> confirmar | /ascensor boton <id> <0|1|quitar0|quitar1> mirando al botón | /ascensor ir | /ascensor estado | /ascensor ampliar <id> [confirmar] | /ascensor tecla <id> <dentro|fuera|quitardentro|quitarfuera> <1-6> | /ascensor revisar <id> | /ascensor quitar <id>";
    }
    @Override public boolean onCommand(CommandSender who,Command c,String alias,String[] a){
        String op=a.length==0?"ayuda":a[0].toLowerCase(Locale.ROOT);
        if(op.equals("ayuda")){who.sendMessage(help());return true;}
        if(op.equals("ir")){
            if(who instanceof Player p && p.hasPermission("nekomc.ascensor.use"))for(var l:lifts.values()){
                if(l.world.equals(p.getWorld().getUID())&&onPlatform(l,p.getLocation())){int dest=l.a.next(l.stop);
                    if(a.length==2){
                        if(!a[1].matches("[1-6]")||Integer.parseInt(a[1])>l.a.stops){who.sendMessage("Usa /ascensor ir <1-6> para una planta activa.");return true;}
                        dest=Integer.parseInt(a[1])-1;
                    }
                    if(l.a.stops>2&&a.length!=2){who.sendMessage("Usa el panel o /ascensor ir <1-6>.");return true;}
                    start(l,dest,p);return true;}
            }
            who.sendMessage("Ponte encima de la plataforma.");return true;
        }
        if(op.equals("estado")){
            if(lifts.isEmpty())who.sendMessage("No hay ascensores registrados.");
            for(var l:lifts.values())who.sendMessage(l.id+": "+(l.moving()?"viajando a "+(l.a.stops>2?l.target+1:l.target):l.broken?"bloqueado":l.a.stops>2?"planta "+(l.stop+1):"parada "+l.stop)+" | botones "+(l.buttons[0]!=null?"0 ":"")+(l.buttons[1]!=null?"1":""));
            return true;
        }
        if(!who.hasPermission("nekomc.ascensor.admin")){who.sendMessage("Solo administración puede configurar ascensores.");return true;}
        if(op.equals("crearplantas")){
            if(a.length!=7){who.sendMessage("/ascensor crearplantas <id> <x> <z> <norte|sur|este|oeste> <Y1,Y2,...> confirmar");return true;}
            String id=a[1].toLowerCase(Locale.ROOT);
            if(!id.matches("[a-z0-9_-]{1,32}")||lifts.containsKey(id)){who.sendMessage("Nombre no valido o repetido.");return true;}
            if(!(who instanceof Player p)){who.sendMessage("Crea desde el juego.");return true;}
            World w=p.getWorld();final Area area;
            try{
                area=Area.explicit(Integer.parseInt(a[2]),Integer.parseInt(a[3]),Side.valueOf(a[4].toUpperCase(Locale.ROOT)),a[5]);
                if(!area.validWorld(w.getMinHeight(),w.getMaxHeight()))throw new IllegalArgumentException();
            }catch(RuntimeException ex){who.sendMessage("Niveles invalidos: 2-6 suelos Y crecientes separados 4-16 bloques, dentro del mundo.");return true;}
            if(!loaded(w,area)){who.sendMessage("Acercate al hueco.");return true;}
            for(var l:lifts.values())if(l.world.equals(w.getUID())&&l.a.sameSpace(area)){who.sendMessage("La zona se solapa con otro ascensor.");return true;}
            var block=obstruction(w,area,false);
            if(block!=null){who.sendMessage("Hueco o puerta no libre: "+block.encode()+". Nada modificado.");return true;}
            if(!w.getNearbyEntities(area.shaft(),this::solidEntity).isEmpty()){who.sendMessage("Despeja todo el hueco.");return true;}
            for(int i=0;i<area.stops;i++)if(!w.getNearbyEntities(area.gateBox(i),this::solidEntity).isEmpty()){who.sendMessage("Despeja todas las puertas.");return true;}
            if(!a[6].equals("confirmar")){who.sendMessage("Hueco libre. Niveles: "+area.levels+"; repite con confirmar.");return true;}
            var l=new Lift(id,w.getUID(),area,0);lifts.put(id,l);
            if(!save()){lifts.remove(id);who.sendMessage("No se guardo, sin cambios.");return true;}
            apply(area,0,w);l.ready=true;who.sendMessage("Ascensor "+id+" creado en "+area.levels+". Elige /ascensor ir <1-"+area.stops+">.");return true;
        }
        if(op.equals("crear")&&a.length==7){
            String id=a[1].toLowerCase(Locale.ROOT);
            if(!id.matches("[a-z0-9_-]{1,32}")||lifts.containsKey(id)){who.sendMessage("Nombre no válido o repetido.");return true;}
            final Area area; final World w;
            try{
                if(who instanceof Player p)w=p.getWorld();else{who.sendMessage("Créalo desde el juego, en el mundo correcto.");return true;}
                int x=Integer.parseInt(a[2]),y=Integer.parseInt(a[3]),z=Integer.parseInt(a[4]);
                // A fixed two-stop elevator may not cross world bounds.
                if(Math.abs((long)x)>29_999_980L||Math.abs((long)z)>29_999_980L||y<w.getMinHeight()||y>w.getMaxHeight()-RISE-CLEAR-1)throw new IllegalArgumentException();
                area=new Area(x,y,z,Side.valueOf(a[5].toUpperCase(Locale.ROOT)));
                if(!a[6].equals("confirmar")){who.sendMessage("Añade confirmar al final para colocar la plataforma y las puertas en el hueco.");return true;}
            }catch(IllegalArgumentException ex){who.sendMessage("Coordenadas o dirección no válidas.");return true;}
            if(!loaded(w,area)){who.sendMessage("Acércate al hueco para cargarlo.");return true;}
            for(var l:lifts.values())if(l.world.equals(w.getUID())&&l.a.sameSpace(area)){who.sendMessage("La zona se solapa con otro ascensor.");return true;}
            var block=obstruction(w,area,false);
            if(block!=null){who.sendMessage("El hueco no está libre: "+block.encode()+" ("+block.block(w).getType()+"). No se cambió nada.");return true;}
            if(!w.getNearbyEntities(area.gateBox(1),this::solidEntity).isEmpty()||!w.getNearbyEntities(floorBox(area,0),this::solidEntity).isEmpty()){who.sendMessage("Despeja la puerta de arriba y sal del hueco para crearlo.");return true;}
            var l=new Lift(id,w.getUID(),area,0);lifts.put(id,l);
            if(!save()){lifts.remove(id);who.sendMessage("No se guardó; sin cambios.");return true;}
            apply(area,0,w);l.ready=true;
            who.sendMessage("Ascensor "+id+" creado. Plataforma en 0 (parking); recepción en 1, cuatro bloques arriba.");return true;
        }
        if(op.equals("crear")&&a.length==6){who.sendMessage("/ascensor crear <id> <x> <y> <z> <norte|sur|este|oeste> confirmar");return true;}
        if(a.length>=2){
            var l=lifts.get(a[1].toLowerCase(Locale.ROOT));if(l==null){who.sendMessage("Ascensor no encontrado.");return true;}
            var w=Bukkit.getWorld(l.world);
            if(op.equals("boton")&&a.length==3&&who instanceof Player p&&p.getWorld().equals(w)){
                if(!a[2].matches("(?:quitar)?[0-5]")||a[2].charAt(a[2].length()-1)-'0'>=l.a.stops){who.sendMessage("Usa 0 para parking, 1 para recepción.");return true;}
                int index=a[2].charAt(a[2].length()-1)-'0';var old=l.buttons[index];
                if(a[2].startsWith("quitar"))l.buttons[index]=null;
                else{
                    var b=p.getTargetBlockExact(6);
                    if(b==null||!Tag.BUTTONS.isTagged(b.getType())){who.sendMessage("Mira directamente al botón que acabas de colocar.");return true;}
                    var pos=new Pos(b.getX(),b.getY(),b.getZ());
                    if(!l.a.nearButton(pos,index)){who.sendMessage("Coloca el botón junto a la entrada de la planta "+index+", a un lateral de la puerta.");return true;}
                    for(var q:lifts.values())for(int k=0;k<q.a.stops;k++)if(q.world.equals(l.world)&&(q!=l||k!=index)&&pos.equals(q.buttons[k])){who.sendMessage("Ese botón ya está vinculado.");return true;}
                    l.buttons[index]=pos;
                }
                if(!save()){l.buttons[index]=old;who.sendMessage("No se guardó el cambio.");return true;}
                who.sendMessage(l.buttons[index]==null?"Botón desvinculado.":"Botón vinculado a la planta "+index+".");return true;
            }
            if(op.equals("ampliar")&&a.length>=2){
                if(l.a.stops!=2||l.a.floor(1)-l.a.floor(0)!=RISE){who.sendMessage("Ampliar es solo para el ascensor clasico de dos paradas. Para plantas nuevas usa crearplantas.");return true;}
                var prev=l.a;
                var area=new Area(prev.x,prev.y,prev.z,prev.side,3);
                if(w==null||l.moving()||!loaded(w,area)||area.top()>=w.getMaxHeight()){who.sendMessage("Acércate al ascensor y espera a que pare.");return true;}
                for(var q:lifts.values())if(q!=l&&q.world.equals(l.world)&&q.a.sameSpace(area)){who.sendMessage("El tercer tramo se solapa con otro ascensor.");return true;}
                Pos issue=obstruction(w,prev,true);
                if(issue==null)issue=extensionObstacle(w,area);
                if(issue!=null){who.sendMessage("Bloque en "+issue.encode()+" ("+issue.block(w).getType()+"). No se cambió nada.");return true;}
                if(a.length!=3||!a[2].equals("confirmar")){
                    who.sendMessage("Hueco libre para la planta 3, suelo Y="+area.floor(2)+". Usa /ascensor ampliar "+l.id+" confirmar.");return true;
                }
                if(!w.getNearbyEntities(area.gateBox(2),this::solidEntity).isEmpty()){who.sendMessage("Aparta a los jugadores de la puerta de la planta 3.");return true;}
                l.a=area;
                if(!save()){l.a=prev;who.sendMessage("No se guardó; sin cambios.");return true;}
                area.gate(2,pos->pos.block(w).setType(GATE,false));
                who.sendMessage("Planta 3 activa. Pon los números con /ascensor tecla "+l.id+" dentro|fuera 1..6.");return true;
            }
            if(op.equals("tecla")&&a.length==4&&who instanceof Player p&&p.getWorld().equals(w)){
                configKey(l,w,p,a[2],a[3]);return true;
            }
            if(op.equals("revisar")&&a.length==2){
                if(l.moving()||w==null||!loaded(w,l.a)){who.sendMessage("Espera a que pare y acércate.");return true;}
                l.ready=false;l.broken=false;who.sendMessage(initialize(l,w)?"Ascensor revisado.":"El hueco o la puerta siguen bloqueados.");return true;
            }
            if(op.equals("quitar")&&a.length==3&&a[2].equals("confirmar")){
                if(l.moving()||w==null||!loaded(w,l.a)){who.sendMessage("No se puede quitar en marcha o sin el hueco cargado.");return true;}
                if(!w.getNearbyEntities(l.a.footprint(),this::solidEntity).isEmpty()){who.sendMessage("Despeja el ascensor antes de quitarlo.");return true;}
                lifts.remove(l.id);
                if(!save()){lifts.put(l.id,l);who.sendMessage("No se pudo guardar; sin cambios.");return true;}
                clearKeys(l);
                for(int i=0;i<l.a.stops;i++){l.a.plane(l.a.floor(i),p->{if(p.block(w).getType()==FLOOR)p.block(w).setType(Material.AIR,false);});
                    l.a.gate(i,p->{if(p.block(w).getType()==GATE)p.block(w).setType(Material.AIR,false);});}
                who.sendMessage("Ascensor retirado. Queda el hueco abierto.");return true;
            }
        }
        who.sendMessage(help());return true;
    }
}
