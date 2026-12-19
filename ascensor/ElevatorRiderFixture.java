package nekomc.elevator;

import org.bukkit.*;
import org.bukkit.block.BlockFace;
import org.bukkit.craftbukkit.CraftServer;
import org.bukkit.craftbukkit.CraftWorld;
import org.bukkit.entity.Player;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.event.player.PlayerMoveEvent;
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

public final class ElevatorRiderFixture extends Elevator {
    World w; Lift l; Player p; ServerPlayer handle;
    void need(boolean b,String why){if(!b)throw new IllegalStateException(why);}
    void later(long n,Runnable r){Bukkit.getScheduler().runTaskLater(this,()->{
        try{r.run();}catch(Throwable e){getLogger().severe("RIDER_FIXTURE_FAIL "+e);e.printStackTrace();Bukkit.shutdown();}
    },n);}
    @Override public void onEnable(){super.onEnable();later(5,this::setup);}
    void setup(){
        w=Bukkit.getWorlds().getFirst();var a=new Area(44,100,44,Side.NORTE);
        for(long k:chunks(a)){w.getChunkAt(cx(k),cz(k));w.setChunkForceLoaded(cx(k),cz(k),true);}
        for(int cy=100;cy<=107;cy++)a.plane(cy,pos->pos.block(w).setType(Material.AIR,false));
        a.gate(0,pos->pos.block(w).setType(Material.AIR,false));a.gate(1,pos->pos.block(w).setType(Material.AIR,false));
        l=new Lift("fixture",w.getUID(),a,0);lifts.put(l.id,l);need(save()&&initialize(l,w),"initialize");
        var server=((CraftServer)Bukkit.getServer()).getServer();
        var level=((CraftWorld)w).getHandle();
        var profile=new GameProfile(UUID.randomUUID(),"LiftTest");
        handle=new ServerPlayer(server,level,profile,ClientInformation.createDefault());
        var connection=new Connection(PacketFlow.SERVERBOUND);connection.channel=new EmbeddedChannel();
        handle.connection=new ServerGamePacketListenerImpl(server,connection,handle,CommonListenerCookie.createInitial(profile,false));
        handle.setPos(46.5,101,47.5);
        handle.joining=false;
        level.addNewPlayer(handle);
        server.getPlayerList().getPlayersByUUID().put(handle.getUUID(),handle);
        p=handle.getBukkitEntity();p.addAttachment(this,"nekomc.ascensor.use",true);
        need(p.isOnline()&&p.hasGravity(),"test player on roster");
        // Exercise the real right-click handler even when vanilla predicted no action.
        click(0); need(l.moving()&&l.occupants.containsKey(p.getUniqueId())&&!p.hasGravity(),"rider locked before departing");
        later(20,()->{
            double y=p.getLocation().getY();need(y>101.3&&y<105,"moving CraftPlayer height "+y+" valid="+p.isValid()+" rides="+l.occupants.size()+" platform="+l.feet+" tick="+l.tick+" online="+p.isOnline()+" conn="+connection.isConnected());
            need(Math.abs(y-l.feet)<.015,"passenger moves with cabin");
            var from=p.getLocation().clone();from.setY(101);
            var to=from.clone();to.setX(45);to.setYaw(55);
            var e=new PlayerMoveEvent(p,from,to);move(e);
            need(e.getTo().equals(to)&&l.occupants.containsKey(p.getUniqueId()),"no extra movement teleport drops the rider");
            handle.setPos(45,101,47.5);
            later(2,()->need(p.getLocation().getY()>101.4&&Math.abs(p.getLocation().getX()-46.5)<.01,"next ticks correct stale input"));
        });
        later(50,()->{
            checkStop(1);click(1);need(l.moving()&&l.occupants.size()==1,"down trip captures rider: "+connection.channel.pipeline()+" "+((EmbeddedChannel)connection.channel).outboundMessages().stream().filter(packet->packet instanceof net.minecraft.network.protocol.game.ClientboundSystemChatPacket).toList()+" loaded="+loaded(w,a)+" feet="+p.getLocation()+" ready="+l.ready);
            later(50,()->{
                checkStop(0);getLogger().info("RIDER_FIXTURE_PASS right-click real-CraftPlayer up down stale-packet gravity");
                testThird(server);

            });
        });
    }
    void testThird(net.minecraft.server.MinecraftServer server){
        var a=new Area(44,100,44,Side.NORTE,3);
        for(int cy=108;cy<=111;cy++)a.plane(cy,pos->pos.block(w).setType(Material.AIR,false));
        a.gate(2,pos->pos.block(w).setType(Material.AIR,false));
        var command=getCommand("ascensor");
        var obstacle=new Pos(44,108,44);
        obstacle.block(w).setType(Material.STONE);
        onCommand(Bukkit.getConsoleSender(),command,"ascensor",new String[]{"ampliar","fixture","confirmar"});
        need(l.a.stops()==2&&obstacle.block(w).getType()==Material.STONE,"extension refuses to remove obstruction");
        obstacle.block(w).setType(Material.AIR);
        onCommand(Bukkit.getConsoleSender(),command,"ascensor",new String[]{"ampliar","fixture"});
        need(l.a.stops()==2&&w.getBlockAt(46,109,43).getType()==Material.AIR,"preflight is read-only");
        onCommand(Bukkit.getConsoleSender(),command,"ascensor",new String[]{"ampliar","fixture","confirmar"});
        need(l.a.stops()==3&&w.getBlockAt(46,109,43).getType()==GATE,"new landing closed");
        var yml=org.bukkit.configuration.file.YamlConfiguration.loadConfiguration(file.toFile());
        need(yml.getInt("ascensores.fixture.plantas")==3,"migration persisted");
        var spot=p.getLocation();spot.setPitch(90);handle.snapTo(spot.getX(),spot.getY(),spot.getZ(),0,90);
        p.addAttachment(this,"nekomc.ascensor.admin",true);
        onCommand(p,command,"ascensor",new String[]{"tecla","fixture","dentro","3"});
        need(l.cabin[2]!=null&&l.visuals.containsKey(2),"command creates numeric key on platform");
        var v=l.visuals.get(2);
        double initial=v.plate().getY();
        var e=new org.bukkit.event.player.PlayerInteractAtEntityEvent(p,v.hit(),new org.bukkit.util.Vector(.1,.2,.1),EquipmentSlot.HAND);
        Bukkit.getPluginManager().callEvent(e);
        need(e.isCancelled()&&l.target==2&&l.occupants.size()==1,"physical key starts 1 to 3");
        later(28,()->need(v.plate().getY()>initial+1&&Math.abs(v.hit().getY()-v.plate().getY())<.2,"key rides cabin"));
        later(77,()->{
            checkStop(2);need(Math.abs(v.plate().getY()-initial-8)<.03,"key arrives with cabin");
            need(w.getBlockAt(46,109,43).getType().isAir()&&w.getBlockAt(46,101,43).getType()==GATE,"correct doors at third floor");
            onCommand(p,command,"ascensor",new String[]{"ir","2"});
            need(l.target==1,"exact selection to middle floor");
            later(50,()->{
                checkStop(1);
                var persisted=org.bukkit.configuration.file.YamlConfiguration.loadConfiguration(file.toFile());
                need(persisted.getInt("ascensores.fixture.parada")==1&&persisted.contains("ascensores.fixture.interior2"),"stop and button persisted");
                getLogger().info("THREE_STOP_FIXTURE_PASS obstruction preflight migration physical_key animated_key passenger 1-3-2 doors persistence");
                server.getPlayerList().getPlayersByUUID().remove(handle.getUUID());
                Bukkit.shutdown();
            });
        });
    }
    void click(int floor){
        var b=w.getBlockAt(46,l.a.floor(floor),47);
        var e=new PlayerInteractEvent(p,Action.RIGHT_CLICK_BLOCK,null,b,BlockFace.UP,EquipmentSlot.HAND);
        e.setCancelled(true);interact(e);
    }
    void checkStop(int s){
        need(l.stop==s&&!l.moving()&&l.occupants.isEmpty(),"at stop "+s);
        need(Math.abs(p.getLocation().getY()-l.a.floor(s)-1)<.01,"arrival feet "+p.getLocation());
        need(p.hasGravity()&&!p.getScoreboardTags().contains(TEMP_GRAVITY_TAG),"gravity restored");
        need(w.getBlockAt(46,l.a.floor(s),47).getType()==FLOOR,"real floor at destination");
    }
}