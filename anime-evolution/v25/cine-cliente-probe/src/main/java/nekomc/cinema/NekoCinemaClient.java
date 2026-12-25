package nekomc.cinema;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.command.v2.*;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientLifecycleEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.*;
import net.fabricmc.fabric.api.client.rendering.v1.level.*;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.phys.Vec3;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

/** Explicitly an offline synthetic texture and packet-receipt probe, not the finished browser mod. */
public final class NekoCinemaClient implements ClientModInitializer {
    private final StateGate gate=new StateGate();
    private final FrameMailbox frames=new FrameMailbox();
    private final ProbeFrame plate=new ProbeFrame();
    private volatile Anchor anchor;
    private volatile CinemaSnapshot latest;
    private CinemaGpuTexture texture;
    private boolean renderFault;
    private record Anchor(ClientLevel world,Vec3 center,Vec3 right,Vec3 normal){}
    @Override public void onInitializeClient(){
        PayloadTypeRegistry.clientboundPlay().register(CinemaPayloads.State.TYPE,CinemaPayloads.State.CODEC);
        PayloadTypeRegistry.serverboundPlay().register(CinemaPayloads.Hello.TYPE,CinemaPayloads.Hello.CODEC);
        ClientPlayNetworking.registerGlobalReceiver(CinemaPayloads.State.TYPE,(payload,ctx)->{
            // The packet never fetches a URL or auto-starts a web player.
            gate.accept(payload.raw()).ifPresent(s->latest=s);
        });
        ClientPlayConnectionEvents.DISCONNECT.register((handler,mc)->{gate.disconnect();latest=null;anchor=null;});
        ClientTickEvents.END_CLIENT_TICK.register(mc->{
            if(mc.level==null){gate.disconnect();latest=null;}
            Anchor a=anchor;if(a!=null&&a.world!=mc.level)anchor=null;
            if(anchor==null&&texture!=null&&RenderSystem.isOnRenderThread()){texture.close();texture=null;}
        });
        ClientLifecycleEvents.CLIENT_STOPPING.register(mc->{anchor=null;frames.close();gate.disconnect();if(texture!=null&&RenderSystem.isOnRenderThread()){texture.close();texture=null;}});
        ClientCommandRegistrationCallback.EVENT.register((dispatcher,registryAccess)->dispatcher.register(
            ClientCommands.literal("nekocineprobe")
            .then(ClientCommands.literal("panel").executes(c->{
                Minecraft mc=c.getSource().getClient();var p=c.getSource().getPlayer();
                if(p==null||mc.level==null)return 0;
                Vec3 f=p.getViewVector(1).horizontal().normalize();
                if(f.lengthSqr()<.001){c.getSource().sendError(Component.literal("Mira hacia delante para colocar la superficie local."));return 0;}
                anchor=new Anchor(mc.level,p.getEyePosition().add(f.scale(4)),new Vec3(-f.z,0,f.x),f.reverse());
                renderFault=false;c.getSource().sendFeedback(Component.literal("Panel local sintético 640×360. Sin navegador ni medios."));return 1;
            }))
            .then(ClientCommands.literal("stop").executes(c->{anchor=null;return 1;}))
            .then(ClientCommands.literal("join").executes(c->{
                if(!ClientPlayNetworking.canSend(CinemaPayloads.Hello.TYPE)){c.getSource().sendError(Component.literal("Servidor sin canal NekoMC Cinema: no se envió nada."));return 0;}
                gate.optIn();ClientPlayNetworking.send(new CinemaPayloads.Hello());
                c.getSource().sendFeedback(Component.literal("Sesión de prueba solicitada. No se abrirá YouTube."));return 1;
            }))
            .then(ClientCommands.literal("state").executes(c->{CinemaSnapshot s=latest;c.getSource().sendFeedback(Component.literal(s==null?"Sin estado recibido":("Estado v1 válido, revision "+s.revision()+" posición "+s.positionMs()+"ms.")));return 1;}))
            .then(ClientCommands.literal("leave").executes(c->{gate.disconnect();latest=null;anchor=null;return 1;}))
        ));
        LevelRenderEvents.COLLECT_SUBMITS.register(this::submit);
    }
    private void submit(LevelSubmitContext context){
        Anchor a=anchor;Minecraft mc=Minecraft.getInstance();
        if(a==null||a.world!=mc.level||renderFault||!RenderSystem.isOnRenderThread())return;
        var cam=context.levelState().cameraRenderState;
        if(cam==null||cam.pos==null||!cam.initialized||cam.pos.distanceToSqr(a.center)>64*64)return;
        try{
            if(texture==null)texture=new CinemaGpuTexture(mc);
            plate.tick(frames,System.nanoTime());texture.upload(frames);
            PoseStack poses=context.poseStack();
            poses.pushPose();
            try{
                Vec3 offset=a.center.subtract(cam.pos);poses.translate(offset.x,offset.y,offset.z);
                context.submitNodeCollector().submitCustomGeometry(poses,RenderTypes.entityCutout(CinemaGpuTexture.NAME,false),
                    (pose,consumer)->quad(pose,consumer,a.right,a.normal));
            }finally{poses.popPose();}
        }catch(RuntimeException e){
            // Probe fails closed; user can still continue playing.
            renderFault=true;anchor=null;
            System.err.println("NekoMC Cinema probe suspended: "+e.getClass().getSimpleName());
        }
    }
    private static void quad(PoseStack.Pose pose,VertexConsumer v,Vec3 right,Vec3 normal){
        float w=1.6f,h=.9f;
        vertex(pose,v,-right.x*w,h,-right.z*w,0,0,normal);
        vertex(pose,v,-right.x*w,-h,-right.z*w,0,1,normal);
        vertex(pose,v,right.x*w,-h,right.z*w,1,1,normal);
        vertex(pose,v,right.x*w,h,right.z*w,1,0,normal);
    }
    private static void vertex(PoseStack.Pose pose,VertexConsumer v,double x,double y,double z,float u,float vv,Vec3 normal){
        v.addVertex(pose,(float)x,(float)y,(float)z).setColor(255,255,255,255).setUv(u,vv).setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightCoordsUtil.FULL_BRIGHT).setNormal(pose,(float)normal.x,0,(float)normal.z);
    }
}
