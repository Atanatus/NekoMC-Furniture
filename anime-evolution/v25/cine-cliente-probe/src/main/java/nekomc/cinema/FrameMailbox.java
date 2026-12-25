package nekomc.cinema;

import java.nio.ByteBuffer;

/** A single bounded latest-frame slot. CEF paint callback never touches Minecraft/GPU. */
public final class FrameMailbox implements AutoCloseable {
    public static final int WIDTH=640, HEIGHT=360, BYTES=WIDTH*HEIGHT*4;
    private static final long MIN_INTERVAL=1_000_000_000L/15;
    private final byte[] bgra=new byte[BYTES];
    private long acceptedAt=Long.MIN_VALUE, generation=0, drained=0;
    private boolean closed;
    public synchronized boolean offer(ByteBuffer transientBgra,int width,int height,long now) {
        if(closed||width!=WIDTH||height!=HEIGHT||transientBgra==null||transientBgra.remaining()!=BYTES)return false;
        if(acceptedAt!=Long.MIN_VALUE&&(now<acceptedAt||now-acceptedAt<MIN_INTERVAL))return false;
        transientBgra.duplicate().get(bgra);
        acceptedAt=now;generation++;
        return true;
    }
    /** Writes RGB+A to a preallocated NativeImage buffer. CEF uses premultiplied BGRA, opaque page.
     * Partial alpha, if any, is composited over black by retaining premultiplied RGB and setting A=255. */
    public synchronized boolean drainTo(ByteBuffer rgba) {
        if(closed||generation==drained)return false;
        if(rgba.remaining()!=BYTES)throw new IllegalArgumentException("RGBA shape");
        ByteBuffer view=rgba.duplicate();
        for(int i=0;i<BYTES;i+=4) view.put(bgra[i+2]).put(bgra[i+1]).put(bgra[i]).put((byte)255);
        drained=generation;return true;
    }
    public synchronized void close(){closed=true;java.util.Arrays.fill(bgra,(byte)0);drained=generation;}
}
