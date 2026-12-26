package nekomc.stadium;
import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.io.*;

final class StadiumCore {
    static final int MAX_SEATS=120000,MAX_ROWS=6000,MAX_GATES=512,MAX_OCCUPIED=64,MAX_TEAM=11;
    static final Set<String> CARRIERS=Set.of("minecraft:red_nether_brick_stairs","minecraft:prismarine_brick_stairs","minecraft:polished_blackstone_brick_stairs");
    static final Set<String> DIRECTIONS=Set.of("north","south","east","west");
    record Pos(int x,int y,int z){}
    record Seat(String sector,Pos pos,String facing,String carrier) {
        double dx(){return switch(facing){case "east"->-.25;case "west"->.25;default->0;};}
        double dz(){return switch(facing){case "north"->.25;case "south"->-.25;default->0;};}
        float yaw(){return switch(facing){case "north"->0;case "south"->180;case "east"->90;default->-90;};}
        String state(){return carrier+"[facing="+facing+",half=bottom,shape=straight,waterlogged=false]";}
    }
    record Gate(String sector,String id,Pos pos){}
        record Group(List<Seat> seats){Group{seats=List.copyOf(seats);}double cx(){return seats.stream().mapToInt(s->s.pos.x).average().orElseThrow()+.5;}double cz(){return seats.stream().mapToInt(s->s.pos.z).average().orElseThrow()+.5;}int y(){return seats.getFirst().pos.y;}String sector(){return seats.getFirst().sector;}float yaw(){return seats.getFirst().yaw();}}
    record Plan(String world,Map<Pos,Seat> seats,Map<String,Integer> capacity,Map<String,List<Gate>> gates,List<Group> groups){}
    static String slug(String s){if(s==null||!s.matches("[a-z0-9][a-z0-9_-]{0,40}"))throw new IllegalArgumentException("identificador invalido");return s;}
    static int integer(String s){if(!s.matches("[+-]?[0-9]{1,10}"))throw new IllegalArgumentException("numero invalido");return Integer.parseInt(s);}
    static Pos pos(String[] a,int i){return validPos(integer(a[i]),integer(a[i+1]),integer(a[i+2]));}
    static Pos validPos(int x,int y,int z){if(Math.abs((long)x)>29999984||Math.abs((long)z)>29999984||y< -64||y>319)throw new IllegalArgumentException("fuera de mundo");return new Pos(x,y,z);}
    static Plan readPlan(Path p)throws IOException {if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||Files.size(p)>3_000_000)throw new IOException("plan no disponible");return parse(Files.readAllLines(p,StandardCharsets.UTF_8));}
    static Plan parse(List<String> lines){String world=null;Map<Pos,Seat> seats=new HashMap<>();Map<String,Integer> caps=new TreeMap<>();Map<String,List<Gate>> gates=new TreeMap<>();Set<Pos> gatePositions=new HashSet<>();Set<String> gateKeys=new HashSet<>();List<Group> groups=new ArrayList<>();int rows=0;
        for(String l:lines){if(l.isBlank()||l.startsWith("#"))continue;String[] a=l.split("\t",-1);if(a[0].equals("H")&&a.length==2&&world==null){if(!a[1].matches("[A-Za-z0-9_.-]{1,100}"))throw new IllegalArgumentException("mundo invalido");world=a[1];}
            else if(a[0].equals("R")&&a.length==10&&world!=null){if(++rows>MAX_ROWS)throw new IllegalArgumentException("limite filas");String sector=slug(a[1]);Pos q=pos(a,2);int count=integer(a[5]),dx=integer(a[6]),dz=integer(a[7]);String facing=a[8],carrier=a[9];if(count<1||count>256||Math.abs((long)dx)+Math.abs((long)dz)!=1||!DIRECTIONS.contains(facing)||!CARRIERS.contains(carrier)||seats.size()+count>MAX_SEATS)throw new IllegalArgumentException("fila de asientos invalida");
                // Row runs perpendicular to the chair's forward/back axis.
                if((facing.equals("north")||facing.equals("south"))?dz!=0:dx!=0)throw new IllegalArgumentException("fila y orientacion incompatibles");
                List<Seat> row=new ArrayList<>();for(int n=0;n<count;n++){Pos v=validPos(q.x()+n*dx,q.y(),q.z()+n*dz);Seat seat=new Seat(sector,v,facing,carrier);if(seats.putIfAbsent(v,seat)!=null)throw new IllegalArgumentException("asiento duplicado");row.add(seat);}int offset=0,remaining=count-count%2;while(remaining>=6){int size=remaining>=20?10:switch(remaining){case 18,16,10->10;case 14,8->8;case 12,6->6;default->0;};if(size==0)break;groups.add(new Group(row.subList(offset,offset+size)));offset+=size;remaining-=size;}caps.merge(sector,count,Integer::sum);}
            else if(a[0].equals("G")&&a.length==6&&world!=null){String sector=slug(a[1]),id=slug(a[2]);Pos q=pos(a,3);if(gateKeys.size()>=MAX_GATES||!gateKeys.add(sector+":"+id)||!gatePositions.add(q))throw new IllegalArgumentException("entrada duplicada/limite");gates.computeIfAbsent(sector,k->new ArrayList<>()).add(new Gate(sector,id,q));}
            else throw new IllegalArgumentException("fila invalida");
        }
        if(world==null||seats.isEmpty()||!caps.keySet().equals(gates.keySet())||gatePositions.stream().anyMatch(seats::containsKey))throw new IllegalArgumentException("faltan asientos/sectores/entradas o solapamiento");
        Map<String,List<Gate>> immutable=new TreeMap<>();gates.forEach((k,v)->immutable.put(k,List.copyOf(v)));return new Plan(world,Map.copyOf(seats),Collections.unmodifiableMap(caps),Collections.unmodifiableMap(immutable),List.copyOf(groups));
    }
    record Field(int x0,int y,int z0,int x1,int z1,boolean longX,double goalMin,double goalMax){
        Field {validPos(x0,y,z0);validPos(x1,y,z1);if(y>317||x1<x0||z1<z0||(long)x1-x0+1!=(longX?105:68)||(long)z1-z0+1!=(longX?68:105))throw new IllegalArgumentException("campo debe medir 105x68 bloques");double lo=longX?z0:x0,hi=(longX?z1:x1)+1d;if(!Double.isFinite(goalMin)||!Double.isFinite(goalMax)||goalMin<lo||goalMax>hi||goalMax-goalMin<5||goalMax-goalMin>10||Math.abs((goalMin+goalMax)/2-(lo+hi)/2)>2)throw new IllegalArgumentException("boca porteria invalida");}
        Field(int x0,int y,int z0,int x1,int z1,boolean longX){this(x0,y,z0,x1,z1,longX,(longX?(z0+z1+1)/2d:(x0+x1+1)/2d)-3.5,(longX?(z0+z1+1)/2d:(x0+x1+1)/2d)+3.5);}
        Field withGoal(double min,double max){return new Field(x0,y,z0,x1,z1,longX,min,max);}
        double cx(){return (x0+x1+1)/2d;}double cz(){return (z0+z1+1)/2d;}
        boolean contains(double x,double z){return x>=x0&&x<=x1+1d&&z>=z0&&z<=z1+1d;}
    }
    record Ball(double x,double z,double vx,double vz){}
    enum Outcome{PLAY,GOAL_LOCAL,GOAL_VISITANTE,OUT}
    record Step(Ball ball,Outcome outcome){}
    static final double SPEED_SHOT=.70,SPEED_PASS=.36,FRICTION=.955,RADIUS=.25,GOAL_HALF=3.5-RADIUS;
    static Ball center(Field f){return new Ball(f.cx(),f.cz(),0,0);}
    static Ball kick(Ball b,double dx,double dz,boolean pass){double len=Math.hypot(dx,dz);if(!Double.isFinite(len)||len<.001)throw new IllegalArgumentException("mira hacia el campo");double speed=pass?SPEED_PASS:SPEED_SHOT;return new Ball(b.x,b.z,speed*dx/len,speed*dz/len);}
    static Step advance(Field f,Ball b){if(!Double.isFinite(b.x)||!Double.isFinite(b.z)||!Double.isFinite(b.vx)||!Double.isFinite(b.vz)||!f.contains(b.x,b.z)||Math.hypot(b.vx,b.vz)>.701)throw new IllegalArgumentException("balon invalido");
        double t=1.0;int axis=-1,side=0;boolean corner=false;double[] p={b.x,b.z},v={b.vx,b.vz},lo={f.x0,f.z0},hi={f.x1+1d,f.z1+1d};
        for(int i=0;i<2;i++){if(v[i]==0)continue;double edge=v[i]>0?hi[i]:lo[i];double at=(edge-p[i])/v[i];if(at>=-1e-9&&at<=1+1e-9){at=Math.max(0,at);if(at<t-1e-9||axis==-1){axis=i;t=at;side=v[i]>0?1:-1;corner=false;}else if(Math.abs(at-t)<=1e-9)corner=true;}}
        double x=b.x+b.vx*t,z=b.z+b.vz*t;if(axis!=-1){boolean goalAxis=axis==(f.longX?0:1);double wide=axis==0?z:x;Outcome out=!corner&&goalAxis&&wide>=f.goalMin+RADIUS&&wide<=f.goalMax-RADIUS?(side>0?Outcome.GOAL_LOCAL:Outcome.GOAL_VISITANTE):Outcome.OUT;return new Step(new Ball(x,z,0,0),out);}
        double vx=b.vx*FRICTION,vz=b.vz*FRICTION;if(Math.hypot(vx,vz)<.012){vx=0;vz=0;}return new Step(new Ball(x,z,vx,vz),Outcome.PLAY);
    }
    /** Match session is deliberately ephemeral. Only configuration persists across server restarts. */
    static final class Session {
        boolean running;Ball ball;int local,visitante;long startTick,resetAt=-1;
        void start(Field field,long tick){running=true;ball=center(field);local=visitante=0;startTick=tick;resetAt=-1;}
        void stop(){running=false;ball=null;resetAt=-1;}
        void accept(Step step,long tick){if(!running||ball==null)throw new IllegalStateException("partida no activa");ball=step.ball();if(step.outcome()==Outcome.GOAL_LOCAL)local++;else if(step.outcome()==Outcome.GOAL_VISITANTE)visitante++;if(step.outcome()!=Outcome.PLAY){ball=null;resetAt=tick+40;}}
        boolean reset(Field f,long tick){if(!running||resetAt<0||tick<resetAt)return false;ball=center(f);resetAt=-1;return true;}
    }
    enum Op { HELLO,ASIENTOS_CARGAR,ASIENTOS_ESTADO,ASIENTOS_REVISAR,ASIENTOS_QUITAR,ASIENTOS_VISTA,SECTOR,CAMPO,PORTERIA,REVISAR,MARCADOR,COMENZAR,PARAR,EQUIPO,ESTADO,SOLTAR }
    record Command(Op op,String arg,int[] coords,float yaw,boolean option){}
    static Command command(String[] a){if(a.length==0)return new Command(Op.HELLO,"",null,0,false);String op=a[0].toLowerCase(Locale.ROOT);switch(op){
        case "asientos": if(a.length==3&&a[1].equals("cargar"))return new Command(Op.ASIENTOS_CARGAR,slug(a[2]),null,0,false);if(a.length==2&&a[1].equals("estado"))return new Command(Op.ASIENTOS_ESTADO,"",null,0,false);if(a.length==2&&a[1].equals("revisar"))return new Command(Op.ASIENTOS_REVISAR,"",null,0,false);if(a.length==2&&a[1].equals("quitar"))return new Command(Op.ASIENTOS_QUITAR,"",null,0,false);if(a.length==3&&a[1].equals("vista")&&Set.of("on","off").contains(a[2]))return new Command(Op.ASIENTOS_VISTA,"",null,0,a[2].equals("on"));break;
        case "sector": if(a.length==1)return new Command(Op.SECTOR,"",null,0,false);if(a.length==2)return new Command(Op.SECTOR,slug(a[1]),null,0,false);break;
        case "campo": if(a.length==7&&(a[6].equals("x")||a[6].equals("z"))){int[] n=new int[5];for(int i=0;i<5;i++)n[i]=integer(a[i+1]);new Field(n[0],n[1],n[2],n[3],n[4],a[6].equals("x"));return new Command(Op.CAMPO,"",n,0,a[6].equals("x"));}break;
        case "porteria": if(a.length==3&&a[1].length()<=24&&a[2].length()<=24){double min=Double.parseDouble(a[1]),max=Double.parseDouble(a[2]);if(!Double.isFinite(min)||!Double.isFinite(max)||max<=min)break;return new Command(Op.PORTERIA,a[1]+","+a[2],null,0,false);}break;
        case "revisar":if(a.length==1)return new Command(Op.REVISAR,"",null,0,false);break;
        case "marcador": if(a.length==5){Pos p=pos(a,1);float yaw=Float.parseFloat(a[4]);if(!Float.isFinite(yaw))break;return new Command(Op.MARCADOR,"",new int[]{p.x,p.y,p.z},yaw,false);}break;
        case "comenzar": if(a.length==2&&Set.of("libre","equipos").contains(a[1]))return new Command(Op.COMENZAR,"",null,0,a[1].equals("equipos"));break;
        case "equipo": if(a.length==2&&Set.of("local","visitante","ninguno").contains(a[1]))return new Command(Op.EQUIPO,a[1],null,0,false);break;
        case "parar":if(a.length==1)return new Command(Op.PARAR,"",null,0,false);break;
        case "estado":if(a.length==1)return new Command(Op.ESTADO,"",null,0,false);break;
        case "soltar":if(a.length==1)return new Command(Op.SOLTAR,"",null,0,false);break;
        default:break;
    }throw new IllegalArgumentException("comando invalido; /estadio");}
    private StadiumCore(){}
}
