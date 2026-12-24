package nekomc.vida;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class RoutePlan {
    static final int CAP=10, MAX_ROUTES=96, MAX_CELLS=64, MAX_POINTS=16;
    static final int RADIUS=44, LEAVE=54, SEPARATION=7;
    static final Set<String> FLOOR=Set.of("SMOOTH_STONE","STONE_BRICKS","STONE","POLISHED_ANDESITE","POLISHED_DIORITE","POLISHED_GRANITE","SMOOTH_QUARTZ","QUARTZ_BLOCK","QUARTZ_BRICKS","POLISHED_DEEPSLATE","DEEPSLATE_BRICKS","DEEPSLATE_TILES","POLISHED_BLACKSTONE","POLISHED_BLACKSTONE_BRICKS","SANDSTONE","SMOOTH_SANDSTONE","CUT_SANDSTONE","OAK_PLANKS","DARK_OAK_PLANKS","SPRUCE_PLANKS","BIRCH_PLANKS","JUNGLE_PLANKS","MANGROVE_PLANKS","CHERRY_PLANKS","ACACIA_PLANKS","PALE_OAK_PLANKS","LIGHT_GRAY_CONCRETE","LIGHT_GRAY_TERRACOTTA","GRAY_TERRACOTTA","CALCITE","TUFF_BRICKS","POLISHED_TUFF","BRICKS","MUD_BRICKS");
    enum Role { PEATON(5,"Peaton"), EMPLEADO(3,"Empleado"), COMERCIO(3,"Comercio"), OCIO(3,"Visitante"), SEGURIDAD(2,"Personal de seguridad");
        final int cap; final String label; Role(int cap,String label){this.cap=cap;this.label=label;}
    }
    enum Mode { WALK, POST }
    record Cell(int x,int y,int z) {
        Cell {
            if(Math.abs((long)x)>29_999_900L||Math.abs((long)z)>29_999_900L||y< -2032||y>2032)
                throw new IllegalArgumentException("Coordenadas fuera de rango");
        }
        double dist2(Cell b){double dx=(double)x-b.x,dy=(double)y-b.y,dz=(double)z-b.z;return dx*dx+dy*dy+dz*dz;}
        String csv(){return x+":"+y+":"+z;}
    }
    record Route(String id,String world,Role role,Mode mode,float yaw,List<Cell> points,List<Cell> cells,Set<Cell> passable,List<Cell> targets) {
        Route(String id,String world,Role role,Mode mode,float yaw,List<Cell> points) {
            this(id,world,role,mode,yaw,List.copyOf(points),expand(mode,points),Set.copyOf(expand(mode,points)),RoutePlan.targets(mode,points));
        }
        Route {
            if(id==null||!id.matches("[a-z0-9][a-z0-9_-]{0,31}")||world==null||!world.matches("[A-Za-z0-9_.-]{1,96}")||!Float.isFinite(yaw)||yaw< -180f||yaw>=360f)
                throw new IllegalArgumentException("Identificador, mundo o giro invalido");
            Objects.requireNonNull(role);Objects.requireNonNull(mode);
            if(points.size()>MAX_POINTS||cells.size()>MAX_CELLS||cells.isEmpty()||passable.size()!=cells.size())throw new IllegalArgumentException("Ruta demasiado grande, cruzada o vacia");
        }
        boolean contains(Cell c){return passable.contains(c);}
        Cell spawn(){return cells.get(cells.size()/2);}
        String csv(){return id+","+world+","+role+","+mode+","+yaw+","+String.join("|",points.stream().map(Cell::csv).toList());}
    }
    static List<Cell> expand(Mode mode,List<Cell> points) {
        if(points.isEmpty()||points.size()>MAX_POINTS||(mode==Mode.POST&&points.size()!=1)||(mode==Mode.WALK&&points.size()<2))
            throw new IllegalArgumentException("Puntos invalidos para modo");
        if(mode==Mode.POST)return List.copyOf(points);
        ArrayList<Cell> out=new ArrayList<>();out.add(points.getFirst());
        for(int i=1;i<points.size();i++){
            Cell a=points.get(i-1),b=points.get(i);
            long dx=(long)b.x-a.x,dz=(long)b.z-a.z;
            if(a.y!=b.y||(dx==0)==(dz==0)||Math.abs(dx)+Math.abs(dz)>=MAX_CELLS)throw new IllegalArgumentException("Tramos planos cardinales, de 1 a 63 bloques");
            int len=(int)(Math.abs(dx)+Math.abs(dz)),sx=Long.signum(dx),sz=Long.signum(dz);
            for(int j=1;j<=len;j++){if(out.size()>=MAX_CELLS)throw new IllegalArgumentException("Ruta supera "+MAX_CELLS+" celdas");out.add(new Cell(a.x+sx*j,a.y,a.z+sz*j));}
        }
        if(out.size()<5)throw new IllegalArgumentException("Ruta peatonal minima de 5 celdas");
        if(new HashSet<>(out).size()!=out.size())throw new IllegalArgumentException("Ruta no debe retroceder o cruzarse");
        return List.copyOf(out);
    }
    static List<Cell> targets(Mode mode,List<Cell> pts){
        if(mode==Mode.POST)return List.copyOf(pts);
        List<Cell> cells=expand(mode,pts);ArrayList<Cell> out=new ArrayList<>();
        out.add(cells.getFirst());
        int prev=0;
        for(int i=1;i<cells.size();i++){
            if(pts.contains(cells.get(i))||i-prev>=5){out.add(cells.get(i));prev=i;}
        }
        if(!out.getLast().equals(cells.getLast()))out.add(cells.getLast());
        return List.copyOf(out);
    }
    static List<Route> parse(InputStream input) throws IOException {
        if(input==null)throw new IOException("No existe routes.csv");
        List<Route> all=new ArrayList<>();Set<String> ids=new HashSet<>();
        try(BufferedReader r=new BufferedReader(new InputStreamReader(input,StandardCharsets.UTF_8))){
            int line=0;for(String s;(s=r.readLine())!=null;){line++;s=s.strip();if(s.isEmpty()||s.startsWith("#"))continue;
                try{
                    if(s.length()>2048||all.size()>=MAX_ROUTES)throw new IllegalArgumentException("Limite de rutas");
                    String[] a=s.split(",",-1);if(a.length!=6)throw new IllegalArgumentException("Formato esperado: id,world,role,mode,yaw,x:y:z|...");
                    ArrayList<Cell> points=new ArrayList<>();
                    for(String sr:a[5].split("\\|",-1)){String[] c=sr.split(":",-1);if(c.length!=3)throw new IllegalArgumentException("Punto invalido");points.add(new Cell(Integer.parseInt(c[0]),Integer.parseInt(c[1]),Integer.parseInt(c[2])));}
                    Route route=new Route(a[0],a[1],Role.valueOf(a[2]),Mode.valueOf(a[3]),Float.parseFloat(a[4]),points);
                    if(!ids.add(route.id))throw new IllegalArgumentException("ID duplicado");
                    all.add(route);
                }catch(RuntimeException e){throw new IOException("Ruta CSV linea "+line+": "+e.getMessage(),e);}
            }
        }
        return List.copyOf(all);
    }
    static int nextTarget(Route r,Cell here,boolean forward){
        int i=r.cells().indexOf(here);List<Cell> nodes=r.targets();
        if(i<0)throw new IllegalArgumentException("Fuera de ruta");
        if(forward){for(int j=0;j<nodes.size();j++)if(r.cells().indexOf(nodes.get(j))>i)return j;return nodes.size()-1;}
        for(int j=nodes.size()-1;j>=0;j--)if(r.cells().indexOf(nodes.get(j))<i)return j;
        return 0;
    }
    static boolean canAdd(int count,int roleCount,Role role){return count<CAP&&roleCount<role.cap;}
    static boolean allowedFloor(String name){return FLOOR.contains(name);}
}
