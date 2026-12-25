package nekomc.cinema;
import java.nio.ByteBuffer;

/** Original moving color plate, no movie, audio or external media. */
public final class ProbeFrame {
    private final ByteBuffer buffer=ByteBuffer.allocate(FrameMailbox.BYTES);
    private long next=-1;
    public void tick(FrameMailbox inbox,long now){
        if(now<next)return;next=now+70_000_000L;
        int line=Math.floorMod(now/70_000_000L,FrameMailbox.WIDTH-60);
        buffer.clear();
        for(int y=0;y<FrameMailbox.HEIGHT;y++)for(int x=0;x<FrameMailbox.WIDTH;x++){
            int r=20,g=33,b=57;
            if(x>420-y/2){r=33;g=55;b=80;}
            if(x>515-y/3){r=46;g=82;b=103;}
            if((x-540)*(x-540)+(y-93)*(y-93)<22*22){r=242;g=216;b=158;}
            if(y>=325&&y<328){r=101;g=126;b=134;}
            if(y>=324&&y<328&&x>=line&&x<line+60){r=225;g=181;b=115;}
            buffer.put((byte)b).put((byte)g).put((byte)r).put((byte)255);
        }
        buffer.flip();inbox.offer(buffer,FrameMailbox.WIDTH,FrameMailbox.HEIGHT,now);
    }
}
