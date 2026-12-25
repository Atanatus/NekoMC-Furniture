package nekomc.furniture;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.*;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.BoundingBox;

/**
 * Approximate native entity collision for server-side furniture.
 * Proxies are invisible, persistent, non-AI happy ghasts. No block is changed.
 * All coordinates are model units (16 per block) relative to anchor cell.
 * This engine is opt-in until tested on the actual client/server build.
 */
final class CollisionEngine {
    record Cube(double x,double y,double z,double size) {}
    record Profile(String kind,List<Cube> cubes) {}
    private final JavaPlugin plugin;
    private final NamespacedKey rootKey, proxyKey, listKey, epochKey, anchorKey;
    private final Map<UUID,Location> anchors=new HashMap<>();
    private int epoch;
    private final Map<String,Profile> profiles=new HashMap<>();
    private boolean automatic;
    private int maintenanceCycle;
    private final CollisionJournal journal;
    CollisionEngine(JavaPlugin plugin,NamespacedKey rootKey) throws IOException {
        this.plugin=plugin;this.rootKey=rootKey;
        proxyKey=new NamespacedKey(plugin,"collision_proxy_v3");
        listKey=new NamespacedKey(plugin,"collision_entities_v3");
        epochKey=new NamespacedKey(plugin,"collision_epoch_v3");
        anchorKey=new NamespacedKey(plugin,"collision_anchor_v3");
        epoch=plugin.getConfig().getInt("collision-epoch",1);
        journal=CollisionJournal.restore(plugin.getConfig().getStringList("collision-retired-proxies-v17"));
        try(InputStream in=plugin.getResource("collision.tsv")){
            if(in==null)throw new IOException("collision.tsv missing");
            for(String line:new String(in.readAllBytes(),StandardCharsets.UTF_8).split("\\R")){
                if(line.isBlank())continue;
                String[] f=line.split("\\t",-1);
                if(f.length!=3)throw new IOException("Invalid collision profile "+line);
                List<Cube> cubes=new ArrayList<>();
                if(!f[2].isBlank())for(String raw:f[2].split(";")){
                    String[] a=raw.split(",");
                    if(a.length!=4)throw new IOException("Invalid cube "+raw);
                    Cube c=new Cube(Double.parseDouble(a[0]),Double.parseDouble(a[1]),Double.parseDouble(a[2]),Double.parseDouble(a[3]));
                    if(!Double.isFinite(c.x())||!Double.isFinite(c.y())||!Double.isFinite(c.z())||!Double.isFinite(c.size())||c.size()<4||c.size()>16)
                        throw new IOException("Invalid collision cube "+raw);
                    cubes.add(c);
                }
                if(cubes.size()>24)throw new IOException("Too many collision proxies");
                profiles.put(f[0],new Profile(f[1],List.copyOf(cubes)));
            }
        }
        automatic=plugin.getConfig().getBoolean("automatic-collisions",false);
        Bukkit.getScheduler().runTaskTimer(plugin,(Runnable)this::maintain,5L,5L);
    }
    private void maintain(){
        boolean verifyOwners=(++maintenanceCycle%4)==0;
        Iterator<Map.Entry<UUID,Location>> it=anchors.entrySet().iterator();
        while(it.hasNext()){
            var item=it.next();Entity e=Bukkit.getEntity(item.getKey());
            if(!(e instanceof HappyGhast ghast)||!proxy(e)||!e.isValid()){it.remove();continue;}
            if(retired(ghast)||(verifyOwners&&ownerRejects(ghast))){ghast.remove();it.remove();continue;}
            Location anchor=item.getValue();
            if(ghast.getWorld()!=anchor.getWorld()){ghast.remove();it.remove();continue;}
            if(!anchor.getWorld().isChunkLoaded(Math.floorDiv(anchor.getBlockX(),16),Math.floorDiv(anchor.getBlockZ(),16)))continue;
            if(ghast.getLocation().distanceSquared(anchor)>.0004)ghast.teleport(anchor);
            if(ghast.getVelocity().lengthSquared()>.0001)ghast.setVelocity(new org.bukkit.util.Vector(0,0,0));
        }
    }
    boolean automatic(){return automatic;}
    void automatic(boolean value){
        automatic=value;
        plugin.getConfig().set("automatic-collisions",value);plugin.saveConfig();
    }
    boolean proxy(Entity e){return e.getPersistentDataContainer().has(proxyKey,PersistentDataType.BYTE);}
    String kind(String id){Profile p=profiles.get(id);return p==null?"interaction":p.kind();}
    private boolean retired(Entity e){
        return journal.retired(e.getUniqueId(),e.getPersistentDataContainer().get(rootKey,PersistentDataType.STRING));
    }
    private boolean ownerRejects(Entity e){
        UUID root=CollisionJournal.uid(e.getPersistentDataContainer().get(rootKey,PersistentDataType.STRING));
        if(root==null)return false;
        Entity owner=Bukkit.getEntity(root);
        // Missing/unloaded owner is not evidence that it was deleted.
        if(!(owner instanceof ItemDisplay d)||!d.isValid()||d.getWorld()!=e.getWorld())return false;
        return CollisionJournal.ownerRejects(d.getPersistentDataContainer().get(listKey,PersistentDataType.STRING),d.getPersistentDataContainer().get(epochKey,PersistentDataType.INTEGER),epoch,e.getUniqueId());
    }
    private void saveJournal(){
        plugin.getConfig().set("collision-retired-proxies-v17",journal.snapshot());
        plugin.saveConfig();
        if(journal.size()>4096)plugin.getLogger().warning("Collision retirement journal large; /menu colisiones off clears obsolete epoch safely.");
    }
    boolean already(ItemDisplay display){
        // A current registration is authoritative even when every auxiliary entity is unloaded.
        return CollisionJournal.registered(display.getPersistentDataContainer().get(listKey,PersistentDataType.STRING),display.getPersistentDataContainer().get(epochKey,PersistentDataType.INTEGER),epoch);
    }
    void remove(ItemDisplay display){
        String raw=display.getPersistentDataContainer().get(listKey,PersistentDataType.STRING);
        UUID owner=display.getUniqueId();boolean changed=false;
        for(UUID id:CollisionJournal.members(raw)){
            Entity e=Bukkit.getEntity(id);
            if(e==null||!e.isValid()){
                changed|=journal.remember(id,owner);
            }else if(proxy(e)&&owner.toString().equals(e.getPersistentDataContainer().get(rootKey,PersistentDataType.STRING))){
                anchors.remove(id);e.remove();
            }
        }
        // Keep explicit retirement records until an epoch reset; a deleted chunk entity may
        // still be present on disk until the next save. No additional chunks are loaded.
        if(changed)saveJournal();
        display.getPersistentDataContainer().remove(listKey);
        display.getPersistentDataContainer().remove(epochKey);
    }
    // Increment epoch so even unloaded obsolete proxies are removed on load.
    void disableAll(){
        automatic(false);
        epoch++;
        journal.clear();plugin.getConfig().set("collision-epoch",epoch);saveJournal();
        for(World w:Bukkit.getWorlds()){
            for(HappyGhast ghast:w.getEntitiesByClass(HappyGhast.class))if(proxy(ghast))ghast.remove();
            for(ItemDisplay d:w.getEntitiesByClass(ItemDisplay.class))clearStale(d);
        }
    }
    void cleanupLoaded(Entity e){
        if(proxy(e)){
            if(retired(e)||!Integer.valueOf(epoch).equals(e.getPersistentDataContainer().get(epochKey,PersistentDataType.INTEGER))){anchors.remove(e.getUniqueId());e.remove();return;}
            String raw=e.getPersistentDataContainer().get(anchorKey,PersistentDataType.STRING);
            if(raw!=null)try{
                String[] a=raw.split(",");
                double x=Double.parseDouble(a[0]),y=Double.parseDouble(a[1]),z=Double.parseDouble(a[2]);
                if(a.length==3&&Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z))anchors.put(e.getUniqueId(),new Location(e.getWorld(),x,y,z));
            }catch(RuntimeException ignored){}
        }
        if(e instanceof ItemDisplay)clearStale(e);
    }
    private void clearStale(Entity e){
        if(!Integer.valueOf(epoch).equals(e.getPersistentDataContainer().get(epochKey,PersistentDataType.INTEGER))){
            e.getPersistentDataContainer().remove(listKey);
            e.getPersistentDataContainer().remove(epochKey);
        }
    }
    int apply(ItemDisplay d,String id,int turn){
        Profile p=profiles.get(id);
        if(p==null||!p.kind().equals("proxy"))return 0;
        if(already(d))return -1;
        World world=d.getWorld();Location origin=d.getLocation();
        List<Location> positions=new ArrayList<>();
        // Validate ALL positions before spawning any.
        for(Cube c:p.cubes()){
            double x=c.x()/16.0-.5,z=c.z()/16.0-.5;
            double rx=switch(turn){case 1->-z;case 2->-x;case 3->z;default->x;};
            double rz=switch(turn){case 1->x;case 2->-z;case 3->-x;default->z;};
            Location l=origin.clone().add(rx,c.y()/16.0-.5,rz);
            double size=c.size()/16.0,half=size/2.0;
            BoundingBox region=new BoundingBox(l.getX()-half,l.getY(),l.getZ()-half,l.getX()+half,l.getY()+size,l.getZ()+half);
            int bx0=(int)Math.floor(region.getMinX()+1e-6),bx1=(int)Math.floor(region.getMaxX()-1e-6);
            int bz0=(int)Math.floor(region.getMinZ()+1e-6),bz1=(int)Math.floor(region.getMaxZ()-1e-6);
            for(int bx=bx0;bx<=bx1;bx++)for(int bz=bz0;bz<=bz1;bz++){
                if(!world.isChunkLoaded(Math.floorDiv(bx,16),Math.floorDiv(bz,16)))return -3;
                for(int by=(int)Math.floor(region.getMinY()+1e-6);by<=(int)Math.floor(region.getMaxY()-1e-6);by++){
                    if(by<world.getMinHeight()||by>=world.getMaxHeight())return -3;
                    Material material=world.getBlockAt(bx,by,bz).getType();
                    if(!material.isAir()&&material!=Material.LIGHT&&material!=Material.WATER)return -4;
                }
            }
            for(Entity e:world.getNearbyEntities(region)){
                if(e instanceof LivingEntity&&!proxy(e))return -5;
            }
            positions.add(l);
        }
        // Per loaded chunk budget limits entity cost; no silent excess.
        Map<Long,Integer> needed=new HashMap<>();
        for(Location l:positions){
            long k=((long)Math.floorDiv(l.getBlockX(),16)<<32)^(Math.floorDiv(l.getBlockZ(),16)&0xffffffffL);
            needed.merge(k,1,Integer::sum);
        }
        for(var e:needed.entrySet()){
            int cx=(int)(e.getKey()>>32),cz=(int)(long)e.getKey();
            int existing=0;for(Entity ent:world.getChunkAt(cx,cz).getEntities())if(proxy(ent))existing++;
            if(existing+e.getValue()>96)return -6;
        }
        List<HappyGhast> made=new ArrayList<>();
        try{
            for(int i=0;i<positions.size();i++){
                final Cube c=p.cubes().get(i);
                final Location target=positions.get(i);
                HappyGhast ghast=world.spawn(target,HappyGhast.class,g->{
                    g.setAdult();g.setAI(false);g.setGravity(false);g.setSilent(true);
                    g.setInvisible(true);g.setInvulnerable(true);g.setCollidable(true);
                    g.setPersistent(true);g.setRemoveWhenFarAway(false);
                    AttributeInstance scale=g.getAttribute(Attribute.SCALE);
                    if(scale==null)throw new IllegalStateException("Scale unavailable");
                    scale.setBaseValue(c.size()/64.0);
                    try {
                        Object handle = g.getClass().getMethod("getHandle").invoke(g);
                        handle.getClass().getMethod("refreshDimensions").invoke(handle);
                    } catch (ReflectiveOperationException ex) {
                        throw new IllegalStateException("Dimension refresh failed", ex);
                    }
                    g.getPersistentDataContainer().set(proxyKey,PersistentDataType.BYTE,(byte)1);
                    g.getPersistentDataContainer().set(rootKey,PersistentDataType.STRING,d.getUniqueId().toString());
                    g.getPersistentDataContainer().set(epochKey,PersistentDataType.INTEGER,epoch);
                    g.getPersistentDataContainer().set(anchorKey,PersistentDataType.STRING,target.getX()+","+target.getY()+","+target.getZ());
                });
                made.add(ghast);
                anchors.put(ghast.getUniqueId(),target.clone());
                double expected=c.size()/16.0;
                if(!ghast.isValid()||Math.abs(ghast.getWidth()-expected)>.12||Math.abs(ghast.getHeight()-expected)>.12)
                    throw new IllegalStateException("Expected="+expected+" Width="+ghast.getWidth()+" Height="+ghast.getHeight()+" Valid="+ghast.isValid());
            }
            StringJoiner joined=new StringJoiner(";");
            for(HappyGhast g:made)joined.add(g.getUniqueId().toString());
            d.getPersistentDataContainer().set(listKey,PersistentDataType.STRING,joined.toString());
            d.getPersistentDataContainer().set(epochKey,PersistentDataType.INTEGER,epoch);
            return made.size();
        }catch(Exception ex){
            for(HappyGhast g:made){anchors.remove(g.getUniqueId());g.remove();}
            plugin.getLogger().warning("Collision rollback for "+id+": "+ex);
            return -7;
        }
    }
}
