import java.nio.*;
import nekomc.cinema.FrameMailbox;
public class FrameMailboxTest {
 static int n;
 static void ok(boolean b){n++;if(!b)throw new AssertionError("case "+n);}
 public static void main(String[] args) {
  FrameMailbox box=new FrameMailbox();ByteBuffer a=ByteBuffer.allocate(FrameMailbox.BYTES), dst=ByteBuffer.allocate(FrameMailbox.BYTES);
  ok(!box.drainTo(dst));
  a.put(0,(byte)0x11);a.put(1,(byte)0x22);a.put(2,(byte)0x33);a.put(3,(byte)0x44);
  ok(!box.offer(null,640,360,0));ok(!box.offer(a,641,360,0));ok(!box.offer(ByteBuffer.allocate(4),640,360,0));
  ok(box.offer(a,640,360,0));a.put(2,(byte)0x88);
  ok(!box.offer(a,640,360,10));ok(box.drainTo(dst));ok(dst.get(0)==0x33&&dst.get(1)==0x22&&dst.get(2)==0x11&&dst.get(3)==(byte)255&&dst.position()==0);ok(!box.drainTo(dst));
  ok(box.offer(a,640,360,100_000_000));a.put(2,(byte)0x99);ok(box.offer(a,640,360,200_000_000));
  ok(!box.offer(a,640,360,150_000_000));
  ok(box.drainTo(dst)&&dst.get(0)==(byte)0x99);ok(!box.drainTo(dst));
  ok(box.offer(a,640,360,300_000_000));box.close();ok(!box.drainTo(dst));ok(!box.offer(a,640,360,400_000_000));
  System.out.println("PASS "+n+" bounded frame-buffer checks");
 }
}
