package nekomc.noria;

import java.util.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.craftbukkit.entity.CraftEntity;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDismountEvent;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

public class Noria extends JavaPlugin implements Listener, TabExecutor {
    static final int CABINS=8, SIDES=16, VIEW=140;
    static final double R=14.75, TAU=2*Math.PI;
    static final Material PINK=Material.PINK_CONCRETE, GOLD=Material.YELLOW_CONCRETE,
      NAVY=Material.BLUE_TERRACOTTA, STEEL=Material.IRON_BLOCK, DARK=Material.POLISHED_BLACKSTONE;
    static final Material PINK_LAMP=Material.PEARLESCENT_FROGLIGHT, GOLD_LAMP=Material.OCHRE_FROGLIGHT;
    record Site(UUID world,double x,double y,double z,boolean axisX,int side) {}
    record V(double u,double y,double a) {}
    record Part(V pos,V size,double pitch,Material type,boolean light,int cabin,boolean rotates) {}
    record Seat(ArmorStand entity,int cabin,int index) {}
    final List<Part> parts=new ArrayList<>();
    final List<BlockDisplay> displays=new ArrayList<>();
    final Map<UUID,Seat> riders=new LinkedHashMap<>();
    Site site;
    Interaction switchBox;
    TextDisplay sign;
    double angle;
    int turns=3, tick, elapsed;
    boolean active, rotating;
    NamespacedKey aboard;
    int ticksPerTurn(){return 560;}
    @Override public void onEnable(){
        aboard=new NamespacedKey(this,"aboard");
        buildGeometry();
        getConfig().addDefault("vueltas",3);
        turns=getConfig().getInt("vueltas",3)==4?4:3;
        try{
            if(getConfig().contains("sitio.mundo")){
                boolean axisX=getConfig().getString("sitio.eje","z").equals("x");
                site=new Site(UUID.fromString(getConfig().getString("sitio.mundo")),getConfig().getDouble("sitio.x"),
                    getConfig().getDouble("sitio.y"),getConfig().getDouble("sitio.z"),axisX,getConfig().getInt("sitio.lado",1)==-1?-1:1);
            }
        }catch(IllegalArgumentException ex){getLogger().warning("Ubicacion de noria invalida. Usa /noria comprobar.");}
        Objects.requireNonNull(getCommand("noria")).setExecutor(this);
        Objects.requireNonNull(getCommand("noria")).setTabCompleter(this);
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskTimer(this,this::pulse,1,1);
        for(Player p:Bukkit.getOnlinePlayers())recover(p);
    }
    void saveSite(){
        getConfig().set("vueltas",turns);
        getConfig().set("sitio",null);
        if(site!=null){
            getConfig().set("sitio.mundo",site.world.toString());getConfig().set("sitio.x",site.x);
            getConfig().set("sitio.y",site.y);getConfig().set("sitio.z",site.z);
            getConfig().set("sitio.eje",site.axisX?"x":"z");getConfig().set("sitio.lado",site.side);
        }
        saveConfig();
    }
    @Override public void onDisable(){clear();}
    void add(double u,double y,double a,double wx,double h,double d,double pitch,Material m,boolean lit,int cab,boolean spin){
        parts.add(new Part(new V(u,y,a),new V(wx,h,d),pitch,m,lit,cab,spin));
    }
    void bar(double u1,double y1,double u2,double y2,double a,double w,double d,Material m,boolean lit,boolean spin){
        add((u1+u2)/2,(y1+y2)/2,a,Math.hypot(u2-u1,y2-y1)+.035,w,d,Math.atan2(y2-y1,u2-u1),m,lit,-1,spin);
    }
    void buildGeometry(){
        double cy=R+.38;
        for(int i=0;i<SIDES;i++){
            double q=i*TAU/SIDES, n=(i+1)*TAU/SIDES;
            double u1=R*Math.sin(q), y1=R*Math.cos(q), u2=R*Math.sin(n),y2=R*Math.cos(n);
            for(double a:new double[]{-.54,.54})bar(u1,y1,u2,y2,a,.33,.27,i%2==0?PINK:GOLD,false,true);
            if(i%2==0)bar(u1*.993,y1*.993,u2*.993,y2*.993,0,.14,.15,i%4==0?PINK_LAMP:GOLD_LAMP,true,true);
            if(i%2==0)bar(0,0,u1,y1,0,.16,.28,i%4==0?GOLD:STEEL,false,true);
        }
        // Fixed steel A-frames, chrome hubs and magenta trim.
        for(double a:new double[]{-1.42,1.42}){
            for(int s:new int[]{-1,1}){
                bar(s*2.35,.48,0,cy,a,.34,.36,STEEL,false,false);
                add(s*2.35,.18,a,.82,.36,.78,0,DARK,false,-1,false);
            }
            add(0,cy,a,1.1,1.1,.28,Math.PI/4,PINK,false,-1,false);
            add(0,cy,a*1.12,.55,.55,.25,0,GOLD_LAMP,true,-1,false);
        }
        add(0,cy,0,.72,.72,3.0,0,DARK,false,-1,false);
        for(int c=0;c<CABINS;c++){
            Material trim=c%2==0?PINK:GOLD, lantern=c%2==0?PINK_LAMP:GOLD_LAMP;
            add(0,-.25,0,2.38,.22,1.64,0,NAVY,false,c,false);
            add(0,.01,-.66,2.38,.33,.25,0,trim,false,c,false);
            add(0,.01,.66,2.38,.33,.25,0,trim,false,c,false);
            add(0,1.87,0,2.48,.19,1.75,0,trim,false,c,false);
            add(0,2.04,0,1.69,.13,1.19,0,lantern,true,c,false);
            for(int s:new int[]{-1,1}) add(s*1.06,.85,0,.14,1.88,1.62,0,s==1?Material.PINK_STAINED_GLASS:Material.YELLOW_STAINED_GLASS,false,c,false);
            add(0,2.31,0,.18,.52,.46,0,STEEL,false,c,false);
        }
    }
    static double progress(int t,int total){
        double r=Math.min(48,total/4.0), v=1.0/(total-r), x=Math.max(0,Math.min(t,total));
        if(x<r)return x*x*v/(2*r);
        if(x>total-r)return 1-(total-x)*(total-x)*v/(2*r);
        return (x-r/2)*v;
    }
    V local(Part p,double a){
        V d=p.pos;
        if(p.rotates){
            return new V(d.u*Math.cos(a)-d.y*Math.sin(a),R+.38+d.u*Math.sin(a)+d.y*Math.cos(a),d.a);
        }
        if(p.cabin>=0){
            double t=a+p.cabin*TAU/CABINS;
            return new V(R*Math.sin(t)+d.u,R+.38-R*Math.cos(t)+d.y,d.a);
        }
        return d;
    }
    static V worldOffset(Site s,V v){return s.axisX?new V(v.a,v.y,-v.u):v;}
    Location at(World w,Site s,V v){V o=worldOffset(s,v);return new Location(w,s.x+o.u,s.y+o.y,s.z+o.a);}
    Location station(World w,Site s){return at(w,s,new V(0,0,s.side*2.65));}
    Location seatAt(World w,int cab,int index){
        double t=angle+cab*TAU/CABINS;
        Location l=at(w,site,new V(R*Math.sin(t)+(index==0?-.59:.59),R+.56-R*Math.cos(t),0));
        l.setYaw(site.axisX?(site.side>0?90:-90):(site.side>0?180:0));return l;
    }
    void render(double a,boolean first){
        for(int i=0;i<parts.size();i++){
            Part p=parts.get(i);
            if(!first&&!p.rotates&&p.cabin<0)continue;
            BlockDisplay e=displays.get(i);
            V q=worldOffset(site,local(p,a));
            Quaternionf rotation=new Quaternionf();
            if(site.axisX)rotation.rotateY((float)(Math.PI/2));
            rotation.rotateZ((float)(p.pitch+(p.rotates?a:0)));
            Vector3f size=new Vector3f((float)p.size.u,(float)p.size.y,(float)p.size.a);
            Vector3f from=new Vector3f((float)q.u,(float)q.y,(float)q.a).add(rotation.transform(new Vector3f(size).mul(-.5f)));
            e.setInterpolationDelay(0);
            e.setTransformation(new Transformation(from,rotation,size,new Quaternionf()));
        }
    }
    boolean night(World w){long t=w.getTime();return t>=12500&&t<=23500;}
    void lamps(World w){
        for(int i=0;i<parts.size();i++)if(parts.get(i).light){
            BlockDisplay e=displays.get(i);
            boolean full=night(w);
            if((e.getBrightness()!=null)!=full)e.setBrightness(full?new Display.Brightness(15,15):null);
        }
    }
    boolean near(Location l,Location pos,double distance){
        return l.getWorld().equals(pos.getWorld())&&l.distanceSquared(pos)<=distance*distance;
    }
    void show(World w){
        if(active)return;
        active=true;
        Location pos=at(w,site,new V(0,0,0));
        try{
            for(Part p:parts)displays.add(w.spawn(pos,BlockDisplay.class,d->{
                d.setPersistent(false);d.setGravity(false);d.setBlock(p.type.createBlockData());
                d.setDisplayWidth(84);d.setDisplayHeight(42);d.setViewRange(2.5f);d.setInterpolationDuration(4);
            }));
            Location s=station(w,site);
            switchBox=w.spawn(s.clone().add(0,.12,0),Interaction.class,d->{
                d.setPersistent(false);d.setInteractionWidth(1.05f);d.setInteractionHeight(1.65f);d.setResponsive(true);
            });
            sign=w.spawn(s.clone().add(0,1.75,0),TextDisplay.class,d->{
                d.setPersistent(false);d.setGravity(false);d.setBillboard(Display.Billboard.CENTER);d.setSeeThrough(false);d.setViewRange(.6f);
            });
            label();render(angle,true);lamps(w);
        }catch(RuntimeException ex){clear();getLogger().warning("No se pudo mostrar la noria: "+ex.getMessage());}
    }
    void label(){if(sign!=null)sign.setText(rotating?"§d§lNORIA SUNSET\n§eEn marcha":"§d§lNORIA SUNSET\n§eClic derecho · 2 por cabina");}
    void clear(){
        for(UUID id:List.copyOf(riders.keySet()))leave(id,true);
        for(BlockDisplay d:displays)d.remove();
        displays.clear();
        if(switchBox!=null)switchBox.remove();if(sign!=null)sign.remove();
        switchBox=null;sign=null;active=false;rotating=false;elapsed=0;angle=0;
    }
    void pulse(){
        tick++;
        if(site==null)return;
        World w=Bukkit.getWorld(site.world);
        if(w==null){if(active)clear();return;}
        if(tick%20==1){
            Location l=station(w,site);
            boolean watched=w.getPlayers().stream().anyMatch(p->near(p.getLocation(),l,VIEW));
            if(watched){
                if(active&&(switchBox==null||!switchBox.isValid()||displays.size()!=parts.size()||displays.stream().anyMatch(d->!d.isValid())))clear();
                show(w);
            }else if(active&&riders.isEmpty()&&!rotating)clear();
            if(active)lamps(w);
        }
        if(!active||!rotating)return;
        int total=turns*ticksPerTurn();
        elapsed++;
        angle=elapsed>=total?0:TAU*turns*progress(elapsed,total);
        for(var entry:List.copyOf(riders.entrySet())){
            Seat sr=entry.getValue();
            if(!sr.entity.isValid()||sr.entity.getPassengers().isEmpty()){leave(entry.getKey(),true);continue;}
            Location pos=seatAt(w,sr.cabin,sr.index);
            var handle=((CraftEntity)sr.entity).getHandle();
            handle.setPos(pos.getX(),pos.getY(),pos.getZ());handle.needsSync=true;
            for(Entity e:sr.entity.getPassengers())handle.positionRider(((CraftEntity)e).getHandle());
        }
        if(elapsed%4==0||elapsed>=total)render(angle,false);
        if(elapsed>=total){
            rotating=false;elapsed=0;label();
            for(UUID id:List.copyOf(riders.keySet()))leave(id,true);
        }
    }
    boolean stationSafe(World w,Site s){
        Location l=station(w,s);int x=l.getBlockX(),z=l.getBlockZ();
        Block floor=w.getBlockAt(x,(int)Math.floor(s.y-.05),z);
        return floor.getType().isSolid()&&w.getBlockAt(x,(int)Math.floor(s.y+.52),z).isEmpty()
            &&w.getBlockAt(x,(int)Math.floor(s.y+1.50),z).isEmpty();
    }
    void evacuate(Player p){
        if(site==null||!p.isOnline()||!p.getWorld().getUID().equals(site.world))return;
        if(near(p.getLocation(),station(p.getWorld(),site),40)){
            Location out=station(p.getWorld(),site);
            if(!stationSafe(p.getWorld(),site))out=p.getWorld().getSpawnLocation();
            out.setYaw(p.getYaw());out.setPitch(0);
            if(!p.teleport(out,PlayerTeleportEvent.TeleportCause.PLUGIN))return;
            p.setFallDistance(0);
        }
        p.getPersistentDataContainer().remove(aboard);
    }
    void recover(Player p){if(p.getPersistentDataContainer().has(aboard))evacuate(p);}
    void leave(UUID id,boolean toStation){
        Seat s=riders.remove(id);if(s==null)return;
        Player p=Bukkit.getPlayer(id);
        s.entity.eject();s.entity.remove();
        if(p!=null&&toStation)evacuate(p);
    }
    boolean inStation(Player p){
        return site!=null&&active&&p.getWorld().getUID().equals(site.world)&&near(p.getLocation(),station(p.getWorld(),site),5);
    }
    void board(Player p,int cab){
        if(!inStation(p)||rotating||p.isInsideVehicle()||riders.containsKey(p.getUniqueId())){p.sendMessage("Sube desde el embarque cuando este parada.");return;}
        int index=0;
        for(int i=0;i<2;i++){
            final int ix=i;
            if(riders.values().stream().noneMatch(s->s.cabin==cab&&s.index==ix)){index=i;break;}
            if(i==1){p.sendMessage("Cabina completa. Elige otra.");return;}
        }
        if(!stationSafe(p.getWorld(),site)){p.sendMessage("El embarque no tiene suelo libre.");return;}
        Location pos=seatAt(p.getWorld(),cab,index);
        ArmorStand mount=p.getWorld().spawn(pos,ArmorStand.class,a->{
            a.setVisible(false);a.setMarker(true);a.setGravity(false);a.setInvulnerable(true);a.setBasePlate(false);a.setArms(false);
            a.setSilent(true);a.setPersistent(false);a.setCanPickupItems(false);a.setCollidable(false);
        });
        if(!mount.addPassenger(p)){mount.remove();p.sendMessage("No se pudo ocupar el asiento.");return;}
        p.getPersistentDataContainer().set(aboard,PersistentDataType.BYTE,(byte)1);
        riders.put(p.getUniqueId(),new Seat(mount,cab,index));p.closeInventory();
        p.sendMessage("Cabina "+(cab+1)+" · plaza "+(index+1)+". /noria salir o Mayus para bajar.");
    }
    void start(CommandSender p){
        if(rotating){p.sendMessage("La noria ya esta dando vueltas.");return;}
        if(!active||site==null){p.sendMessage("Acercate a la noria antes de arrancarla.");return;}
        String block=preflight(Objects.requireNonNull(Bukkit.getWorld(site.world)),site);
        if(block!=null){p.sendMessage(block);return;}
        rotating=true;elapsed=0;label();p.sendMessage("Salida: "+turns+" vueltas.");
    }
    String preflight(World w,Site s){
        if(s.y< w.getMinHeight()+1||s.y+35>=w.getMaxHeight())return "La altura no cabe en este mundo.";
        Set<Long> cells=new HashSet<>();
        for(int i=0;i<360;i+=2){
            double q=Math.toRadians(i);
            V v=worldOffset(s,new V(R*Math.sin(q),R+.38-R*Math.cos(q),0));
            double x=s.x+v.u,z=s.z+v.a;
            for(int bx=(int)Math.floor(x-(s.axisX?1.12:1.35));bx<=(int)Math.floor(x+(s.axisX?1.12:1.35));bx++)
            for(int bz=(int)Math.floor(z-(s.axisX?1.35:1.12));bz<=(int)Math.floor(z+(s.axisX?1.35:1.12));bz++)
            for(int by=(int)Math.floor(s.y+Math.max(.5,v.y-.6));by<=(int)Math.floor(s.y+v.y+2.76);by++){
                long key=((long)(bx&0x3ffffff)<<38)|((long)(bz&0x3ffffff)<<12)|(by&0xfff);
                if(cells.add(key)){
                    if(!w.isChunkLoaded(bx>>4,bz>>4))return "Falta cargar el tramo "+bx+", "+bz+". Acercate y vuelve a comprobar.";
                    if(!w.getBlockAt(bx,by,bz).isEmpty())return "Obstaculo en "+bx+" "+by+" "+bz+". No se ha tocado ningun bloque.";
                }
            }
        }
        for(Part p:parts){
            if(p.rotates||p.cabin>=0||p.pos.y<.6)continue;
            for(int i=-14;i<=14;i++){
                double step=p.size.u*i/28;
                Location l=at(w,s,new V(p.pos.u+step*Math.cos(p.pitch),p.pos.y+step*Math.sin(p.pitch),p.pos.a));
                if(l.getY()<s.y+.5)continue;
                if(!w.getBlockAt(l).isEmpty())return "Obstaculo en el soporte: "+l.getBlockX()+" "+l.getBlockY()+" "+l.getBlockZ()+". No se ha tocado nada.";
            }
        }
        return stationSafe(w,s)?null:"El embarque del lado elegido necesita suelo libre a la altura marcada.";
    }
    final class Menu implements InventoryHolder {
        Inventory inv;
        public Inventory getInventory(){return inv;}
    }
    void menu(Player p){
        if(!inStation(p))return;
        if(rotating){p.sendMessage("En marcha. Espera al embarque.");return;}
        Menu m=new Menu();m.inv=Bukkit.createInventory(m,9,"Noria Sunset");
        for(int i=0;i<CABINS;i++){
            final int c=i;
            int free=2-(int)riders.values().stream().filter(s->s.cabin==c).count();
            ItemStack item=new ItemStack(free==0?Material.GRAY_CONCRETE:(i%2==0?PINK:GOLD));
            var meta=item.getItemMeta();
            meta.setDisplayName("Cabina "+(i+1)+" · "+free+" libres");item.setItemMeta(meta);m.inv.setItem(i,item);
        }
        var play=new ItemStack(Material.EMERALD);var meta=play.getItemMeta();meta.setDisplayName("Iniciar "+turns+" vueltas");play.setItemMeta(meta);
        m.inv.setItem(8,play);p.openInventory(m.inv);
    }
    @EventHandler public void click(PlayerInteractAtEntityEvent e){
        if(switchBox!=null&&switchBox.equals(e.getRightClicked())&&e.getHand()==EquipmentSlot.HAND){
            e.setCancelled(true);menu(e.getPlayer());
        }
    }
    @EventHandler public void select(InventoryClickEvent e){
        if(!(e.getView().getTopInventory().getHolder() instanceof Menu)||!(e.getWhoClicked() instanceof Player p))return;
        e.setCancelled(true);
        int slot=e.getRawSlot();
        if(slot>=0&&slot<9)Bukkit.getScheduler().runTask(this,()->{
            if(!inStation(p))return;
            if(slot==8){p.closeInventory();start(p);}
            else board(p,slot);
        });
    }
    @EventHandler public void drag(InventoryDragEvent e){if(e.getView().getTopInventory().getHolder() instanceof Menu)e.setCancelled(true);}
    @EventHandler public void exit(EntityDismountEvent e){
        if(!(e.getEntity() instanceof Player p))return;
        Seat s=riders.get(p.getUniqueId());
        if(s!=null&&s.entity.equals(e.getDismounted()))
            Bukkit.getScheduler().runTask(this,()->leave(p.getUniqueId(),true));
    }
    @EventHandler public void quit(PlayerQuitEvent e){leave(e.getPlayer().getUniqueId(),true);}
    @EventHandler public void join(PlayerJoinEvent e){Bukkit.getScheduler().runTask(this,()->recover(e.getPlayer()));}
    @Override public List<String> onTabComplete(CommandSender s,Command c,String l,String[] a){
        List<String> options=a.length==1?List.of("ayuda","subir","iniciar","salir","estado","comprobar","montar","vueltas","retirar"):
            (a.length==5&&(a[0].equals("montar")||a[0].equals("comprobar"))?List.of("x+","x-","z+","z-"):List.of());
        return options.stream().filter(x->x.startsWith(a[a.length-1].toLowerCase(Locale.ROOT))).toList();
    }
    @Override public boolean onCommand(CommandSender s,Command c,String l,String[] a){
        String op=a.length==0?"subir":a[0].toLowerCase(Locale.ROOT);
        if(op.equals("salir")&&s instanceof Player p){leave(p.getUniqueId(),true);return true;}
        if(op.equals("estado")){s.sendMessage(site==null?"Noria no montada.":"Noria Sunset · "+(rotating?"girando":"parada")+" · "+riders.size()+"/16 · "+turns+" vueltas.");return true;}
        if(op.equals("subir")&&s instanceof Player p){
            if(!inStation(p)){p.sendMessage("Acercate al cartel de la Noria Sunset.");return true;}
            if(a.length==2)try{int n=Integer.parseInt(a[1]);if(n>=1&&n<=8){board(p,n-1);return true;}}catch(NumberFormatException ignored){}
            menu(p);return true;
        }
        if(op.equals("iniciar")&&s instanceof Player p){
            if(!inStation(p)&&!riders.containsKey(p.getUniqueId()))p.sendMessage("Solo desde el embarque o desde tu asiento.");
            else start(p);
            return true;
        }
        if(!s.hasPermission("nekomc.noria.admin")){s.sendMessage("/noria subir [1..8], /noria iniciar, /noria salir");return true;}
        if(op.equals("vueltas")&&a.length==2&&(a[1].equals("3")||a[1].equals("4"))){
            if(rotating){s.sendMessage("Espera al final del ciclo.");return true;}
            turns=Integer.parseInt(a[1]);saveSite();s.sendMessage("Ciclos de "+turns+" vueltas.");return true;
        }
        if(op.equals("retirar")&&a.length==2&&a[1].equals("confirmar")){
            clear();site=null;saveSite();s.sendMessage("Noria retirada. Ningun bloque se ha editado.");return true;
        }
        if((op.equals("comprobar")||op.equals("montar"))&&s instanceof Player p&&a.length==5&&Set.of("x+","x-","z+","z-").contains(a[4])){
            if(rotating||!riders.isEmpty()){s.sendMessage("Primero deja que termine el viaje.");return true;}
            try{
                double x=Double.parseDouble(a[1]), y=Double.parseDouble(a[2]), z=Double.parseDouble(a[3]);
                if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)||Math.abs(x)>29_999_900||Math.abs(z)>29_999_900)throw new NumberFormatException();
                Site newSite=new Site(p.getWorld().getUID(),x,y,z,a[4].startsWith("x"),a[4].endsWith("-")?-1:1);
                if(!near(p.getLocation(),station(p.getWorld(),newSite),32)){s.sendMessage("Colocate junto a la base.");return true;}
                String err=preflight(p.getWorld(),newSite);
                if(err!=null){s.sendMessage(err);return true;}
                Location dock=station(p.getWorld(),newSite);
                if(op.equals("comprobar"))s.sendMessage("Hueco libre · embarque en "+dock.getBlockX()+" "+dock.getY()+" "+dock.getBlockZ()+". Montar no modifica bloques.");
                else {clear();site=newSite;saveSite();show(p.getWorld());s.sendMessage("Noria Sunset montada. Clic en el cartel para elegir cabina.");}
                return true;
            }catch(NumberFormatException ignored){s.sendMessage("Coordenadas invalidas.");return true;}
        }
        s.sendMessage("/noria comprobar <x> <y superior del suelo> <z> <x+|x-|z+|z-> · /noria montar con los mismos datos");
        s.sendMessage("/noria vueltas 3|4 · /noria retirar confirmar");
        return true;
    }
}
