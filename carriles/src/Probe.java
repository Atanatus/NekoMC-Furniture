package nekomc.carriles;
import java.util.*;
import org.bukkit.Material;
public class Probe {
  static void ok(boolean b){if(!b)throw new AssertionError();}
  public static void main(String[] args) {
    var r=new Carriles.Lane(-10,62,-7,-7,7);
    ok(r.valid()&&r.aligned(Carriles.Dir.NORTE)&&r.aligned(Carriles.Dir.SUR)&&!r.aligned(Carriles.Dir.OESTE));
    ok(new HashSet<>(r.corners()).size()==4 && r.corners().stream().allMatch(v->v.y()==61));
    ok(!new Carriles.Lane(0,62,0,0,8).valid());
    ok(!new Carriles.Lane(0,62,0,127,127).valid());
    ok(Carriles.Dir.from(Material.LIME_GLAZED_TERRACOTTA)==Carriles.Dir.OESTE);
    ok(!Carriles.replaceable(Material.WATER)&&!Carriles.replaceable(Material.BEDROCK)&&!Carriles.replaceable(Material.CHEST));
    System.out.println("PASS: lane axes, four unique underground corners, bounds, marker decoding, protected blocks");
  }
}

