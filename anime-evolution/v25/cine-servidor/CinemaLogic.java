package nekomc.cinema;
import java.net.URI;
import java.util.*;
import java.util.regex.Pattern;
import java.nio.*;
import java.nio.charset.*;
import java.io.*;
import com.google.gson.*;
import com.google.gson.stream.*;
final class CinemaLogic {
 static final int CAP=1024,MAX_VIEWERS=96; static final long MAX_POSITION=7_200_000;
 static final Pattern ID=Pattern.compile("[A-Za-z0-9_-]{11}");
 static String id(String text){
  if(text==null||text.length()>256||!text.equals(text.strip()))throw new IllegalArgumentException("Video no valido");
  if(ID.matcher(text).matches())return text;
  URI u=URI.create(text);
  if(!"https".equalsIgnoreCase(u.getScheme())||u.getHost()==null||u.getUserInfo()!=null||u.getPort()!=-1||u.getRawFragment()!=null)throw new IllegalArgumentException("Solo URL HTTPS de YouTube");
  String host=u.getHost().toLowerCase(Locale.ROOT),path=u.getRawPath(),id=null;
  if(host.equals("youtu.be")&&path.matches("/[A-Za-z0-9_-]{11}")){id=path.substring(1);if(u.getRawQuery()!=null)for(String part:u.getRawQuery().split("&",-1))if(!part.matches("(?:t|start)=[0-9]{1,6}s?")&&!part.matches("si=[A-Za-z0-9_-]{1,64}"))throw new IllegalArgumentException("Parametro no previsto");}
  if(Set.of("youtube.com","www.youtube.com","m.youtube.com").contains(host)&&"/watch".equals(path)&&u.getRawQuery()!=null){
   for(String part:u.getRawQuery().split("&",-1)){
    if(part.startsWith("v=")){if(id!=null)throw new IllegalArgumentException("ID duplicado");id=part.substring(2);}
    else if(!part.matches("(?:t|start)=[0-9]{1,6}s?")&&!part.matches("si=[A-Za-z0-9_-]{1,64}"))throw new IllegalArgumentException("Parametro no previsto");
   }
  }
  if(id==null&&Set.of("youtube.com","www.youtube.com","m.youtube.com").contains(host)&&path.matches("/shorts/[A-Za-z0-9_-]{11}")&&u.getRawQuery()==null)id=path.substring(8);
  if(id==null||!ID.matcher(id).matches())throw new IllegalArgumentException("ID no valido");return id;
 }
 static boolean hello(byte[] data){
  if(data==null||data.length==0||data.length>CAP)return false;
  try{
   String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(data)).toString();
   try(JsonReader r=new JsonReader(new StringReader(s))){
    r.setStrictness(Strictness.STRICT);r.beginObject();boolean version=false,consent=false;
    while(r.hasNext()){
     String k=r.nextName();
     if(k.equals("version")&&!version){if(r.peek()!=JsonToken.NUMBER||!r.nextString().equals("1"))return false;version=true;}
     else if(k.equals("consent")&&!consent){if(r.peek()!=JsonToken.BOOLEAN||!r.nextBoolean())return false;consent=true;}
     else return false;
    }
    r.endObject();return version&&consent&&r.peek()==JsonToken.END_DOCUMENT;
   }
  }catch(Exception e){return false;}
 }
 static final class Timeline {
  String video; boolean playing; long base,epoch,last;
  void check(long now){if(now<0||now<last)throw new IllegalArgumentException("clock");last=now;}
  long position(long now){return Math.min(MAX_POSITION,base+(playing?Math.max(0,now-epoch):0));}
  void cue(String text,long now){String v=id(text);check(now);video=v;playing=false;base=0;epoch=now;}
  void play(long now){if(video==null)throw new IllegalStateException("Elige un video");check(now);if(!playing){playing=true;epoch=now;}}
  void pause(long now){check(now);if(playing){base=position(now);epoch=now;playing=false;}}
  void seek(long value,long now){if(video==null||value<0||value>MAX_POSITION)throw new IllegalArgumentException("Posicion 0..7200 segundos");check(now);base=value;epoch=now;}
  void stop(long now){check(now);video=null;playing=false;base=0;epoch=now;}
  byte[] packet(long sequence,long now,long wall,boolean visible){
   if(sequence<0||wall<0)throw new IllegalArgumentException("sequence/time");check(now);
   var j=new JsonObject();j.addProperty("version",1);if(visible&&video!=null)j.addProperty("videoId",video);else j.add("videoId",JsonNull.INSTANCE);
   j.addProperty("revision",sequence);j.addProperty("playing",visible&&playing&&video!=null);j.addProperty("positionMs",visible&&video!=null?position(now):0);j.addProperty("serverTimeMs",wall);
   byte[] out=j.toString().getBytes(StandardCharsets.UTF_8);if(out.length>CAP)throw new IllegalStateException("packet cap");return out;
  }
 }
 record Bounds(UUID world,int x1,int y1,int z1,int x2,int y2,int z2){
  Bounds{Objects.requireNonNull(world);if(x2<x1||y2<y1||z2<z1||(long)x2-x1>96||(long)z2-z1>96||(long)y2-y1>40||y1 < -64||y2>319||Math.abs((long)x1)>29999984||Math.abs((long)x2)>29999984||Math.abs((long)z1)>29999984||Math.abs((long)z2)>29999984)throw new IllegalArgumentException("Limites de la sala invalidos");}
  boolean contains(UUID w,double x,double y,double z){return world.equals(w)&&x>=x1&&x<x2+1.0&&y>=y1&&y<y2+1.0&&z>=z1&&z<z2+1.0;}
 }
}

