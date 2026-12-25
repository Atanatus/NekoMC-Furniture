import java.nio.charset.StandardCharsets;
import nekomc.cinema.*;
public class SnapshotTest {
 static int n;
 static void ok(boolean b){n++;if(!b)throw new AssertionError("case "+n);}
 static byte[] b(String s){return s.getBytes(StandardCharsets.UTF_8);}
 public static void main(String[] args){
  String good="{\"version\":1,\"videoId\":\"NekoTest001\",\"revision\":1,\"playing\":false,\"positionMs\":500,\"serverTimeMs\":1}";
  ok(CinemaSnapshot.parse(b(good)).isPresent());
  ok(CinemaSnapshot.parse(b(good)).get().pageScript().contains("\"basePositionMs\":500"));
  for(String bad:new String[]{good.replace("NekoTest001","https://bad"),good.replace("\"playing\":false","\"playing\":\"false\""),good.replace("\"revision\":1","\"revision\":1,\"revision\":2"),good.replace("\"revision\":1","\"revision\":1.0"),good.replace("\"revision\":1","\"revision\":-1"),good.replace("\"revision\":1","\"revision\":1e0"),good.replace("\"revision\":1","\"revision\":9007199254740992"),good.replace("\"videoId\":\"NekoTest001\"","\"videoId\":\"a<script>\""),good.replace("\"positionMs\":500","\"positionMs\":7200001"),good.replace("\"version\":1","\"version\":2"),good.replace("\"version\":1","\"version\":\"1\""),good.replace("\"serverTimeMs\":1","\"serverTimeMs\":1,\"extra\":1"),good.replace("\"serverTimeMs\":1","\"serverTimeMs\":null"),good+"{}",good+"// comment","{"+good,good.repeat(20)})ok(CinemaSnapshot.parse(b(bad)).isEmpty());
  ok(CinemaSnapshot.parse(new byte[]{(byte)0xC0,(byte)0xAF}).isEmpty());
  ok(CinemaSnapshot.parse(b(good.replace("\"NekoTest001\"","null"))).isEmpty());
  String stop=good.replace("\"NekoTest001\"","null").replace("500","0").replace("\"revision\":1","\"revision\":2");
  ok(CinemaSnapshot.parse(b(stop)).get().pageScript().endsWith("disconnect();"));
  StateGate g=new StateGate();ok(g.accept(b(good)).isEmpty());g.optIn();ok(g.accept(b(good)).isPresent());ok(g.accept(b(good)).isEmpty());ok(g.accept(b(stop)).isPresent());ok(g.accept(b(good)).isEmpty());g.disconnect();ok(g.accept(b(stop)).isEmpty());g.optIn();ok(g.accept(b(good)).isPresent());
  System.out.println("PASS "+n+" strict UTF-8 JSON and consent/revision checks");
 }
}
