package nekomc.furniture;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import net.kyori.adventure.text.Component;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.BlockFace;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.*;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.entity.PlayerLeashEntityEvent;
import org.bukkit.event.vehicle.VehicleEnterEvent;
import org.bukkit.event.entity.EntityExplodeEvent;
import org.bukkit.event.world.EntitiesLoadEvent;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

public final class Furniture extends JavaPlugin implements Listener {
    private static final String PERM="nekomc.catalog";
    private static final int PAGE=36;
    private final Map<String,Spec> specs=new LinkedHashMap<>();
    private final Map<Material,String> legacy=new HashMap<>();
    private CollisionEngine collisions;
    private SlidingDoor doors;
    private BathroomDetector bathrooms;
    private SecurityAccess security;
    private HatchEngine hatches;
    private SteelSlabs slabs;
    private CoupeEngine coupes;
    private Arsenal arsenal;
    private CustomMaterials materials;
    private AirMarineEngine airMarine;
    private AmbientLighting ambientLighting;
    private final Map<UUID,Long> proxyClicks=new HashMap<>();
    private NamespacedKey idKey, rootKey, cellsKey, lightKey, surfaceKey, anchorKey, orientationKey;
    private static final String VAULT="boveda_moderna";
    private static final int VAULT_COST=4;
    private record Spec(String id,String name,String category,String mode,double minX,double minY,double minZ,double maxX,double maxY,double maxZ,int light,int surface) {}
    private record Cell(int x,int y,int z) {}
    private record Legacy(ItemStack item,String label) {}
    @Override public void onDisable(){if(materials!=null)materials.disable();if(airMarine!=null)airMarine.disable();if(ambientLighting!=null)ambientLighting.disable();if(arsenal!=null)arsenal.disable();if(coupes!=null)coupes.disable();if(doors!=null)doors.disable();if(bathrooms!=null)bathrooms.disable();}
    @Override public void onEnable() {
        idKey=new NamespacedKey(this,"furniture_id"); rootKey=new NamespacedKey(this,"root");
        cellsKey=new NamespacedKey(this,"cells"); lightKey=new NamespacedKey(this,"light");
        surfaceKey=new NamespacedKey(this,"surface"); anchorKey=new NamespacedKey(this,"anchor");
        orientationKey=new NamespacedKey(this,"orientation_v2");
        try (InputStream in=getResource("catalog.tsv")) {
            if(in==null) throw new IOException("catalog.tsv missing");
            String raw=new String(in.readAllBytes(),StandardCharsets.UTF_8);
            for(String line:raw.split("\\R")) {
                if(line.isBlank()) continue; String[] f=line.split("\\t",-1);
                if(f.length!=12) throw new IOException("Bad catalog line: "+line);
                Spec s=new Spec(f[0],f[1],f[2],f[3],Double.parseDouble(f[4]),Double.parseDouble(f[5]),Double.parseDouble(f[6]),Double.parseDouble(f[7]),Double.parseDouble(f[8]),Double.parseDouble(f[9]),Integer.parseInt(f[10]),Integer.parseInt(f[11]));
                specs.put(s.id(),s);
            }
        } catch(Exception e) {getLogger().severe("No se pudo leer catalogo: "+e);getServer().getPluginManager().disablePlugin(this);return;}
        try{
            collisions=new CollisionEngine(this,rootKey);
            doors=new SlidingDoor(this,idKey,rootKey,cellsKey,anchorKey,orientationKey);
            security=new SecurityAccess(this,idKey,doors);doors.security(security);
            hatches=new HatchEngine(this,idKey,rootKey,cellsKey,anchorKey,orientationKey);
            bathrooms=new BathroomDetector(this,idKey,rootKey,cellsKey,anchorKey,orientationKey);
            materials=new CustomMaterials(this);
            ambientLighting=new AmbientLighting(this,idKey);
            try(InputStream in=getResource("legacy.tsv")){
                if(in==null)throw new IOException("legacy.tsv missing");
                for(String line:new String(in.readAllBytes(),StandardCharsets.UTF_8).split("\\R")){
                    if(line.isBlank())continue;
                    String[] f=line.split("\\t",-1);
                    if(f.length!=3)throw new IOException("Invalid legacy mapping");
                    Material m=Material.matchMaterial(f[0]);if(m!=null&&specs.containsKey(f[1]))legacy.put(m,f[1]);
                }
            }
        }catch(Exception e){getLogger().severe("Engine load failed: "+e);getServer().getPluginManager().disablePlugin(this);return;}
        getServer().getPluginManager().registerEvents(this,this);
        slabs=new SteelSlabs(this);
        slabs.enable();
        coupes=new CoupeEngine(this);coupes.enable();
        airMarine=new AirMarineEngine(this);airMarine.enable();
        arsenal=new Arsenal(this);arsenal.enable();
        getLogger().info("NekoMC Urban: "+Tab.values().length+" pestanas, "+slabs.items().size()+" losas nativas en Industrial.");
        for(World world:Bukkit.getWorlds())for(HappyGhast g:world.getEntitiesByClass(HappyGhast.class))collisions.cleanupLoaded(g);
        for(World world:Bukkit.getWorlds())
            for(ItemDisplay display:world.getEntitiesByClass(ItemDisplay.class)){fixOrientation(display);collisions.cleanupLoaded(display);hatches.registerLoaded(display);doors.registerLoaded(display);bathrooms.registerLoaded(display);registerLighthouse(display);}
        doors.enable();bathrooms.enable();
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(lighthouses.isEmpty())return;
            lighthousePhase=(lighthousePhase+1)%12;
            lighthouses.values().removeIf(d->!d.isValid());
            for(ItemDisplay d:lighthouses.values())lighthousePose(d);
        },10L,10L);
        getLogger().info("NekoMC Furniture: "+specs.size()+" modelos nuevos disponibles.");
    }
    private ItemStack named(Material material,String name) {
        ItemStack st=new ItemStack(material); ItemMeta m=st.getItemMeta();
        if(m!=null){m.displayName(Component.text(name));st.setItemMeta(m);}return st;
    }
    private boolean signal(String id){return id!=null&&id.startsWith("vial_semaforo_");}
    private NamespacedKey signalKey(){return new NamespacedKey(this,"traffic_signal_phase");}
    private void signalClick(ItemDisplay d){
        String id=d.getPersistentDataContainer().get(idKey,PersistentDataType.STRING);
        Spec spec=specs.get(id);if(!signal(id)||spec==null)return;
        int phases=id.endsWith("_peaton")?2:3;
        int phase=(d.getPersistentDataContainer().getOrDefault(signalKey(),PersistentDataType.INTEGER,0)+1)%phases;
        ItemStack st=item(spec);
        if(phase>0){ItemMeta meta=st.getItemMeta();
            meta.setItemModel(NamespacedKey.fromString("nekomc:furniture/"+id+"_fase"+phase));
            st.setItemMeta(meta);}
        d.setItemStack(st);
        d.getPersistentDataContainer().set(signalKey(),PersistentDataType.INTEGER,phase);
    }
    private static final String LIGHTHOUSE="puerto_faro_esfera";
    private final Map<UUID,ItemDisplay> lighthouses=new HashMap<>();
    private int lighthousePhase=0;
    private void lighthousePose(ItemDisplay d){
        d.setInterpolationDelay(0);
        d.setTransformation(new Transformation(new Vector3f(1.5f,1.5f,1.5f),
                new Quaternionf().rotationY((float)(lighthousePhase*Math.PI/6.0)),new Vector3f(2,2,2),new Quaternionf()));
    }
    private void registerLighthouse(ItemDisplay d){
        if(!LIGHTHOUSE.equals(d.getPersistentDataContainer().get(idKey,PersistentDataType.STRING)))return;
        d.setBrightness(new Display.Brightness(15,15));
        d.setDisplayWidth(6f);
        d.setDisplayHeight(6f);
        d.setViewRange(2.75f);
        d.setInterpolationDuration(0);
        lighthousePose(d);
        d.setInterpolationDuration(10);
        lighthouses.put(d.getUniqueId(),d);
    }
    @EventHandler public void lighthouseUnloaded(org.bukkit.event.world.EntitiesUnloadEvent e){
        for(Entity ent:e.getEntities()){if(ent instanceof ItemDisplay d)lighthouses.remove(d.getUniqueId());bathrooms.unregister(ent);}
    }
    private static final String RETRACTABLE="urban_bolardo_retractil";
    private final Set<UUID> movingBollards=new HashSet<>();
    private NamespacedKey loweredKey(){return new NamespacedKey(this,"bollard_lowered");}
    private boolean retractable(ItemDisplay d){return RETRACTABLE.equals(d.getPersistentDataContainer().get(idKey,PersistentDataType.STRING));}
    private boolean bollardDown(ItemDisplay d){return d.getPersistentDataContainer().getOrDefault(loweredKey(),PersistentDataType.BYTE,(byte)0)!=0;}
    private void bollardFrame(ItemDisplay d,int frame){
        Spec spec=specs.get(RETRACTABLE);
        if(spec==null)return;
        ItemStack st=item(spec);
        if(frame>0){
            ItemMeta meta=st.getItemMeta();
            meta.setItemModel(NamespacedKey.fromString("nekomc:furniture/"+RETRACTABLE+"_"+frame));
            st.setItemMeta(meta);
        }
        d.setItemStack(st);
    }
    private void toggleBollard(Player p,Interaction hit,ItemDisplay d){
        UUID id=d.getUniqueId();
        if(!movingBollards.add(id))return;
        boolean down=!bollardDown(d);
        d.getPersistentDataContainer().set(loweredKey(),PersistentDataType.BYTE,(byte)(down?1:0));
        hit.setInteractionHeight(.88f);
        p.getWorld().playSound(d.getLocation(),"minecraft:block.iron_trapdoor."+(down?"open":"close"),.34f,.78f);
        new BukkitRunnable(){
            int step;
            @Override public void run(){
                if(!d.isValid()||!hit.isValid()){movingBollards.remove(id);cancel();return;}
                ++step;
                int frame=down?step:4-step;
                bollardFrame(d,frame);
                if(step>=4){hit.setInteractionHeight(down?.19f:.88f);movingBollards.remove(id);cancel();}
            }
        }.runTaskTimer(this,0L,2L);
    }
    private ItemStack item(Spec s) {
        ItemStack st=new ItemStack(HatchEngine.isId(s.id())?HatchEngine.CARRIER:Material.PAPER); ItemMeta m=st.getItemMeta();
        m.displayName(Component.text(s.name()));
        m.setItemModel(NamespacedKey.fromString("nekomc:furniture/"+s.id()));
        if(HatchEngine.isId(s.id())){
            m.lore(List.of(Component.text("Trampilla nativa | 1 x 1"),Component.text("Clic derecho: abrir / cerrar"),Component.text("Compatible con redstone y agua")));
        }else if("urban_vending_2x2".equals(s.id())){
            m.lore(List.of(Component.text("2 de ancho x 2 de alto | 1 de fondo"),Component.text("Coloca desde un extremo"),Component.text("Agachado + clic derecho: retirar")));
        }else if("urban_vending_3x2".equals(s.id())){
            m.lore(List.of(Component.text("3 de ancho x 2 de alto | 1 de fondo"),Component.text("Coloca desde el bloque central"),Component.text("Agachado + clic derecho: retirar")));
        }else if(BathroomDetector.accepts(s.id())){
            m.lore(s.id().equals(BathroomDetector.ARCH)?List.of(Component.text("3 x 3 | paso de 1 x 2"),Component.text("Avisa al detectar objetos metalicos")):List.of(Component.text("1 x 2"),Component.text("Clic derecho: abrir / cerrar")));
        }else if(SecurityAccess.DOOR.equals(s.id())){
            m.lore(List.of(Component.text("5 x 4 | recorrido lateral de 5"),Component.text("Vincula entrada y salida"),Component.text("Propietario: retirar agachado")));
        }else if(SecurityAccess.EXIT.equals(s.id())){
            m.lore(List.of(Component.text("Coloca en pared interior"),Component.text("Vincula despues del panel de entrada"),Component.text("Clic derecho: salir")));
        }else if(SecurityAccess.PANEL.equals(s.id())){
            m.lore(List.of(Component.text("Coloca en pared exterior"),Component.text("Vincula desde el ordenador"),Component.text("Clic derecho: solicitar acceso")));
        }else if(SecurityAccess.COMPUTER.equals(s.id())){
            m.lore(List.of(Component.text("Registro privado de empleados"),Component.text("Clic derecho: gestionar y vincular"),Component.text("Solo propietario")));
        }else if(s.id().equals(SlidingDoor.ID)){
            m.lore(List.of(Component.text("5 x 4 bloques | recorrido izquierdo de 5"),Component.text("Coloca desde el extremo derecho"),Component.text("Automatico por proximidad"),Component.text("Agachado + clic derecho: retirar")));
        }else if(s.id().equals(VAULT)){
            m.lore(List.of(Component.text("Almacenamiento: 54 espacios"),Component.text("Requiere 4 unidades en la mano"),Component.text("Clic derecho: colocar / abrir"),Component.text("Agachado + clic derecho: retirar vacia")));
        }else if(AirMarineEngine.vehicleId(s.id()))m.lore(List.of(Component.text(AirMarineEngine.lore(s.id())),Component.text("Clic derecho: subir | Mayús: bajar en zona segura")));
        else if(CoupeEngine.vehicleId(s.id()))m.lore(List.of(Component.text(VehicleProfiles.lore(s.id())),Component.text("Clic derecho: subir | Mayús: salir"),Component.text(VehicleProfiles.profile(s.id()).canReverse()?"WASD: conducir | Espacio: freno de mano":"W: avanzar | S: freno | A/D: giro | Espacio: freno")));
        else if(signal(s.id()))m.lore(List.of(Component.text("Ciudad · señal luminosa"),Component.text("Clic derecho: cambiar de fase"),Component.text("Agachado + clic derecho: retirar")));
        else if(LIGHTHOUSE.equals(s.id()))m.lore(List.of(Component.text("Ambientación · esfera luminosa 4 × 4 × 4"),Component.text("Giro continuo · una vuelta cada 6 segundos"),Component.text("Clic derecho: colocar desde una esquina"),Component.text("Agachado + clic derecho: retirar")));
        else if(RETRACTABLE.equals(s.id()))m.lore(List.of(Component.text("Ciudad · acceso retráctil"),Component.text("Clic derecho: bajar / subir"),Component.text("Agachado + clic derecho: retirar")));
        else if(Collection.UTILERIA.has(s))m.lore(List.of(Component.text("Atrezzo RP · sin disparos ni daño especial"),Component.text("Clic derecho: exponer"),Component.text("Agachado + clic derecho: retirar")));
        else {
            List<Component> details=new ArrayList<>();
            for(Collection collection:Collection.values())if(collection.has(s))details.add(Component.text(collection.label));
            details.addAll(List.of(Component.text(s.category()),Component.text("Clic derecho: colocar"),Component.text("Agachado + clic derecho: retirar")));
            m.lore(details);
        }
        m.getPersistentDataContainer().set(idKey,PersistentDataType.STRING,s.id());st.setItemMeta(m);return st;
    }
    private Spec spec(ItemStack st) {
        if(st==null||!st.hasItemMeta()||(st.getType()!=Material.PAPER&&st.getType()!=HatchEngine.CARRIER))return null;
        String id=st.getItemMeta().getPersistentDataContainer().get(idKey,PersistentDataType.STRING);
        return id==null||(st.getType()==HatchEngine.CARRIER&&!HatchEngine.isId(id))?null:specs.get(id);
    }

    // Only exact old generated labels on our own tagged items are replaced.
    private static final Map<String,String> OLD_LABELS=Map.ofEntries(
        Map.entry("Escritorio Executive · roble","Escritorio ejecutivo - roble"),
        Map.entry("Escritorio Old Spice · nogal y latón","Escritorio clasico - nogal y laton"),
        Map.entry("Escritorio Power Broker · hielo","Escritorio moderno - tono hielo"),
        Map.entry("Terminal CEO","Terminal de oficina"),
        Map.entry("Recepción Executive · chapa de roble","Mostrador de recepcion - roble"),
        Map.entry("Armario de utilería CEO","Armario de oficina"),
        Map.entry("Escritorio modular · oficina tech","Escritorio modular"),
        Map.entry("Rack de servidores · oficina tech","Rack de servidores"),
        Map.entry("Taquillas blancas · oficina tech","Taquillas blancas"),
        Map.entry("Sofá De Santa · lino","Sofa de lino"),
        Map.entry("Nevera de acero · De Santa","Nevera de acero"),
        Map.entry("Cama doble · De Santa","Cama doble"),
        Map.entry("Mostrador Diamond · mármol y oro","Mostrador de lujo - marmol y oro"),
        Map.entry("Bar Diamond · módulo ochavado","Bar octogonal"),
        Map.entry("Neón Car Meet · doble rayo","Neon de taller - doble rayo"),
        Map.entry("Topiario Diamond · ónix y oro","Topiario de boj - onix y oro"),
        Map.entry("Oficinas CEO","Oficinas"),
        Map.entry("Oficina tech","Tecnologia"),
        Map.entry("Residencia De Santa","Viviendas"),
        Map.entry("Diamond","Lujo"),
        Map.entry("Los Santos Tuners","Taller"),
        Map.entry("Utilería voxel","Atrezzo")
    );
    private void correctLegacyNames(Inventory inv){
        for(int i=0;i<inv.getSize();i++){
            ItemStack st=inv.getItem(i);
            if(spec(st)==null)continue;
            ItemMeta meta=st.getItemMeta();
            boolean changed=false;
            for(var alias:OLD_LABELS.entrySet()){
                if(Objects.equals(meta.displayName(),Component.text(alias.getKey()))){
                    meta.displayName(Component.text(alias.getValue()));changed=true;break;
                }
            }
            List<Component> lore=meta.lore();
            if(lore!=null){
                List<Component> next=new ArrayList<>(lore);
                for(int k=0;k<next.size();k++){
                    for(var alias:OLD_LABELS.entrySet())if(next.get(k).equals(Component.text(alias.getKey()))){
                        next.set(k,Component.text(alias.getValue()));changed=true;break;
                    }
                }
                if(!next.equals(lore))meta.lore(next);
            }
            if(changed){st.setItemMeta(meta);inv.setItem(i,st);}
        }
    }
    @EventHandler public void renameOnJoin(PlayerJoinEvent e){correctLegacyNames(e.getPlayer().getInventory());}
    @EventHandler(ignoreCancelled=true) public void renameOnOpen(InventoryOpenEvent e){
        Inventory top=e.getView().getTopInventory();
        if(top.getHolder() instanceof CatalogMenu||top.getHolder() instanceof HubMenu||top.getHolder() instanceof Menu||top.getHolder() instanceof PlantMenu)return;
        correctLegacyNames(top);
    }

    private enum PlantGroup {
        TODO("Todas",Material.COMPASS), PALMERAS("Palmeras",Material.JUNGLE_SAPLING),
        HOTEL("Hotel y casino",Material.GOLD_INGOT), JARDIN("Jardín sin maceta",Material.FERN),
        FLORES("Flores",Material.PEONY), MACETAS("Macetas y jardineras",Material.FLOWER_POT);
        final String label; final Material icon;
        PlantGroup(String label,Material icon){this.label=label;this.icon=icon;}
    }
    private static final Map<String,PlantGroup> PLANTS=Map.ofEntries(
        Map.entry("vege_palma_datilera",PlantGroup.PALMERAS),
        Map.entry("vege_arbol_sombra",PlantGroup.JARDIN),
        Map.entry("vege_arce_dorado",PlantGroup.JARDIN),
        Map.entry("vege_eucalipto",PlantGroup.JARDIN),
        Map.entry("vege_acacia",PlantGroup.JARDIN),
        Map.entry("vege_pino",PlantGroup.JARDIN),
        Map.entry("vege_arbol_seco",PlantGroup.JARDIN),
        Map.entry("vege_arbusto_parque",PlantGroup.JARDIN),
        Map.entry("vege_chaparral",PlantGroup.JARDIN),
        Map.entry("vege_matorral_seco",PlantGroup.JARDIN),
        Map.entry("vege_yuca",PlantGroup.JARDIN),
        Map.entry("vege_agave",PlantGroup.JARDIN),
        Map.entry("vege_cactus_saguaro",PlantGroup.JARDIN),
        Map.entry("vege_juncos",PlantGroup.JARDIN),
        Map.entry("vege_pasto_seco",PlantGroup.JARDIN),
        Map.entry("vege_hiedra_muro",PlantGroup.JARDIN),
        Map.entry("vege_macizo_estacional",PlantGroup.FLORES),
        Map.entry("vege_hojas_caidas",PlantGroup.JARDIN),
        Map.entry("jardinera_cactus",PlantGroup.MACETAS),
        Map.entry("jardinera_suculenta",PlantGroup.MACETAS),
        Map.entry("jardinera_arbusto",PlantGroup.MACETAS),
        Map.entry("indoor_maceta_tela",PlantGroup.MACETAS),
        Map.entry("indoor_maceta_cuadrada",PlantGroup.MACETAS),
        Map.entry("jarron_1",PlantGroup.MACETAS),
        Map.entry("jarron_2",PlantGroup.MACETAS),
        Map.entry("jarron_3",PlantGroup.MACETAS),
        Map.entry("metro_villa_plant",PlantGroup.HOTEL),
        Map.entry("indoor_verde",PlantGroup.HOTEL),
        Map.entry("indoor_cubo",PlantGroup.HOTEL),
        Map.entry("indoor_bandeja",PlantGroup.HOTEL),
        Map.entry("indoor_joven",PlantGroup.HOTEL),
        Map.entry("indoor_rack_exposicion",PlantGroup.HOTEL),
        Map.entry("indoor_cogollos",PlantGroup.HOTEL),
        Map.entry("indoor_purpura",PlantGroup.HOTEL),
        Map.entry("ind_royal_azalea",PlantGroup.FLORES),
        Map.entry("ind_lavanda",PlantGroup.FLORES),
        Map.entry("ind_tulipanes",PlantGroup.FLORES),
        Map.entry("ind_orquideas",PlantGroup.FLORES),
        Map.entry("bot_palma_real",PlantGroup.PALMERAS),
        Map.entry("bot_palma_canaria",PlantGroup.PALMERAS),
        Map.entry("bot_palma_coco",PlantGroup.PALMERAS),
        Map.entry("bot_palma_washingtonia",PlantGroup.PALMERAS),
        Map.entry("bot_palma_abanico",PlantGroup.PALMERAS),
        Map.entry("bot_palma_kentia",PlantGroup.PALMERAS),
        Map.entry("bot_palma_areca",PlantGroup.PALMERAS),
        Map.entry("bot_platano_huerto",PlantGroup.JARDIN),
        Map.entry("bot_platano_tropical",PlantGroup.JARDIN),
        Map.entry("bot_platano_rojo",PlantGroup.HOTEL),
        Map.entry("bot_olivo_patio",PlantGroup.JARDIN),
        Map.entry("bot_helecho_jardin",PlantGroup.JARDIN),
        Map.entry("bot_monstera_jardin",PlantGroup.JARDIN),
        Map.entry("bot_boj_seto",PlantGroup.JARDIN),
        Map.entry("bot_seto_muro",PlantGroup.JARDIN),
        Map.entry("bot_boj_diamond",PlantGroup.HOTEL),
        Map.entry("bot_olivo_travertino",PlantGroup.HOTEL),
        Map.entry("bot_ficus_lobby",PlantGroup.HOTEL),
        Map.entry("bot_monstera_laton",PlantGroup.HOTEL),
        Map.entry("bot_helecho_terra",PlantGroup.HOTEL),
        Map.entry("bot_bonsai_recepcion",PlantGroup.HOTEL),
        Map.entry("bot_orquidea_marfil",PlantGroup.FLORES),
        Map.entry("bot_orquidea_magenta",PlantGroup.FLORES),
        Map.entry("bot_rosa_vino",PlantGroup.FLORES),
        Map.entry("bot_ave_paraiso",PlantGroup.FLORES),
        Map.entry("bot_hortensia",PlantGroup.FLORES),
        Map.entry("bot_lirio_blanco",PlantGroup.FLORES),
        Map.entry("bot_lavanda_silvestre",PlantGroup.FLORES),
        Map.entry("bot_tulipan_coral",PlantGroup.FLORES),
        Map.entry("bot_margaritas",PlantGroup.FLORES),
        Map.entry("bot_buganvilla",PlantGroup.FLORES),
        Map.entry("bot_graminea",PlantGroup.JARDIN),
        Map.entry("bot_maceta_onix",PlantGroup.MACETAS),
        Map.entry("bot_maceta_marfil",PlantGroup.MACETAS),
        Map.entry("bot_maceta_terra",PlantGroup.MACETAS),
        Map.entry("bot_maceta_laton",PlantGroup.MACETAS),
        Map.entry("bot_jardinera_hotel",PlantGroup.MACETAS)
    );
    private static boolean isPlant(Spec s){return PLANTS.containsKey(s.id());}
    private record PlantSize(float scale,float width,float height){}
    private static PlantSize plantSize(String id){
        return switch(id){
            case "vege_palma_datilera" -> new PlantSize(4.0f,4.425f,7.0f);
            case "vege_arbol_sombra" -> new PlantSize(2.5f,4.1625f,4.132812f);
            case "vege_arce_dorado" -> new PlantSize(2.5f,3.468438f,3.972656f);
            case "vege_eucalipto" -> new PlantSize(3.0f,3.630375f,5.04375f);
            case "vege_acacia" -> new PlantSize(2.0f,3.2125f,2.675f);
            case "vege_pino" -> new PlantSize(3.0f,3.0f,5.7f);
            case "vege_arbol_seco" -> new PlantSize(2.3f,2.1275f,3.88125f);
            case "vege_arbusto_parque" -> new PlantSize(1.0f,1.05575f,0.642813f);
            case "vege_chaparral" -> new PlantSize(1.0f,0.990625f,0.625f);
            case "vege_matorral_seco" -> new PlantSize(1.0f,0.6875f,0.625f);
            case "vege_yuca" -> new PlantSize(1.5f,1.21875f,1.96875f);
            case "vege_agave" -> new PlantSize(1.0f,0.76625f,0.5625f);
            case "vege_cactus_saguaro" -> new PlantSize(1.5f,1.125f,1.96875f);
            case "vege_juncos" -> new PlantSize(1.0f,0.75f,1.3125f);
            case "vege_pasto_seco" -> new PlantSize(1.0f,0.70625f,0.7375f);
            case "vege_hiedra_muro" -> new PlantSize(1.0f,1.0f,0.98125f);
            case "vege_macizo_estacional" -> new PlantSize(1.0f,0.8125f,0.4f);
            case "vege_hojas_caidas" -> new PlantSize(1.0f,0.875f,0.01625f);
            case "bot_palma_real" -> new PlantSize(3.000000f,2.520153f,5.872037f);
            case "bot_palma_canaria" -> new PlantSize(2.000000f,2.932754f,3.747037f);
            case "bot_palma_coco" -> new PlantSize(3.000000f,3.955730f,4.934537f);
            case "bot_palma_washingtonia" -> new PlantSize(4.000000f,2.497716f,6.934537f);
            case "bot_palma_abanico" -> new PlantSize(1.500000f,1.792262f,2.559537f);
            case "bot_palma_kentia" -> new PlantSize(1.500000f,1.357292f,2.747037f);
            case "bot_palma_areca" -> new PlantSize(1.500000f,1.511627f,2.497037f);
            case "bot_platano_huerto" -> new PlantSize(1.500000f,1.665276f,2.658187f);
            case "bot_platano_tropical" -> new PlantSize(2.000000f,2.062565f,3.345687f);
            case "bot_platano_rojo" -> new PlantSize(1.500000f,1.141576f,2.283187f);
            case "bot_olivo_patio" -> new PlantSize(1.500000f,1.497106f,2.087198f);
            case "bot_helecho_jardin" -> new PlantSize(1.000000f,1.149671f,0.759250f);
            case "bot_monstera_jardin" -> new PlantSize(1.000000f,1.272968f,1.387313f);
            case "bot_boj_seto" -> new PlantSize(1.000000f,0.950000f,1.062500f);
        case "bot_seto_muro" -> new PlantSize(1f,1f,2f);
            case "bot_boj_diamond" -> new PlantSize(1.000000f,0.812500f,1.750000f);
            case "bot_olivo_travertino" -> new PlantSize(1.250000f,0.921296f,1.936182f);
            case "bot_ficus_lobby" -> new PlantSize(1.250000f,0.968933f,1.895040f);
            case "bot_monstera_laton" -> new PlantSize(1.000000f,1.075693f,1.509250f);
            case "bot_helecho_terra" -> new PlantSize(1.000000f,1.026374f,0.884250f);
            case "bot_orquidea_marfil" -> new PlantSize(1.000000f,1.016411f,1.311250f);
            case "bot_orquidea_magenta" -> new PlantSize(1.000000f,1.016411f,1.311250f);
            case "bot_rosa_vino" -> new PlantSize(1.000000f,1.016411f,1.140000f);
            case "bot_ave_paraiso" -> new PlantSize(1.000000f,1.016411f,1.492500f);
            case "bot_hortensia" -> new PlantSize(1.000000f,1.016411f,1.061250f);
            case "bot_lirio_blanco" -> new PlantSize(1.000000f,1.016411f,0.748750f);
            case "bot_lavanda_silvestre" -> new PlantSize(1.000000f,1.016411f,0.855625f);
            case "bot_tulipan_coral" -> new PlantSize(1.000000f,1.016411f,0.827500f);
            case "bot_margaritas" -> new PlantSize(1.000000f,1.016411f,0.748750f);
            case "bot_buganvilla" -> new PlantSize(1.000000f,1.016411f,0.748750f);
            case "bot_graminea" -> new PlantSize(1.000000f,1.016411f,1.105625f);
            default -> null;
        };
    }
    private enum HubAction {
        CIUDAD("Ciudad",Material.BRICKS),INTERIORES("Interiores",Material.WHITE_BED),
        INDUSTRIAL("Industria",Material.IRON_BLOCK),AMBIENTACION("Ambientacion",Material.LANTERN),
        SOCIEDAD("Sociedad",Material.BOOK),ROL("Atrezzo",Material.NAME_TAG),
        PLANTAS("Plantas",Material.JUNGLE_SAPLING),VEHICULOS("Vehiculos",Material.MINECART),
        EQUIPO("Equipamiento",Material.IRON_CHESTPLATE);
        final String label;final Material icon;
        HubAction(String label,Material icon){this.label=label;this.icon=icon;}
    }
    private final Set<UUID> basicMenus=new HashSet<>();
    static int hubIndex(int slot){return slot<0||slot>=54?-1:(slot/18)*3+(slot%9)/3;}
    private final class HubMenu implements InventoryHolder {
        final Inventory inv;final boolean collections;
        HubMenu(boolean collections,boolean graphic){
            this.collections=collections;
            Component title=graphic?Component.text(collections?"\uE001":"\uE000")
                .font(net.kyori.adventure.key.Key.key("nekomc:menu"))
                .color(net.kyori.adventure.text.format.NamedTextColor.WHITE)
                :Component.text(collections?"NekoMC | Colecciones":"NekoMC | Menu");
            inv=Bukkit.createInventory(this,54,title);
            for(int i=0;i<54;i++){
                int k=hubIndex(i);
                String label=collections?(k==0?"Todas":Collection.values()[k-1].label):HubAction.values()[k].label;
                Material icon=collections?(k==0?Material.BOOK:Collection.values()[k-1].icon):HubAction.values()[k].icon;
                ItemStack st=named(graphic?Material.PAPER:icon,label);
                ItemMeta meta=st.getItemMeta();
                meta.lore(List.of(Component.text("Clic para abrir")));
                if(graphic)meta.setItemModel(NamespacedKey.fromString("nekomc:menu/invisible"));
                st.setItemMeta(meta);inv.setItem(i,st);
            }
        }
        @Override public Inventory getInventory(){return inv;}
    }
    void openHome(Player p){openCatalog(p,MenuLayout.ROOT,0);}
    private void openCollections(Player p){openCatalog(p,new MenuLayout.Route("colecciones"),0);}
    private boolean equipmentHolder(Inventory inv){
        InventoryHolder h=inv.getHolder();
        return h!=null&&h.getClass().getName().equals("nekomc.furniture.Arsenal$Menu");
    }
    private void openEquipment(Player p){
        arsenal.command(p,new String[0]);
        Inventory inv=p.getOpenInventory().getTopInventory();
        if(equipmentHolder(inv))inv.setItem(22,named(Material.COMPASS,"Volver al menu"));
    }
    private void clickHub(InventoryClickEvent e,Player p,HubMenu m){
        e.setCancelled(true);int k=hubIndex(e.getRawSlot());
        if(!p.hasPermission(PERM)||k<0||e.isShiftClick()||!e.isLeftClick()&&!e.isRightClick())return;
        Bukkit.getScheduler().runTask(this,()->{
            if(!p.isOnline()||p.getOpenInventory().getTopInventory().getHolder()!=m)return;
            if(m.collections){if(k==0)open(p,Tab.TODO,0);else open(p,Tab.TODO,0,Collection.values()[k-1]);return;}
            switch(HubAction.values()[k]){
                case CIUDAD->open(p,Tab.CIUDAD,0);
                case INTERIORES->open(p,Tab.INTERIORES,0);
                case INDUSTRIAL->open(p,Tab.INDUSTRIAL,0);
                case AMBIENTACION->open(p,Tab.AMBIENTACION,0);
                case SOCIEDAD->open(p,Tab.SOCIEDAD,0);
                case ROL->open(p,Tab.ROL,0);
                case PLANTAS->openPlants(p,PlantGroup.TODO,0);
                case VEHICULOS->open(p,Tab.TODO,0,Collection.COUPE);
                case EQUIPO->openEquipment(p);
            }
        });
    }

    private final class PlantMenu implements InventoryHolder {
        final Inventory inv; final int page,pages; final PlantGroup group;
        PlantMenu(PlantGroup group,int wanted){
            this.group=group;
            List<Spec> rows=new ArrayList<>();
            for(Spec s:specs.values()){
                PlantGroup actual=PLANTS.get(s.id());
                if(actual!=null&&(group==PlantGroup.TODO||group==actual))rows.add(s);
            }
            rows.sort(Comparator.comparing((Spec s)->!s.id().startsWith("bot_"))
                .thenComparingInt(s->PLANTS.get(s.id()).ordinal()));
            pages=Math.max(1,(rows.size()+PAGE-1)/PAGE);
            page=Math.max(0,Math.min(wanted,pages-1));
            inv=Bukkit.createInventory(this,54,Component.text("Plantas | "+group.label+" | "+(page+1)+"/"+pages));
            for(PlantGroup choice:PlantGroup.values()){
                ItemStack icon=named(choice.icon,choice.label);
                ItemMeta meta=icon.getItemMeta();
                meta.setEnchantmentGlintOverride(choice==group);icon.setItemMeta(meta);
                inv.setItem(choice.ordinal(),icon);
            }
            inv.setItem(8,named(Material.COMPASS,"Volver al menu"));
            for(int i=0;i<PAGE&&page*PAGE+i<rows.size();i++)inv.setItem(9+i,item(rows.get(page*PAGE+i)));
            if(page>0)inv.setItem(45,named(Material.ARROW,"Anterior"));
            inv.setItem(49,named(Material.COMPASS,"Volver al menu"));
            if(page+1<pages)inv.setItem(53,named(Material.ARROW,"Siguiente"));
        }
        @Override public Inventory getInventory(){return inv;}
    }
    private void openPlants(Player p,PlantGroup group,int page){
        openCatalog(p,new MenuLayout.Route("plantas",group==PlantGroup.TODO?"":group.name().toLowerCase(Locale.ROOT)),page);
    }
    private void clickPlants(InventoryClickEvent e,Player p,PlantMenu m){
        int slot=e.getRawSlot();
        if(!p.hasPermission(PERM)){e.setCancelled(true);return;}
        if(slot<0)return;
        if(slot>=54){
            if(e.isShiftClick()||e.getAction()==InventoryAction.COLLECT_TO_CURSOR)e.setCancelled(true);
            return;
        }
        e.setCancelled(true);
        if(slot<PlantGroup.values().length){
            PlantGroup next=PlantGroup.values()[slot];
            getServer().getScheduler().runTask(this,(Runnable)()->openPlants(p,next,0));return;
        }
        if(slot==49||slot==8){getServer().getScheduler().runTask(this,(Runnable)()->openHome(p));return;}
        if(slot==45&&m.page>0||slot==53&&m.page+1<m.pages){
            int next=slot==45?m.page-1:m.page+1;
            getServer().getScheduler().runTask(this,(Runnable)()->openPlants(p,m.group,next));return;
        }
        if(slot<9||slot>=9+PAGE||(!e.isLeftClick()&&!e.isRightClick()))return;
        ItemStack selected=e.getCurrentItem();
        if(selected==null||selected.getType().isAir())return;
        ItemStack copy=selected.clone();
        if(e.isShiftClick()){copy.setAmount(copy.getMaxStackSize());p.getInventory().addItem(copy);return;}
        if(!p.getItemOnCursor().getType().isAir())return;
        copy.setAmount(e.isRightClick()?copy.getMaxStackSize():1);p.setItemOnCursor(copy);
    }

    private enum Tab {
        TODO("Todo",Material.COMPASS), CIUDAD("Ciudad",Material.BRICKS),
        INTERIORES("Interiores",Material.WHITE_BED), INDUSTRIAL("Industrial",Material.IRON_BLOCK),
        AMBIENTACION("Ambientación",Material.LANTERN), SOCIEDAD("Sociedad",Material.BOOK),
        ROL("Atrezzo RP",Material.NAME_TAG), ARCHIVO("Archivo",Material.CHEST);
        final String label; final Material icon;
        Tab(String label,Material icon){this.label=label;this.icon=icon;}
    }
    private Tab section(Spec s){
        String c=s.category().toLowerCase(Locale.ROOT);
        if(c.contains("industrial")||c.contains("metálic")||c.contains("metalic"))return Tab.INDUSTRIAL;
        if(c.equals("ciudad")||c.contains("arquitectura"))return Tab.CIUDAD;
        if(c.equals("sociedad"))return Tab.SOCIEDAD;
        if(c.equals("atrezzo rp"))return Tab.ROL;
        if(c.startsWith("01 ")||c.startsWith("02 ")||c.contains("interiores")||c.contains("mobiliario")||c.contains("almacenamiento"))return Tab.INTERIORES;
        if(c.startsWith("03 ")||c.startsWith("04 ")||c.startsWith("05 ")||c.contains("iluminación")||c.contains("iluminacion")||c.contains("detalles")||c.contains("plantas")||c.equals("ambientación"))return Tab.AMBIENTACION;
        return Tab.ARCHIVO;
    }
    private List<ItemStack> factoryItems(){return List.of(
        named(Material.CHISELED_CINNABAR,"Terrazo Perla"),
        named(Material.CINNABAR_BRICKS,"Panel Roble Claro"),
        named(Material.POLISHED_CINNABAR,"Plafon Blanco Mate"),
        named(Material.CHISELED_SULFUR,"Gres Azul Pizarra"),
        named(Material.SULFUR_BRICKS,"Panel Acero Azul"),
        named(Material.POLISHED_SULFUR,"Plafon Lineal"),
        named(Material.CHISELED_SOULSHALE,"Epoxi Grafito"),
        named(Material.CHISELED_RESIN_BRICKS,"Panel Antracita"),
        named(Material.CHISELED_RED_SANDSTONE,"Techo Tecnico Grafito"),
        named(Material.SMOOTH_RED_SANDSTONE,"Porcelanico Antideslizante"),
        named(Material.CHISELED_QUARTZ_BLOCK,"Azulejo Marfil"),
        named(Material.QUARTZ_BRICKS,"Techo Higienico"),
        named(Material.SMOOTH_QUARTZ,"Goma Verde Salvia"),
        named(Material.MAGENTA_CONCRETE,"Panel Verde Salvia"),
        named(Material.PINK_CONCRETE,"Plafon Arena"),
        named(Material.LIME_CONCRETE,"Epoxi Industrial Azul"),
        named(Material.ORANGE_CONCRETE,"Panel Sandwich Blanco"),
        named(Material.CYAN_CONCRETE,"Chapa Industrial"),
        named(Material.GREEN_CONCRETE,"Hormigon Cuarzo"),
        named(Material.PURPLE_CONCRETE,"Chapa Galvanizada"),
        named(Material.BROWN_CONCRETE,"Techo Nave Almacen")
    );}
    private List<ItemStack> allItems(Tab tab) {
        List<ItemStack> out=new ArrayList<>();
        if(tab==Tab.INDUSTRIAL){out.addAll(slabs.items());out.addAll(factoryItems());}
        for(Spec s:specs.values())if(!s.id().equals("urban_vending")&&!s.id().equals("urban_vending_3x2")&&!isPlant(s)&&!Collection.COUPE.has(s)&&(tab==Tab.TODO||section(s)==tab))out.add(item(s));
        if(tab==Tab.TODO){out.addAll(slabs.items());out.addAll(factoryItems());}
        if(tab!=Tab.TODO&&tab!=Tab.ARCHIVO)return out;
        Path pack=Path.of(System.getProperty("user.home"),"Downloads","NekoMC-Furniture.zip");
        Pattern model=Pattern.compile("nekomc:block/([a-z0-9_/-]+)");
        try(ZipFile zip=new ZipFile(pack.toFile())) {
            Enumeration<? extends ZipEntry> ent=zip.entries();
            while(ent.hasMoreElements()) {
                ZipEntry e=ent.nextElement();String n=e.getName().replace('\\','/');
                if(!n.startsWith("assets/minecraft/items/")||!n.endsWith(".json"))continue;
                String carrier=n.substring("assets/minecraft/items/".length(),n.length()-5);
                if(carrier.contains("/"))continue;
                String json;try(InputStream in=zip.getInputStream(e)){json=new String(in.readAllBytes(),StandardCharsets.UTF_8);}
                Matcher match=model.matcher(json);if(!match.find())continue;
                Material mat=Material.matchMaterial(carrier);if(mat==null||!mat.isItem()||legacy.containsKey(mat))continue;
                out.add(named(mat,"NekoMC "+match.group(1).replace('_',' ')));
            }
        }catch(IOException ex){getLogger().warning("Catalogo anterior: "+ex.getMessage());}
        return out;
    }
    private enum Collection {
        CEO("ceo","Oficinas",Material.WRITABLE_BOOK), TECH("tech","Tecnologia",Material.REDSTONE),
        VILLA("villa","Viviendas",Material.FLOWER_POT), DIAMOND("diamond","Lujo",Material.DIAMOND),
        TUNERS("tuners","Taller",Material.PISTON), UTILERIA("utileria","Atrezzo",Material.ITEM_FRAME),
        FARO("faro","Faro del puerto",Material.SEA_LANTERN), VIAL("vial","Calles del puerto",Material.IRON_BARS), COUPE("coupe","Vehículos",Material.MINECART);
        final String key,label; final Material icon;
        Collection(String key,String label,Material icon){this.key=key;this.label=label;this.icon=icon;}
        boolean has(Spec spec){if(isPlant(spec))return false;return this==COUPE?CoupeEngine.vehicleId(spec.id()):this==FARO?LIGHTHOUSE.equals(spec.id()):this==VIAL?spec.id().startsWith("vial_"):spec.id().startsWith("metro_"+key+"_");}
    }
    private final class Menu implements InventoryHolder {
        private final Inventory inv; private final int page,pages; private final Tab tab; private final Collection collection;
        Menu(Tab tab,int wanted) {this(tab,wanted,null);}
        Menu(Tab tab,int wanted,Collection collection) {
            this.tab=tab;this.collection=collection;
            List<ItemStack> items=new ArrayList<>();
            if(collection==null)items=allItems(tab);
            else for(Spec spec:specs.values())if(collection.has(spec)&&(tab==Tab.TODO||section(spec)==tab))items.add(item(spec));
            pages=Math.max(1,(items.size()+PAGE-1)/PAGE);page=Math.max(0,Math.min(wanted,pages-1));
            inv=Bukkit.createInventory(this,54,Component.text(collection==Collection.COUPE?"Coches | NekoMC":"Muebles · "+(collection==null?tab.label:collection.label)+" · "+(page+1)+"/"+pages));
            inv.setItem(0,named(Material.COMPASS,"Menu principal"));
            inv.setItem(4,named(collection==null?tab.icon:collection.icon,collection==null?tab.label:collection.label));
            if(collection!=Collection.COUPE){
                inv.setItem(2,named(Material.CHEST,"Todo el catalogo"));
                inv.setItem(6,named(Material.BOOK,"Archivo"));
                inv.setItem(8,named(Material.WRITABLE_BOOK,"Colecciones"));
            }
            if(items.isEmpty())inv.setItem(22,named(Material.GRAY_STAINED_GLASS_PANE,"Sin piezas en esta pestaña"));
            for(int i=0;i<PAGE&&page*PAGE+i<items.size();i++)inv.setItem(i+9,items.get(page*PAGE+i));
            if(page>0)inv.setItem(45,named(Material.ARROW,"Anterior"));
            inv.setItem(49,named(Material.COMPASS,"Volver al menu"));
            if(page+1<pages)inv.setItem(53,named(Material.ARROW,"Siguiente"));
        }
        @Override public Inventory getInventory(){return inv;}
    }
    private void open(Player p,int page){open(p,Tab.TODO,page);}
    private void open(Player p,Tab tab,int page){openCatalog(p,routeFor(tab,null),page);}
    private void open(Player p,Tab tab,int page,Collection collection){openCatalog(p,routeFor(tab,collection),page);}
    private CityWorks cityWorks;
    private boolean cityCommand(Player p,String[] args){
        if(cityWorks==null)cityWorks=new CityWorks(this);
        return cityWorks.command(p,args,new CityWorks.Access(){
            private Spec allowed(String id){
                Spec s=specs.get(id);
                if(s==null||(!"floor".equals(s.mode())&&!"ceiling".equals(s.mode()))||VAULT.equals(id)||SlidingDoor.isId(id)||BathroomDetector.accepts(id)||HatchEngine.isId(id)||SecurityAccess.isDevice(id)||CoupeEngine.vehicleId(id)||AirMarineEngine.vehicleId(id)||LIGHTHOUSE.equals(id)||RETRACTABLE.equals(id)||signal(id)||Collection.UTILERIA.has(s))return null;
                return s;
            }
            public List<CityWorksPlan.Pos> cells(CityWorksPlan.Piece piece,World w){
                Spec s=allowed(piece.id());if(s==null)return null;
                var q=piece.at();List<Cell> base=footprint(s,w.getBlockAt(q.x(),q.y(),q.z()),piece.rotation(),0);
                return base.stream().map(c->new CityWorksPlan.Pos(c.x(),c.y(),c.z())).toList();
            }
            public boolean ceiling(CityWorksPlan.Piece piece){Spec s=allowed(piece.id());return s!=null&&"ceiling".equals(s.mode());}
            public boolean present(CityWorksPlan.Piece piece,World w){
                var q=piece.at();if(!w.isChunkLoaded(Math.floorDiv(q.x(),16),Math.floorDiv(q.z(),16)))return false;
                Location l=new Location(w,q.x()+.5,q.y()+.5,q.z()+.5);
                for(Entity e:w.getNearbyEntities(l,.75,.75,.75))if(e instanceof ItemDisplay d&&piece.id().equals(d.getPersistentDataContainer().get(idKey,PersistentDataType.STRING))&&(q.x()+","+q.y()+","+q.z()).equals(d.getPersistentDataContainer().get(anchorKey,PersistentDataType.STRING))&&Math.floorMod(Math.round((d.getLocation().getYaw()-180f)/90f),4)==piece.rotation())return true;
                return false;
            }
            public boolean occupied(CityWorksPlan.Pos at,World w){return Furniture.this.occupied(w,new Cell(at.x(),at.y(),at.z()));}
            public boolean place(CityWorksPlan.Piece piece,Player p){Spec s=allowed(piece.id());if(s==null)return false;var q=piece.at();return Furniture.this.place(p,s,p.getWorld().getBlockAt(q.x(),q.y(),q.z()),piece.rotation(),0);}
        });
    }
    @Override public boolean onCommand(CommandSender sender,Command cmd,String label,String[] args){
        if(args.length>0&&args[0].equalsIgnoreCase("equipo")){
            if(args.length>1)return arsenal.command(sender,Arrays.copyOfRange(args,1,args.length));
            if(sender instanceof Player player&&player.hasPermission(PERM))openEquipment(player);
            return true;
        }
        if(!(sender instanceof Player p)||!p.hasPermission(PERM))return true;
        if(args.length>0&&args[0].equalsIgnoreCase("obra"))return cityCommand(p,args);
        if(materials!=null&&materials.handleCommand(p,args))return true;
        if(args.length>0&&args[0].equalsIgnoreCase("basico")){basicMenus.add(p.getUniqueId());openHome(p);return true;}
        if(args.length>0&&args[0].equalsIgnoreCase("grafico")){basicMenus.remove(p.getUniqueId());openHome(p);return true;}
        if(args.length>0&&args[0].equalsIgnoreCase("plantas")){openPlants(p,PlantGroup.TODO,0);return true;}
        if(args.length>0&&(args[0].equalsIgnoreCase("coches")||args[0].equalsIgnoreCase("vehiculos")||args[0].equalsIgnoreCase("transporte"))){
            String filter="";
            if(args.length>1){String candidate=MenuLayout.normalize(args[1]);for(MenuLayout.Family f:MenuLayout.Family.values())if(f.key.equals(candidate)||MenuLayout.normalize(f.label).equals(candidate))filter=f.key;}
            openCatalog(p,new MenuLayout.Route("transporte",filter),0);return true;
        }
        if(args.length>0&&args[0].equalsIgnoreCase("quitar")){
            if(hatches.commandNative(p,true))return true;
            Interaction hit=targetMarker(p);
            if(hit!=null)removeFurniture(p,hit);else p.sendMessage("Apunta a un mueble NekoMC para retirarlo.");return true;
        }
        if(args.length>0&&args[0].equalsIgnoreCase("colision")){
            if(!p.isOp()){p.sendMessage("Solo administradores.");return true;}
            if(hatches.commandNative(p,false))return true;
            Interaction hit=targetMarker(p);ItemDisplay d=hit==null?null:displayFor(hit);
            if(d==null){p.sendMessage("Apunta a un mueble NekoMC.");return true;}
            String id=d.getPersistentDataContainer().get(idKey,PersistentDataType.STRING);
            if(args.length>1&&args[1].equalsIgnoreCase("quitar")){
                collisions.remove(d);p.sendMessage("Colision auxiliar retirada.");return true;
            }
            int rotation=Math.floorMod(Math.round((d.getLocation().getYaw()-180f)/90f),4);
            p.sendMessage(collisionMessage(collisions.apply(d,id,rotation),collisions.kind(id)));return true;
        }
        if(args.length>0&&args[0].equalsIgnoreCase("colisiones")){
            if(!p.isOp()){p.sendMessage("Solo administradores.");return true;}
            if(args.length>1&&args[1].equalsIgnoreCase("on")){collisions.automatic(true);p.sendMessage("Colisiones automaticas activadas para nuevas piezas.");}
            else if(args.length>1&&args[1].equalsIgnoreCase("off")){collisions.disableAll();p.sendMessage("Colisiones auxiliares desactivadas y retiradas. Las piezas se conservan.");}
            else p.sendMessage("Automaticas: "+collisions.automatic()+" | /menu colision para una pieza");
            return true;
        }
        if(args.length>0&&args[0].equalsIgnoreCase("migrar")){
            if(!p.isOp()){p.sendMessage("Solo administradores.");return true;}
            migrate(p);return true;
        }
        if(args.length>0){
            String key=args[0].toLowerCase(Locale.ROOT);
            if(key.equals("comprobar")&&p.isOp()){
                p.sendMessage("NekoMC: "+specs.size()+" modelos · "+MenuLayout.PAGE+" objetos por página.");
                for(String group:List.of("todo","ciudad","interiores","industria","ambiente","sociedad","atrezzo","plantas","transporte","materiales","colecciones","archivo","federal","comisaria","iluminacion")){
                    MenuLayout.Route route=new MenuLayout.Route(group);int count=catalogItems(route).size();
                    p.sendMessage(MenuLayout.label(route)+": "+count+" objetos · "+MenuLayout.pagination(count,0).pages()+" páginas.");
                    if(MenuLayout.includesSlabs(route)){
                        long slabCount=catalogItems(route).stream().filter(slabs::isSlab).count();
                        p.sendMessage("   Losas metálicas NekoMC: "+slabCount+" / "+slabs.items().size());
                    }
                }
                return true;
            }
            if(key.equals("coupe")){openCatalog(p,new MenuLayout.Route("transporte","coupe"),0);return true;}
            if(List.of("materiales","colecciones","federal","comisaria","iluminacion","industria","ambiente","atrezzo").contains(key)){openCatalog(p,new MenuLayout.Route(key),0);return true;}
            for(Collection collection:Collection.values())if(collection.key.equals(key)){open(p,Tab.TODO,0,collection);return true;}
            for(Tab tab:Tab.values())if(tab.name().equalsIgnoreCase(key)){open(p,tab,0);return true;}
        }
        openHome(p);return true;
    }
    @EventHandler(ignoreCancelled=true) public void shortcut(PlayerSwapHandItemsEvent e){if(e.getPlayer().isSneaking()&&e.getPlayer().hasPermission(PERM)){e.setCancelled(true);openHome(e.getPlayer());}}
    @EventHandler public void click(InventoryClickEvent e){
        Inventory top=e.getView().getTopInventory();
        if(top.getHolder() instanceof CatalogMenu catalog&&e.getWhoClicked() instanceof Player p){clickCatalog(e,p,catalog);return;}
        if(top.getHolder() instanceof HubMenu hub&&e.getWhoClicked() instanceof Player p){clickHub(e,p,hub);return;}
        if(equipmentHolder(top)&&e.getRawSlot()==22&&e.getWhoClicked() instanceof Player p){e.setCancelled(true);Bukkit.getScheduler().runTask(this,()->openHome(p));return;}
        if(e.getView().getTopInventory().getHolder() instanceof PlantMenu m&&e.getWhoClicked() instanceof Player p){clickPlants(e,p,m);return;}
        if(!(e.getView().getTopInventory().getHolder() instanceof Menu m)||!(e.getWhoClicked() instanceof Player p))return;
        if(!p.hasPermission(PERM)){e.setCancelled(true);return;}int slot=e.getRawSlot();if(slot<0)return;
        if(slot>=54){if(e.isShiftClick()||e.getAction()==InventoryAction.COLLECT_TO_CURSOR)e.setCancelled(true);return;}
        e.setCancelled(true);
        if(slot<9){
            if(slot==0){Bukkit.getScheduler().runTask(this,()->openHome(p));return;}
            if(m.collection!=Collection.COUPE){
                if(slot==2){Bukkit.getScheduler().runTask(this,()->open(p,Tab.TODO,0));return;}
                if(slot==6){Bukkit.getScheduler().runTask(this,()->open(p,Tab.ARCHIVO,0));return;}
                if(slot==8){Bukkit.getScheduler().runTask(this,()->openCollections(p));return;}
            }
            return;
        }
        if(slot==49||slot==45&&m.page>0||slot==53&&m.page+1<m.pages){
            final int next=slot==45?m.page-1:m.page+1;
            new BukkitRunnable(){@Override public void run(){if(slot==49)openHome(p);else open(p,m.tab,next,m.collection);}}.runTask(this);return;
        }
        if(slot<9||slot>=9+PAGE||m.collection!=null&&slot==22&&e.getCurrentItem()!=null&&e.getCurrentItem().getType()==Material.GRAY_STAINED_GLASS_PANE)return;ItemStack selected=e.getCurrentItem();if(selected==null||selected.getType().isAir())return;ItemStack copy=selected.clone();
        if(e.isShiftClick()){copy.setAmount(copy.getMaxStackSize());p.getInventory().addItem(copy);return;}
        if(!e.isLeftClick()&&!e.isRightClick())return;
        ItemStack cursor=p.getItemOnCursor();if(cursor!=null&&!cursor.getType().isAir())return;
        copy.setAmount(e.isRightClick()?copy.getMaxStackSize():1);p.setItemOnCursor(copy);
    }
    @EventHandler public void drag(InventoryDragEvent e){if(e.getView().getTopInventory().getHolder() instanceof HubMenu){e.setCancelled(true);return;}if(!(e.getView().getTopInventory().getHolder() instanceof CatalogMenu)&&!(e.getView().getTopInventory().getHolder() instanceof Menu)&&!(e.getView().getTopInventory().getHolder() instanceof PlantMenu))return;for(int slot:e.getRawSlots())if(slot<54){e.setCancelled(true);return;}}
    // Unified catalog: fixed navigation (0–17), results (18–44) and pagination (45–53).
    private final Map<MenuLayout.Route,List<ItemStack>> catalogCache=new HashMap<>();
    private boolean visibleSpec(Spec s){return !s.id().equals("urban_vending")&&!s.id().equals("urban_vending_3x2");}
    private boolean federalSpec(Spec s){return !MenuLayout.policeStation(s.id(),s.category())&&(s.id().startsWith("federal_")||MenuLayout.normalize(s.category()).contains("federal"));}
    private String family(Spec s){String key=MenuLayout.transportFamily(s.id(),s.category());return !key.isEmpty()?key:CoupeEngine.vehicleId(s.id())?"otros":"";}
    private Tab catalogSection(String key){
        return switch(key){case "ciudad"->Tab.CIUDAD;case "interiores"->Tab.INTERIORES;
            case "industria"->Tab.INDUSTRIAL;case "ambiente"->Tab.AMBIENTACION;case "sociedad"->Tab.SOCIEDAD;
            case "atrezzo"->Tab.ROL;case "archivo"->Tab.ARCHIVO;default->null;};
    }
    private MenuLayout.Route routeFor(Tab tab,Collection c){
        if(c!=null)return c==Collection.COUPE?new MenuLayout.Route("transporte"):new MenuLayout.Route("colecciones",c.key);
        return new MenuLayout.Route(switch(tab){case TODO->"todo";case CIUDAD->"ciudad";case INTERIORES->"interiores";case INDUSTRIAL->"industria";case AMBIENTACION->"ambiente";case SOCIEDAD->"sociedad";case ROL->"atrezzo";case ARCHIVO->"archivo";});
    }
    // Integration point for independent namespaced custom materials. Never return an official carrier
    // item as if it were a custom block when running a clean pack. Legacy methods remain for migration.
    private List<ItemStack> customMaterialItems(){return materials==null?List.of():materials.items();}
    private List<ItemStack> customMaterialItems(String group){return materials==null?List.of():materials.items(group);}
    private List<ItemStack> catalogMaterials(){
        // Keep only distinct exact item snapshots; no native legacy fallbacks in the clean catalog.
        List<ItemStack> out=new ArrayList<>(customMaterialItems());
        if(slabs!=null)out.addAll(slabs.items()); // Existing tagged, functional slabs only.
        return out.stream().distinct().toList();
    }
    private boolean catalogMatches(Spec s,MenuLayout.Route route){
        if(!visibleSpec(s))return false;
        String key=route.key(),filter=route.filter();
        if(key.equals("todo"))return true;
        if(key.equals("transport")||key.equals("transporte")){
            String f=family(s);return !f.isEmpty()&&(filter.isEmpty()||filter.equals(f));
        }
        if(key.equals("plantas")){
            PlantGroup group=PLANTS.get(s.id());
            return group!=null&&(filter.isEmpty()||group.name().equalsIgnoreCase(filter));
        }
        if(key.equals("comisaria"))return MenuLayout.policeStation(s.id(),s.category());
        if(key.equals("federal"))return federalSpec(s);
        if(key.equals("iluminacion"))return MenuLayout.lighting(s.id(),s.category());
        if(key.equals("colecciones")){
            if(isPlant(s)||!family(s).isEmpty())return false;
            for(Collection c:Collection.values())if(c!=Collection.COUPE&&(filter.isEmpty()||c.key.equals(filter))&&c.has(s))return true;
            return false;
        }
        if(key.equals("materiales")||key.equals("equipo"))return false;
        Tab tab=catalogSection(key);
        return tab!=null&&!isPlant(s)&&family(s).isEmpty()&&section(s)==tab;
    }
    private List<ItemStack> catalogItems(MenuLayout.Route route){
        return catalogCache.computeIfAbsent(route,r->{
            List<ItemStack> rows=new ArrayList<>();
            for(Spec s:specs.values())if(catalogMatches(s,r))rows.add(item(s));
            if(MenuLayout.includesMaterials(r))rows.addAll(catalogMaterials());
            else if(MenuLayout.includesSlabs(r)&&slabs!=null)rows.addAll(slabs.items());
            else if(MenuLayout.includesCollectionMaterials(r))rows.addAll(customMaterialItems(r.key()));
            else if(r.key().equals("plantas")&&(r.filter().isEmpty()||r.filter().equals("jardin")))rows.addAll(customMaterialItems("plantas"));
            return List.copyOf(rows);
        });
    }
    private ItemStack uiIcon(String material,String title,String hint,boolean active){
        Material icon=Material.matchMaterial(material);if(icon==null||!icon.isItem())icon=Material.PAPER;
        ItemStack st=new ItemStack(icon);ItemMeta meta=st.getItemMeta();
        meta.displayName(Component.text(title,active?net.kyori.adventure.text.format.NamedTextColor.GOLD:net.kyori.adventure.text.format.NamedTextColor.WHITE)
          .decoration(net.kyori.adventure.text.format.TextDecoration.ITALIC,false));
        meta.lore(List.of(Component.text(hint,net.kyori.adventure.text.format.NamedTextColor.GRAY)
          .decoration(net.kyori.adventure.text.format.TextDecoration.ITALIC,false)));
        meta.setEnchantmentGlintOverride(active);st.setItemMeta(meta);return st;
    }
    private ItemStack uiFiller(){
        ItemStack st=new ItemStack(Material.GRAY_STAINED_GLASS_PANE);ItemMeta meta=st.getItemMeta();
        meta.displayName(Component.empty());meta.setEnchantmentGlintOverride(false);st.setItemMeta(meta);return st;
    }
    private final class CatalogMenu implements InventoryHolder {
        final Inventory inv;final MenuLayout.Route route;final MenuLayout.Pagination pagination;
        final Map<Integer,MenuLayout.Button> buttons=new HashMap<>();final List<ItemStack> rows;
        CatalogMenu(MenuLayout.Route route,int requested,boolean graphic){
            this.route=route;this.rows=catalogItems(route);this.pagination=MenuLayout.pagination(rows.size(),requested);
            String title="NekoMC | "+MenuLayout.label(route);
            inv=Bukkit.createInventory(this,MenuLayout.SIZE,Component.text(title,net.kyori.adventure.text.format.NamedTextColor.DARK_GRAY));
            ItemStack filler=uiFiller();
            for(int i=MenuLayout.NAV_START;i<MenuLayout.NAV_END;i++)inv.setItem(i,filler.clone());
            for(MenuLayout.Button b:MenuLayout.nav(route)){
                boolean selected=MenuLayout.selected(route,b);
                buttons.put(b.slot(),b);
                ItemStack icon=uiIcon(b.icon(),b.label(),selected?"Categoría activa":"Abrir",selected);
                if(graphic){
                    ItemMeta meta=icon.getItemMeta();
                    meta.setItemModel(new NamespacedKey("nekomc",MenuLayout.assetKey(b,selected)));
                    meta.setEnchantmentGlintOverride(false);icon.setItemMeta(meta);
                }
                inv.setItem(b.slot(),icon);
            }
            for(int i=pagination.start();i<pagination.end();i++)
                inv.setItem(MenuLayout.ITEM_START+i-pagination.start(),rows.get(i).clone());
            if(rows.isEmpty()){
                String explanation=route.key().equals("materiales")?"Materiales independientes en preparación":"No hay piezas disponibles en esta categoría";
                inv.setItem(31,uiIcon("GRAY_DYE","Sin piezas",explanation,false));
            }
            for(int i=MenuLayout.ITEM_END;i<MenuLayout.SIZE;i++)inv.setItem(i,filler.clone());
            inv.setItem(MenuLayout.PREVIOUS,uiIcon(pagination.canPrevious()?"ARROW":"GRAY_DYE","Anterior",pagination.canPrevious()?"Página "+pagination.page():"Primera página",false));
            inv.setItem(MenuLayout.PAGE_STATUS,uiIcon("PAPER","Página "+(pagination.page()+1)+" / "+pagination.pages(),rows.size()+" objetos",false));
            inv.setItem(MenuLayout.NEXT,uiIcon(pagination.canNext()?"ARROW":"GRAY_DYE","Siguiente",pagination.canNext()?"Página "+(pagination.page()+2):"Última página",false));
        }
        @Override public Inventory getInventory(){return inv;}
    }
    private void openCatalog(Player p,MenuLayout.Route route,int page){
        if(p.hasPermission(PERM))p.openInventory(new CatalogMenu(route,page,!basicMenus.contains(p.getUniqueId())).getInventory());
    }
    private void catalogNavigate(Player p,CatalogMenu current,MenuLayout.Route target,int page){
        Bukkit.getScheduler().runTask(this,()->{
            if(!p.isOnline()||!p.hasPermission(PERM)||p.getOpenInventory().getTopInventory().getHolder()!=current)return;
            if(target.equals(MenuLayout.EQUIPMENT))openEquipment(p);else openCatalog(p,target,page);
        });
    }
    private void clickCatalog(InventoryClickEvent e,Player p,CatalogMenu current){
        int slot=e.getRawSlot();if(!p.hasPermission(PERM)){e.setCancelled(true);return;}
        if(e.getAction()==InventoryAction.COLLECT_TO_CURSOR){e.setCancelled(true);return;}
        if(slot<0)return;
        if(slot>=MenuLayout.SIZE){
            if(e.isShiftClick()||e.getAction()==InventoryAction.COLLECT_TO_CURSOR)e.setCancelled(true);
            return;
        }
        e.setCancelled(true);
        ClickType kind=e.getClick();boolean basic=kind==ClickType.LEFT||kind==ClickType.RIGHT;
        MenuLayout.Button button=current.buttons.get(slot);
        if(button!=null){if(basic&&!MenuLayout.selected(current.route,button))catalogNavigate(p,current,button.route(),0);return;}
        if(slot==MenuLayout.PREVIOUS||slot==MenuLayout.NEXT){
            if(!basic)return;
            var page=current.pagination;
            if(slot==MenuLayout.PREVIOUS&&page.canPrevious())catalogNavigate(p,current,current.route,page.page()-1);
            if(slot==MenuLayout.NEXT&&page.canNext())catalogNavigate(p,current,current.route,page.page()+1);
            return;
        }
        if(!MenuLayout.isItem(slot))return;
        int idx=current.pagination.start()+slot-MenuLayout.ITEM_START;
        if(idx>=current.pagination.end())return;
        if(kind!=ClickType.LEFT&&kind!=ClickType.RIGHT&&kind!=ClickType.SHIFT_LEFT&&kind!=ClickType.SHIFT_RIGHT)return;
        ItemStack copy=current.rows.get(idx).clone();
        if(e.isShiftClick()){copy.setAmount(copy.getMaxStackSize());p.getInventory().addItem(copy);return;}
        ItemStack cursor=p.getItemOnCursor();if(cursor!=null&&!cursor.getType().isAir())return;
        copy.setAmount(kind==ClickType.RIGHT?copy.getMaxStackSize():1);p.setItemOnCursor(copy);
    }
    private String rootId(Entity e){return e.getPersistentDataContainer().get(rootKey,PersistentDataType.STRING);}
    private boolean occupied(World w,Cell c){
        Location l=new Location(w,c.x()+.5,c.y()+.5,c.z()+.5);
        for(Entity e:w.getNearbyEntities(l,.51,.51,.51)){
            if(e instanceof Interaction&&LIGHTHOUSE.equals(e.getPersistentDataContainer().get(idKey,PersistentDataType.STRING))&&e.getBoundingBox().overlaps(new org.bukkit.util.BoundingBox(c.x()+.05,c.y()+.05,c.z()+.05,c.x()+.95,c.y()+.95,c.z()+.95)))return true;
            if(e instanceof Interaction&&rootId(e)!=null&&e.getLocation().getBlockX()==c.x()&&e.getLocation().getBlockY()==c.y()&&e.getLocation().getBlockZ()==c.z())return true;
        }return false;
    }
    // ItemDisplay adds its own 180-degree Y rotation to an item model.
    // Keep footprint rotation unchanged; compensate only the visual yaw.
    private float displayYaw(int turn){return (turn*90f+180f)%360f;}
    private void fixOrientation(ItemDisplay d){
        String id=d.getPersistentDataContainer().get(idKey,PersistentDataType.STRING);
        if(id==null||!specs.containsKey(id)||rootId(d)==null)return;
        if(d.getPersistentDataContainer().has(orientationKey,PersistentDataType.BYTE))return;
        d.setRotation((d.getLocation().getYaw()+180f)%360f,d.getLocation().getPitch());
        d.getPersistentDataContainer().set(orientationKey,PersistentDataType.BYTE,(byte)1);
    }
    @EventHandler public void entitiesLoaded(EntitiesLoadEvent e){
        for(Entity ent:e.getEntities()){if(ent instanceof ItemDisplay d){fixOrientation(d);if(retractable(d))bollardFrame(d,bollardDown(d)?4:0);registerLighthouse(d);} if(ent instanceof Interaction hit&&RETRACTABLE.equals(hit.getPersistentDataContainer().get(idKey,PersistentDataType.STRING))){ItemDisplay root=displayFor(hit);if(root!=null&&retractable(root))hit.setInteractionHeight(bollardDown(root)?.19f:.88f);}collisions.cleanupLoaded(ent);hatches.registerLoaded(ent);doors.registerLoaded(ent);bathrooms.registerLoaded(ent);}
    }
    private int turn(float yaw){return Math.floorMod(Math.round(yaw/90f),4);}
    private int wallTurn(BlockFace f){return switch(f){case NORTH->0;case EAST->1;case SOUTH->2;case WEST->3;default->0;};}
    private static Cell rotated(int x,int y,int z,int turn){return switch(turn){case 1->new Cell(-z,y,x);case 2->new Cell(-x,y,-z);case 3->new Cell(z,y,-x);default->new Cell(x,y,z);};}
    private static List<Cell> footprint(Spec s,Block anchor,int turn,double offset){
        List<Cell> cells=new ArrayList<>();
        if(LIGHTHOUSE.equals(s.id())){
            for(int x=0;x<4;x++)for(int z=0;z<4;z++)for(int y=0;y<4;y++)cells.add(new Cell(anchor.getX()+x,anchor.getY()+y,anchor.getZ()+z));
            return cells;
        }
        int x0=(int)Math.floor(s.minX()/16),x1=(int)Math.ceil(s.maxX()/16)-1;
        int z0=(int)Math.floor(s.minZ()/16),z1=(int)Math.ceil(s.maxZ()/16)-1;
        int y1=Math.max(0,(int)Math.ceil(s.maxY()/16+offset)-1);
        for(int x=x0;x<=x1;x++)for(int z=z0;z<=z1;z++)for(int y=0;y<=y1;y++){
            Cell q=rotated(x,y,z,turn);cells.add(new Cell(anchor.getX()+q.x(),anchor.getY()+q.y(),anchor.getZ()+q.z()));}
        return cells;
    }
    private boolean waterAllowed(Spec s){return s.id().equals("led_piscina");}
    private boolean vault(ItemDisplay d){return VAULT.equals(d.getPersistentDataContainer().get(idKey,PersistentDataType.STRING));}
    private Interaction vaultMarker(Block b){
        if(b.getType()!=Material.CHEST&&b.getType()!=Material.BARRIER)return null;
        Location l=b.getLocation().add(.5,.5,.5);
        for(Entity ent:b.getWorld().getNearbyEntities(l,.51,.51,.51)){
            if(ent instanceof Interaction hit&&VAULT.equals(hit.getPersistentDataContainer().get(idKey,PersistentDataType.STRING))
                &&hit.getLocation().getBlockX()==b.getX()&&hit.getLocation().getBlockY()==b.getY()&&hit.getLocation().getBlockZ()==b.getZ())return hit;
        }
        return null;
    }
    private boolean protectedVaultBlock(Block b){
        if(b.getType()!=Material.CHEST&&b.getType()!=Material.BARRIER)return false;
        if(b.getState() instanceof org.bukkit.block.Chest c&&VAULT.equals(c.getPersistentDataContainer().get(idKey,PersistentDataType.STRING)))return true;
        return vaultMarker(b)!=null;
    }
    private List<Cell> vaultCells(ItemDisplay d){
        String raw=d.getPersistentDataContainer().get(cellsKey,PersistentDataType.STRING);
        if(raw==null)return List.of();
        List<Cell> out=new ArrayList<>();
        for(String row:raw.split(";")){
            String[] v=row.split(",");
            if(v.length!=3)return List.of();
            Cell c=new Cell(Integer.parseInt(v[0]),Integer.parseInt(v[1]),Integer.parseInt(v[2]));
            if(!d.getWorld().isChunkLoaded(Math.floorDiv(c.x(),16),Math.floorDiv(c.z(),16)))return List.of();
            out.add(c);
        }
        return out;
    }
    private org.bukkit.block.Chest vaultChest(Block b,String uuid){
        if(!(b.getState() instanceof org.bukkit.block.Chest c))return null;
        if(!VAULT.equals(c.getPersistentDataContainer().get(idKey,PersistentDataType.STRING)))return null;
        if(!uuid.equals(c.getPersistentDataContainer().get(rootKey,PersistentDataType.STRING)))return null;
        return c;
    }
    private void openVault(Player p,ItemDisplay d){
        if(!p.hasPermission(PERM))return;
        String uuid=rootId(d);
        List<Cell> cells=vaultCells(d);
        if(cells.size()!=4){p.sendMessage("Acercate para cargar la boveda completa.");return;}
        List<org.bukkit.block.Chest> storage=new ArrayList<>();
        int barriers=0;
        for(Cell cell:cells){
            Block b=d.getWorld().getBlockAt(cell.x(),cell.y(),cell.z());
            org.bukkit.block.Chest c=vaultChest(b,uuid);
            if(c!=null)storage.add(c);else if(b.getType()==Material.BARRIER)barriers++;
        }
        if(storage.size()!=2||barriers!=2){p.sendMessage("Boveda incompleta. No se modificara su contenido.");return;}
        Inventory inv=storage.get(0).getInventory();
        if(inv.getSize()!=54){p.sendMessage("Los dos cofres de la boveda no estan unidos.");return;}
        p.openInventory(inv);
    }
    private void useVault(Player p,Interaction hit){
        if(!p.hasPermission(PERM))return;
        String uuid=rootId(hit);
        if(uuid==null)return;
        Entity root=Bukkit.getEntity(UUID.fromString(uuid));
        if(!(root instanceof ItemDisplay d)||!vault(d)){p.sendMessage("Acercate al centro de la boveda.");return;}
        if(p.isSneaking())removeFurniture(p,hit);else openVault(p,d);
    }
    private void createVaultBlocks(World w,Block anchor,int rotation,String uuid,List<Block> physical){
        BlockFace front=switch(rotation){case 1->BlockFace.EAST;case 2->BlockFace.SOUTH;case 3->BlockFace.WEST;default->BlockFace.NORTH;};
        Cell next=rotated(1,0,0,rotation);
        Block first=anchor;
        Block second=w.getBlockAt(anchor.getX()+next.x(),anchor.getY(),anchor.getZ()+next.z());
        Block topFirst=first.getRelative(BlockFace.UP);
        Block topSecond=second.getRelative(BlockFace.UP);
        for(Block b:List.of(first,second)){
            physical.add(b);
            b.setType(Material.CHEST,false);
        }
        for(int i=0;i<2;i++){
            Block b=i==0?first:second;
            org.bukkit.block.data.type.Chest data=(org.bukkit.block.data.type.Chest)b.getBlockData();
            data.setFacing(front);
            data.setType(i==0?org.bukkit.block.data.type.Chest.Type.LEFT:org.bukkit.block.data.type.Chest.Type.RIGHT);
            b.setBlockData(data,false);
        }
        for(Block b:List.of(first,second)){
            org.bukkit.block.Chest state=(org.bukkit.block.Chest)b.getState();
            state.customName(Component.text("Boveda NekoMC"));
            state.getPersistentDataContainer().set(idKey,PersistentDataType.STRING,VAULT);
            state.getPersistentDataContainer().set(rootKey,PersistentDataType.STRING,uuid);
            if(!state.update(false,false))throw new IllegalStateException("Could not save chest metadata");
        }
        for(Block b:List.of(topFirst,topSecond)){
            physical.add(b);
            b.setType(Material.BARRIER,false);
        }
        if(((org.bukkit.block.Chest)first.getState()).getInventory().getSize()!=54)
            throw new IllegalStateException("Double chest not linked");
    }
    private boolean place(Player p,Spec s,Block anchor,int rotation,double offset){
        if(!p.hasPermission(PERM))return false;
        if(SlidingDoor.isId(s.id()))return doors.place(p,anchor,rotation,item(s));
        if(BathroomDetector.accepts(s.id()))return bathrooms.place(p,anchor,rotation,item(s),s.id());
        if(HatchEngine.isId(s.id())){p.sendMessage("Coloca la trampilla en el lateral del suelo.");return false;}
        World w=anchor.getWorld();List<Cell> cells=footprint(s,anchor,rotation,offset);
        boolean isVault=s.id().equals(VAULT),isFaro=LIGHTHOUSE.equals(s.id());
        if(isVault){
            ItemStack held=p.getInventory().getItemInMainHand();
            if(spec(held)!=s||held.getAmount()<VAULT_COST){p.sendMessage("Necesitas 4 unidades de Boveda en la mano.");return false;}
            if(cells.size()!=4){p.sendMessage("Configuracion de boveda incorrecta.");return false;}
        }
        for(Cell c:cells){
            if(c.y()<w.getMinHeight()||c.y()>=w.getMaxHeight()||!w.isChunkLoaded(Math.floorDiv(c.x(),16),Math.floorDiv(c.z(),16))){p.sendMessage("No hay espacio cargado para este mueble.");return false;}
            Block b=w.getBlockAt(c.x(),c.y(),c.z());if((!b.getType().isAir()&&!(waterAllowed(s)&&b.getType()==Material.WATER))||occupied(w,c)){p.sendMessage("Espacio ocupado: mueve el mueble a una zona libre.");return false;}
            if(isVault){
                if(c.y()==anchor.getY()&&!b.getRelative(BlockFace.DOWN).getType().isSolid()){p.sendMessage("La boveda necesita dos bloques de suelo firme.");return false;}
                for(Entity entity:w.getNearbyEntities(b.getLocation().add(.5,.5,.5),.49,.49,.49)){
                    if(entity instanceof LivingEntity){p.sendMessage("Despeja el espacio de la boveda.");return false;}
                }
            }
        }
        // ItemDisplay origin is the centre of the model's anchor cell.
        Location loc=new Location(w,anchor.getX()+.5,anchor.getY()+.5+offset,anchor.getZ()+.5,displayYaw(rotation),0);
        ItemDisplay display=null;List<Interaction> markers=new ArrayList<>();Block light=null;Material previous=null;
        List<Block> physical=new ArrayList<>();
        try{
            display=w.spawn(loc,ItemDisplay.class);display.setItemDisplayTransform(ItemDisplay.ItemDisplayTransform.NONE);display.setItemStack(item(s));display.setRotation(displayYaw(rotation),0);display.setPersistent(true);
            display.getPersistentDataContainer().set(orientationKey,PersistentDataType.BYTE,(byte)1);
            String uuid=display.getUniqueId().toString();
            display.getPersistentDataContainer().set(idKey,PersistentDataType.STRING,s.id());
            display.getPersistentDataContainer().set(rootKey,PersistentDataType.STRING,uuid);
            display.getPersistentDataContainer().set(anchorKey,PersistentDataType.STRING,anchor.getX()+","+anchor.getY()+","+anchor.getZ());
            display.getPersistentDataContainer().set(surfaceKey,PersistentDataType.INTEGER,s.surface());
            if(isFaro)display.setRotation(180f,0f);
            if("urban_vending_3x2".equals(s.id())){display.setDisplayWidth(4f);display.setDisplayHeight(3f);}
            if("urban_vending_2x2".equals(s.id())){display.setDisplayWidth(3f);display.setDisplayHeight(3f);}
            PlantSize plant=plantSize(s.id());
            if(plant!=null){
                float scale=plant.scale();
                display.setTransformation(new Transformation(new Vector3f(0,(scale-1)*.5f,0),new Quaternionf(),new Vector3f(scale,scale,scale),new Quaternionf()));
                display.setDisplayHeight(plant.height()+1);display.setDisplayWidth(plant.width()+1);
            }
            if(s.id().startsWith("vial_")){
                display.setTransformation(new Transformation(new Vector3f(0,.5f,0),new Quaternionf(),new Vector3f(1,2,1),new Quaternionf()));
                display.setDisplayHeight(4.5f);display.setDisplayWidth(1.5f);
                if(signal(s.id()))display.setBrightness(new Display.Brightness(15,15));
            }
            StringJoiner joined=new StringJoiner(";");
            for(Cell c:cells){
                joined.add(c.x()+","+c.y()+","+c.z());
                if(isFaro)continue;
                Interaction hit=w.spawn(new Location(w,c.x()+.5,c.y(),c.z()+.5),Interaction.class);markers.add(hit);
                hit.setInteractionWidth(RETRACTABLE.equals(s.id())?.55f:.98f);hit.setInteractionHeight(RETRACTABLE.equals(s.id())?.88f:.98f);hit.setResponsive(true);hit.setPersistent(true);
                hit.getPersistentDataContainer().set(rootKey,PersistentDataType.STRING,uuid);
                if(isVault||RETRACTABLE.equals(s.id())||signal(s.id()))hit.getPersistentDataContainer().set(idKey,PersistentDataType.STRING,s.id());
            }
            if(isFaro){
                Location center=new Location(w,anchor.getX()+2,anchor.getY(),anchor.getZ()+2);
                Interaction hit=w.spawn(center,Interaction.class);markers.add(hit);
                hit.setInteractionWidth(3.96f);hit.setInteractionHeight(3.96f);hit.setResponsive(false);hit.setPersistent(true);
                hit.getPersistentDataContainer().set(rootKey,PersistentDataType.STRING,uuid);
                hit.getPersistentDataContainer().set(idKey,PersistentDataType.STRING,LIGHTHOUSE);
            }
            display.getPersistentDataContainer().set(cellsKey,PersistentDataType.STRING,joined.toString());
            if(s.light()>0){
                Cell c=cells.get(0);for(Cell q:cells)if(q.x()==anchor.getX()&&q.z()==anchor.getZ()&&q.y()>=c.y())c=q;
                light=isFaro?w.getBlockAt(anchor.getX()+1,anchor.getY()+1,anchor.getZ()+1):w.getBlockAt(c.x(),c.y(),c.z());
                if(isFaro)c=new Cell(light.getX(),light.getY(),light.getZ());
                previous=light.getType();boolean water=previous==Material.WATER;
                light.setBlockData(Bukkit.createBlockData("minecraft:light[level="+s.light()+",waterlogged="+water+"]"),false);
                display.getPersistentDataContainer().set(lightKey,PersistentDataType.STRING,c.x()+","+c.y()+","+c.z()+","+previous.name());
            }
            if(isVault){
                createVaultBlocks(w,anchor,rotation,uuid,physical);
                ItemStack held=p.getInventory().getItemInMainHand();
                if(held.getAmount()==VAULT_COST)p.getInventory().setItemInMainHand(new ItemStack(Material.AIR));
                else held.setAmount(held.getAmount()-VAULT_COST);
                p.sendMessage("Boveda creada: 4 bloques, 54 espacios.");
            }
            // Other decorative furniture retains its original free-placement behavior.
            if(isFaro)registerLighthouse(display);
            if(!isVault&&!isFaro&&!SecurityAccess.isDevice(s.id())&&collisions.automatic()){
                int result=collisions.apply(display,s.id(),rotation);
                if(result<0)p.sendMessage(collisionMessage(result,collisions.kind(s.id())));
            }
            if(SecurityAccess.isDevice(s.id())&&!security.placed(p,display))throw new IllegalStateException("Security registry unavailable");
            return true;
        }catch(Exception ex){for(Block b:physical)b.setType(Material.AIR,false);if(display!=null){collisions.remove(display);display.remove();}for(Interaction m:markers)m.remove();if(light!=null&&previous!=null&&light.getType()==Material.LIGHT)light.setType(previous,false);getLogger().warning("Placement rollback: "+ex);p.sendMessage("No se pudo colocar esta pieza.");return false;}
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true) public void onPlace(PlayerInteractEvent e){
        if(e.getHand()!=EquipmentSlot.HAND||e.getAction()!=Action.RIGHT_CLICK_BLOCK)return;
        Block clicked=e.getClickedBlock();if(clicked==null)return;
        if(hatches.clickBlock(e,clicked)||doors.clickBlock(e,clicked)||bathrooms.clickBlock(e,clicked))return;
        Interaction vaultHit=vaultMarker(clicked);
        if(vaultHit!=null){e.setCancelled(true);useVault(e.getPlayer(),vaultHit);return;}
        if(protectedVaultBlock(clicked)){e.setCancelled(true);e.getPlayer().sendMessage("Acercate al centro de la boveda.");return;}
        Spec s=spec(e.getItem());if(s==null)return;
        if(AirMarineEngine.vehicleId(s.id())){e.setCancelled(true);airMarine.place(e.getPlayer(),clicked,e.getBlockFace(),e.getItem(),s.id());return;}
        if(CoupeEngine.vehicleId(s.id())){
            e.setCancelled(true);
            if(e.getBlockFace()!=BlockFace.UP){e.getPlayer().sendMessage("Coloca el coche sobre una superficie horizontal.");return;}
            coupes.place(e.getPlayer(),clicked,e.getItem(),s.id());return;
        }
        if(HatchEngine.isId(s.id())){
            if(e.getItem().getType()==Material.PAPER){e.setCancelled(true);hatches.upgradeHeld(e.getPlayer(),e.getItem(),s.id());}
            // A native trapdoor item must reach vanilla placement without cancellation.
            return;
        }
        e.setCancelled(true);Player p=e.getPlayer();BlockFace face=e.getBlockFace();
        if(s.mode().equals("wall")&&(face==BlockFace.UP||face==BlockFace.DOWN)){p.sendMessage("Coloca esta pieza sobre una pared.");return;}
        if(s.mode().equals("ceiling")&&face!=BlockFace.DOWN){p.sendMessage("Coloca esta luminaria bajo el techo.");return;}
        if((s.mode().equals("floor")||s.mode().equals("surface"))&&face!=BlockFace.UP){p.sendMessage("Coloca esta pieza sobre una superficie horizontal.");return;}
        double offset=0;
        if(s.mode().equals("surface")&&clicked.getType()==Material.BROWN_STAINED_GLASS)offset=-5.0/16.0;
        place(p,s,clicked.getRelative(face),s.mode().equals("wall")?wallTurn(face):turn(p.getLocation().getYaw()),offset);
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true) public void onFurnitureClick(PlayerInteractAtEntityEvent e){
        if(e.getHand()!=EquipmentSlot.HAND||!(e.getRightClicked() instanceof Interaction hit))return;
        String id=rootId(hit);if(id==null)return;e.setCancelled(true);Player p=e.getPlayer();
        interactFurniture(p,hit);
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true) public void onHatchClick(PlayerInteractEntityEvent e){
        if(e.getHand()!=EquipmentSlot.HAND||!(e.getRightClicked() instanceof Interaction hit)||!hatches.hatch(hit))return;
        e.setCancelled(true);hatches.interact(e.getPlayer(),hit);
    }
    private void interactFurniture(Player p,Interaction hit){
        String id=rootId(hit);if(id==null)return;
        if(bathrooms.owns(hit)){bathrooms.interact(p,hit);return;}
        ItemDisplay accessRoot=displayFor(hit);
        if(accessRoot!=null&&security.deviceClick(p,accessRoot))return;
        if(doors.secure(hit)){doors.interact(p,hit);return;}
        if(!p.hasPermission(PERM))return;
        if(hatches.hatch(hit)){hatches.interact(p,hit);return;}
        if(doors.door(hit)){doors.interact(p,hit);return;}
        if(VAULT.equals(hit.getPersistentDataContainer().get(idKey,PersistentDataType.STRING))){useVault(p,hit);return;}
        if(p.isSneaking()){removeFurniture(p,hit);return;}
        if(accessRoot!=null&&ambientLighting!=null&&ambientLighting.interact(p,accessRoot))return;
        String clickedId=hit.getPersistentDataContainer().get(idKey,PersistentDataType.STRING);
        if(signal(clickedId)){ItemDisplay signalDisplay=displayFor(hit);if(signalDisplay!=null)signalClick(signalDisplay);return;}
        if(RETRACTABLE.equals(clickedId)){
            ItemDisplay bollard=displayFor(hit);
            if(bollard!=null&&retractable(bollard))toggleBollard(p,hit,bollard);
            return;
        }
        Spec s=spec(p.getInventory().getItemInMainHand());if(s==null||!s.mode().equals("surface"))return;
        Entity root=Bukkit.getEntity(UUID.fromString(id));if(!(root instanceof ItemDisplay d))return;
        Integer top=d.getPersistentDataContainer().get(surfaceKey,PersistentDataType.INTEGER);if(top==null||top<=0){p.sendMessage("Esta pieza no es una superficie para accesorios.");return;}
        String a=d.getPersistentDataContainer().get(anchorKey,PersistentDataType.STRING);if(a==null)return;String[] pos=a.split(",");
        int y=Integer.parseInt(pos[1]);int level=(int)Math.ceil(top/16.0);Location target=hit.getLocation();
        Block b=p.getWorld().getBlockAt(target.getBlockX(),y+level,target.getBlockZ());
        place(p,s,b,turn(p.getLocation().getYaw()),top/16.0-level);
    }
    private void removeFurniture(Player p,Interaction hit){
        if(!p.hasPermission(PERM))return;String id=rootId(hit);if(id==null)return;Entity ent=Bukkit.getEntity(UUID.fromString(id));
        if(!(ent instanceof ItemDisplay d)){p.sendMessage("La pieza principal no está cargada. Acércate al centro.");return;}
        if(hatches.hatch(d)){hatches.remove(p,d);return;}
        if(doors.door(d)){doors.remove(p,d);return;}
        if(bathrooms.owns(d)){bathrooms.remove(p,d);return;}
        if(!security.canRemove(p,d))return;
        World w=d.getWorld();String cells=d.getPersistentDataContainer().get(cellsKey,PersistentDataType.STRING);if(cells==null)return;
        List<Cell> list=new ArrayList<>();for(String cell:cells.split(";")){String[] x=cell.split(",");Cell c=new Cell(Integer.parseInt(x[0]),Integer.parseInt(x[1]),Integer.parseInt(x[2]));if(!w.isChunkLoaded(Math.floorDiv(c.x(),16),Math.floorDiv(c.z(),16))){p.sendMessage("Acércate para cargar toda la pieza.");return;}list.add(c);}
        if(vault(d)){
            if(list.size()!=4){p.sendMessage("Boveda incompleta; no se retirara.");return;}
            List<org.bukkit.block.Chest> storage=new ArrayList<>();
            int barriers=0;
            for(Cell c:list){
                Block b=w.getBlockAt(c.x(),c.y(),c.z());
                org.bukkit.block.Chest chest=vaultChest(b,id);
                if(chest!=null)storage.add(chest);else if(b.getType()==Material.BARRIER)barriers++;
            }
            if(storage.size()!=2||barriers!=2){p.sendMessage("Boveda incompleta; no se retirara.");return;}
            for(org.bukkit.block.Chest chest:storage){
                if(!chest.getBlockInventory().isEmpty()){p.sendMessage("Vacia la boveda antes de retirarla.");return;}
                if(!chest.getInventory().getViewers().isEmpty()){p.sendMessage("Cierra la boveda antes de retirarla.");return;}
            }
            for(Cell c:list)w.getBlockAt(c.x(),c.y(),c.z()).setType(Material.AIR,false);
            ItemStack refund=item(specs.get(VAULT));refund.setAmount(VAULT_COST);
            for(ItemStack rest:p.getInventory().addItem(refund).values())w.dropItemNaturally(p.getLocation(),rest);
        }
        if(!security.removing(p,d))return;
        String light=d.getPersistentDataContainer().get(lightKey,PersistentDataType.STRING);
        if(light!=null){String[] x=light.split(",");Block b=w.getBlockAt(Integer.parseInt(x[0]),Integer.parseInt(x[1]),Integer.parseInt(x[2]));if(b.getType()==Material.LIGHT){Material prev=Material.matchMaterial(x[3]);if(prev!=null)b.setType(prev,false);}}
        for(Cell c:list){for(Entity e:w.getNearbyEntities(new Location(w,c.x()+.5,c.y()+.5,c.z()+.5),.51,.51,.51))if(e instanceof Interaction&&id.equals(rootId(e)))e.remove();}
        collisions.remove(d);d.remove();
    }
    private ItemDisplay displayFor(Entity ent){
        String id=rootId(ent);if(id==null)return null;
        try{Entity root=Bukkit.getEntity(UUID.fromString(id));return root instanceof ItemDisplay d?d:null;}catch(IllegalArgumentException ex){return null;}
    }
    private Interaction markerFor(Entity ent){
        if(ent instanceof Interaction hit&&rootId(hit)!=null)return hit;
        if(ent==null||!collisions.proxy(ent))return null;
        ItemDisplay d=displayFor(ent);if(d==null)return null;
        String id=rootId(d);
        Interaction best=null;double distance=Double.MAX_VALUE;
        for(Cell cell:vaultCells(d)){
            Location l=new Location(d.getWorld(),cell.x()+.5,cell.y()+.5,cell.z()+.5);
            for(Entity e:d.getWorld().getNearbyEntities(l,.51,.51,.51))if(e instanceof Interaction hit&&id.equals(rootId(hit))){
                double dist=hit.getLocation().distanceSquared(ent.getLocation());
                if(dist<distance){distance=dist;best=hit;}
            }
        }
        return best;
    }
    private Interaction targetMarker(Player p){
        Entity ent=p.getTargetEntity(6);Interaction hit=ent==null?null:markerFor(ent);
        if(hit!=null)return hit;
        Block block=p.getTargetBlockExact(6);
        if(block==null)return null;
        Interaction hatch=hatches.markerForBlock(block);if(hatch!=null)return hatch; Interaction door=doors.markerForBlock(block);return door!=null?door:bathrooms.markerForBlock(block);
    }
    private String collisionMessage(int result,String kind){
        if(result>0)return "Colision aplicada: "+result+" volumenes auxiliares.";
        if(result==0)return kind.equals("native")?"Esta pieza ya tiene colision nativa.":"Decoracion de paso libre; utiliza su hitbox de interaccion.";
        return switch(result){
            case -1->"La pieza ya tiene colision.";
            case -3->"Acercate para cargar toda la pieza.";
            case -4->"La colision intersecta un bloque real. No se modifico nada.";
            case -5->"Despeja el espacio y vuelve a aplicar la colision.";
            case -6->"Limite de 96 entidades de colision por chunk alcanzado.";
            default->"No se pudo activar la colision. La pieza original se conserva.";
        };
    }
    @EventHandler(priority=EventPriority.HIGHEST) public void proxyClick(PlayerInteractEntityEvent e){
        if(!collisions.proxy(e.getRightClicked()))return;
        e.setCancelled(true);if(e.getHand()!=EquipmentSlot.HAND)return;
        doProxyClick(e.getPlayer(),e.getRightClicked());
    }
    @EventHandler(priority=EventPriority.HIGHEST) public void proxyClickAt(PlayerInteractAtEntityEvent e){
        if(!collisions.proxy(e.getRightClicked()))return;
        e.setCancelled(true);if(e.getHand()!=EquipmentSlot.HAND)return;
        doProxyClick(e.getPlayer(),e.getRightClicked());
    }
    private void doProxyClick(Player p,Entity ent){
        long now=System.nanoTime();Long prior=proxyClicks.put(p.getUniqueId(),now);
        if(prior!=null&&now-prior<100_000_000L)return;
        Interaction i=markerFor(ent);if(i!=null)interactFurniture(p,i);
    }
    @EventHandler public void proxyQuit(PlayerQuitEvent e){proxyClicks.remove(e.getPlayer().getUniqueId());}
    @EventHandler(priority=EventPriority.HIGHEST) public void proxyDamage(EntityDamageEvent e){if(collisions.proxy(e.getEntity()))e.setCancelled(true);}
    @EventHandler(priority=EventPriority.HIGHEST) public void proxyMount(VehicleEnterEvent e){if(collisions.proxy(e.getVehicle()))e.setCancelled(true);}
    @EventHandler(priority=EventPriority.HIGHEST) public void proxyLeash(PlayerLeashEntityEvent e){if(collisions.proxy(e.getEntity()))e.setCancelled(true);}
    private void migrate(Player p){
        Block b=p.getTargetBlockExact(6);
        if(b==null){p.sendMessage("Apunta a un bloque de mueble antiguo.");return;}
        String id=legacy.get(b.getType());Spec s=id==null?null:specs.get(id);
        if(s==null){p.sendMessage("Ese bloque no tiene una conversion individual. Marmol y puerta requieren otra migracion.");return;}
        if(b.getBlockData() instanceof org.bukkit.block.data.Waterlogged water&&water.isWaterlogged()){
            p.sendMessage("No se migra una pieza sumergida. No se ha modificado nada.");return;
        }
        org.bukkit.block.data.BlockData previous=b.getBlockData().clone();
        double offset=(id.equals("ind_monitor_mesa_baja")||id.equals("ind_revistas_mesa_baja"))?-5.0/16.0:0;
        b.setType(Material.AIR,false);
        boolean success=false;
        try{success=place(p,s,b,0,offset);}finally{if(!success)b.setBlockData(previous,false);}
        if(success)p.sendMessage("Pieza convertida a identificador independiente. El resto de bloques no se ha modificado.");
    }
    @EventHandler(ignoreCancelled=true) public void blockPlaced(BlockPlaceEvent e){Block b=e.getBlockPlaced();if(occupied(b.getWorld(),new Cell(b.getX(),b.getY(),b.getZ()))){e.setCancelled(true);e.getPlayer().sendMessage("Retira primero el mueble NekoMC.");}}
    @EventHandler(ignoreCancelled=true) public void breakVault(BlockBreakEvent e){
        if(hatches.protectedBlock(e.getBlock())){e.setCancelled(true);e.getPlayer().sendMessage("Retira la trampilla con agachado + clic derecho.");return;}
        if(bathrooms.protectedBlock(e.getBlock())){e.setCancelled(true);e.getPlayer().sendMessage("Retira la pieza con agachado + clic derecho.");return;}
        if(doors.protectedBlock(e.getBlock())){e.setCancelled(true);e.getPlayer().sendMessage("Retira la puerta con agachado + clic derecho.");return;}
        if(protectedVaultBlock(e.getBlock())){e.setCancelled(true);e.getPlayer().sendMessage("Vacia la boveda y retirala con agachado + clic derecho.");}
    }
    @EventHandler(ignoreCancelled=true) public void entityBlast(EntityExplodeEvent e){e.blockList().removeIf(b->protectedVaultBlock(b)||doors.protectedBlock(b)||hatches.protectedBlock(b)||bathrooms.protectedBlock(b));}
    @EventHandler(ignoreCancelled=true) public void blockBlast(BlockExplodeEvent e){e.blockList().removeIf(b->protectedVaultBlock(b)||doors.protectedBlock(b)||hatches.protectedBlock(b)||bathrooms.protectedBlock(b));}
    @EventHandler(ignoreCancelled=true) public void damage(EntityDamageByEntityEvent e){if(e.getEntity() instanceof Interaction&&rootId(e.getEntity())!=null)e.setCancelled(true);}
}
