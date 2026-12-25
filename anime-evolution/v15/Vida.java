package nekomc.vida;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.inventory.ItemStack;
import static nekomc.vida.ReactionPlan.*;
import org.bukkit.event.world.EntitiesUnloadEvent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import io.papermc.paper.event.entity.EntityMoveEvent;
import static nekomc.vida.RoutePlan.*;

public final class Vida extends JavaPlugin implements Listener {
    static final int PERIOD=20, FAIL=8, VERIFY_LIMIT=8;
    static final String PERMISSION="nekomc.vida.admin";
    record Draft(String id,String world,Role role,Mode mode,float yaw,List<Cell> points){}
    static final class Walker {
        final Villager villager;final Route route;final Temperament temperament;
        Session reaction;ItemDisplay blade;long nextPath;
        boolean forward;int index,stuck,pause;double lastX,lastZ;
        Walker(Villager v,Route r,boolean f,Temperament t){villager=v;route=r;temperament=t;forward=f;index=RoutePlan.nextTarget(r,cell(v.getLocation()),f);lastX=v.getX();lastZ=v.getZ();}
    }
    private final Map<UUID,Walker> walkers=new HashMap<>();
    private final Map<UUID,Draft> drafts=new HashMap<>();
    private final Map<String,Long> cooldown=new HashMap<>();
    private final Random random=new Random();
    private List<Route> routes=List.of();
    private NamespacedKey owned;
    private Path routeFile;
    private long step, reactionClock;
    private boolean reactions;
    private boolean enabled;
    private int invalid,unloaded,offsetSpawns;
    private String lastError="";
    static Cell cell(Location l){return new Cell(l.getBlockX(),l.getBlockY(),l.getBlockZ());}
    static Location loc(World w,Cell c,float yaw){return new Location(w,c.x()+.5,c.y(),c.z()+.5,yaw,0);}
    static double distance2(Location a,Location b){if(a.getWorld()!=b.getWorld())return Double.POSITIVE_INFINITY;double x=a.getX()-b.getX(), y=a.getY()-b.getY(), z=a.getZ()-b.getZ();return x*x+y*y+z*z;}
    static double closest(Location a,List<Location> users){return users.stream().mapToDouble(u->distance2(a,u)).min().orElse(Double.POSITIVE_INFINITY);}
    static boolean loaded(World w,Cell c){return w!=null&&c.y()>w.getMinHeight()&&c.y()+1<w.getMaxHeight()&&w.isChunkLoaded(c.x()>>4,c.z()>>4);}
    static boolean safe(World w,Cell c){
        if(!loaded(w,c))return false;
        Block floor=w.getBlockAt(c.x(),c.y()-1,c.z());
        return allowedFloor(floor.getType().name())&&floor.getType().isSolid()&&w.getBlockAt(c.x(),c.y(),c.z()).getType().isAir()&&w.getBlockAt(c.x(),c.y()+1,c.z()).getType().isAir();
    }
    static boolean safe(Route r,Location l){Cell c=cell(l);return l.getWorld().getName().equals(r.world())&&r.contains(c)&&safe(l.getWorld(),c);}
    @Override public void onEnable(){
        owned=new NamespacedKey(this,"civil");
        try{
            Files.createDirectories(getDataFolder().toPath());routeFile=getDataFolder().toPath().resolve("routes.csv");
            if(!Files.exists(routeFile))saveResource("routes.csv",false);
            routes=readRoutes();
        }catch(Exception e){lastError=e.getMessage();getLogger().severe("Rutas no cargadas; NPCs desactivados: "+lastError);routes=List.of();}
        enabled=lastError.isEmpty()&&getConfig().getBoolean("enabled",true);
        getServer().getPluginManager().registerEvents(this,this);
        reactions=getConfig().getBoolean("reactions",true);
        getServer().getScheduler().runTaskTimer(this,this::tick,40,PERIOD);
        getServer().getScheduler().runTaskTimer(this,this::reactionTick,40,5);
        getLogger().info("NekoMC Vida 2.2: "+routes.size()+" rutas configuradas; limite "+CAP+"; no se fuerzan chunks.");
    }
    private List<Route> readRoutes() throws IOException {return RoutePlan.parse(Files.newInputStream(routeFile));}
    private void saveRoutes(List<Route> replacement) throws IOException {
        if(replacement.size()>MAX_ROUTES)throw new IOException("Limite de rutas");
        Path tmp=Files.createTempFile(routeFile.getParent(),"routes-",".tmp");
        try {
            ArrayList<String> lines=new ArrayList<>();lines.add("# NekoMC Vida 2.2: id,world,role,WALK|POST,yaw,x:y:z|...");
            replacement.stream().map(Route::csv).forEach(lines::add);
            Files.write(tmp,lines,StandardCharsets.UTF_8);
            try{Files.move(tmp,routeFile,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}
            catch(AtomicMoveNotSupportedException e){Files.move(tmp,routeFile,StandardCopyOption.REPLACE_EXISTING);}
            routes=List.copyOf(replacement);
        }finally{Files.deleteIfExists(tmp);}
    }
    @Override public void onDisable(){clear();drafts.clear();}
    private void clear(){for(Walker w:walkers.values()){clearBlade(w);w.villager.remove();}walkers.clear();cooldown.clear();}
    private void remove(UUID id,boolean penalty){Walker w=walkers.remove(id);if(w!=null){clearBlade(w);w.villager.remove();if(penalty)cooldown.put(w.route.id(),step+12);}}
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void move(EntityMoveEvent e){Walker w=walkers.get(e.getEntity().getUniqueId());if(w!=null&&e.hasChangedBlock()&&!safe(w.route,e.getTo()))e.setCancelled(true);}
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void interact(PlayerInteractEntityEvent e){if(isOwned(e.getRightClicked()))e.setCancelled(true);}
    @EventHandler
    public void unload(EntitiesUnloadEvent e){
        for(Entity v:e.getEntities())if(walkers.containsKey(v.getUniqueId()))remove(v.getUniqueId(),false);
    }
    private boolean isOwned(Entity e){return walkers.containsKey(e.getUniqueId())||e.getPersistentDataContainer().has(owned,PersistentDataType.BYTE);}
    private void clearBlade(Walker w){if(w.blade!=null){w.blade.remove();w.blade=null;}}
    private void endReaction(Walker w){
        clearBlade(w);w.reaction=null;w.nextPath=0;w.stuck=0;w.pause=1;
        if(!w.villager.isValid())return;
        w.villager.getPathfinder().stopPathfinding();
        if(w.route.mode()==Mode.WALK&&w.route.contains(cell(w.villager.getLocation())))w.index=RoutePlan.nextTarget(w.route,cell(w.villager.getLocation()),w.forward);
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=false)
    public void hurt(EntityDamageEvent e){
        Walker w=walkers.get(e.getEntity().getUniqueId());
        if(w==null)return;
        boolean allowed=!e.isCancelled();e.setCancelled(true);
        if(!allowed||!enabled||!reactions||!(e instanceof EntityDamageByEntityEvent hit)||!(hit.getDamager() instanceof Player p)||p.getGameMode()==GameMode.SPECTATOR)return;
        if(distance2(p.getLocation(),w.villager.getLocation())>25)return;
        if(w.reaction!=null&&w.reaction.active(reactionClock)){
            if(!w.reaction.refresh(p.getUniqueId(),reactionClock))return;
        }else{
            endReaction(w);w.reaction=new Session(p.getUniqueId(),reactionClock);w.nextPath=reactionClock;
        }
        w.villager.playHurtAnimation(0);w.villager.getPathfinder().stopPathfinding();
        w.villager.getWorld().spawnParticle(w.temperament==Temperament.HUIDA?Particle.CLOUD:Particle.ANGRY_VILLAGER,w.villager.getLocation().add(0,1.8,0),3,.2,.1,.2,0);
    }
    private Location bladeLocation(Villager v){
        Location l=v.getLocation();double a=Math.toRadians(v.getBodyYaw());
        return l.add(.47*Math.cos(a)-.18*Math.sin(a),1.08,.47*Math.sin(a)+.18*Math.cos(a));
    }
    private void showBlade(Walker w){
        Location at=bladeLocation(w.villager);
        at.setYaw(w.villager.getBodyYaw()-90);at.setPitch(20);
        if(!loaded(at.getWorld(),cell(at))){clearBlade(w);return;}
        if(w.blade==null||!w.blade.isValid()){
            clearBlade(w);
            w.blade=at.getWorld().spawn(at,ItemDisplay.class,d->{
                d.setPersistent(false);d.setInvulnerable(true);d.setItemStack(new ItemStack(Material.IRON_SWORD));
                d.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.FIXED);d.setTeleportDuration(5);
            });
        }else w.blade.teleport(at);
    }
    private void reactionTick(){
        reactionClock+=5;
        for(Walker w:List.copyOf(walkers.values())){
            if(w.reaction==null)continue;
            Villager v=w.villager;Player p=Bukkit.getPlayer(w.reaction.target);
            Location here=v.getLocation();
            if(!enabled||!reactions||!v.isValid()||v.isDead()||!w.reaction.active(reactionClock)||p==null||!p.isOnline()||p.isDead()||p.getGameMode()==GameMode.SPECTATOR||distance2(here,p.getLocation())>MAX_PURSUIT*MAX_PURSUIT||!safe(w.route,here)){endReaction(w);continue;}
            Location there=p.getLocation();boolean flee=w.temperament==Temperament.HUIDA;
            double distance=Math.sqrt(distance2(here,there));
            if(!flee){
                float yaw=(float)Math.toDegrees(Math.atan2(here.getX()-there.getX(),there.getZ()-here.getZ()));
                v.setRotation(yaw,0);v.setBodyYaw(yaw);
                if(w.temperament==Temperament.ARMADO)showBlade(w);
                if(w.reaction.strike(reactionClock,distance,v.hasLineOfSight(p))){
                    v.getPathfinder().stopPathfinding();v.swingMainHand();
                    v.getWorld().spawnParticle(w.temperament==Temperament.ARMADO?Particle.SWEEP_ATTACK:Particle.CRIT,here.clone().add(0,1.3,0),1);
                    if(p.getGameMode()==GameMode.SURVIVAL||p.getGameMode()==GameMode.ADVENTURE)p.damage(w.temperament==Temperament.ARMADO?3:1,v);
                }
            }
            if(reactionClock<w.nextPath)continue;
            w.nextPath=reactionClock+10;
            if(w.route.mode()==Mode.WALK&&(flee||distance>REACH)){
                Cell target=ReactionPlan.next(w.route,cell(here),cell(there),flee);
                if(!target.equals(cell(here))&&safe(here.getWorld(),target))v.getPathfinder().moveTo(loc(here.getWorld(),target,w.route.yaw()),flee?1.18:.85);
                else v.getPathfinder().stopPathfinding();
            }else v.getPathfinder().stopPathfinding();
        }
    }
    private static SpawnPlan.Point spawnPoint(Location l){return new SpawnPlan.Point(l.getWorld().getName(),l.getX(),l.getY(),l.getZ());}
    private List<Location> observers(){
        return Bukkit.getOnlinePlayers().stream().filter(p->p.getGameMode()!=GameMode.SPECTATOR).map(Player::getLocation).toList();
    }
    private void advance(Walker w,Location here,World world,List<Location> users){
        if(w.route.mode()==Mode.POST){
            // A stationed worker acknowledges nearby visitors without wandering or trading.
            Location nearby=null;double best=36;
            for(Location u:users){double d=distance2(here,u);if(d<best&&Math.abs(u.getY()-here.getY())<2){nearby=u;best=d;}}
            if(nearby!=null){double dx=nearby.getX()-here.getX(),dz=nearby.getZ()-here.getZ();if(dx*dx+dz*dz>.25)w.villager.setRotation((float)Math.toDegrees(Math.atan2(-dx,dz)),0);}
            return;
        }
        List<Cell> nodes=w.route.targets();Location target=loc(world,nodes.get(w.index),w.route.yaw());
        if(distance2(here,target)<.7){
            w.villager.getPathfinder().stopPathfinding();w.stuck=0;
            if(w.index==(w.forward?nodes.size()-1:0)){
                w.forward=!w.forward;w.pause=switch(w.route.role()){case PEATON->1+random.nextInt(2);case OCIO->2+random.nextInt(3);default->2+random.nextInt(2);};
            }
            w.index+=w.forward?1:-1;return;
        }
        if(w.pause>0){w.pause--;return;}
        double dx=here.getX()-w.lastX,dz=here.getZ()-w.lastZ;
        w.lastX=here.getX();w.lastZ=here.getZ();
        if(dx*dx+dz*dz<.035)w.stuck++;else w.stuck=0;
        // A pathfinder gets at most one short request per second and only within loaded, verified cells.
        if(safe(world,nodes.get(w.index))&&!w.villager.getPathfinder().hasPath()){
            double speed=w.route.role()==Role.SEGURIDAD?.70:.63;
            if(!w.villager.getPathfinder().moveTo(target,speed))w.stuck++;
        }
    }
    private void tick(){
        step++;
        if(!enabled){if(!walkers.isEmpty())clear();return;}
        List<Location> users=observers();if(users.isEmpty()){if(!walkers.isEmpty())clear();return;}
        EnumMap<Role,Integer> roleCount=new EnumMap<>(Role.class);Set<String> active=new HashSet<>();
        for(UUID id:List.copyOf(walkers.keySet())){
            Walker w=walkers.get(id);if(w==null)continue;Villager v=w.villager;Location here=v.getLocation();
            if(!v.isValid()||v.isDead()||closest(here,users)>LEAVE*LEAVE||!safe(w.route,here)||w.stuck>=FAIL
                ||!w.route.cells().stream().allMatch(c->loaded(here.getWorld(),c))
                ||(step%5==0&&!w.route.cells().stream().allMatch(c->safe(here.getWorld(),c)))){
                remove(id,true);continue;
            }
            active.add(w.route.id());roleCount.merge(w.route.role(),1,Integer::sum);
            if(w.reaction==null)advance(w,here,here.getWorld(),users);
        }
        if(walkers.size()>=CAP||step%2!=0)return;
        // Choose a safe candidate geometrically before the bounded loaded-route validation.
        record Candidate(Route route,World world,Location spawn,SpawnPlan.Choice choice){}
        List<SpawnPlan.Point> near=users.stream().map(Vida::spawnPoint).toList();
        List<SpawnPlan.Point> occupied=walkers.values().stream().map(a->spawnPoint(a.villager.getLocation())).toList();
        List<Candidate> candidates=new ArrayList<>();
        for(Route r:routes){
            if(active.contains(r.id())||cooldown.getOrDefault(r.id(),0L)>step||!canAdd(walkers.size(),roleCount.getOrDefault(r.role(),0),r.role()))continue;
            World world=Bukkit.getWorld(r.world());if(world==null)continue;
            var choice=SpawnPlan.choose(r,near,occupied);
            choice.ifPresent(p->candidates.add(new Candidate(r,world,loc(world,p.cell(),r.yaw()),p)));
        }
        candidates.sort(Comparator.comparingDouble((Candidate c)->c.choice.score()).thenComparingDouble(c->c.choice.distance2()).thenComparing(c->c.route.id()));
        int inspected=0;
        for(Candidate c:candidates){
            Route r=c.route;World world=c.world;Location spawn=c.spawn;
            if(closest(spawn,users)<SpawnPlan.MIN*SpawnPlan.MIN||walkers.values().stream().anyMatch(a->distance2(a.villager.getLocation(),spawn)<SEPARATION*SEPARATION))continue;
            if(++inspected>VERIFY_LIMIT)break;
            if(!r.cells().stream().allMatch(p->loaded(world,p))){unloaded++;cooldown.put(r.id(),step+6);continue;}
            if(!r.cells().stream().allMatch(p->safe(world,p))){invalid++;cooldown.put(r.id(),step+15);continue;}
            final Villager v;
            try{
                v=world.spawn(spawn,Villager.class,x->{
                    x.getPersistentDataContainer().set(owned,PersistentDataType.BYTE,(byte)1);
                    x.setPersistent(false);x.setInvulnerable(false);x.setCollidable(false);x.setCanPickupItems(false);x.setRemoveWhenFarAway(false);
                    x.setSilent(true);x.setAdult();x.setAgeLock(true);
                    x.setVillagerType(random.nextBoolean()?Villager.Type.PLAINS:Villager.Type.SAVANNA);
                    Villager.Profession[] looks=switch(r.role()){
                        case PEATON -> new Villager.Profession[]{Villager.Profession.NITWIT,Villager.Profession.CARTOGRAPHER,Villager.Profession.SHEPHERD};
                        case EMPLEADO -> new Villager.Profession[]{Villager.Profession.LIBRARIAN,Villager.Profession.CARTOGRAPHER};
                        case COMERCIO -> new Villager.Profession[]{Villager.Profession.FARMER,Villager.Profession.BUTCHER};
                        case OCIO -> new Villager.Profession[]{Villager.Profession.SHEPHERD,Villager.Profession.FISHERMAN,Villager.Profession.NITWIT};
                        case SEGURIDAD -> new Villager.Profession[]{Villager.Profession.ARMORER,Villager.Profession.CLERIC};
                    };
                    x.setProfession(looks[random.nextInt(looks.length)]);x.setVillagerExperience(250);
                    x.customName(net.kyori.adventure.text.Component.text(r.role().label));
                    x.setCustomNameVisible(false);
                    if(r.mode()==Mode.POST)x.setAI(false);
                    else{x.getPathfinder().setCanOpenDoors(false);x.getPathfinder().setCanPassDoors(false);x.getPathfinder().setCanFloat(false);}
                });
            }catch(RuntimeException e){lastError=e.getMessage();cooldown.put(r.id(),step+20);return;}
            if(v.isValid()){walkers.put(v.getUniqueId(),new Walker(v,r,random.nextBoolean(),ReactionPlan.choose(r.role(),random.nextInt(100))));if(!c.choice.cell().equals(r.spawn()))offsetSpawns++;}
            break; // At most one spawn every two seconds, globally.
        }
    }
    @Override public boolean onCommand(CommandSender who,Command c,String label,String[] args){
        if(!who.hasPermission(PERMISSION)){who.sendMessage("No tienes permiso.");return true;}
        String sub=args.length==0?"estado":args[0].toLowerCase(Locale.ROOT);
        try{
            switch(sub){
                case "on","off" -> {if(args.length!=1)return help(who);enabled=sub.equals("on");getConfig().set("enabled",enabled);saveConfig();if(!enabled)clear();status(who);}
                case "estado" -> status(who);
                case "reacciones" -> {
                    if(args.length!=2||(!args[1].equalsIgnoreCase("on")&&!args[1].equalsIgnoreCase("off")))return help(who);
                    reactions=args[1].equalsIgnoreCase("on");getConfig().set("reactions",reactions);saveConfig();
                    if(!reactions)for(Walker w:walkers.values())if(w.reaction!=null)endReaction(w);status(who);
                }
                case "recargar" -> {List<Route> replacement=readRoutes();clear();routes=replacement;invalid=0;unloaded=0;offsetSpawns=0;lastError="";status(who);}
                case "listar" -> {for(Route r:routes)who.sendMessage(r.id()+" "+r.role()+" "+r.mode()+" "+r.world()+" "+r.cells().size()+" celdas");if(routes.isEmpty())who.sendMessage("No hay rutas.");}
                case "ruta" -> {
                    if(!(who instanceof Player p)||args.length!=4)return help(who);
                    String id=args[1].toLowerCase(Locale.ROOT);
                    if(!id.matches("[a-z0-9][a-z0-9_-]{0,31}")||routes.stream().anyMatch(r->r.id().equals(id)))throw new IllegalArgumentException("ID invalido o ya existente.");
                    Role role=Role.valueOf(args[2].toUpperCase(Locale.ROOT));
                    Mode mode=switch(args[3].toLowerCase(Locale.ROOT)){case "caminar","walk"->Mode.WALK;case "puesto","post"->Mode.POST;default->throw new IllegalArgumentException("Modo caminar o puesto");};
                    float yaw=p.getLocation().getYaw();yaw=((yaw%360)+360)%360;
                    Cell first=cell(p.getLocation());
                    if(!safe(p.getWorld(),first))throw new IllegalArgumentException("Punto inicial no es suelo peatonal seguro");
                    drafts.put(p.getUniqueId(),new Draft(id,p.getWorld().getName(),role,mode,yaw,new ArrayList<>(List.of(first))));
                    who.sendMessage("Ruta "+id+": inicio marcado. "+(mode==Mode.WALK?"Ve por tramos rectos y usa /vidaurbana punto. ":"")+"Termina con /vidaurbana guardar.");
                }
                case "punto" -> {
                    if(!(who instanceof Player p))return help(who);
                    Draft d=drafts.get(p.getUniqueId());if(d==null||d.mode()!=Mode.WALK)throw new IllegalArgumentException("No hay ruta peatonal en edicion");
                    if(!p.getWorld().getName().equals(d.world()))throw new IllegalArgumentException("Mismo mundo requerido");
                    Cell here=cell(p.getLocation()),prev=d.points().getLast();
                    if(here.y()!=prev.y()||(here.x()==prev.x())==(here.z()==prev.z()))throw new IllegalArgumentException("Tramo cardinal y horizontal; marca cada giro.");
                    if(d.points().size()>=MAX_POINTS)throw new IllegalArgumentException("Limite de puntos");
                    if(!safe(p.getWorld(),here))throw new IllegalArgumentException("Punto no transitable");
                    d.points().add(here);who.sendMessage("Punto "+d.points().size()+" guardado: "+here.csv());
                }
                case "guardar" -> {
                    if(!(who instanceof Player p))return help(who);Draft d=drafts.get(p.getUniqueId());if(d==null)throw new IllegalArgumentException("No hay ruta en edicion");
                    if(!p.getWorld().getName().equals(d.world()))throw new IllegalArgumentException("Mismo mundo requerido");
                    Route r=new Route(d.id(),d.world(),d.role(),d.mode(),d.yaw(),d.points());
                    if(!r.cells().stream().allMatch(a->safe(p.getWorld(),a)))throw new IllegalArgumentException("Ruta bloqueada, sin cargar, o sobre calzada; no se guardo.");
                    ArrayList<Route> replacement=new ArrayList<>(routes);replacement.add(r);
                    saveRoutes(replacement);drafts.remove(p.getUniqueId());who.sendMessage("Ruta "+r.id()+" validada y guardada ("+r.cells().size()+" celdas).");
                }
                case "cancelar" -> {if(who instanceof Player p)drafts.remove(p.getUniqueId());who.sendMessage("Edicion cancelada.");}
                case "borrar" -> {
                    if(args.length!=2)return help(who);String id=args[1];ArrayList<Route> replacement=new ArrayList<>(routes);
                    if(!replacement.removeIf(r->r.id().equals(id)))throw new IllegalArgumentException("Ruta desconocida");
                    saveRoutes(replacement);for(UUID uuid:List.copyOf(walkers.keySet()))if(walkers.get(uuid).route.id().equals(id))remove(uuid,false);
                    who.sendMessage("Ruta "+id+" retirada.");
                }
                default -> {return help(who);}
            }
        }catch(Exception e){who.sendMessage("Vida urbana: "+e.getMessage());}
        return true;
    }
    private void status(CommandSender who){
        who.sendMessage("Vida urbana "+(enabled?"activa":"apagada")+": "+walkers.size()+"/"+CAP+" NPCs; "+routes.size()+" rutas; "+invalid+" validaciones bloqueadas, "+unloaded+" sin chunks cargados.");
        for(Role r:Role.values())who.sendMessage(r.label+": "+walkers.values().stream().filter(w->w.route.role()==r).count()+"/"+r.cap);
        who.sendMessage("Reacciones "+(reactions?"activas":"apagadas")+": "+walkers.values().stream().filter(w->w.reaction!=null).count()+" en curso; "+walkers.values().stream().filter(w->w.temperament==Temperament.HUIDA).count()+" huidizos / "+walkers.values().stream().filter(w->w.temperament==Temperament.DEFENSA).count()+" defensivos / "+walkers.values().stream().filter(w->w.temperament==Temperament.ARMADO).count()+" armados.");
        who.sendMessage("Apariciones adaptadas al tramo: "+offsetSpawns);
        if(!lastError.isEmpty())who.sendMessage("Ultima incidencia: "+lastError);
    }
    private boolean help(CommandSender who){
        who.sendMessage("/vidaurbana estado | on | off | listar | recargar | reacciones on/off\n/vidaurbana ruta <id> <PEATON|EMPLEADO|COMERCIO|OCIO|SEGURIDAD> <caminar|puesto>\n/vidaurbana punto | guardar | cancelar | borrar <id>");return true;
    }
}
