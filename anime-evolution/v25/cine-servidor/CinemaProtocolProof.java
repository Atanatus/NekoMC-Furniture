package nekomc.cinema;
import java.util.*;import java.nio.charset.StandardCharsets;import com.google.gson.*;
public final class CinemaProtocolProof{
 static int n;
 static void ok(boolean b){n++;if(!b)throw new AssertionError("case "+n);}
 static void bad(Runnable r){n++;try{r.run();throw new AssertionError("expected rejection");}catch(IllegalArgumentException|IllegalStateException e){}}
 static boolean hello(String s){return CinemaLogic.hello(s.getBytes(StandardCharsets.UTF_8));}
 public static void main(String[] args){
  ok(hello("{\"version\":1,\"consent\":true}"));ok(hello("{\"consent\":true,\"version\":1}"));
  for(String s:List.of("{}", "{\"version\":1,\"consent\":false}","{\"version\":1,\"version\":1,\"consent\":true}","{\"version\":1,\"consent\":true,\"x\":1}","{\"version\":\"1\",\"consent\":true}","{\"version\":1.0,\"consent\":true}","{\"version\":2,\"consent\":true}","{\"version\":1,\"consent\":true}{}","{\"version\":1,\"consent\":\"true\"}"))ok(!hello(s));
  ok(!CinemaLogic.hello(new byte[]{(byte)0x80}));ok(!CinemaLogic.hello(new byte[1025]));ok(!CinemaLogic.hello(new byte[0]));
  String id="NekoTest001";ok(CinemaLogic.id(id).equals(id));ok(CinemaLogic.id("https://youtu.be/"+id).equals(id));ok(CinemaLogic.id("https://www.youtube.com/watch?v="+id+"&si=Abc").equals(id));ok(CinemaLogic.id("https://youtu.be/"+id+"?si=Abc").equals(id));ok(CinemaLogic.id("https://www.youtube.com/shorts/"+id).equals(id));
  for(String s:List.of("http://youtube.com/watch?v="+id,"https://youtube.com.evil.test/watch?v="+id,"https://youtube.com@evil.test/watch?v="+id,"https://www.youtube.com:443/watch?v="+id,"https://www.youtube.com/watch?v="+id+"&v="+id,"https://youtu.be/"+id+"#x","file:///etc/passwd","javascript:alert(1)","https://www.youtube.com/playlist?list=x"," https://youtu.be/"+id))bad(()->CinemaLogic.id(s));
  var t=new CinemaLogic.Timeline();bad(()->t.play(0));t.cue(id,0);t.play(100);ok(t.position(1100)==1000);t.pause(2100);ok(t.position(5000)==2000);t.seek(15000,6000);t.play(7000);ok(t.position(10000)==18000);bad(()->t.seek(-1,10000));bad(()->t.seek(7200001,10000));bad(()->t.pause(999));var j=JsonParser.parseString(new String(t.packet(9,11000,5000,true),StandardCharsets.UTF_8)).getAsJsonObject();ok(j.size()==6);ok(j.get("version").getAsInt()==1&&j.get("videoId").getAsString().equals(id)&&j.get("playing").getAsBoolean());ok(j.get("positionMs").getAsLong()==19000&&j.get("revision").getAsLong()==9);
  j=JsonParser.parseString(new String(t.packet(10,11000,6000,false),StandardCharsets.UTF_8)).getAsJsonObject();ok(j.get("videoId").isJsonNull()&&!j.get("playing").getAsBoolean()&&j.get("positionMs").getAsLong()==0);t.stop(12000);ok(t.video==null&&!t.playing);
  var w=UUID.randomUUID();var b=new CinemaLogic.Bounds(w,10,30,10,42,45,38);ok(b.contains(w,10,30,10));ok(!b.contains(w,43,30,10));ok(!b.contains(UUID.randomUUID(),10,30,10));bad(()->new CinemaLogic.Bounds(w,0,0,0,120,6,6));
  System.out.println("PASS "+n+" strict protocol, URL, timeline and room checks; no media fetched, no server started");
 }
}

