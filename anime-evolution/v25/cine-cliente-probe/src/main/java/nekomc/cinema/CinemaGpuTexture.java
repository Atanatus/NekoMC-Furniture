package nekomc.cinema;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.commands.CommandEncoder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.ExternalTextureProvider;
import net.minecraft.client.renderer.texture.TextureResources;
import net.minecraft.resources.Identifier;

/** Minecraft 26.4 RenderPearl path; never uses raw GL/Vulkan handles. Runtime still needs test. */
public final class CinemaGpuTexture implements AutoCloseable {
    public static final Identifier NAME=Identifier.fromNamespaceAndPath("nekomc_cinema_probe","screen/own_surface");
    private final Minecraft mc;
    private final NativeImage image;
    private final TextureResources resources;
    private boolean closed;
    public CinemaGpuTexture(Minecraft mc){
        RenderSystem.assertOnRenderThread();
        this.mc=mc;
        NativeImage pixels=new NativeImage(FrameMailbox.WIDTH,FrameMailbox.HEIGHT,false);
        TextureResources handle=null;
        try{
            pixels.fillRect(0,0,FrameMailbox.WIDTH,FrameMailbox.HEIGHT,0xFF142139);
            handle=TextureResources.from2dImage(()->"NekoMC cinema original probe",pixels);
            // No dump/external frame file. Texture provider is an externally-owned handle.
            mc.getTextureManager().registerProvider(NAME,new ExternalTextureProvider(handle,(id,path)->{}));
        }catch(RuntimeException failure){
            if(handle!=null)handle.close();pixels.close();throw failure;
        }
        image=pixels;resources=handle;
    }
    public void upload(FrameMailbox mailbox){
        RenderSystem.assertOnRenderThread();
        if(closed)return;
        if(!mailbox.drainTo(image.getPixelBytes().clear()))return;
        CommandEncoder encoder=RenderSystem.getDevice().createCommandEncoder();
        image.writeToGpuTexture(encoder,resources.texture());
        // Vanilla MapTextureManager/TextureResources in 26.4 enqueue the upload;
        // do not submit the shared device encoder early during level collection.
    }
    public void close(){
        RenderSystem.assertOnRenderThread();
        if(closed)return;closed=true;
        mc.getTextureManager().release(NAME);
        image.close();
        // Queue resource close after submitted GPU work. Not executed in CEF callback.
        RenderSystem.queueFencedTask(resources::close);
    }
}
