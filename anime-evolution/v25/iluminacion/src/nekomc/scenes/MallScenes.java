package nekomc.scenes;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.data.type.Light;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.persistence.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

/** Controls ONLY explicitly adopted NekoMC LIGHT sources; no RGB world lighting claim. */
public final class MallScenes extends JavaPlugin {
    private static final NamespacedKey ID=new NamespacedKey("nekomccatalog","furniture_id"),
        ROOT=new NamespacedKey("nekomccatalog","root"), ANCHOR=new NamespacedKey("nekomccatalog","anchor"),
        LIGHT_KEY=new NamespacedKey("nekomccatalog","light"), CELLS=new NamespacedKey("nekomccatalog","cells");
    private NamespacedKey lastKey;
    private record Binding(UUID world,UUID entity,SceneProfile.Zone zone,String model,Plan.Point anchor,Plan.Point cell,String prior,int base){}
    private final Map<UUID,Binding> bindings=new LinkedHashMap<>();
    private SceneProfile.Mode mode=SceneProfile.Mode.AUTO;
    private boolean cinema=false;
    private BukkitTask task;
    private int cursor;
    private Path data;
    private static final int CAP=512,BATCH=16,INTERVAL=10;
    @Override public void onEnable(){
        lastKey=new NamespacedKey(this,"expected_level");
        data=getDataFolder().toPath();
        try{Files.createDirectories(data);Files.createDirectories(data.resolve("plans"));load();}
        catch(Exception ex){getLogger().severe("Archivo de escenas invalido: "+ex.getMessage());getServer().getPluginManager().disablePlugin(this);return;}
        getCommand("nekoluz").setExecutor(this);
        task=getServer().getScheduler().runTaskTimer(this,this::pulse,INTERVAL,INTERVAL);
    }
    @Override public void onDisable(){if(task!=null)task.cancel();task=null;}
    private String pdc(Entity d,NamespacedKey k){return d.getPersistentDataContainer().get(k,PersistentDataType.STRING);}
    private Plan.Point parseCell(String s){String[] a=s.split(",",-1);if(a.length!=3)throw new IllegalArgumentException("cell");return Plan.point(a[0],a[1],a[2]);}
    private boolean matches(ItemDisplay d,Binding b){
        return d.isValid() && d.getUniqueId().equals(b.entity) && d.getWorld().getUID().equals(b.world)
          && b.model.equals(pdc(d,ID)) && b.entity.toString().equals(pdc(d,ROOT)) && b.anchor.str().equals(pdc(d,ANCHOR))
          && (b.cell.str()+","+b.prior).equals(pdc(d,LIGHT_KEY))
          && Arrays.asList(Objects.toString(pdc(d,CELLS),"").split(";")).contains(b.cell.str());
    }
    private Block safeBlock(World w,Plan.Point c){
        if(!w.isChunkLoaded(c.x()>>4,c.z()>>4)||c.y()<w.getMinHeight()||c.y()>=w.getMaxHeight())return null;
        return w.getBlockAt(c.x(),c.y(),c.z());
    }
    private ItemDisplay known(Binding b){
        World w=Bukkit.getWorld(b.world);
        if(w==null||!w.isChunkLoaded(b.anchor.x()>>4,b.anchor.z()>>4))return null;
        Entity e=w.getEntity(b.entity);return e instanceof ItemDisplay d&&matches(d,b)?d:null;
    }
    private void pulse(){
        if(bindings.isEmpty())return;
        List<Binding> list=new ArrayList<>(bindings.values());int checked=0;
        // Visit at most BATCH lamps per pulse. No entity scans, no loaded chunk requests.
        while(checked++<Math.min(BATCH,list.size())){
            Binding b=list.get(Math.floorMod(cursor++,list.size()));ItemDisplay d=known(b);
            if(d==null)continue;Block block=safeBlock(d.getWorld(),b.cell);if(block==null)continue;
            if(!(block.getBlockData() instanceof Light l)||l.isWaterlogged())continue;
            Integer expected=d.getPersistentDataContainer().get(lastKey,PersistentDataType.INTEGER);
            if(expected==null||expected<1||expected>b.base||l.getLevel()!=expected)continue; // external mutation: skip, never overwrite.
            int desired=SceneProfile.desired(b.zone,mode,cinema,d.getWorld().getTime(),b.base);
            int next=SceneProfile.next(expected,desired);if(next==expected)continue;
            l.setLevel(next);block.setBlockData(l,false);
            d.getPersistentDataContainer().set(lastKey,PersistentDataType.INTEGER,next);
        }
    }
    private Binding resolve(World w,Plan.Row row){
        Plan.Point a=row.anchor();
        if(!w.isChunkLoaded(a.x()>>4,a.z()>>4))throw new IllegalArgumentException("chunk no cargado "+a.str());
        Chunk chunk=w.getChunkAt(a.x()>>4,a.z()>>4);
        if(!chunk.isEntitiesLoaded())throw new IllegalArgumentException("entidades sin cargar "+a.str());
        ItemDisplay found=null;
        for(Entity e:chunk.getEntities()){
            if(e instanceof ItemDisplay d&&row.model().equals(pdc(d,ID))&&a.str().equals(pdc(d,ANCHOR))){
                if(found!=null)throw new IllegalArgumentException("duplicado "+a.str());found=d;
            }
        }
        if(found==null)throw new IllegalArgumentException("falta luminaria "+row.model()+" "+a.str());
        String value=pdc(found,LIGHT_KEY);
        if(value==null)throw new IllegalArgumentException("sin LIGHT "+a.str());
        String[] parts=value.split(",",-1);if(parts.length!=4)throw new IllegalArgumentException("LIGHT invalido "+a.str());
        Plan.Point cell=Plan.point(parts[0],parts[1],parts[2]);String prior=parts[3];
        if(!Set.of("AIR","CAVE_AIR","VOID_AIR").contains(prior))throw new IllegalArgumentException("luz no terrestre "+a.str());
        int base=SceneProfile.models().get(row.model());
        Binding b=new Binding(w.getUID(),found.getUniqueId(),row.zone(),row.model(),a,cell,prior,base);
        if(!matches(found,b))throw new IllegalArgumentException("PDC inconsistente "+a.str());
        Block block=safeBlock(w,cell);if(block==null||!(block.getBlockData() instanceof Light l)||l.isWaterlogged())throw new IllegalArgumentException("LIGHT ausente "+cell.str());
        Binding old=bindings.get(b.entity);
        Integer expected=found.getPersistentDataContainer().get(lastKey,PersistentDataType.INTEGER);
        if(old==null){if(l.getLevel()!=base||expected!=null)throw new IllegalArgumentException("nivel inicial inesperado "+cell.str());}
        else {if(!old.equals(b))throw new IllegalArgumentException("ya registrada con otra configuracion "+a.str());if(expected==null){if(l.getLevel()!=base)throw new IllegalArgumentException("estado no recuperable");}else if(expected<1||expected>base||l.getLevel()!=expected)throw new IllegalArgumentException("nivel cambiado externamente "+cell.str());}
        return b;
    }
    private String key(Binding b){return b.world+","+b.cell.str();}
    private List<Binding> validatePlan(Player p,String name)throws Exception{
        if(!name.matches("[A-Za-z0-9_-]{1,48}"))throw new IllegalArgumentException("nombre plan invalido");
        Path path=data.resolve("plans").resolve(name+".tsv");
        if(Files.isSymbolicLink(path)||!path.normalize().startsWith(data.resolve("plans").normalize()))throw new IOException("plan invalido");
        List<Binding> out=new ArrayList<>();Map<String,UUID> cells=new HashMap<>();
        bindings.values().forEach(b->cells.put(key(b),b.entity));
        for(Plan.Row r:Plan.parse(path)){
            Binding b=resolve(p.getWorld(),r);UUID old=cells.putIfAbsent(key(b),b.entity);
            if(old!=null&&!old.equals(b.entity))throw new IllegalArgumentException("LIGHT compartida "+b.cell.str());out.add(b);
        }
        Set<UUID> all=new HashSet<>(bindings.keySet());out.forEach(b->all.add(b.entity));if(all.size()>CAP)throw new IllegalArgumentException("maximo "+CAP);
        return out;
    }
    private void load()throws IOException {
        Path p=data.resolve("bindings.tsv");
        if(!Files.exists(p))return;if(Files.size(p)>200000)throw new IOException("archivo demasiado grande");
        Map<String,UUID> cells=new HashMap<>();
        for(String l:Files.readAllLines(p,StandardCharsets.UTF_8)){
            if(l.isBlank()||l.startsWith("#"))continue;String[] a=l.split("\\t",-1);
            if(a.length!=12||bindings.size()>=CAP)throw new IOException("fila");
            UUID w=UUID.fromString(a[0]),id=UUID.fromString(a[1]);var z=SceneProfile.zone(a[2]);
            String model=a[3];if(!SceneProfile.validFixture(z,model))throw new IOException("ID");
            Plan.Point anchor=Plan.point(a[4],a[5],a[6]),cell=Plan.point(a[7],a[8],a[9]);
            int base=Integer.parseInt(a[11]);if(base!=SceneProfile.models().get(model)||!Set.of("AIR","CAVE_AIR","VOID_AIR").contains(a[10]))throw new IOException("base");
            Binding b=new Binding(w,id,z,model,anchor,cell,a[10],base);
            if(bindings.putIfAbsent(id,b)!=null||cells.putIfAbsent(key(b),id)!=null)throw new IOException("duplicado");
        }
        Path s=data.resolve("modo.txt");if(Files.isRegularFile(s)){String[] a=Files.readString(s).strip().split(" ");if(a.length!=2||!Set.of("true","false").contains(a[1]))throw new IOException("modo");mode=SceneProfile.Mode.valueOf(a[0]);cinema=Boolean.parseBoolean(a[1]);}
    }
    private void atomic(Path p,String value)throws IOException{
        Path tmp=Files.createTempFile(data,"scene-",".tmp");
        try{Files.writeString(tmp,value,StandardCharsets.UTF_8);Files.move(tmp,p,StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);}
        finally{Files.deleteIfExists(tmp);}
    }
    private void saveBindings(Collection<Binding> items)throws IOException{
        StringBuilder s=new StringBuilder("# IDs y LIGHT de luminarias verificadas; no contiene coordenadas externas.\n");
        for(Binding b:items)s.append(b.world).append('\t').append(b.entity).append('\t').append(b.zone).append('\t').append(b.model)
         .append('\t').append(b.anchor.x()).append('\t').append(b.anchor.y()).append('\t').append(b.anchor.z())
         .append('\t').append(b.cell.x()).append('\t').append(b.cell.y()).append('\t').append(b.cell.z())
         .append('\t').append(b.prior).append('\t').append(b.base).append('\n');
        atomic(data.resolve("bindings.tsv"),s.toString());
    }
    private void saveMode(SceneProfile.Mode m,boolean c)throws IOException{atomic(data.resolve("modo.txt"),m+" "+c+"\n");mode=m;cinema=c;}
    @Override public boolean onCommand(CommandSender sender,Command cmd,String lab,String[] args){
        if(!sender.hasPermission("nekomc.scenes.admin")){sender.sendMessage("Sin permiso.");return true;}
        try{
            String a=args.length==0?"estado":args[0].toLowerCase(Locale.ROOT);
            switch(a){
                case "estado" -> {
                    int live=0,altered=0,waiting=0,atTarget=0;
                    for(Binding b:bindings.values()){
                        ItemDisplay d=known(b);if(d==null){waiting++;continue;}Block bl=safeBlock(d.getWorld(),b.cell);
                        Integer expected=d.getPersistentDataContainer().get(lastKey,PersistentDataType.INTEGER);
                        if(bl==null||!(bl.getBlockData() instanceof Light l)||l.isWaterlogged()||expected==null||l.getLevel()!=expected){altered++;continue;}
                        live++;if(expected==SceneProfile.desired(b.zone,mode,cinema,d.getWorld().getTime(),b.base))atTarget++;
                    }
                    sender.sendMessage("Escenas "+mode+" | cine="+cinema+" | "+bindings.size()+" registradas | "+live+" cargadas | "+atTarget+" objetivo | "+waiting+" sin cargar | "+altered+" alteradas (omitidas)");
                }
                case "revisar","aplicar","liberar" -> {
                    if(!(sender instanceof Player p)||args.length!=2)throw new IllegalArgumentException("En juego: /nekoluz "+a+" nombre");
                    List<Binding> plan=validatePlan(p,args[1]);if(a.equals("revisar")){sender.sendMessage("PASS "+plan.size()+" luminarias verificadas; no cambios.");break;}
                    if(a.equals("liberar")){
                        if(mode!=SceneProfile.Mode.BASE)throw new IllegalArgumentException("primero /nekoluz modo base");
                        Map<UUID,Binding> staged=new LinkedHashMap<>(bindings);
                        for(Binding b:plan){
                            if(!bindings.containsKey(b.entity))throw new IllegalArgumentException("no registrada "+b.anchor.str());
                            ItemDisplay d=known(b);Block bl=d==null?null:safeBlock(d.getWorld(),b.cell);
                            if(bl==null||!(bl.getBlockData() instanceof Light l)||l.getLevel()!=b.base)
                                throw new IllegalArgumentException("espera nivel base "+b.anchor.str());
                            staged.remove(b.entity);
                        }
                        saveBindings(staged.values());bindings.clear();bindings.putAll(staged);
                        for(Binding b:plan){ItemDisplay d=known(b);if(d!=null)d.getPersistentDataContainer().remove(lastKey);}
                        sender.sendMessage("Liberadas "+plan.size()+" luminarias al nivel base.");break;
                    }
                    Map<UUID,Binding> staged=new LinkedHashMap<>(bindings);plan.forEach(b->staged.put(b.entity,b));saveBindings(staged.values());
                    bindings.clear();bindings.putAll(staged);
                    for(Binding b:plan){ItemDisplay d=known(b);if(d!=null&&!d.getPersistentDataContainer().has(lastKey,PersistentDataType.INTEGER))d.getPersistentDataContainer().set(lastKey,PersistentDataType.INTEGER,b.base);}
                    sender.sendMessage("Registradas "+plan.size()+" luminarias. Transicion gradual activa.");
                }
                case "depurar" -> {
                    Map<UUID,Binding> staged=new LinkedHashMap<>(bindings);
                    for(Binding b:bindings.values()){
                        World w=Bukkit.getWorld(b.world);
                        if(w==null||!w.isChunkLoaded(b.anchor.x()>>4,b.anchor.z()>>4))continue;
                        Chunk ch=w.getChunkAt(b.anchor.x()>>4,b.anchor.z()>>4);
                        if(ch.isEntitiesLoaded()&&w.getEntity(b.entity)==null)staged.remove(b.entity);
                    }
                    int removed=bindings.size()-staged.size();if(removed>0){saveBindings(staged.values());bindings.clear();bindings.putAll(staged);}
                    sender.sendMessage("Registros obsoletos eliminados: "+removed+". No se modifica ningun bloque.");
                }
                case "modo" -> {if(args.length!=2)throw new IllegalArgumentException("modo auto|dia|noche|base");saveMode(SceneProfile.Mode.valueOf(args[1].toUpperCase(Locale.ROOT)),cinema);sender.sendMessage("Modo "+mode+"; gradual.");}
                case "cine" -> {if(args.length!=2||!Set.of("on","off").contains(args[1]))throw new IllegalArgumentException("cine on|off");saveMode(mode,args[1].equals("on"));sender.sendMessage("Cine "+(cinema?"proyeccion":"recepcion")+"; gradual.");}
                default -> sender.sendMessage("/nekoluz revisar|aplicar|liberar nombre | /nekoluz depurar | /nekoluz modo auto|dia|noche|base | /nekoluz cine on|off | /nekoluz estado");
            }
        }catch(Exception ex){sender.sendMessage("Sin cambios: "+ex.getMessage());}
        return true;
    }
}

