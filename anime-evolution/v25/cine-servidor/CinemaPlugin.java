package nekomc.cinema;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.event.server.PluginDisableEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.plugin.messaging.PluginMessageListener;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.NamedTextColor;
import java.util.*;
public final class CinemaPlugin extends JavaPlugin implements Listener,PluginMessageListener {
 static final String HELLO="nekomc:cinema_hello",STATE="nekomc:cinema_state";
 static final NamespacedKey ROOT=new NamespacedKey("nekomccatalog","root"),ID=new NamespacedKey("nekomccatalog","furniture_id");
 final CinemaLogic.Timeline timeline=new CinemaLogic.Timeline();
 final Map<UUID,Long> sequence=new HashMap<>(),lastHello=new HashMap<>(),lastClick=new HashMap<>();
 final Set<UUID> viewers=new HashSet<>();
 CinemaLogic.Bounds room;final long origin=System.nanoTime();
 long now(){return Math.max(0,(System.nanoTime()-origin)/1_000_000);}
 @Override public void onEnable(){
  var conf=getConfig();
  if(conf.contains("room.world"))try{
   room=new CinemaLogic.Bounds(UUID.fromString(conf.getString("room.world","")),conf.getInt("room.x1"),conf.getInt("room.y1"),conf.getInt("room.z1"),conf.getInt("room.x2"),conf.getInt("room.y2"),conf.getInt("room.z2"));
  }catch(RuntimeException e){getLogger().warning("Sala guardada no valida; configure e intente otra vez.");}
  getServer().getMessenger().registerIncomingPluginChannel(this,HELLO,this);getServer().getMessenger().registerOutgoingPluginChannel(this,STATE);
  getServer().getPluginManager().registerEvents(this,this);
  getServer().getScheduler().runTaskTimer(this,this::tick,20,20);
 }
 @Override public void onDisable(){viewers.clear();sequence.clear();lastHello.clear();lastClick.clear();getServer().getMessenger().unregisterIncomingPluginChannel(this);getServer().getMessenger().unregisterOutgoingPluginChannel(this);}
 boolean inside(Player p){if(room==null)return false;var l=p.getLocation();return room.contains(p.getWorld().getUID(),l.getX(),l.getY(),l.getZ());}
 void send(Player p,boolean visible){
  if(!p.isOnline()||!p.getListeningPluginChannels().contains(STATE))return;
  long seq=sequence.merge(p.getUniqueId(),1L,Long::sum);
  p.sendPluginMessage(this,STATE,timeline.packet(seq,now(),System.currentTimeMillis(),visible));
 }
 void tick(){
  for(UUID id:List.copyOf(viewers)){
   Player p=Bukkit.getPlayer(id);
   if(p==null||!p.isOnline()){viewers.remove(id);sequence.remove(id);lastHello.remove(id);continue;}
   if(!inside(p)){send(p,false);viewers.remove(id);continue;}
  }
 }
 void broadcast(){tick();for(UUID id:List.copyOf(viewers)){Player p=Bukkit.getPlayer(id);if(p!=null&&inside(p))send(p,true);}}
 @Override public void onPluginMessageReceived(String channel,Player player,byte[] message){
  if(!HELLO.equals(channel)||!CinemaLogic.hello(message))return;
  if(!Bukkit.isPrimaryThread()){getServer().getScheduler().runTask(this,()->hello(player));return;}hello(player);
 }
 void hello(Player p){
  if(!p.isOnline()||!inside(p)||!p.hasPermission("nekomc.cinema.use"))return;
  long now=now();Long prev=lastHello.get(p.getUniqueId());if(prev!=null&&now-prev<500)return;
  lastHello.put(p.getUniqueId(),now);
  if(!viewers.contains(p.getUniqueId())&&viewers.size()>=CinemaLogic.MAX_VIEWERS){p.sendMessage("Sala de cine llena.");return;}
  viewers.add(p.getUniqueId());send(p,true);
 }
 @EventHandler public void quit(PlayerQuitEvent e){UUID id=e.getPlayer().getUniqueId();viewers.remove(id);sequence.remove(id);lastHello.remove(id);lastClick.remove(id);}
 @EventHandler public void changeWorld(PlayerChangedWorldEvent e){if(viewers.remove(e.getPlayer().getUniqueId()))send(e.getPlayer(),false);}
 @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=false)
 public void terminal(PlayerInteractEntityEvent e){
  Player p=e.getPlayer();if(e.getHand()!=EquipmentSlot.HAND||p.isSneaking()||!inside(p)||!p.hasPermission("nekomc.cinema.use"))return;
  Entity clicked=e.getRightClicked();String root=clicked.getPersistentDataContainer().get(ROOT,PersistentDataType.STRING);if(root==null)return;
  Entity display;try{display=Bukkit.getEntity(UUID.fromString(root));}catch(RuntimeException ex){return;}
  if(!(display instanceof ItemDisplay)||!display.getWorld().equals(p.getWorld())||display.getLocation().distanceSquared(p.getLocation())>25||!"cine_terminal".equals(display.getPersistentDataContainer().get(ID,PersistentDataType.STRING)))return;
  Long last=lastClick.get(p.getUniqueId());long at=now();if(last!=null&&at-last<400)return;lastClick.put(p.getUniqueId(),at);menu(p);
 }
 void menu(Player p){
  p.sendMessage(Component.text("NEKOMC | Cine: "+(timeline.video==null?"sin proyeccion":timeline.playing?"en reproduccion":"en pausa"),NamedTextColor.GOLD));
  if(p.hasPermission("nekomc.cinema.manage")){
   p.sendMessage(Component.text("[Seleccionar video de YouTube]",NamedTextColor.AQUA).clickEvent(ClickEvent.suggestCommand("/cine poner ")));
   p.sendMessage(Component.text("[Reproducir]",NamedTextColor.GREEN).clickEvent(ClickEvent.runCommand("/cine play")).append(Component.text("   [Pausa]",NamedTextColor.YELLOW).clickEvent(ClickEvent.runCommand("/cine pausa"))).append(Component.text("   [Finalizar]",NamedTextColor.RED).clickEvent(ClickEvent.runCommand("/cine parar"))));
  }
  p.sendMessage(Component.text("Cliente NekoMC Cinema: usa /nekocineprobe join cuando este disponible.",NamedTextColor.GRAY));
  if(timeline.video!=null)p.sendMessage(Component.text("[Abrir en YouTube (opcional, navegador externo)]",NamedTextColor.AQUA).clickEvent(ClickEvent.openUrl("https://www.youtube.com/watch?v="+timeline.video)));
 }
 @Override public boolean onCommand(CommandSender who,Command c,String alias,String[] a){
  if(!(who instanceof Player p)||!p.hasPermission("nekomc.cinema.use"))return true;
  String op=a.length==0?"menu":a[0].toLowerCase(Locale.ROOT);
  if(op.equals("configurar")){
   if(!p.hasPermission("nekomc.cinema.manage"))return true;
   if(a.length!=7){p.sendMessage("/cine configurar x1 y1 z1 x2 y2 z2");return true;}
   try{
    int[] n=new int[6];for(int i=0;i<6;i++)n[i]=Integer.parseInt(a[i+1]);
    var next=new CinemaLogic.Bounds(p.getWorld().getUID(),Math.min(n[0],n[3]),Math.min(n[1],n[4]),Math.min(n[2],n[5]),Math.max(n[0],n[3]),Math.max(n[1],n[4]),Math.max(n[2],n[5]));
    if(next.y1()<p.getWorld().getMinHeight()||next.y2()>=p.getWorld().getMaxHeight())throw new IllegalArgumentException("Fuera del mundo");
    for(UUID id:List.copyOf(viewers)){Player q=Bukkit.getPlayer(id);if(q!=null)send(q,false);}viewers.clear();
    room=next;var cfg=getConfig();cfg.set("room.world",next.world().toString());cfg.set("room.x1",next.x1());cfg.set("room.y1",next.y1());cfg.set("room.z1",next.z1());cfg.set("room.x2",next.x2());cfg.set("room.y2",next.y2());cfg.set("room.z2",next.z2());saveConfig();p.sendMessage("Sala configurada.");
   }catch(RuntimeException ex){p.sendMessage("Limites no validos.");}return true;
  }
  if(op.equals("salir")){if(viewers.remove(p.getUniqueId()))send(p,false);p.sendMessage("Has salido de la sesion.");return true;}
  if(!inside(p)){p.sendMessage("Entra en la sala de cine.");return true;}
  if(op.equals("menu")||op.equals("estado")||op.equals("ver")){menu(p);return true;}
  if(!p.hasPermission("nekomc.cinema.manage")){p.sendMessage("Solo el encargado controla la proyeccion.");return true;}
  try{
   switch(op){
    case "poner"->{if(a.length!=2)throw new IllegalArgumentException("/cine poner ID-o-URL");timeline.cue(a[1],now());}
    case "play"->timeline.play(now());
    case "pausa"->timeline.pause(now());
    case "parar"->timeline.stop(now());
    case "ir"->{if(a.length!=2)throw new IllegalArgumentException("/cine ir segundos");long sec=Long.parseLong(a[1]);if(sec<0||sec>7200)throw new IllegalArgumentException("0..7200 segundos");timeline.seek(sec*1000,now());}
    default->{menu(p);return true;}
   }
   broadcast();menu(p);
  }catch(RuntimeException ex){p.sendMessage("No se pudo ejecutar: "+(ex.getMessage()==null?"comando invalido":ex.getMessage()));}
  return true;
 }
}

