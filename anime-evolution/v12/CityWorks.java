package nekomc.furniture;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;

final class CityWorks {
    interface Access {
        List<CityWorksPlan.Pos> cells(CityWorksPlan.Piece piece,World w);
        boolean present(CityWorksPlan.Piece piece,World w);
        boolean ceiling(CityWorksPlan.Piece piece);
        boolean occupied(CityWorksPlan.Pos at,World w);
        boolean place(CityWorksPlan.Piece piece,Player p);
    }
    private final JavaPlugin plugin;
    private boolean running;
    CityWorks(JavaPlugin p){plugin=p;}
    private record Prepared(List<CityWorksPlan.Edit> edits,List<CityWorksPlan.Piece> pieces,int already){}
    private static Block block(World w,CityWorksPlan.Pos q){return w.getBlockAt(q.x(),q.y(),q.z());}
    private static boolean loaded(World w,CityWorksPlan.Pos q){return w.isChunkLoaded(Math.floorDiv(q.x(),16),Math.floorDiv(q.z(),16));}
    private static boolean matches(BlockData wanted,BlockData actual){return (wanted.getMaterial().isAir()&&actual.getMaterial().isAir())||wanted.matches(actual);}
    private static boolean playerInside(World w,CityWorksPlan.Pos q){
        for(Player p:w.getPlayers()){
            Location l=p.getLocation();
            if(Math.abs(l.getX()-q.x()-.5)<.9&&Math.abs(l.getZ()-q.z()-.5)<.9&&l.getY()<q.y()+1.0&&l.getY()+1.9>q.y())return true;
        }return false;
    }
    private Prepared prepare(Player p,CityWorksPlan.Plan plan,Access access){
        World w=p.getWorld();if(!w.getName().equals(plan.world()))throw new IllegalStateException("mundo incorrecto");
        Map<CityWorksPlan.Pos,BlockData> planned=new HashMap<>();
        List<CityWorksPlan.Edit> edits=new ArrayList<>();List<CityWorksPlan.Piece> pieces=new ArrayList<>();
        Set<CityWorksPlan.Pos> reserved=new HashSet<>();int already=0;
        for(var e:plan.edits()){
            if(!loaded(w,e.at()))throw new IllegalStateException("chunk sin cargar en "+e.at());
            BlockData newData=Bukkit.createBlockData(e.next()),oldData=Bukkit.createBlockData(e.expected()),current=block(w,e.at()).getBlockData();
            planned.put(e.at(),newData);
            if(matches(newData,current)){already++;continue;}
            if(!matches(oldData,current))throw new IllegalStateException("bloque cambiado por jugador: "+e.at());
            if(!newData.getMaterial().isAir()&&(access.occupied(e.at(),w)||playerInside(w,e.at())))throw new IllegalStateException("espacio ocupado: "+e.at());
            edits.add(e);
        }
        for(var f:plan.pieces()){
            var cells=access.cells(f,w);
            if(cells==null||cells.isEmpty()||cells.size()>128)throw new IllegalStateException("pieza no apta: "+f.id());
            boolean exists=access.present(f,w);boolean ceiling=access.ceiling(f);int maxY=cells.stream().mapToInt(CityWorksPlan.Pos::y).max().orElse(f.at().y());
            for(var c:cells){
                if(!plan.bounds().contains(c)||!loaded(w,c)||!reserved.add(c))throw new IllegalStateException("huella fuera de parcela, descargada o solapada: "+c);
                if(exists)continue;
                BlockData future=planned.get(c);if(future==null)future=block(w,c).getBlockData();
                if(!future.getMaterial().isAir()||access.occupied(c,w))throw new IllegalStateException("mueble o bloque ocupando "+c);
                if((!ceiling&&c.y()==f.at().y())||(ceiling&&c.y()==maxY)){
                    var below=new CityWorksPlan.Pos(c.x(),c.y()+(ceiling?1:-1),c.z());
                    if(!loaded(w,below))throw new IllegalStateException("suelo sin cargar");
                    BlockData ground=planned.get(below);if(ground==null)ground=block(w,below).getBlockData();
                    if(!ground.getMaterial().isSolid())throw new IllegalStateException("pieza sin suelo: "+c);
                }
            }
            if(exists)already++;else pieces.add(f);
        }
        return new Prepared(edits,pieces,already);
    }
    boolean command(Player player,String[] args,Access access){
        if(!player.isOp()){player.sendMessage("Solo administradores.");return true;}
        if(args.length<2||(!args[1].equalsIgnoreCase("revisar")&&!args[1].equalsIgnoreCase("aplicar"))){
            player.sendMessage("/menu obra revisar [plan] | /menu obra aplicar [plan]");return true;
        }
        if(running){player.sendMessage("Ya hay una obra en curso.");return true;}
        boolean apply=args[1].equalsIgnoreCase("aplicar");
        String filter;
        try{filter=args.length<3||args[2].equalsIgnoreCase("todo")?null:CityWorksPlan.slug(args[2]);}
        catch(IllegalArgumentException ex){player.sendMessage("Nombre de plano incorrecto.");return true;}
        final List<Path> files;
        Path dir=plugin.getDataFolder().toPath().resolve("cityworks");
        try{
            if(!Files.isDirectory(dir)){player.sendMessage("No hay planos instalados.");return true;}
            try(var stream=Files.list(dir)){
                files=stream.filter(x->Files.isRegularFile(x,LinkOption.NOFOLLOW_LINKS)&&x.getFileName().toString().matches("[a-z0-9][a-z0-9_-]{0,80}\\.tsv")).filter(x->filter==null||x.getFileName().toString().equals(filter+".tsv")).sorted().limit(40).toList();
            }
        }catch(IOException ex){player.sendMessage("Error leyendo planos: "+ex.getMessage());return true;}
        if(files.isEmpty()){player.sendMessage("No existe el plano solicitado.");return true;}
        running=true;
        UUID actor=player.getUniqueId();
        new BukkitRunnable(){
            int index=0,bi=0,fi=0,good=0,skips=0,blocks=0,objects=0;
            Prepared work=null;Path current=null;CityWorksPlan.Plan plan=null;
            World ticketWorld=null;final ArrayDeque<long[]> pending=new ArrayDeque<>();final List<long[]> tickets=new ArrayList<>();
            void release(){if(ticketWorld!=null)for(long[] c:tickets)ticketWorld.removePluginChunkTicket((int)c[0],(int)c[1],plugin);tickets.clear();pending.clear();ticketWorld=null;}
            void next(){release();work=null;plan=null;bi=fi=0;index++;}
            void finish(Player p){release();running=false;cancel();if(p!=null)p.sendMessage("Obra "+(apply?"aplicada":"revisada")+": "+good+" planos OK, "+skips+" omitidos; "+blocks+" bloques y "+objects+" muebles "+(apply?"aplicados":"previstos")+".");}
            @Override public void run(){
                Player p=Bukkit.getPlayer(actor);
                if(p==null||!p.isOnline()||!p.isOp()){finish(p);return;}
                if(index>=files.size()){finish(p);return;}
                try{
                    World w=p.getWorld();
                    if(work==null){
                        if(plan==null){
                            current=files.get(index);plan=CityWorksPlan.read(current);
                            if(!w.getName().equals(plan.world()))throw new IllegalStateException("mundo incorrecto");
                            ticketWorld=w;
                            var b=plan.bounds();int x0=Math.floorDiv(b.min().x(),16),x1=Math.floorDiv(b.max().x(),16),z0=Math.floorDiv(b.min().z(),16),z1=Math.floorDiv(b.max().z(),16);
                            if((x1-x0+1)*(z1-z0+1)>24)throw new IllegalStateException("parcela demasiado grande para una fase");
                            for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++)pending.add(new long[]{x,z});
                        }
                        if(w!=ticketWorld)throw new IllegalStateException("cambio de mundo");
                        if(!pending.isEmpty()){
                            long[] c=pending.removeFirst();int x=(int)c[0],z=(int)c[1];
                            if(!w.isChunkLoaded(x,z)&&!w.isChunkGenerated(x,z))throw new IllegalStateException("chunk no generado; no se modificara "+x+","+z);
                            if(w.addPluginChunkTicket(x,z,plugin))tickets.add(c);
                            if(!w.isChunkLoaded(x,z))throw new IllegalStateException("chunk no cargado "+x+","+z);
                            return;
                        }
                        work=prepare(p,plan,access);
                        if(!apply){blocks+=work.edits.size();objects+=work.pieces.size();good++;p.sendMessage(current.getFileName()+" OK: "+work.edits.size()+" bloques / "+work.pieces.size()+" muebles / "+work.already+" ya hechos.");next();return;}
                    }
                    if(!w.getName().equals(plan.world()))throw new IllegalStateException("cambio de mundo");
                    int limit=Math.min(bi+72,work.edits.size());
                    while(bi<limit){
                        var e=work.edits.get(bi);
                        if(!loaded(w,e.at()))throw new IllegalStateException("chunk descargado");
                        Block b=block(w,e.at());BlockData n=Bukkit.createBlockData(e.next()),o=Bukkit.createBlockData(e.expected());
                        if(!matches(n,b.getBlockData())){
                            if(!matches(o,b.getBlockData())||(!n.getMaterial().isAir()&&(access.occupied(e.at(),w)||playerInside(w,e.at()))))throw new IllegalStateException("cambio concurrente "+e.at());
                            b.setBlockData(n,false);blocks++;
                        }bi++;
                    }
                    if(bi<work.edits.size())return;
                    int pieceLimit=Math.min(fi+3,work.pieces.size());
                    while(fi<pieceLimit){
                        var f=work.pieces.get(fi);
                        if(!access.present(f,w)){if(!access.place(f,p))throw new IllegalStateException("colocacion nativa rechazada: "+f.id()+" "+f.at());objects++;}
                        fi++;
                    }
                    if(fi==work.pieces.size()){good++;p.sendMessage(current.getFileName()+" OK.");next();}
                }catch(Exception ex){skips++;p.sendMessage((current==null?"plan":current.getFileName())+" omitido/detenido: "+ex.getMessage()+". Se conservan cambios ya aplicados y se puede repetir.");next();}
            }
        }.runTaskTimer(plugin,1L,1L);
        player.sendMessage("Obra "+(apply?"iniciada":"en revision")+" ("+files.size()+" planos).");
        return true;
    }
}