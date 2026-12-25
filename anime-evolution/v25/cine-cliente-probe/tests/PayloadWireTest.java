import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import io.netty.buffer.Unpooled;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.core.RegistryAccess;
import nekomc.cinema.*;
public class PayloadWireTest{
 public static void main(String[] args){
  var hello=new RegistryFriendlyByteBuf(Unpooled.buffer(),RegistryAccess.EMPTY);
  CinemaPayloads.Hello.CODEC.encode(hello,new CinemaPayloads.Hello());byte[] h=new byte[hello.readableBytes()];hello.readBytes(h);hello.release();
  if(!new String(h,StandardCharsets.UTF_8).equals("{\"version\":1,\"consent\":true}"))throw new AssertionError("Hello isn't raw UTF-8");
  String sample="{\"version\":1,\"videoId\":\"NekoTest001\",\"revision\":1,\"playing\":false,\"positionMs\":500,\"serverTimeMs\":1}";
  byte[] bytes=sample.getBytes(StandardCharsets.UTF_8);
  var state=new RegistryFriendlyByteBuf(Unpooled.wrappedBuffer(bytes),RegistryAccess.EMPTY);
  var decoded=CinemaPayloads.State.CODEC.decode(state);if(state.readableBytes()!=0||!Arrays.equals(decoded.raw(),bytes)||CinemaSnapshot.parse(decoded.raw()).isEmpty())throw new AssertionError("bad raw state");
  state.release();
  var oversize=new RegistryFriendlyByteBuf(Unpooled.wrappedBuffer(new byte[1025]),RegistryAccess.EMPTY);
  if(CinemaPayloads.State.CODEC.decode(oversize).raw().length!=0||oversize.readableBytes()!=0)throw new AssertionError("oversize not rejected");oversize.release();
  System.out.println("PASS: actual Minecraft RegistryFriendlyByteBuf raw hello/state/oversize codec");
 }
}
