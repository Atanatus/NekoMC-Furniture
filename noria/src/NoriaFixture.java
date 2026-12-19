package nekomc.noria;

import org.bukkit.*;
import org.bukkit.block.data.type.Slab;
import org.bukkit.craftbukkit.CraftServer;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.entity.*;
import org.bukkit.event.player.PlayerInteractAtEntityEvent;
import org.bukkit.inventory.EquipmentSlot;
import java.util.UUID;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;

public final class NoriaFixture extends Noria {
    World w; Player a,b,c; final java.util.List<ServerPlayer> fixtures=new java.util.ArrayList<>();
    void check(boolean b,String why){if(!b)throw new IllegalStateException(why);}
    void later(long n,Runnable r){Bukkit.getScheduler().runTaskLater(this,()->{
        try{r.run();}catch(Throwable e){getLogger().severe("NORIA_FAIL "+e);e.printStackTrace();Bukkit.shutdown();}
    },n);}
    @Override public int ticksPerTurn(){return 48;}
    @Override public void onEnable(){super.onEnable();later(5,this::setup);}
    Player player(String name){
        var s=((CraftServer)Bukkit.getServer()).getServer();var level=((CraftWorld)w).getHandle();
        var profile=new GameProfile(UUID.randomUUID(),name);
        var p=new ServerPlayer(s,level,profile,ClientInformation.createDefault());var conn=new Connection(PacketFlow.SERVERBOUND);
        conn.channel=new EmbeddedChannel();
        p.connection=new ServerGamePacketListenerImpl(s,conn,p,CommonListenerCookie.createInitial(profile,false));
        Location at=station(w,site);p.setPos(at.getX(),at.getY(),at.getZ());p.joining=false;level.addNewPlayer(p);
        s.getPlayerList().getPlayersByUUID().put(p.getUUID(),p);fixtures.add(p);
        return p.getBukkitEntity();
    }
    void setup(){
        w=Bukkit.getWorlds().getFirst();w.setTime(17500);
        site=new Site(w.getUID(),48,102.5,48,false,1);
        for(int x=1;x<=4;x++)for(int z=2;z<=3;z++){w.getChunkAt(x,z);w.setChunkForceLoaded(x,z,true);}
        var slab=(Slab)Material.RESIN_BRICK_SLAB.createBlockData();slab.setType(Slab.Type.BOTTOM);
        for(int x=44;x<=51;x++)for(int z=43;z<=52;z++)w.getBlockAt(x,102,z).setBlockData(slab,false);
        check(preflight(w,site)==null,"initial preflight: "+preflight(w,site));
        w.getBlockAt(48,104,48).setType(Material.STONE,false);
        check(preflight(w,site)!=null,"reject obstruction");
        check(w.getBlockAt(48,104,48).getType()==Material.STONE,"no overwrite");
        w.getBlockAt(48,104,48).setType(Material.AIR,false);
        show(w);
        check(displays.size()==parts.size()&&parts.size()<=128,"render budget "+parts.size());
        check(displays.stream().anyMatch(x->x.getBrightness()!=null&&x.getBrightness().getSkyLight()==15),"night lights");
        a=player("NoriaTestA");b=player("NoriaTestB");c=player("NoriaTestC");
        check(a.isOnline(),"fake player roster");
        var click=new PlayerInteractAtEntityEvent(a,switchBox,new org.bukkit.util.Vector(.1,.2,.1),EquipmentSlot.HAND);
        Bukkit.getPluginManager().callEvent(click);
        check(click.isCancelled()&&a.getOpenInventory().getTopInventory().getHolder() instanceof Menu,"real interaction opens menu");
        board(a,0);board(b,0);board(c,0);
        check(riders.size()==2&&!c.isInsideVehicle(),"third player refused");
        board(c,4);check(riders.size()==3&&c.isInsideVehicle(),"second cabin works");
        start(a);check(rotating,"started");
        later(28,()->{
            check(rotating&&angle>0,"wheel moving");
            var s=riders.get(a.getUniqueId());
            check(a.isInsideVehicle()&&Math.abs(a.getY()-s.entity().getY())<1&&Math.abs(a.getX()-s.entity().getX())<.05,"rider follows moving seat: "+a.getLocation()+" "+s.entity().getLocation());
            check(a.getY()>site.y()+1,"physical rise");
            c.leaveVehicle();
            later(3,()->check(!riders.containsKey(c.getUniqueId())&&near(c.getLocation(),station(w,site),.3),"emergency exit to platform"));
        });
        later(150,()->{
            check(!rotating&&angle==0&&riders.isEmpty(),"three turns park exactly at cabin 1");
            check(!a.isInsideVehicle()&&near(a.getLocation(),station(w,site),.3),"arrival on platform");
            check(!a.getPersistentDataContainer().has(aboard),"cleared rider marker");
            turns=4;start(a);
            later(151,()->check(rotating,"four turn ride not complete by turn 3"));
            later(198,()->{
                check(!rotating&&angle==0,"four turns park");
                w.setTime(6000);lamps(w);check(displays.stream().allMatch(x->x.getBrightness()==null),"day lights");
                clear();check(displays.isEmpty()&&switchBox==null,"entity cleanup");
                getLogger().info("NORIA_PASS 2 seats, other cabins, physical movement, exact 3/4 turns, emergency exit, obstruction refusal, lamps, cleanup; entities="+parts.size());
                var s=((CraftServer)Bukkit.getServer()).getServer();
                for(var fp:fixtures)s.getPlayerList().getPlayersByUUID().remove(fp.getUUID());
                Bukkit.shutdown();
            });
        });
    }
}
