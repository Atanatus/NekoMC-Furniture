package nekomc.scenes;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public final class ProbeScenes {
    static void req(boolean t,String msg){if(!t)throw new AssertionError(msg);}
    public static void main(String[] args)throws Exception{
        if(args.length==1&&args[0].equals("catalog")){SceneProfile.models().entrySet().stream().sorted(Map.Entry.comparingByKey()).forEach(e->System.out.println(e.getKey()+"\t"+e.getValue()));return;}
        int cases=0;
        req(SceneProfile.models().size()==39,"catalog count");
        for(var z:SceneProfile.Zone.values())for(var m:SceneProfile.Mode.values())for(boolean c:new boolean[]{false,true})for(long time:new long[]{0,12999,13000,22999,23000,24000})for(int b=1;b<=15;b++){
            int t=SceneProfile.desired(z,m,c,time,b);
            req(t>=1&&t<=b,"range");if(m==SceneProfile.Mode.BASE)req(t==b,"restore");
            if(z==SceneProfile.Zone.SALIDA)req(t==b,"exit unchanged");
            if(c&&z==SceneProfile.Zone.CINE&&m!=SceneProfile.Mode.BASE)req(t==Math.min(b,6),"cine");
            for(int q=0;q<16;q++){int n=SceneProfile.next(q,t);req(Math.abs(n-q)<=1&&Math.abs(n-t)<=Math.abs(q-t),"smooth");}
            cases++;
        }
        Path p=Files.createTempFile("nk-scene","tsv");
        try{
            Files.writeString(p,"zone\tid\tx\ty\tz\natrio\tluz_chandelier_warm\t1\t64\t2\ncine\tluz_spot_warm\t3\t65\t4\n",StandardCharsets.UTF_8);
            req(Plan.parse(p).size()==2,"plan");
            for(String line:List.of("cine\tluz_laser_green\t3\t65\t4", "cine\tbad\t3\t65\t4", "cine\tluz_spot_warm\t1\t64\t2","cine\tluz_spot_warm\t1\t999\t4")){
                Files.writeString(p,"atrio\tluz_chandelier_warm\t1\t64\t2\n"+line+"\n");
                boolean fail=false;try{Plan.parse(p);}catch(Exception ex){fail=true;}req(fail,"reject "+line);cases++;
            }
        }finally{Files.deleteIfExists(p);}
        System.out.println("PASS "+cases+" perfiles y pruebas de plan, 39 IDs");
    }
}

