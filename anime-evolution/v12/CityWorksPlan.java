package nekomc.furniture;
import java.nio.file.*;
import java.util.*;
import java.io.*;

final class CityWorksPlan {
    record Pos(int x,int y,int z) {}
    record Edit(Pos at,String expected,String next) {}
    record Piece(String id,Pos at,int rotation) {}
    record Bounds(Pos min,Pos max) {
        boolean contains(Pos p){return p.x>=min.x&&p.x<=max.x&&p.y>=min.y&&p.y<=max.y&&p.z>=min.z&&p.z<=max.z;}
    }
    record Plan(String world,Bounds bounds,List<Edit> edits,List<Piece> pieces) {}
    static String slug(String s){if(s==null||!s.matches("[a-z0-9][a-z0-9_-]{0,80}"))throw new IllegalArgumentException("Invalid plan name");return s;}
    static Pos pos(String[] a,int i){return new Pos(Integer.parseInt(a[i]),Integer.parseInt(a[i+1]),Integer.parseInt(a[i+2]));}
    static String block(String s){if(s.length()>280||!s.matches("minecraft:[a-z0-9_]+(\\[[a-z0-9_=,.-]+\\])?"))throw new IllegalArgumentException("Invalid block data "+s);return s;}
    static Plan read(Path p)throws IOException{
        if(Files.size(p)>3_000_000)throw new IllegalArgumentException("Plan too large");
        Bounds b=null;String world=null;List<Edit> edits=new ArrayList<>();List<Piece> pieces=new ArrayList<>();
        Set<Pos> changed=new HashSet<>(),anchors=new HashSet<>();
        for(String l:Files.readAllLines(p,java.nio.charset.StandardCharsets.UTF_8)){
            if(l.isBlank()||l.startsWith("#"))continue;
            String[] a=l.split("\\t",-1);
            if(a[0].equals("H")&&a.length==8&&b==null){
                world=a[1];if(!world.matches("[A-Za-z0-9_.-]{1,100}"))throw new IllegalArgumentException("Invalid world");
                Pos lo=pos(a,2),hi=pos(a,5);b=new Bounds(lo,hi);
                if(hi.x<lo.x||hi.y<lo.y||hi.z<lo.z||(long)hi.x-lo.x>256||(long)hi.z-lo.z>256||hi.y-lo.y>160||lo.y< -64||hi.y>319||lo.x< -29999984||hi.x>29999984||lo.z< -29999984||hi.z>29999984)throw new IllegalArgumentException("Invalid bounds");
            } else if(a[0].equals("B")&&a.length==6&&b!=null){
                Pos q=pos(a,1);if(!b.contains(q)||!changed.add(q))throw new IllegalArgumentException("Duplicate/outside block "+q);
                edits.add(new Edit(q,block(a[4]),block(a[5])));
            } else if(a[0].equals("F")&&a.length==6&&b!=null){
                String id=slug(a[1]);Pos q=pos(a,2);int r=Integer.parseInt(a[5]);
                if(!b.contains(q)||r<0||r>3||!anchors.add(q))throw new IllegalArgumentException("Invalid furniture anchor "+q);
                pieces.add(new Piece(id,q,r));
            } else throw new IllegalArgumentException("Invalid row: "+l);
            if(edits.size()>18000||pieces.size()>180)throw new IllegalArgumentException("Per-plan cap exceeded");
        }
        if(b==null)throw new IllegalArgumentException("Missing header");
        return new Plan(world,b,List.copyOf(edits),List.copyOf(pieces));
    }
}