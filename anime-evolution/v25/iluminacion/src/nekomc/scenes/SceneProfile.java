package nekomc.scenes;
import java.util.*;

final class SceneProfile {
    enum Zone { ATRIO, ACUARIO, CINE, PASILLOS, TIENDAS, TERRAZAS, PARKING, SALIDA, RESTAURANTE }
    enum Mode { AUTO, DIA, NOCHE, BASE }
    private static final Map<Zone,int[]> LEVELS=Map.of(
        Zone.ATRIO,new int[]{10,14}, Zone.ACUARIO,new int[]{10,12}, Zone.CINE,new int[]{12,12},
        Zone.PASILLOS,new int[]{12,13}, Zone.TIENDAS,new int[]{13,14}, Zone.TERRAZAS,new int[]{8,13},
        Zone.PARKING,new int[]{13,13}, Zone.SALIDA,new int[]{15,15}, Zone.RESTAURANTE,new int[]{12,14});
    static boolean night(long t){t=Math.floorMod(t,24000);return t>=13000&&t<23000;}
    static int desired(Zone z,Mode mode,boolean cine,long time,int base) {
        if(base<1||base>15)throw new IllegalArgumentException("base");
        if(mode==Mode.BASE)return base;
        if(cine&&z==Zone.CINE)return Math.min(base,6);
        int[] v=LEVELS.get(z);
        return Math.min(base,v[mode==Mode.NOCHE||mode==Mode.AUTO&&night(time)?1:0]);
    }
    static int next(int current,int target){return current+Integer.compare(target,current);}
    static Map<String,Integer> models(){
        Map<String,Integer> r=new HashMap<>();
        for(String c:List.of("warm","neutral","cool","rgb")){
            r.put("luz_lineal_"+c,13);r.put("luz_neon_"+c,11);r.put("luz_wash_"+c,11);
            r.put("luz_spot_"+c,12);r.put("luz_downlight_"+c,14);
        }
        r.put("luz_matriz_rgb",10);r.put("luz_estrellas",5);r.put("luz_halo_violeta",10);
        r.put("luz_moving_rgb",12);r.put("luz_beam_blue",9);r.put("luz_laser_green",5);
        r.put("luz_aplique_brass",12);r.put("luz_peldano_amber",7);r.put("luz_lightbox_warm",13);
        r.put("luz_flood_cool",15);r.put("luz_mast_dual",15);r.put("luz_boulevard",15);r.put("luz_uplight_rgb",9);
        r.put("luz_tunel_amber",12);r.put("luz_chandelier_warm",15);
        for(String c:List.of("amber","blue","red"))r.put("luz_emergencia_"+c,8);
        r.put("luz_mesa_casino",9);return Collections.unmodifiableMap(r);
    }
    static Zone zone(String z){return Zone.valueOf(z.toUpperCase(Locale.ROOT));}
    static boolean validFixture(Zone z,String model){
        if(!models().containsKey(model))return false;
        // Never animate safety luminaires. Only explicitly named modes and groups.
        return !model.startsWith("luz_emergencia_")&&!model.startsWith("luz_laser_");
    }
}

