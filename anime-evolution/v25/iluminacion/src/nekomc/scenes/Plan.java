package nekomc.scenes;
import java.io.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;

final class Plan {
    static final int CAP=512;
    record Point(int x,int y,int z){String str(){return x+","+y+","+z;} }
    record Row(SceneProfile.Zone zone,String model,Point anchor){}
    static Point point(String x,String y,String z){
        int a=Integer.parseInt(x),b=Integer.parseInt(y),c=Integer.parseInt(z);
        if(Math.abs((long)a)>29999984||Math.abs((long)c)>29999984||b<-64||b>319)throw new IllegalArgumentException("coord");
        return new Point(a,b,c);
    }
    static List<Row> parse(Path path)throws IOException {
        if(!Files.isRegularFile(path)||Files.size(path)>64000)throw new IOException("plan ausente o demasiado grande");
        List<Row> out=new ArrayList<>();Set<Point> points=new HashSet<>();
        for(String l:Files.readAllLines(path,StandardCharsets.UTF_8)){
            if(l.isBlank()||l.startsWith("#")||l.equals("zone\tid\tx\ty\tz"))continue;
            String[] v=l.split("\\t",-1);
            if(v.length!=5)throw new IOException("fila invalida: "+l);
            SceneProfile.Zone zone=SceneProfile.zone(v[0]);String model=v[1];Point a=point(v[2],v[3],v[4]);
            if(out.size()>=CAP||!SceneProfile.validFixture(zone,model)||!points.add(a))throw new IOException("modelo, duplicado o limite: "+l);
            out.add(new Row(zone,model,a));
        }
        if(out.isEmpty())throw new IOException("plan vacio");
        return List.copyOf(out);
    }
}

