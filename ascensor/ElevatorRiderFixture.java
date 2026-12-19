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