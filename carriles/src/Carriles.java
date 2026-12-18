package nekomc.carriles;
import java.util.*;
import com.sk89q.worldedit.*;
import com.sk89q.worldedit.bukkit.*;
import com.sk89q.worldedit.math.BlockVector3;
import com.sk89q.worldedit.regions.*;
import org.bukkit.Material;
import org.bukkit.block.data.type.Slab;
import org.bukkit.command.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;

public final class Carriles extends JavaPlugin {
    enum Dir {
        NORTE(Material.RED_GLAZED_TERRACOTTA,true,"rojo (-Z)"),
        SUR(Material.BLUE_GLAZED_TERRACOTTA,true,"azul (+Z)"),
        OESTE(Material.LIME_GLAZED_TERRACOTTA,false,"verde (-X)"),
        ESTE(Material.YELLOW_GLAZED_TERRACOTTA,false,"amarillo (+X)");
        final Material marker; final boolean z; final String label;
        Dir(Material marker,boolean z,String label){this.marker=marker;this.z=z;this.label=label;}
        static Dir from(Material m){for(Dir d:values())if(d.marker==m)return d; return null;}
    }
    record Lane(int x1,int y,int z1,int x2,int z2) {
        long w(){return (long)x2-x1+1;}
        long l(){return (long)z2-z1+1;}
        boolean valid(){return w()>=2&&l()>=2&&w()<=128&&l()<=128&&w()*l()<=1024;}
        boolean aligned(Dir d){return d.z?l()>=w():w()>=l();}
        List<BlockVector3> corners(){return List.of(BlockVector3.at(x1,y-1,z1),BlockVector3.at(x1,y-1,z2),BlockVector3.at(x2,y-1,z1),BlockVector3.at(x2,y-1,z2));}
    }
    static final Set<Material> SAFE=EnumSet.of(Material.STONE,Material.STONE_BRICKS,Material.COBBLESTONE,
        Material.DIRT,Material.GRASS_BLOCK,Material.COARSE_DIRT,Material.DEEPSLATE,Material.SMOOTH_STONE,
        Material.BLACK_CONCRETE,Material.GRAY_CONCRETE,Material.LIGHT_GRAY_CONCRETE,
        Material.POLISHED_ANDESITE,Material.ANDESITE,Material.TERRACOTTA,Material.BRICKS,Material.BEDROCK);
    static boolean replaceable(Material m){return (m!=Material.BEDROCK&&SAFE.contains(m))||Dir.from(m)!=null;}
    static boolean asphalt(org.bukkit.block.Block b) {
        return b.getType()==Material.PETRIFIED_OAK_SLAB&&b.getBlockData() instanceof Slab s&&s.getType()==Slab.Type.DOUBLE&&!s.isWaterlogged();
    }
    static org.bukkit.block.Block block(org.bukkit.World w, BlockVector3 v){return w.getBlockAt(v.x(),v.y(),v.z());}
    @Override public boolean onCommand(CommandSender who,Command command,String alias,String[] args){
        if(!(who instanceof Player p)){who.sendMessage("Usa /carril desde Minecraft.");return true;}
        if(!p.hasPermission("nekomc.carril.admin"))return true;
        if(args.length==0){
            p.sendMessage("Selecciona con WorldEdit dos esquinas opuestas de un carril de asfalto, a la misma altura.");
            p.sendMessage("/carril comprobar | /carril marcar norte|sur|oeste|este");
            return true;
        }
        Dir dir=null;
        if(args.length==2&&args[0].equalsIgnoreCase("marcar")){
            try{dir=Dir.valueOf(args[1].toUpperCase(Locale.ROOT));}
            catch(IllegalArgumentException ex){p.sendMessage("Sentidos: norte, sur, oeste, este.");return true;}
        }else if(args.length!=1||!args[0].equalsIgnoreCase("comprobar"))return false;
        if(dir!=null&&!p.hasPermission("worldedit.region.set")){p.sendMessage("Necesitas permiso de WorldEdit para editar bloques.");return true;}
        var w=p.getWorld();
        var player=BukkitAdapter.adapt(p);
        var session=WorldEdit.getInstance().getSessionManager().get(player);
        Region area;
        try{area=session.getSelection(BukkitAdapter.adapt(w));}
        catch(IncompleteRegionException ex){p.sendMessage("Selecciona dos esquinas del asfalto con WorldEdit.");return true;}
        var lo=area.getMinimumPoint();var hi=area.getMaximumPoint();
        var lane=new Lane(lo.x(),lo.y(),lo.z(),hi.x(),hi.z());
        if(!(area instanceof CuboidRegion)||lo.y()!=hi.y()||lo.y()<=w.getMinHeight()||!lane.valid()){
            p.sendMessage("Seleccion rectangular, plana, de al menos 2 x 2, hasta 128 bloques por lado y 1024 en total.");return true;
        }
        if(dir!=null&&!lane.aligned(dir)){p.sendMessage("Ese sentido no coincide con el eje largo del carril.");return true;}
        for(int cx=lo.x()>>4;cx<=(hi.x()>>4);cx++)for(int cz=lo.z()>>4;cz<=(hi.z()>>4);cz++){
            if(!w.isChunkLoaded(cx,cz)){p.sendMessage("Acercate hasta que el tramo completo este cargado.");return true;}
        }
        for(int x=lo.x();x<=hi.x();x++)for(int z=lo.z();z<=hi.z();z++){
            if(!asphalt(w.getBlockAt(x,lo.y(),z))){p.sendMessage("No es todo asfalto NekoMC: "+x+" "+lo.y()+" "+z+". No incluye linea ni acera.");return true;}
        }
        var corners=lane.corners();
        if(dir==null){
            Dir first=Dir.from(block(w,corners.getFirst()).getType());
            if(first!=null&&lane.aligned(first)&&corners.stream().allMatch(v->block(w,v).getType()==first.marker))
                p.sendMessage("Carril valido: "+first.name()+" / "+first.label+". Cuatro marcadores ocultos a Y="+(lo.y()-1)+".");
            else p.sendMessage("Asfalto valido, pero faltan cuatro marcadores del mismo sentido.");
            return true;
        }
        for(var v:corners){
            var old=block(w,v).getType();
            if(!replaceable(old)){
                p.sendMessage("No se toca "+old+" en "+v.x()+" "+v.y()+" "+v.z()+". Ningun bloque cambiado.");return true;
            }
        }
        var target=BukkitAdapter.adapt(dir.marker.createBlockData());
        var edit=session.createEditSession(player);
        try(edit){for(var v:corners)edit.setBlock(v,target);}
        catch(Exception ex){getLogger().warning("Marcado interrumpido: "+ex.getMessage());}
        finally{session.remember(edit);}
        final Material expected=dir.marker;
        long ok=corners.stream().filter(v->block(w,v).getType()==expected).count();
        if(ok!=4){p.sendMessage("Solo "+ok+"/4 marcadores aplicados. Puedes usar //undo para revertir la edicion.");return true;}
        p.sendMessage("Carril marcado: "+dir.name()+" / "+dir.label+". El asfalto no ha cambiado. Para deshacer: //undo.");
        return true;
    }
}

