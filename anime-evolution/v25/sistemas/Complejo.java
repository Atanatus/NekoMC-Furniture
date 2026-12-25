package nekomc.complejo;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.event.world.*;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.components.FoodComponent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;
import org.bukkit.util.Vector;
import org.bukkit.util.BoundingBox;
import io.papermc.paper.datacomponent.DataComponentTypes;
import io.papermc.paper.datacomponent.item.Consumable;
import io.papermc.paper.datacomponent.item.consumable.ItemUseAnimation;
import org.bukkit.craftbukkit.entity.CraftEntity;
import net.kyori.adventure.text.Component;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public final class Complejo extends JavaPlugin implements Listener {
    static final int MAX_CARTS=12,MAX_SEATS=80,MAX_ROUTES=24,MAX_RIDERS=12,MAX_TERMINALS=64;
    static final NamespacedKey CATALOG_ROOT=new NamespacedKey("nekomccatalog","root"), CATALOG_ID=new NamespacedKey("nekomccatalog","furniture_id");
    final Map<String,Cart> carts=new LinkedHashMap<>();
    final Map<String,Route> routes=new LinkedHashMap<>();
    final Map<UUID,Seat> seats=new HashMap<>();
    final Map<UUID,Ride> rides=new HashMap<>();
    final Map<UUID,Location> previous=new HashMap<>();
    final Map<UUID,Long> cooldown=new HashMap<>();
    final Map<UUID,Long> arrival=new HashMap<>();
    final Map<UUID,Long> clicks=new HashMap<>();
    final Set<Pos> terminals=new HashSet<>();
    final Map<Pos,Float> fixedSeats=new HashMap<>();
    long tick;
    boolean dirty,shuttingDown,stateWritable=true;
    BukkitTask task;
    Path file;
    NamespacedKey ownsKey,foodKey;
    record Pos(UUID world,int x,int y,int z) {
        static Pos from(Location l){return new Pos(l.getWorld().getUID(),l.getBlockX(),l.getBlockY(),l.getBlockZ());}
        Location center(){World w=Bukkit.getWorld(world);return w==null?null:new Location(w,x+.5,y,z+.5);}
    }
    record Route(String id,Pos start,Pos end){}
    static final class Cart {
        final String id;UUID world;double x,y,z;float yaw;
        UUID driver;ItemDisplay model;Interaction hit;ArmorStand carrier;
        Cart(String id,UUID world,double x,double y,double z,float yaw){this.id=id;this.world=world;this.x=x;this.y=y;this.z=z;this.yaw=yaw;}
        Location pos(){World w=Bukkit.getWorld(world);return w==null?null:new Location(w,x,y,z,yaw,0);}
    }
    record Seat(UUID origin,ArmorStand carrier,Location anchor){}
    static final class Ride {
        final Route route;final ArmorStand carrier;double progress=0;
        Ride(Route r,ArmorStand stand){route=r;carrier=stand;}
    }
    enum Snack {
        POP("cine_palomitas","Palomitas de cine",2,.2f,false,11),
        SODA("cine_refresco","Refresco de cine",1,.1f,true,13),
        COFFEE("cafe_taza","Cafe",1,.1f,true,15);
        final String id,title;final int nutrition,slot;final float saturation;final boolean drink;
        Snack(String i,String t,int n,float s,boolean d,int sl){id=i;title=t;nutrition=n;saturation=s;drink=d;slot=sl;}
    }
    static final class OrderMenu implements InventoryHolder {
        final UUID user;final Location terminal;final long expires;final boolean cafe;Inventory inv;
        OrderMenu(Player p,Location l,long e,boolean cafe){user=p.getUniqueId();terminal=l.clone();expires=e;this.cafe=cafe;}
        boolean offers(Snack snack){return !cafe||snack!=Snack.POP;}
        @Override public Inventory getInventory(){return inv;}
    }
    @Override public void onEnable(){
        ownsKey=new NamespacedKey(this,"owned");foodKey=new NamespacedKey(this,"snack");
        file=getDataFolder().toPath().resolve("state-v1.tsv");
        loadState();
        getServer().getPluginManager().registerEvents(this,this);
        task=getServer().getScheduler().runTaskTimer(this,this::pulse,1,1);
        getLogger().info("Complejo v0.1.3: cine/asientos, concesiones, carritos y escaleras. No instala ni cambia bloques.");
    }
    @Override public void onDisable(){
        shuttingDown=true;if(task!=null)task.cancel();
        for(UUID u:new ArrayList<>(seats.keySet()))stopSeat(u);
        for(UUID u:new ArrayList<>(rides.keySet()))stopRide(u,false);
        for(Cart c:carts.values())despawnCart(c);
        saveState();
    }
    static boolean near(Location a,Location b,double r){return a!=null&&b!=null&&a.getWorld()!=null&&a.getWorld().equals(b.getWorld())&&a.distanceSquared(b)<=r*r;}
    static boolean loaded(Location l){return l!=null&&l.getWorld()!=null&&l.getBlockY()>=l.getWorld().getMinHeight()&&l.getBlockY()<l.getWorld().getMaxHeight()&&l.getWorld().isChunkLoaded(l.getBlockX()>>4,l.getBlockZ()>>4);}
    static Block block(World w,int x,int y,int z){if(y<w.getMinHeight()||y>=w.getMaxHeight()||!w.isChunkLoaded(x>>4,z>>4))return null;return w.getBlockAt(x,y,z);}
    static boolean pass(World w,double x,double y,double z){
        Block b=block(w,(int)Math.floor(x),(int)Math.floor(y),(int)Math.floor(z));
        return b!=null&&b.isPassable()&&!b.isLiquid();
    }
    // Never force-load a chunk, or ignore a solid block within the rider's clearance.
    static boolean clearBody(Location feet,double radius,double height){
        if(!loaded(feet))return false;
        World w=feet.getWorld();
        for(double x=-radius;x<=radius+.001;x+=Math.max(.15,radius*2))
            for(double z=-radius;z<=radius+.001;z+=Math.max(.15,radius*2))
                for(double y=.05;y<height;y+=.45)if(!pass(w,feet.getX()+x,feet.getY()+y,feet.getZ()+z))return false;
        return pass(w,feet.getX(),feet.getY()+height-.05,feet.getZ());
    }
    // Physical staircase support: highest collidable block near the expected path.
    // Approximate stair bounding boxes deliberately overestimate height to avoid clipping.
    static double supportAt(World w,double x,double expected,double z){
        int bx=(int)Math.floor(x),bz=(int)Math.floor(z);
        int start=(int)Math.floor(expected+.9);
        double best=Double.NaN;
        for(int by=start;by>=start-3;by--){
            Block b=block(w,bx,by,bz);if(b==null)return Double.NaN;
            if(b.isPassable()||b.isLiquid())continue;
            double top=b.getBoundingBox().getMaxY();
            if(top<by||top>by+2)top=by+1;
            if(top<=expected+1.05&&top>=expected-1.1){best=top;break;}
        }
        return best;
    }
    static boolean supported(Location l){
        if(!loaded(l))return false;double top=supportAt(l.getWorld(),l.getX(),l.getY(),l.getZ());
        return Double.isFinite(top)&&Math.abs(top-l.getY())<=.32;
    }
    static Location offset(Location l,double forward,double lateral,double y){
        double rad=Math.toRadians(l.getYaw()),fx=-Math.sin(rad),fz=Math.cos(rad);
        return l.clone().add(fx*forward+fz*lateral,y,fz*forward-fx*lateral);
    }
    ItemDisplay catalogDisplay(Entity ent){
        String id=ent.getPersistentDataContainer().get(CATALOG_ROOT,PersistentDataType.STRING);
        if(id==null)return null;
        try{
            Entity e=Bukkit.getEntity(UUID.fromString(id));
            if(e instanceof ItemDisplay d&&d.isValid()&&d.getWorld().equals(ent.getWorld())
               &&d.getUniqueId().toString().equals(d.getPersistentDataContainer().get(CATALOG_ROOT,PersistentDataType.STRING)))return d;
        }catch(IllegalArgumentException ignored){}
        return null;
    }
    ArmorStand carrier(Location p){
        if(!loaded(p))return null;
        ArmorStand a=p.getWorld().spawn(p,ArmorStand.class,e->{
            e.setVisible(false);e.setMarker(true);e.setBasePlate(false);e.setArms(false);e.setCanPickupItems(false);
            e.setGravity(false);e.setInvulnerable(true);e.setSilent(true);e.setPersistent(false);
            e.setCollidable(false);e.getPersistentDataContainer().set(ownsKey,PersistentDataType.STRING,"carrier");
        });
        return a;
    }
    boolean mayRide(Player p){
        return p.hasPermission("nekomc.complejo.use")&&!p.isDead()&&!p.isInsideVehicle()&&!p.isFlying()
            &&p.getGameMode()!=GameMode.SPECTATOR&&!p.isSneaking()&&!seats.containsKey(p.getUniqueId())&&!rides.containsKey(p.getUniqueId())
            &&carts.values().stream().noneMatch(c->p.getUniqueId().equals(c.driver));
    }
    boolean occupySeat(Player p,Location at,UUID origin){
        if(!mayRide(p)||seats.size()>=MAX_SEATS||!near(p.getLocation(),at,4)||!clearBody(at,.24,1.55)
           ||seats.values().stream().anyMatch(s->Objects.equals(origin,s.origin())||near(at,s.anchor(),.75))){
            p.sendMessage("Butaca ocupada o no disponible.");return false;
        }
        // Model contract is seat center (8,7.8,7) / 16; the invisible mount is at this height.
        ArmorStand a=carrier(at);if(a==null)return false;
        if(!a.addPassenger(p)){a.remove();return false;}
        seats.put(p.getUniqueId(),new Seat(origin,a,at.clone()));
        p.sendMessage("Sentado. Pulsa Mayus para levantarte.");return true;
    }
    void stopSeat(UUID u){Seat s=seats.remove(u);if(s!=null){s.carrier().eject();s.carrier().remove();}}
    void openOrder(Player p,Location at){openOrder(p,at,false);}
    void openOrder(Player p,Location at,boolean cafe){
        if(!p.hasPermission("nekomc.complejo.use")||!near(p.getLocation(),at,5))return;
        OrderMenu h=new OrderMenu(p,at,tick+600,cafe);
        h.inv=Bukkit.createInventory(h,27,Component.text(cafe?"NekoMC | Cafeteria":"NekoMC | Concesiones"));
        for(Snack snack:Snack.values())if(h.offers(snack))h.inv.setItem(snack.slot,makeSnack(snack));
        p.openInventory(h.inv);
    }
    ItemStack model(String id,String title){
        ItemStack item=new ItemStack(Material.PAPER);ItemMeta m=item.getItemMeta();
        m.displayName(Component.text(title));m.setItemModel(new NamespacedKey("nekomc","furniture/"+id));item.setItemMeta(m);return item;
    }
    ItemStack makeSnack(Snack s){
        ItemStack item=model(s.id,s.title);ItemMeta m=item.getItemMeta();
        m.getPersistentDataContainer().set(foodKey,PersistentDataType.STRING,s.id);
        m.setMaxStackSize(16);FoodComponent f=m.getFood();f.setNutrition(s.nutrition);f.setSaturation(s.saturation);f.setCanAlwaysEat(true);m.setFood(f);
        item.setItemMeta(m);
        item.setData(DataComponentTypes.CONSUMABLE,Consumable.consumable().consumeSeconds(s.drink?1f:1.6f)
            .animation(s.drink?ItemUseAnimation.DRINK:ItemUseAnimation.EAT)
            .sound(s.drink?Sound.ENTITY_GENERIC_DRINK:Sound.ENTITY_GENERIC_EAT).hasConsumeParticles(!s.drink));
        return item;
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true) public void orderClick(InventoryClickEvent e){
        if(!(e.getView().getTopInventory().getHolder() instanceof OrderMenu menu))return;
        e.setCancelled(true);if(!(e.getWhoClicked() instanceof Player p)||!menu.user.equals(p.getUniqueId()))return;
        if(tick>menu.expires||!near(p.getLocation(),menu.terminal,6)){p.closeInventory();return;}
        if(e.getRawSlot()<0||e.getRawSlot()>=27||!e.isLeftClick()||e.isShiftClick())return;
        if(cooldown.getOrDefault(menu.user,0L)>tick)return;
        for(Snack snack:Snack.values())if(menu.offers(snack)&&snack.slot==e.getRawSlot()){
            cooldown.put(menu.user,tick+8);
            ItemStack item=makeSnack(snack);
            if(!p.getInventory().addItem(item).isEmpty())p.sendMessage("Inventario lleno.");
            else {p.playSound(p.getLocation(),Sound.ENTITY_EXPERIENCE_ORB_PICKUP,.4f,1.3f);p.sendMessage("Pedido: "+snack.title+" (prototipo gratuito).");}
            return;
        }
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true) public void orderDrag(InventoryDragEvent e){if(e.getView().getTopInventory().getHolder() instanceof OrderMenu)e.setCancelled(true);}
    @EventHandler(priority=EventPriority.LOWEST,ignoreCancelled=true) public void interactAt(PlayerInteractAtEntityEvent e){clickEntity(e);}
    @EventHandler(priority=EventPriority.LOWEST,ignoreCancelled=true) public void interact(PlayerInteractEntityEvent e){clickEntity(e);}
    private void clickEntity(PlayerInteractEntityEvent e){
        if(e.getHand()!=EquipmentSlot.HAND)return;
        Player p=e.getPlayer();Entity ent=e.getRightClicked();
        if(!near(p.getLocation(),ent.getLocation(),5))return;
        String owned=ent.getPersistentDataContainer().get(ownsKey,PersistentDataType.STRING);
        if(owned!=null&&owned.startsWith("cart:")){
            Cart c=carts.get(owned.substring(5));e.setCancelled(true);
            if(c==null||!(ent.getUniqueId().equals(c.hit==null?null:c.hit.getUniqueId())||ent.getUniqueId().equals(c.model==null?null:c.model.getUniqueId())))return;
            if(debounce(p))clickCart(p,c);return;
        }
        if(p.isSneaking())return; // preserve the catalog's normal removal gesture.
        ItemDisplay d=catalogDisplay(ent);if(d==null)return;
        String id=d.getPersistentDataContainer().get(CATALOG_ID,PersistentDataType.STRING);
        if("cine_butaca".equals(id)){
            e.setCancelled(true);if(debounce(p)){Location at=offset(d.getLocation(),.0625,0,-.0125);occupySeat(p,at,d.getUniqueId());}
        }else if("silla_comedor".equals(id)){
            // Existing NekoMC cafeteria chair: seat top 11/16, center 8/16. Same north front.
            e.setCancelled(true);if(debounce(p))occupySeat(p,d.getLocation().clone().add(0,.1875,0),d.getUniqueId());
        }else if("cine_mostrador".equals(id)){
            e.setCancelled(true);if(debounce(p))openOrder(p,d.getLocation());
        }else if("cafe_barra".equals(id)||"cafe_vitrina".equals(id)){
            e.setCancelled(true);if(debounce(p))openOrder(p,d.getLocation(),true);
        }
        // cine_terminal is reserved for the separate cinema/browser client module.
    }
    boolean debounce(Player p){UUID id=p.getUniqueId();if(clicks.getOrDefault(id,-10L)+2>tick)return false;clicks.put(id,tick);return true;}
    @EventHandler(priority=EventPriority.LOWEST,ignoreCancelled=true) public void clickBlock(PlayerInteractEvent e){
        if(e.getHand()!=EquipmentSlot.HAND||e.getAction()!=org.bukkit.event.block.Action.RIGHT_CLICK_BLOCK||e.getClickedBlock()==null||e.getPlayer().isSneaking())return;
        Player p=e.getPlayer();Pos pos=Pos.from(e.getClickedBlock().getLocation());
        if(terminals.contains(pos)){e.setCancelled(true);if(debounce(p))openOrder(p,pos.center());return;}
        Pos seat=new Pos(pos.world(),pos.x(),pos.y()+1,pos.z());Float yaw=fixedSeats.get(seat);
        if(yaw!=null){e.setCancelled(true);if(debounce(p)){Location at=seat.center();if(at!=null){at.setYaw(yaw);occupySeat(p,at,UUID.nameUUIDFromBytes(seat.toString().getBytes(StandardCharsets.UTF_8)));}}}
    }
    void clickCart(Player p,Cart c){
        if(!near(p.getLocation(),c.pos(),3.4)||!p.hasPermission("nekomc.complejo.use"))return;
        UUID u=p.getUniqueId();
        if(u.equals(c.driver)){releaseDriver(c);p.sendMessage("Carrito aparcado.");return;}
        if(c.driver==null){
            if(!mayRide(p))return;c.driver=u;dirty=true;
            p.sendMessage("Agarras el carrito. Anda normalmente; Mayus o /complejo soltar para dejarlo.");return;
        }
        if(c.carrier==null||!c.carrier.isValid()||!c.carrier.getPassengers().isEmpty()||!mayRide(p)){p.sendMessage("Carrito ocupado.");return;}
        if(c.carrier.addPassenger(p))p.sendMessage("Vas en el carrito. Pulsa Mayus para bajar voluntariamente.");
    }
    static boolean furnitureClear(Location center,double rx,double ry,double rz){
        if(!loaded(center))return false;
        BoundingBox body=new BoundingBox(center.getX()-rx,center.getY()-ry,center.getZ()-rz,center.getX()+rx,center.getY()+ry,center.getZ()+rz);
        for(Entity e:center.getWorld().getNearbyEntities(center,rx+1,ry+1,rz+1)){
            if(e instanceof Interaction&&e.getPersistentDataContainer().has(CATALOG_ROOT,PersistentDataType.STRING)&&e.getBoundingBox().overlaps(body))return false;
        }
        return true;
    }
    static boolean walkClear(Location feet){return clearBody(feet,.28,1.9)&&furnitureClear(feet.clone().add(0,.95,0),.28,.9,.28);}
    boolean cartClear(Location anchor,Cart self){
        if(!loaded(anchor))return false;
        // Front anchor and back wheel/handle; require broad 2-block footprint and flat solid support.
        for(double f:new double[]{.25,-.3,-.85})for(double side:new double[]{-.36,0,.36}){
            Location at=offset(anchor,f,side,0);
            if(!supported(at)||!clearBody(at,.09,1.85))return false;
        }
        // Avoid crossing other managed carts; their visual models do not have physical collision boxes.
        for(Cart other:carts.values()){
            Location q=other.pos();if(other==self||q==null)continue;
            if(other.model!=null&&near(q,anchor,1.1))return false;
        }
        Location middle=offset(anchor,-.33,0,.8);
        double rad=Math.toRadians(anchor.getYaw()),fx=Math.abs(Math.sin(rad)),fz=Math.abs(Math.cos(rad));
        if(!furnitureClear(middle,.86*fx+.42*fz,.78,.86*fz+.42*fx))return false;
        for(Entity e:anchor.getWorld().getNearbyEntities(middle,.78,.9,.95))if(e instanceof Player p){
            if(self!=null&&(p.getUniqueId().equals(self.driver)||self.carrier!=null&&self.carrier.getPassengers().contains(p)))continue;
            if(p.getGameMode()!=GameMode.SPECTATOR)return false;
        }
        return true;
    }
    void spawnCartEntities(Cart c){
        Location at=c.pos();if(!loaded(at)||!cartClear(at,c))return;
        if(c.model!=null&&c.model.isValid()&&c.hit!=null&&c.hit.isValid()&&c.carrier!=null&&c.carrier.isValid())return;
        despawnCart(c);
        ItemDisplay d=null;Interaction h=null;ArmorStand a=null;
        try{
            d=at.getWorld().spawn(at.clone().add(0,.5,0),ItemDisplay.class,e->{
                e.setItemStack(model("hiper_carrito","Carrito de compra"));e.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE);
                e.setGravity(false);e.setPersistent(false);e.setTeleportDuration(2);e.setDisplayWidth(3);e.setDisplayHeight(2);
                e.getPersistentDataContainer().set(ownsKey,PersistentDataType.STRING,"cart:"+c.id);
            });
            Location hit=offset(at,-.42,0,0);
            h=at.getWorld().spawn(hit,Interaction.class,e->{e.setInteractionWidth(1.35f);e.setInteractionHeight(1.25f);e.setResponsive(true);e.setPersistent(false);e.getPersistentDataContainer().set(ownsKey,PersistentDataType.STRING,"cart:"+c.id);});
            a=carrier(at.clone().add(0,.8125,0));
            if(a==null)throw new IllegalStateException("carrier");
            c.model=d;c.hit=h;c.carrier=a;
        }catch(Exception ex){if(a!=null)a.remove();if(h!=null)h.remove();if(d!=null)d.remove();getLogger().warning("Carrito no creado: "+ex.getClass().getSimpleName());}
    }
    void releaseDriver(Cart c){c.driver=null;dirty=true;if(c.carrier!=null&&c.carrier.isValid())c.carrier.eject();}
    void despawnCart(Cart c){
        releaseDriver(c);
        if(c.carrier!=null)c.carrier.remove();if(c.hit!=null)c.hit.remove();if(c.model!=null)c.model.remove();
        c.carrier=null;c.hit=null;c.model=null;
    }
    void moveCart(Cart c){
        Location at=c.pos();
        if(!loaded(at)||c.model==null||!c.model.isValid()||c.hit==null||!c.hit.isValid()||c.carrier==null||!c.carrier.isValid()){despawnCart(c);return;}
        if(c.driver==null)return;Player p=Bukkit.getPlayer(c.driver);
        if(p==null||!p.isOnline()||p.isDead()||p.isSneaking()||p.isFlying()||p.isInsideVehicle()||!near(p.getLocation(),at,5)||Math.abs(p.getLocation().getY()-at.getY())>.48){releaseDriver(c);return;}
        Location target=offset(p.getLocation(),1.42,0,0);
        target.setY(at.getY());target.setPitch(0);
        double dx=target.getX()-at.getX(),dz=target.getZ()-at.getZ(),d=Math.hypot(dx,dz);
        float yaw=ComplexMath.turn(at.getYaw(),target.getYaw(),18f);
        if(d<.035&&Math.abs(yaw-at.getYaw())<.4)return;
        double scale=d>.16?.16/d:1;Location next=at.clone().add(dx*scale,0,dz*scale);next.setYaw(yaw);
        if(!cartClear(next,c))return;
        // Same local server tracking strategy as the tested NekoMC transport engine.
        // Preflight checks above guarantee every movement stays in loaded, clear space.
        if(!track(c.carrier,next.clone().add(0,.8125,0),true)||!track(c.model,next.clone().add(0,.5,0),false)||!track(c.hit,offset(next,-.42,0,0),false)){
            despawnCart(c);return;
        }
        c.x=next.getX();c.z=next.getZ();c.yaw=next.getYaw();dirty=true;
    }
    static boolean track(Entity e,Location l,boolean seat){
        if(e==null||!e.isValid()||!loaded(l)||!e.getWorld().equals(l.getWorld()))return false;
        try{var h=((CraftEntity)e).getHandle();h.setPos(l.getX(),l.getY(),l.getZ());h.setYRot(l.getYaw());h.needsSync=true;
            if(seat)for(Entity rider:e.getPassengers())h.positionRider(((CraftEntity)rider).getHandle());return true;
        }catch(RuntimeException|LinkageError err){return false;}
    }
    Location path(Route r,double progress){
        Location a=r.start().center(),b=r.end().center();if(a==null||b==null)return null;
        Location l=a.clone().add(b.clone().subtract(a).toVector().multiply(progress));
        l.setDirection(b.toVector().subtract(a.toVector()).setY(0));l.setPitch(0);
        double highest=Double.NEGATIVE_INFINITY;
        for(double dx:new double[]{-.28,0,.28})for(double dz:new double[]{-.28,0,.28}){double top=supportAt(l.getWorld(),l.getX()+dx,l.getY(),l.getZ()+dz);if(!Double.isFinite(top))return null;highest=Math.max(highest,top);}
        l.setY(highest+.015);return l;
    }
    boolean validRoute(Route r,boolean validateWorld){
        Pos a=r.start(),b=r.end();
        if(!a.world().equals(b.world())||!ComplexMath.validRoute(a.x(),a.y(),a.z(),b.x(),b.y(),b.z()))return false;
        if(!validateWorld)return true;
        int n=(int)Math.ceil(Math.hypot(a.x()-b.x(),a.z()-b.z())*4);
        for(int i=0;i<=n;i++){Location l=path(r,(double)i/n);if(l==null||!walkClear(l))return false;}
        return true;
    }
    boolean beginRide(Player p,Route r){
        if(!mayRide(p)||rides.size()>=MAX_RIDERS||arrival.getOrDefault(p.getUniqueId(),0L)>tick)return false;
        Location l=path(r,0);if(!near(p.getLocation(),l,1.3)||!walkClear(l))return false;
        ArmorStand a=carrier(l);if(a==null)return false;
        if(!a.addPassenger(p)){a.remove();return false;}
        rides.put(p.getUniqueId(),new Ride(r,a));p.sendMessage("Escalera mecanica: Mayus para salir.");return true;
    }
    void stopRide(UUID u,boolean completed){
        Ride r=rides.remove(u);if(r!=null){r.carrier.eject();r.carrier.remove();arrival.put(u,tick+40);
            Player p=Bukkit.getPlayer(u);if(completed&&p!=null){Location landing=path(r.route,1);if(landing!=null&&clearBody(landing,.28,1.9)&&walkClear(landing)&&near(p.getLocation(),landing,2))p.teleport(landing);p.sendMessage("Fin de la escalera.");}}
    }
    void moveRide(UUID u,Ride r){
        Player p=Bukkit.getPlayer(u);
        if(p==null||!p.isOnline()||p.isDead()||p.isSneaking()||!r.carrier.isValid()||!r.carrier.getPassengers().contains(p)){stopRide(u,false);return;}
        Pos a=r.route.start(),b=r.route.end();
        double len=Math.hypot(a.x()-b.x(),a.z()-b.z());
        double next=ComplexMath.progress(r.progress,len,.10);
        Location at=path(r.route,next);
        if(at==null||!walkClear(at)||!near(r.carrier.getLocation(),at,1.5)){
            stopRide(u,false);p.sendMessage("Escalera detenida: paso bloqueado.");return;
        }
        if(!track(r.carrier,at,true)){
            stopRide(u,false);p.sendMessage("Movimiento no disponible.");return;
        }
        r.progress=next;
        if(next>=1)stopRide(u,true);
    }
    void pulse(){
        if(shuttingDown)return;tick++;
        for(var e:new ArrayList<>(seats.entrySet())){
            Player p=Bukkit.getPlayer(e.getKey());Seat s=e.getValue();
            if(p==null||!p.isOnline()||p.isDead()||p.isSneaking()||!s.carrier().isValid()||!s.carrier().getPassengers().contains(p))stopSeat(e.getKey());
        }
        for(var e:new ArrayList<>(rides.entrySet()))moveRide(e.getKey(),e.getValue());
        for(Cart c:carts.values()){
            if(c.model!=null)moveCart(c);else if(tick%20==0&&loaded(c.pos()))spawnCartEntities(c);
        }
        if(tick%4==0){
            int n=0;
            for(Player p:Bukkit.getOnlinePlayers()){
                if(++n>80)break;
                UUID u=p.getUniqueId();Location p0=previous.put(u,p.getLocation());
                if(p0==null||!near(p0,p.getLocation(),2)||!mayRide(p)||arrival.getOrDefault(u,0L)>tick)continue;
                double dx=p.getLocation().getX()-p0.getX(),dz=p.getLocation().getZ()-p0.getZ();if(Math.hypot(dx,dz)<.08)continue;
                for(Route r:routes.values()){
                    Location start=r.start().center();if(!near(p.getLocation(),start,.90))continue;
                    Pos a=r.start(),b=r.end();if(ComplexMath.dot(dx,dz,b.x()-a.x(),b.z()-a.z())>.2&&beginRide(p,r))break;
                }
            }
        }
        if(tick%100==0&&dirty)saveState();
    }
    void dropPerson(UUID id){
        stopSeat(id);stopRide(id,false);previous.remove(id);arrival.remove(id);cooldown.remove(id);clicks.remove(id);
        for(Cart c:carts.values()){
            if(id.equals(c.driver))releaseDriver(c);
            if(c.carrier!=null)for(Entity e:new ArrayList<>(c.carrier.getPassengers()))if(id.equals(e.getUniqueId()))c.carrier.removePassenger(e);
        }
    }
    @EventHandler public void quit(PlayerQuitEvent e){dropPerson(e.getPlayer().getUniqueId());}
    @EventHandler public void death(PlayerDeathEvent e){dropPerson(e.getEntity().getUniqueId());}
    @EventHandler public void worldChanged(PlayerChangedWorldEvent e){dropPerson(e.getPlayer().getUniqueId());}
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true) public void teleported(PlayerTeleportEvent e){
        // Internal carrier movement may produce player teleport events. Only external dismounting teleports detach state.
        if(e.getTo()==null||!e.getFrom().getWorld().equals(e.getTo().getWorld())||e.getFrom().distanceSquared(e.getTo())>9)dropPerson(e.getPlayer().getUniqueId());
    }
    @EventHandler(priority=EventPriority.LOWEST,ignoreCancelled=true) public void protect(EntityDamageEvent e){if(e.getEntity().getPersistentDataContainer().has(ownsKey,PersistentDataType.STRING))e.setCancelled(true);}
    @EventHandler public void unloaded(EntitiesUnloadEvent e){
        // Ephemeral display/seat entities are not persisted; the next loaded chunk pass recreates parked carts.
        Set<UUID> uu=new HashSet<>();for(Entity ent:e.getEntities())uu.add(ent.getUniqueId());
        for(Cart c:carts.values())if(c.model!=null&&(uu.contains(c.model.getUniqueId())||c.hit!=null&&uu.contains(c.hit.getUniqueId())||c.carrier!=null&&uu.contains(c.carrier.getUniqueId())))despawnCart(c);
        for(var s:new ArrayList<>(seats.entrySet()))if(uu.contains(s.getValue().carrier().getUniqueId()))stopSeat(s.getKey());
        for(var r:new ArrayList<>(rides.entrySet()))if(uu.contains(r.getValue().carrier.getUniqueId()))stopRide(r.getKey(),false);
    }
    static String slug(String s){if(!s.matches("[a-z0-9][a-z0-9_-]{0,20}"))throw new IllegalArgumentException("id invalido");return s;}
    Pos parsePos(Player p,String[] a,int i){
        int x=Integer.parseInt(a[i]),y=Integer.parseInt(a[i+1]),z=Integer.parseInt(a[i+2]);
        if(!ComplexMath.worldCoord(x,y,z))throw new IllegalArgumentException("coordenadas fuera de rango");
        return new Pos(p.getWorld().getUID(),x,y,z);
    }
    @Override public boolean onCommand(CommandSender who,Command c,String alias,String[] a){
        if(!(who instanceof Player p)){who.sendMessage("Usa el comando dentro del mundo.");return true;}
        if(!p.hasPermission("nekomc.complejo.use"))return true;
        if(a.length==0){p.sendMessage("/complejo soltar | subir <id> | estado. Admin: carrito, quitarcarrito, asiento x y z [yaw], terminal x y z, escalera id x1 y1 z1 x2 y2 z2, borrar-escalera id");return true;}
        try{
            String op=a[0].toLowerCase(Locale.ROOT);
            if("soltar".equals(op)){dropPerson(p.getUniqueId());p.sendMessage("Liberado.");return true;}
            if("subir".equals(op)&&a.length==2){Route r=routes.get(slug(a[1]));if(r==null||!beginRide(p,r))p.sendMessage("Acercate a la entrada libre de la escalera.");return true;}
            if("estado".equals(op)){p.sendMessage("Carritos "+carts.size()+"/"+MAX_CARTS+"; escaleras "+routes.size()+"; pasajeros "+rides.size()+"; butacas ocupadas "+seats.size());return true;}
            if(!p.hasPermission("nekomc.complejo.admin")){p.sendMessage("Solo administradores.");return true;}
            if(!stateWritable){p.sendMessage("Registro no disponible; conserva el archivo original y revisa el log.");return true;}
            if("carrito".equals(op)&&a.length==1){
                if(carts.size()>=MAX_CARTS){p.sendMessage("Limite de carritos.");return true;}
                Location at=offset(p.getLocation(),1.7,0,0);at.setPitch(0);
                if(!cartClear(at,null)){p.sendMessage("Busca un suelo plano, libre de obstaculos.");return true;}
                String id=UUID.randomUUID().toString().substring(0,12);
                Cart cart=new Cart(id,at.getWorld().getUID(),at.getX(),at.getY(),at.getZ(),at.getYaw());
                carts.put(id,cart);spawnCartEntities(cart);
                if(cart.model==null){carts.remove(id);p.sendMessage("No se pudo crear el carrito.");return true;}
                dirty=true;saveState();p.sendMessage("Carrito "+id+" creado.");return true;
            }
            if("quitarcarrito".equals(op)){
                Cart found=null;double best=9;
                for(Cart q:carts.values()){Location l=q.pos();if(near(p.getLocation(),l,3)){double d=l.distanceSquared(p.getLocation());if(d<best){best=d;found=q;}}}
                if(found==null||found.driver!=null||found.carrier!=null&&!found.carrier.getPassengers().isEmpty()){p.sendMessage("Acercate a un carrito aparcado y libre.");return true;}
                despawnCart(found);carts.remove(found.id);dirty=true;saveState();p.sendMessage("Carrito eliminado.");return true;
            }
            if("terminal".equals(op)&&a.length==4){
                Pos pos=parsePos(p,a,1);if(terminals.size()>=MAX_TERMINALS&&!terminals.contains(pos))throw new IllegalArgumentException("limite");
                if(!near(p.getLocation(),pos.center(),7)||!loaded(pos.center()))throw new IllegalArgumentException("acercate al bloque");
                terminals.add(pos);dirty=true;saveState();p.sendMessage("Terminal de concesiones registrada.");return true;
            }
            if("asiento".equals(op)&&(a.length==4||a.length==5)){
                Pos pos=parsePos(p,a,1);Location at=pos.center();float yaw=a.length==5?Float.parseFloat(a[4]):p.getLocation().getYaw();
                if(!Float.isFinite(yaw)||fixedSeats.size()>=MAX_TERMINALS&&!fixedSeats.containsKey(pos)||!near(p.getLocation(),at,7)||!supported(at)||!clearBody(at,.25,1.8))throw new IllegalArgumentException("posicion no libre o sin apoyo");
                fixedSeats.put(pos,yaw);dirty=true;saveState();p.sendMessage("Asiento registrado; clic en el apoyo.");return true;
            }
            if("escalera".equals(op)&&a.length==8){
                String id=slug(a[1]);Route r=new Route(id,parsePos(p,a,2),parsePos(p,a,5));
                if(routes.size()>=MAX_ROUTES&&!routes.containsKey(id)||!near(p.getLocation(),r.start().center(),6)||!validRoute(r,true))throw new IllegalArgumentException("ruta no cardinal, pendiente/rango incorrecto, suelo o paso no libre");
                if(rides.values().stream().anyMatch(v->v.route.id().equals(id)))throw new IllegalArgumentException("escalera ocupada");
                routes.put(id,r);dirty=true;saveState();p.sendMessage("Escalera registrada: "+id);return true;
            }
            if("borrar-escalera".equals(op)&&a.length==2){
                String id=slug(a[1]);if(rides.values().stream().anyMatch(r->r.route.id().equals(id)))throw new IllegalArgumentException("escalera ocupada");
                routes.remove(id);dirty=true;saveState();p.sendMessage("Registro retirado.");return true;
            }
            if("quitar-terminal".equals(op)&&a.length==4){terminals.remove(parsePos(p,a,1));dirty=true;saveState();p.sendMessage("Registro retirado.");return true;}
            if("quitar-asiento".equals(op)&&a.length==4){fixedSeats.remove(parsePos(p,a,1));dirty=true;saveState();p.sendMessage("Registro retirado.");return true;}
            p.sendMessage("Argumentos invalidos. /complejo");
        }catch(IllegalArgumentException ex){p.sendMessage("No aplicado: "+ex.getMessage());}
        return true;
    }
    static Pos parseSavedPos(String[] s,int i){UUID w=UUID.fromString(s[i]);int x=Integer.parseInt(s[i+1]),y=Integer.parseInt(s[i+2]),z=Integer.parseInt(s[i+3]);if(!ComplexMath.worldCoord(x,y,z))throw new IllegalArgumentException();return new Pos(w,x,y,z);}
    static String posString(Pos p){return p.world()+"\t"+p.x()+"\t"+p.y()+"\t"+p.z();}
    void loadState(){
        if(!Files.isRegularFile(file))return;
        try{
            if(Files.size(file)>65536)throw new IOException("Registro demasiado grande");
            List<String> lines=Files.readAllLines(file,StandardCharsets.UTF_8);
            if(lines.isEmpty()||!lines.get(0).equals("NEKOMC_COMPLEJO_1"))throw new IOException("Version desconocida");
            for(String line:lines.subList(1,lines.size()))try{
                String[] s=line.split("\\t",-1);
                if(s[0].equals("C")&&s.length==7&&carts.size()<MAX_CARTS){
                    String id=slug(s[1]);UUID w=UUID.fromString(s[2]);double x=Double.parseDouble(s[3]),y=Double.parseDouble(s[4]),z=Double.parseDouble(s[5]);float yaw=Float.parseFloat(s[6]);
                    if(!ComplexMath.worldCoord(x,y,z)||!Float.isFinite(yaw)||carts.putIfAbsent(id,new Cart(id,w,x,y,z,yaw))!=null)throw new IllegalArgumentException();
                }else if(s[0].equals("E")&&s.length==10&&routes.size()<MAX_ROUTES){
                    String id=slug(s[1]);Route r=new Route(id,parseSavedPos(s,2),parseSavedPos(s,6));if(!validRoute(r,false)||routes.putIfAbsent(id,r)!=null)throw new IllegalArgumentException();
                }else if(s[0].equals("T")&&s.length==5&&terminals.size()<MAX_TERMINALS)terminals.add(parseSavedPos(s,1));
                else if(s[0].equals("S")&&s.length==6&&fixedSeats.size()<MAX_TERMINALS){float yaw=Float.parseFloat(s[5]);if(!Float.isFinite(yaw)||fixedSeats.putIfAbsent(parseSavedPos(s,1),yaw)!=null)throw new IllegalArgumentException();}
                else throw new IllegalArgumentException();
            }catch(RuntimeException e){stateWritable=false;getLogger().warning("Linea de estado invalida; conservar archivo original.");}
        }catch(IOException e){stateWritable=false;getLogger().warning("No se pudo leer registro; no se sobrescribira: "+e.getMessage());}
    }
    void saveState(){
        if(file==null||!stateWritable)return;
        try{
            Files.createDirectories(file.getParent());StringBuilder s=new StringBuilder("NEKOMC_COMPLEJO_1\n");
            for(Cart c:carts.values())s.append("C\t").append(c.id).append('\t').append(c.world).append('\t').append(c.x).append('\t').append(c.y).append('\t').append(c.z).append('\t').append(c.yaw).append('\n');
            for(Route r:routes.values())s.append("E\t").append(r.id()).append('\t').append(posString(r.start())).append('\t').append(posString(r.end())).append('\n');
            for(Pos q:terminals)s.append("T\t").append(posString(q)).append('\n');
            for(var e:fixedSeats.entrySet())s.append("S\t").append(posString(e.getKey())).append('\t').append(e.getValue()).append('\n');
            Path tmp=file.resolveSibling(file.getFileName()+".tmp");Files.writeString(tmp,s,StandardCharsets.UTF_8);
            try{Files.move(tmp,file,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}catch(AtomicMoveNotSupportedException ex){Files.move(tmp,file,StandardCopyOption.REPLACE_EXISTING);}
            dirty=false;
        }catch(IOException ex){getLogger().warning("No se pudo guardar estado: "+ex.getMessage());}
    }
}
