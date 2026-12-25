package nekomc.cinema;

import com.google.gson.Strictness;
import com.google.gson.stream.*;
import java.io.StringReader;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.Pattern;

/** Version 1 Paper plugin-message wire contract: raw UTF-8 JSON, 1024-byte cap. */
public record CinemaSnapshot(String videoId,long revision,boolean playing,long positionMs,long serverTimeMs) {
    public static final int MAX_BYTES=1024;
    private static final long SAFE=9_007_199_254_740_991L;
    private static final Pattern ID=Pattern.compile("[A-Za-z0-9_-]{11}"), INTEGER=Pattern.compile("0|[1-9][0-9]{0,15}");
    public CinemaSnapshot {
        if((videoId!=null&&!ID.matcher(videoId).matches())||revision<0||revision>SAFE||
           positionMs<0||positionMs>7200000||serverTimeMs<0||serverTimeMs>SAFE||
           (videoId==null&&(playing||positionMs!=0)))throw new IllegalArgumentException("Invalid cinema state");
    }
    static long integer(JsonReader r)throws java.io.IOException {
        if(r.peek()!=JsonToken.NUMBER)throw new IllegalArgumentException("integer");
        String raw=r.nextString();if(!INTEGER.matcher(raw).matches())throw new IllegalArgumentException("integer");
        long n=Long.parseLong(raw);if(n>SAFE)throw new IllegalArgumentException("unsafe integer");return n;
    }
    public static Optional<CinemaSnapshot> parse(byte[] raw) {
        if(raw==null||raw.length==0||raw.length>MAX_BYTES)return Optional.empty();
        try {
            String s=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(raw)).toString();
            try(JsonReader r=new JsonReader(new StringReader(s))){
                r.setStrictness(Strictness.STRICT);
                Set<String> seen=new HashSet<>();
                long version=-1,revision=-1,pos=-1,time=-1;String video=null;Boolean playing=null;
                r.beginObject();
                while(r.hasNext()){
                    String key=r.nextName();if(!seen.add(key))return Optional.empty();
                    switch(key){
                        case "version" -> version=integer(r);
                        case "videoId" -> {if(r.peek()==JsonToken.NULL)r.nextNull();else{if(r.peek()!=JsonToken.STRING)return Optional.empty();video=r.nextString();}}
                        case "revision" -> revision=integer(r);
                        case "playing" -> {if(r.peek()!=JsonToken.BOOLEAN)return Optional.empty();playing=r.nextBoolean();}
                        case "positionMs" -> pos=integer(r);
                        case "serverTimeMs" -> time=integer(r);
                        default -> {return Optional.empty();}
                    }
                }
                r.endObject();if(seen.size()!=6||version!=1||playing==null||r.peek()!=JsonToken.END_DOCUMENT)return Optional.empty();
                return Optional.of(new CinemaSnapshot(video,revision,playing,pos,time));
            }
        } catch(Exception e){return Optional.empty();}
    }
    /** Only strict ASCII IDs, bounded numeric values and fixed property names can enter generated JS. */
    public String pageScript() {
        if(videoId==null)return "window.NekoCinema.disconnect();";
        return "window.NekoCinema.receive({\"videoId\":\""+videoId+"\",\"revision\":"+revision+",\"playing\":"+playing+",\"basePositionMs\":"+positionMs+",\"sampledAtMs\":"+serverTimeMs+"});";
    }
}
