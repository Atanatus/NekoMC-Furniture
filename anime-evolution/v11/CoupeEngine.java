
package nekomc.furniture;

import java.util.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.craftbukkit.entity.CraftEntity;
import net.kyori.adventure.text.Component;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.event.world.EntitiesLoadEvent;
import org.bukkit.event.world.EntitiesUnloadEvent;
import org.bukkit.inventory.*;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

public final class CoupeEngine implements Listener {
    static final String ID="puerto_coupe";
    static boolean vehicleId(String id){return VehicleProfiles.vehicleId(id);}
    static boolean sportId(String id){return VehicleProfiles.sportId(id);}
    private final JavaPlugin plugin;
    private final NamespacedKey kind,link,variant;
    private final Map<UUID,Car> cars=new HashMap<>();
    private final Set<UUID> occupied=new HashSet<>();
    private final Map<UUID,Integer> inputCooldown=new HashMap<>();
    private int tick;
    private long turboClock;
    private static final class Car {
        final ItemDisplay body;
        final VehicleProfiles.Profile profile;
        Interaction hit;
        ArmorStand driver,guest;
        CoupeDynamics.Drive drive=CoupeDynamics.STOPPED;
        double steering,slip;
        int reverseHold;
        TurboDrive.Pulse turbo=TurboDrive.READY;
        float yaw;
        Car(ItemDisplay body,VehicleProfiles.Profile profile){this.body=body;this.profile=profile;this.yaw=heading(body.getLocation().getYaw()-180);body.setTeleportDuration(3);applyBody(body,profile);}
    }
    CoupeEngine(JavaPlugin plugin){
        this.plugin=plugin;kind=new NamespacedKey(plugin,"neko_coupe_role");link=new NamespacedKey(plugin,"neko_coupe_link");variant=new NamespacedKey(plugin,"neko_coupe_variant");
    }
    void enable(){
        Bukkit.getPluginManager().registerEvents(this,plugin);
        for(World world:Bukkit.getWorlds())for(ItemDisplay d:world.getEntitiesByClass(ItemDisplay.class))register(d);
        Bukkit.getScheduler().runTaskTimer(plugin,this::update,1L,1L);
    }
    void disable(){for(Car car:cars.values())clearSeats(car);occupied.clear();cars.clear();}
    private static float heading(float yaw){return (yaw%360+360)%360;}
    private String role(Entity e){return e.getPersistentDataContainer().get(kind,PersistentDataType.STRING);}
    private void tag(Entity e,String role){e.getPersistentDataContainer().set(kind,PersistentDataType.STRING,role);}
    private UUID other(Entity e){String raw=e.getPersistentDataContainer().get(link,PersistentDataType.STRING);if(raw==null)return null;try{return UUID.fromString(raw);}catch(IllegalArgumentException ex){return null;}}
    private void bind(Entity e,Entity peer){e.getPersistentDataContainer().set(link,PersistentDataType.STRING,peer.getUniqueId().toString());}
    private VehicleProfiles.Profile profile(ItemDisplay d){return VehicleProfiles.profile(d.getPersistentDataContainer().get(variant,PersistentDataType.STRING));}
    private void register(ItemDisplay d){if("body".equals(role(d)))cars.computeIfAbsent(d.getUniqueId(),k->new Car(d,profile(d)));}
    @EventHandler public void load(EntitiesLoadEvent e){for(Entity ent:e.getEntities())if(ent instanceof ItemDisplay d)register(d);for(Entity ent:e.getEntities())if(ent instanceof Interaction i&&"hit".equals(role(i))){Car c=cars.get(other(i));if(c!=null){c.hit=i;applyHit(i,c.profile);}}}
    @EventHandler public void unload(EntitiesUnloadEvent e){
        for(Entity ent:e.getEntities())if(ent instanceof ItemDisplay d&&"body".equals(role(d))){
            Car c=cars.remove(d.getUniqueId());occupied.remove(d.getUniqueId());if(c!=null)clearSeats(c);
        }
    }
    private static void applyBody(ItemDisplay b,VehicleProfiles.Profile p){
        b.setDisplayWidth(p.displayWidth());b.setDisplayHeight(p.displayHeight());
        b.setTransformation(new Transformation(new Vector3f(0,p.scaleY()/2,0),new Quaternionf(),new Vector3f(p.scaleX(),p.scaleY(),p.scaleZ()),new Quaternionf()));
    }
    private static void applyHit(Interaction i,VehicleProfiles.Profile p){i.setInteractionWidth(p.interactionWidth());i.setInteractionHeight(p.interactionHeight());}
    private ArmorStand seat(Location position){
        return position.getWorld().spawn(position,ArmorStand.class,a->{
            tag(a,"seat"); a.setVisible(false);a.setGravity(false);a.setMarker(true);a.setInvulnerable(true);
            a.setBasePlate(false);a.setArms(false);a.setSilent(true);a.setPersistent(false);
            a.setCanPickupItems(false);a.setCollidable(false);
        });
    }
    private Location seatAt(Location center,float yaw,boolean driver,VehicleProfiles.Profile profile){
        CoupeDynamics.XZ o=VehicleProfiles.seatOffset(profile,yaw,driver);
        return new Location(center.getWorld(),center.getX()+o.x(),center.getY()+profile.seatY(),center.getZ()+o.z(),yaw,0);
    }
    private static Player occupant(ArmorStand seat){
        return seat==null||!seat.isValid()?null:seat.getPassengers().stream().filter(Player.class::isInstance).map(Player.class::cast).findFirst().orElse(null);
    }
    private void removeSeat(ArmorStand a){if(a!=null&&a.isValid()){a.eject();a.remove();}}
    private void clearSeats(Car c){removeSeat(c.driver);removeSeat(c.guest);c.driver=null;c.guest=null;resetMotion(c);}
    private void resetMotion(Car c){c.turbo=c.turbo.cancel(turboClock);c.drive=CoupeDynamics.STOPPED;c.steering=0;c.slip=0;c.reverseHold=0;}
    void place(Player p,Block floor,ItemStack held,String variantId){
        if(!p.hasPermission("nekomc.catalog")||!vehicleId(variantId))return;
        Location base=floor.getLocation().add(.5,1,.5);
        float yaw=heading(Math.round(p.getLocation().getYaw()/90f)*90f);
        VehicleProfiles.Profile profile=VehicleProfiles.profile(variantId);
        if(!clear(base,yaw,null,profile)){p.sendMessage("El vehículo necesita suelo plano y espacio libre.");return;}
        ItemDisplay body=null;Interaction marker=null;
        try{
            Location where=base.clone();where.setYaw(yaw+180f);
            ItemStack one=held.asOne();
            body=base.getWorld().spawn(where,ItemDisplay.class,b->{
                if(!ID.equals(variantId))b.getPersistentDataContainer().set(variant,PersistentDataType.STRING,variantId);
                tag(b,"body");b.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE);b.setItemStack(one);
                b.setPersistent(true);b.setTeleportDuration(3);b.setDisplayWidth(profile.displayWidth());b.setDisplayHeight(profile.displayHeight());
                applyBody(b,profile);
            });
            marker=base.getWorld().spawn(base,Interaction.class,i->{
                tag(i,"hit");i.setPersistent(true);i.setInteractionWidth(profile.interactionWidth());i.setInteractionHeight(profile.interactionHeight());i.setResponsive(false);
            });
            bind(body,marker);bind(marker,body);
            Car c=new Car(body,profile);c.hit=marker;cars.put(body.getUniqueId(),c);
            if(p.getGameMode()!=GameMode.CREATIVE)held.setAmount(held.getAmount()-1);
        }catch(RuntimeException ex){if(body!=null)body.remove();if(marker!=null)marker.remove();plugin.getLogger().warning("Coupe placement aborted: "+ex.getClass().getSimpleName());p.sendMessage("No se pudo colocar el coche.");}
    }
    private Interaction marker(Car c){
        if(c.hit!=null&&c.hit.isValid())return c.hit;
        UUID id=other(c.body);Entity e=id==null?null:Bukkit.getEntity(id);
        if(e instanceof Interaction i&&"hit".equals(role(i))){applyHit(i,c.profile);return c.hit=i;}
        return null;
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void click(PlayerInteractAtEntityEvent e){
        if(e.getHand()!=EquipmentSlot.HAND||!(e.getRightClicked() instanceof Interaction hit)||!"hit".equals(role(hit)))return;
        e.setCancelled(true);Player p=e.getPlayer();
        if(!p.hasPermission("nekomc.catalog")||p.isInsideVehicle())return;
        UUID id=other(hit);if(id==null)return;
        Entity root=Bukkit.getEntity(id);if(!(root instanceof ItemDisplay d)||!"body".equals(role(d)))return;
        Car c=cars.computeIfAbsent(id,k->new Car(d,profile(d)));c.hit=hit;applyHit(hit,c.profile);
        Integer last=inputCooldown.put(p.getUniqueId(),tick);if(last!=null&&tick-last<3)return;
        if(p.isSneaking()){
            if(occupant(c.driver)!=null||occupant(c.guest)!=null){p.sendMessage("El coche tiene ocupantes.");return;}
            ItemStack refund=c.body.getItemStack().asOne();
            clearSeats(c);c.body.remove();hit.remove();cars.remove(id);occupied.remove(id);
            if(p.getGameMode()!=GameMode.CREATIVE)for(ItemStack item:p.getInventory().addItem(refund).values())p.getWorld().dropItemNaturally(p.getLocation(),item);
            return;
        }
        boolean driverFree=occupant(c.driver)==null,guestFree=c.profile.seats()>1&&occupant(c.guest)==null;
        if(!driverFree&&!guestFree){p.sendMessage("No quedan asientos libres.");return;}
        boolean driving=driverFree;
        Location now=c.body.getLocation();
        ArmorStand mount=driving?c.driver:c.guest;
        if(mount==null||!mount.isValid()){mount=seat(seatAt(now,c.yaw,driving,c.profile));if(driving)c.driver=mount;else c.guest=mount;}
        if(!mount.addPassenger(p)){removeSeat(mount);p.sendMessage("No se pudo ocupar el asiento.");return;}
        occupied.add(id);
        Component keys=Component.keybind("key.togglePerspective");
        Component controls=driving?Component.text("W/S: gas y freno | A/D: giro | ")
            .append(Component.keybind("key.jump")).append(Component.text(": freno de mano | ")):Component.text("Copiloto | ");
        if(driving&&TurboDrive.supported(c.profile))controls=controls.append(Component.keybind("key.swapOffhand")).append(Component.text(": turbo con W | "));
        p.sendActionBar(controls.append(keys).append(Component.text(": cámara | "))
            .append(Component.keybind("key.sneak")).append(Component.text(": bajar")));
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void turboKey(PlayerSwapHandItemsEvent e){
        Player p=e.getPlayer();
        if(!p.hasPermission("nekomc.catalog")||!p.isInsideVehicle())return;
        for(UUID id:occupied){
            Car c=cars.get(id);if(c==null||!c.body.isValid()||!TurboDrive.supported(c.profile)||c.driver==null)continue;
            if(!c.driver.equals(p.getVehicle())||occupant(c.driver)==null||!occupant(c.driver).getUniqueId().equals(p.getUniqueId()))continue;
            e.setCancelled(true);Input in=p.getCurrentInput();
            var next=TurboDrive.request(c.profile,c.turbo,turboClock,in.isForward(),in.isBackward(),in.isJump(),c.drive.speed());
            if(!next.equals(c.turbo)){c.turbo=next;p.sendActionBar(Component.text("TURBO ACTIVADO",net.kyori.adventure.text.format.NamedTextColor.AQUA));}
            else if(!c.turbo.ready(turboClock))p.sendActionBar(Component.text("Turbo en recarga",net.kyori.adventure.text.format.NamedTextColor.GOLD));
            else p.sendActionBar(Component.text("Mantén W y pulsa F para el turbo"));
            return;
        }
    }
    private void turboEffects(Car c,Player p,boolean boosted){
        if(!TurboDrive.supported(c.profile))return;
        if(turboClock%10==0){
            String state=boosted?"TURBO":c.turbo.ready(turboClock)?"TURBO LISTO":"RECARGA";
            var color=boosted?net.kyori.adventure.text.format.NamedTextColor.AQUA:c.turbo.ready(turboClock)?net.kyori.adventure.text.format.NamedTextColor.GREEN:net.kyori.adventure.text.format.NamedTextColor.GOLD;
            p.sendActionBar(Component.text(String.format(java.util.Locale.ROOT,"%.0f km/h  |  ",Math.abs(c.drive.speed())*72)).append(Component.text(state,color)));
        }
        if(boosted&&turboClock%4==0&&c.drive.speed()>.20){
            var off=CoupeDynamics.offset(c.yaw,0,-c.profile.halfLength()-.12);Location rear=c.body.getLocation().add(off.x(),.25,off.z());
            rear.getWorld().spawnParticle(Particle.DUST,rear,2,.08,.04,.08,0,new Particle.DustOptions(Color.fromRGB(125,231,255),1.0f));
            rear.getWorld().spawnParticle(Particle.DUST,rear,1,.04,.03,.04,0,new Particle.DustOptions(Color.fromRGB(239,252,255),.65f));
        }
    }
    private boolean clear(Location at,float yaw,UUID own,VehicleProfiles.Profile profile){return clear(at,yaw,own,profile,new HashMap<>());}
    private boolean clear(Location at,float yaw,UUID own,VehicleProfiles.Profile profile,Map<Long,Boolean> road){
        World w=at.getWorld();
        int y=(int)Math.floor(at.getY()+.001);
        if(y-1<w.getMinHeight()||y+profile.clearance()>=w.getMaxHeight()||!w.getWorldBorder().isInside(at))return false;
        double radius=VehicleProfiles.radius(profile)+.03;
        int x0=(int)Math.floor(at.getX()-radius),x1=(int)Math.floor(at.getX()+radius);
        int z0=(int)Math.floor(at.getZ()-radius),z1=(int)Math.floor(at.getZ()+radius);
        for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++){
            if(!VehicleProfiles.overlapsTile(profile,at.getX(),at.getZ(),yaw,x,z))continue;
            long tile=((long)x<<32)|(z&0xffffffffL);
            final int bx=x,bz=z;
            if(!road.computeIfAbsent(tile,k->roadTile(w,bx,y,bz,profile.clearance())))return false;
        }
        for(Car c:cars.values()){
            if(!c.body.isValid()||c.body.getUniqueId().equals(own)||!c.body.getWorld().equals(w))continue;
            Location b=c.body.getLocation();
            boolean sameLevel=at.getY()<b.getY()+c.profile.height()&&b.getY()<at.getY()+profile.height();
            if(sameLevel&&VehicleProfiles.overlap(profile,at.getX(),at.getZ(),yaw,c.profile,b.getX(),b.getZ(),c.yaw))return false;
        }
        return true;
    }
    private static boolean roadTile(World w,int x,int y,int z,int clearance){
        if(!w.isChunkLoaded(Math.floorDiv(x,16),Math.floorDiv(z,16)))return false;
        Block ground=w.getBlockAt(x,y-1,z);
        if(ground.isLiquid()||!fullSurface(ground))return false;
        for(int i=y;i<y+clearance;i++){Block b=w.getBlockAt(x,i,z);if(b.isLiquid()||!b.getCollisionShape().getBoundingBoxes().isEmpty())return false;}
        return true;
    }
    private static boolean fullSurface(Block b){
        if(!b.getType().isSolid())return false;
        for(BoundingBox bb:b.getCollisionShape().getBoundingBoxes()){
            if(bb.getWidthX()>=.9999&&bb.getHeight()>=.9999&&bb.getWidthZ()>=.9999)return true;
        }
        return false;
    }
    // Keep passenger mounts intact. Use normal entity tracking instead of a teleport per tick.
    private static void track(Entity entity,Location pos,boolean seat){
        if(entity==null||!entity.isValid())return;
        var handle=((CraftEntity)entity).getHandle();
        handle.setPos(pos.getX(),pos.getY(),pos.getZ());
        handle.setYRot(pos.getYaw());
        handle.needsSync=true;
        if(seat)for(Entity rider:entity.getPassengers())handle.positionRider(((CraftEntity)rider).getHandle());
    }
    private boolean move(Car c,Location to,float yaw){
        Interaction hit=marker(c);if(hit==null)return false;
        Location render=to.clone();render.setYaw(yaw+180);
        track(c.body,render,false);
        track(hit,to,false);
        track(c.driver,seatAt(to,yaw,true,c.profile),true);
        track(c.guest,seatAt(to,yaw,false,c.profile),true);
        c.yaw=yaw;return true;
    }
    private void update(){
        ++tick;++turboClock;
        if(tick%160==0)inputCooldown.values().removeIf(t->tick-t>80);
        Iterator<UUID> it=occupied.iterator();
        while(it.hasNext()){
            UUID id=it.next();Car c=cars.get(id);if(c==null||!c.body.isValid()){it.remove();if(c!=null){clearSeats(c);cars.remove(id);}continue;}
            Player driver=occupant(c.driver),guest=occupant(c.guest);
            if(driver==null){removeSeat(c.driver);c.driver=null;resetMotion(c);}
            if(guest==null){removeSeat(c.guest);c.guest=null;}
            if(driver==null&&guest==null){it.remove();continue;}
            if(driver==null)continue;
            Input in=driver.getCurrentInput();
            boolean w=in.isForward(),s=in.isBackward(),handbrake=in.isJump();
            boolean left=in.isLeft(),right=in.isRight();
            if(c.profile.canReverse()&&s&&!w&&!handbrake&&c.drive.speed()<=0)c.reverseHold=Math.min(20,c.reverseHold+1);else c.reverseHold=0;
            boolean drifting=VehicleProfiles.drifting(c.profile,handbrake,left,right,c.drive.speed(),c.slip);
            boolean wasBoosted=c.turbo.active(turboClock);
            if(!w||s||handbrake)c.turbo=c.turbo.cancel(turboClock);
            boolean boosted=c.turbo.active(turboClock)&&TurboDrive.supported(c.profile);
            var next=TurboDrive.drive(c.profile,c.drive,w,s,handbrake,drifting,c.reverseHold,wasBoosted);
            double distance=next.speed();
            c.drive=next;
            if(Math.abs(distance)<.00001){c.steering=0;c.slip=0;turboEffects(c,driver,false);continue;}
            double handlingSpeed=VehicleProfiles.handlingSpeed(c.profile,distance);
            c.steering=drifting?CoupeDynamics.driftSteering(c.steering,handlingSpeed,right):CoupeDynamics.steering(c.steering,handlingSpeed,left,right);
            double lastSlip=c.slip;
            c.slip=distance>0?CoupeDynamics.slide(c.slip,c.steering,drifting):0;
            Location from=c.body.getLocation();
            var dx=CoupeDynamics.offset(heading((float)(c.yaw+c.steering*.5-(lastSlip+c.slip)*.5)),0,distance);
            float yaw=heading((float)(c.yaw+c.steering));
            Map<Long,Boolean> road=new HashMap<>();
            Location pos=from;
            int steps=CoupeDynamics.sweepSteps(distance);
            boolean valid=true;
            for(int step=1;step<=steps;step++){
                double fraction=(double)step/steps;
                pos=from.clone().add(dx.x()*fraction,0,dx.z()*fraction);
                if(!clear(pos,heading((float)(c.yaw+c.steering*fraction)),id,c.profile,road)){valid=false;break;}
            }
            if(!valid||!move(c,pos,yaw)){resetMotion(c);turboEffects(c,driver,false);continue;}
            turboEffects(c,driver,boosted);
        }
    }
}
