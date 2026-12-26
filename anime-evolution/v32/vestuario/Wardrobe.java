package nekomc.vestuario;

import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.components.EquippableComponent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

/** Original NekoMC opt-in free dressing prototype. Real equippables, no profile replacement. */
public final class Wardrobe extends JavaPlugin implements Listener,TabExecutor {
    private static final String PERM="nekomc.vestuario";
    private static final String[] IDS={"bruma","solar","duna","violeta","noche","puerto"};
    private static final String[] NAMES={"Bruma","Solar","Duna","Violeta","Noche","Puerto"};
    private static final String[] DESC={"Tech bomber / cargo","Varsity / denim","Sobrecamisa / cargo","Hoodie / jogger","Chaqueta utilitaria / recto","Varsity / chino"};
    private static final String[] PARTS={"chest","legs","feet"};
    private static final String[] PART_NAMES={"Chaqueta","Pantalón","Zapatillas"};
    private static final EquipmentSlot[] SLOTS={EquipmentSlot.CHEST,EquipmentSlot.LEGS,EquipmentSlot.FEET};
    private NamespacedKey ownedKey,lastKey;
    private static final NamespacedKey ROOT=Objects.requireNonNull(NamespacedKey.fromString("nekomccatalog:root"));
    private static final NamespacedKey FURNITURE=Objects.requireNonNull(NamespacedKey.fromString("nekomccatalog:furniture_id"));
    private final class FittingRoom implements InventoryHolder {
        final UUID owner; final Inventory inv;
        FittingRoom(Player p){owner=p.getUniqueId();inv=Bukkit.createInventory(this,45,Component.text("Vestuario NekoMC",NamedTextColor.DARK_AQUA));}
        @Override public Inventory getInventory(){return inv;}
    }
    @Override public void onEnable(){
        ownedKey=new NamespacedKey(this,"garment");
        lastKey=new NamespacedKey(this,"last_outfit");
        getServer().getPluginManager().registerEvents(this,this);
        PluginCommand cmd=Objects.requireNonNull(getCommand("vestuario"));
        cmd.setExecutor(this);cmd.setTabCompleter(this);
    }
    @Override public void onDisable(){
        for(Player p:Bukkit.getOnlinePlayers())if(p.getOpenInventory().getTopInventory().getHolder() instanceof FittingRoom)p.closeInventory();
    }
    private static boolean empty(ItemStack stack){return stack==null||stack.getType().isAir();}
    private NamespacedKey key(String id){return Objects.requireNonNull(NamespacedKey.fromString("nekomc:vestuario/"+id));}
    private ItemStack garment(int choice,int part,boolean preview){
        String id=WardrobeRules.id(IDS[choice],PARTS[part]);
        ItemStack item=new ItemStack(Material.PAPER);
        ItemMeta meta=item.getItemMeta();
        meta.setItemModel(key(id));meta.setMaxStackSize(1);
        meta.displayName(Component.text(preview?NAMES[choice]:PART_NAMES[part]+" "+NAMES[choice],NamedTextColor.AQUA));
        if(preview)meta.lore(List.of(Component.text(DESC[choice],NamedTextColor.GRAY),Component.text("Clic izquierdo para vestir el conjunto.",NamedTextColor.YELLOW)));
        else {
            EquippableComponent eq=meta.getEquippable();eq.setSlot(SLOTS[part]);eq.setModel(key(id));
            eq.setAllowedEntities(EntityType.PLAYER);eq.setDispensable(false);eq.setSwappable(false);
            eq.setDamageOnHurt(false);eq.setEquipOnInteract(false);eq.setCanBeSheared(false);
            meta.setEquippable(eq);
            meta.getPersistentDataContainer().set(ownedKey,PersistentDataType.STRING,id);
            meta.lore(List.of(Component.text("Prenda de rol. Sin bonificación defensiva.",NamedTextColor.GRAY),
                          Component.text("Usa /vestuario quitar para retirarla.",NamedTextColor.GRAY)));
        }
        item.setItemMeta(meta);return item;
    }
    private ItemStack partPreview(Player p,int choice,int part){
        ItemStack item=garment(choice,part,true);ItemMeta m=item.getItemMeta();
        m.displayName(Component.text(PART_NAMES[part]+" "+NAMES[choice],NamedTextColor.AQUA));
        ItemStack current=existing(p)[part];
        String id=WardrobeRules.id(IDS[choice],PARTS[part]);
        boolean active=owned(current,PARTS[part])&&id.equals(garmentId(current));
        m.lore(List.of(Component.text(DESC[choice],NamedTextColor.GRAY),
                       Component.text(active?"Puesta en tu personaje.":"Clic para probar solo esta prenda.",active?NamedTextColor.GREEN:NamedTextColor.YELLOW)));
        item.setItemMeta(m);return item;
    }
    private ItemStack label(Material material,String text,NamedTextColor color){
        ItemStack item=new ItemStack(material);ItemMeta m=item.getItemMeta();
        m.displayName(Component.text(text,color));item.setItemMeta(m);return item;
    }
    private String garmentId(ItemStack s){
        return empty(s)||!s.hasItemMeta()?null:s.getItemMeta().getPersistentDataContainer().get(ownedKey,PersistentDataType.STRING);
    }
    private boolean owned(ItemStack item,String slot){
        if(empty(item)||item.getType()!=Material.PAPER||!item.hasItemMeta())return false;
        ItemMeta m=item.getItemMeta();String id=m.getPersistentDataContainer().get(ownedKey,PersistentDataType.STRING);
        return WardrobeRules.validGarment(id,slot)&&key(id).equals(m.getItemModel());
    }
    private boolean owned(ItemStack item){for(String slot:PARTS)if(owned(item,slot))return true;return false;}
    private WardrobeRules.Status status(ItemStack item,String slot){return empty(item)?WardrobeRules.Status.EMPTY:owned(item,slot)?WardrobeRules.Status.OWN:WardrobeRules.Status.OTHER;}
    private ItemStack[] existing(Player p){
        PlayerInventory i=p.getInventory();return new ItemStack[]{i.getChestplate(),i.getLeggings(),i.getBoots()};
    }
    private void set(Player p,ItemStack[] x){
        PlayerInventory i=p.getInventory();i.setChestplate(x[0]);i.setLeggings(x[1]);i.setBoots(x[2]);
    }
    private void setOne(Player p,int part,ItemStack item){
        PlayerInventory i=p.getInventory();
        if(part==0)i.setChestplate(item);
        else if(part==1)i.setLeggings(item);
        else if(part==2)i.setBoots(item);
        else throw new IllegalArgumentException("Slot de ropa inválido");
    }
    private void refreshLastOutfit(Player p){
        ItemStack[] x=existing(p);String[] ids=new String[3];
        for(int i=0;i<3;i++)if(owned(x[i],PARTS[i]))ids[i]=garmentId(x[i]);
        String uniform=WardrobeRules.uniformSet(ids[0],ids[1],ids[2]);
        if(uniform==null)p.getPersistentDataContainer().remove(lastKey);
        else p.getPersistentDataContainer().set(lastKey,PersistentDataType.STRING,uniform);
    }
    private boolean dressPart(Player p,int choice,int part){
        ItemStack prior=existing(p)[part];
        if(!WardrobeRules.canReplace(status(prior,PARTS[part]))){
            p.sendMessage(Component.text("Retira primero tu equipo de esa ranura. No se ha modificado ninguna otra pieza.",NamedTextColor.RED));return false;
        }
        ItemStack next=garment(choice,part,false);
        try{setOne(p,part,next);}catch(RuntimeException e){setOne(p,part,prior);throw e;}
        refreshLastOutfit(p);
        p.sendMessage(Component.text(PART_NAMES[part]+" "+NAMES[choice]+" puesta/o.",NamedTextColor.GREEN));
        return true;
    }
    private boolean undressPart(Player p,int part){
        ItemStack current=existing(p)[part];
        if(!owned(current,PARTS[part])){
            p.sendMessage(Component.text("No llevas una prenda NekoMC en esa ranura.",NamedTextColor.GRAY));return false;
        }
        setOne(p,part,null);refreshLastOutfit(p);
        p.sendMessage(Component.text(PART_NAMES[part]+" NekoMC retirada/o.",NamedTextColor.GRAY));return true;
    }
    private int parsePart(String part){
        return switch(part.toLowerCase(Locale.ROOT)){
            case "chaqueta","chest"->0;
            case "pantalon","pantalón","legs"->1;
            case "zapatillas","feet"->2;
            default->-1;
        };
    }
    private boolean dress(Player p,int choice){
        ItemStack[] old=existing(p);
        if(!WardrobeRules.canDress(status(old[0],PARTS[0]),status(old[1],PARTS[1]),status(old[2],PARTS[2]))){
            p.sendMessage(Component.text("Retira primero tu armadura de torso, piernas y pies. No se ha modificado ninguna pieza.",NamedTextColor.RED));return false;
        }
        ItemStack[] next={garment(choice,0,false),garment(choice,1,false),garment(choice,2,false)};
        try{set(p,next);}catch(RuntimeException e){set(p,old);throw e;}
        p.getPersistentDataContainer().set(lastKey,PersistentDataType.STRING,IDS[choice]);
        p.sendMessage(Component.text("Conjunto "+NAMES[choice]+" puesto. Tu cara y skin original no se modifican.",NamedTextColor.GREEN));
        return true;
    }
    private void undress(Player p){
        ItemStack[] now=existing(p);boolean changed=false;
        for(int i=0;i<3;i++)if(owned(now[i],PARTS[i])){now[i]=null;changed=true;}
        if(changed)set(p,now);
        // Recover a try-on garment displaced by vanilla gear swaps without touching other belongings.
        PlayerInventory inv=p.getInventory();
        ItemStack[] storage=inv.getStorageContents();boolean storageChanged=false;
        for(int i=0;i<storage.length;i++)if(owned(storage[i])){storage[i]=null;storageChanged=true;}
        if(storageChanged){inv.setStorageContents(storage);changed=true;}
        if(owned(inv.getItemInOffHand())){inv.setItemInOffHand(null);changed=true;}
        if(owned(inv.getHelmet())){inv.setHelmet(null);changed=true;}
        if(owned(p.getItemOnCursor())){p.setItemOnCursor(null);changed=true;}
        p.getPersistentDataContainer().remove(lastKey);
        p.sendMessage(Component.text(changed?"Prendas NekoMC retiradas.":"No llevas prendas del probador.",NamedTextColor.GRAY));
    }
    private void open(Player p){
        if(!p.hasPermission(PERM)){p.sendMessage(Component.text("No tienes acceso al vestuario.",NamedTextColor.RED));return;}
        if(p.getOpenInventory().getTopInventory().getHolder() instanceof FittingRoom)return;
        FittingRoom holder=new FittingRoom(p);
        refreshGui(p,holder);
        p.openInventory(holder.inv);
    }
    private void refreshGui(Player p,FittingRoom h){
        h.inv.setItem(0,label(Material.PAPER,"Conjuntos completos",NamedTextColor.GOLD));
        for(int i=0;i<3;i++)h.inv.setItem((i+1)*9,label(Material.PAPER,PART_NAMES[i],NamedTextColor.GOLD));
        for(int i=0;i<6;i++){
            h.inv.setItem(i+1,garment(i,0,true));
            for(int part=0;part<3;part++)h.inv.setItem((part+1)*9+i+1,partPreview(p,i,part));
        }
        h.inv.setItem(36,label(Material.PAPER,"Retirar",NamedTextColor.GRAY));
        for(int part=0;part<3;part++)h.inv.setItem(37+part,label(Material.BARRIER,"Quitar "+PART_NAMES[part],NamedTextColor.RED));
        h.inv.setItem(40,label(Material.BARRIER,"Quitar todas las prendas NekoMC",NamedTextColor.RED));
        h.inv.setItem(42,label(Material.PAPER,"Cierra el menú para ver tu ropa",NamedTextColor.GRAY));
    }
    @Override public boolean onCommand(CommandSender sender,Command cmd,String label,String[] args){
        if(!(sender instanceof Player p)){sender.sendMessage("Este comando necesita un jugador conectado.");return true;}
        if(!p.hasPermission(PERM))return true;
        if(args.length==0){open(p);return true;}
        if(args.length==1&&args[0].equalsIgnoreCase("quitar")){undress(p);return true;}
        if(args.length==2&&args[0].equalsIgnoreCase("quitar")){
            int part=parsePart(args[1]);if(part>=0){undressPart(p,part);return true;}
        }
        if(args.length==3&&args[0].equalsIgnoreCase("prenda")){
            int part=parsePart(args[1]);
            if(part>=0)for(int i=0;i<IDS.length;i++)if(IDS[i].equalsIgnoreCase(args[2])){dressPart(p,i,part);return true;}
        }
        if(args.length==2&&args[0].equalsIgnoreCase("poner")){
            for(int i=0;i<IDS.length;i++)if(IDS[i].equalsIgnoreCase(args[1])){dress(p,i);return true;}
        }
        p.sendMessage(Component.text("/vestuario | poner <conjunto> | prenda <chaqueta|pantalon|zapatillas> <conjunto> | quitar [prenda]",NamedTextColor.YELLOW));return true;
    }
    @Override public List<String> onTabComplete(CommandSender sender,Command cmd,String alias,String[] args){
        if(args.length==1)return List.of("poner","prenda","quitar");
        if(args.length==2&&args[0].equalsIgnoreCase("poner"))return List.of(IDS);
        if(args.length==2&&(args[0].equalsIgnoreCase("prenda")||args[0].equalsIgnoreCase("quitar")))return List.of("chaqueta","pantalon","zapatillas");
        if(args.length==3&&args[0].equalsIgnoreCase("prenda"))return List.of(IDS);
        return List.of();
    }
    @EventHandler(priority=EventPriority.LOW,ignoreCancelled=true)
    public void terminal(PlayerInteractAtEntityEvent e){
        if(e.getHand()!=EquipmentSlot.HAND||e.getPlayer().isSneaking()||!(e.getRightClicked() instanceof Interaction hit))return;
        if(!e.getPlayer().hasPermission(PERM)||hit.getLocation().distanceSquared(e.getPlayer().getLocation())>25)return;
        String id=hit.getPersistentDataContainer().get(ROOT,PersistentDataType.STRING);if(id==null)return;
        try{
            Entity root=Bukkit.getEntity(UUID.fromString(id));
            if(!(root instanceof ItemDisplay d)||d.getWorld()!=hit.getWorld()||d.getLocation().distanceSquared(hit.getLocation())>9)return;
            if(!"ropa_terminal".equals(d.getPersistentDataContainer().get(FURNITURE,PersistentDataType.STRING)))return;
            e.setCancelled(true);open(e.getPlayer());
        }catch(IllegalArgumentException ignored){}
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void guiClick(InventoryClickEvent e){
        if(e.getView().getTopInventory().getHolder() instanceof FittingRoom h){
            e.setCancelled(true);
            if(!(e.getWhoClicked() instanceof Player p)||!h.owner.equals(p.getUniqueId())||e.getClick()!=ClickType.LEFT)return;
            int slot=e.getRawSlot(),row=slot/9,col=slot%9;
            boolean pick=slot>=0&&row>=0&&row<=3&&col>=1&&col<=6;
            if(!pick&&(slot<37||slot>40))return;
            Bukkit.getScheduler().runTask(this,()->{
                if(!p.isOnline()||!p.hasPermission(PERM)||p.getOpenInventory().getTopInventory().getHolder()!=h)return;
                if(slot==40){undress(p);refreshGui(p,h);}
                else if(slot>=37&&slot<=39){if(undressPart(p,slot-37))refreshGui(p,h);}
                else if(row==0){if(dress(p,col-1))refreshGui(p,h);}
                else if(dressPart(p,col-1,row-1))refreshGui(p,h);
            });
            return;
        }
        // Free try-on garments are not tradable inventory commodities (paper carrier).
        if(owned(e.getCurrentItem())||owned(e.getCursor())){e.setCancelled(true);return;}
        if(e.getWhoClicked() instanceof Player p){
            if(e.getHotbarButton()>=0&&owned(p.getInventory().getItem(e.getHotbarButton())))e.setCancelled(true);
            if(e.getClick()==ClickType.SWAP_OFFHAND&&owned(p.getInventory().getItemInOffHand()))e.setCancelled(true);
        }
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void guiDrag(InventoryDragEvent e){
        if(e.getView().getTopInventory().getHolder() instanceof FittingRoom||owned(e.getOldCursor()))e.setCancelled(true);
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void noDrop(PlayerDropItemEvent e){if(owned(e.getItemDrop().getItemStack()))e.setCancelled(true);}
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void noEquipSwap(PlayerInteractEvent e){
        if(!e.getAction().isRightClick())return;
        ItemStack item=e.getItem();if(empty(item))return;
        ItemMeta m=item.getItemMeta();
        EquipmentSlot slot=m.hasEquippable()?m.getEquippable().getSlot():null;
        // Bukkit ItemMeta can omit default components on native gear. Recognize base gear too.
        if(slot==null){
            String material=item.getType().name();
            if(material.endsWith("_CHESTPLATE")||material.equals("ELYTRA"))slot=EquipmentSlot.CHEST;
            else if(material.endsWith("_LEGGINGS"))slot=EquipmentSlot.LEGS;
            else if(material.endsWith("_BOOTS"))slot=EquipmentSlot.FEET;
        }
        if(slot==null)return;
        ItemStack[] current=existing(e.getPlayer());
        for(int i=0;i<3;i++)if(SLOTS[i]==slot&&owned(current[i],PARTS[i])){
            e.setCancelled(true);e.getPlayer().sendMessage(Component.text("Usa /vestuario quitar antes de ponerte armadura.",NamedTextColor.YELLOW));return;
        }
    }
    @EventHandler(priority=EventPriority.HIGHEST)
    public void death(PlayerDeathEvent e){if(!e.getKeepInventory())e.getDrops().removeIf(this::owned);}
}
