package nekomc.vida;
import java.util.*;
import org.bukkit.Material;
public class Probe {
  static void check(boolean b){if(!b)throw new AssertionError();}
  public static void main(String[] args) throws Exception {
    var rs=Vida.parse(Vida.class.getResourceAsStream("/routes.csv"));
    check(rs.size()==111);
    var counts=new EnumMap<Vida.Zone,Integer>(Vida.Zone.class);
    Set<String> seen=new HashSet<>();
    for(var r:rs){
      counts.merge(r.zone(),1,Integer::sum);
      check(r.contains(r.x1(),63,r.z1()));
      check(r.contains(r.x2(),63,r.z2()));
      check(!r.contains(r.x2(),62,r.z2()));
      check(!r.contains(r.x2()+1,63,r.z2()+1));
      check(!r.zone().floor.contains(Material.PETRIFIED_OAK_SLAB));
      for(int i=0;i<=r.len();i++){
        int x=r.x1()+(r.x1()==r.x2()?0:i), z=r.z1()+(r.z1()==r.z2()?0:i);
        check(seen.add(x+":"+z));
      }
    }
    check(counts.get(Vida.Zone.puerto)==76 && counts.get(Vida.Zone.faro)==6 && counts.get(Vida.Zone.barrio)==22 && counts.get(Vida.Zone.puente)==7);
    check(Vida.CAP==10);
    System.out.println("PASS routes, bounds, unique cells ("+seen.size()+"), four zones, asphalt exclusion, global cap");
  }
}

