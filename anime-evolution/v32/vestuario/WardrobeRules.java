package nekomc.vestuario;

import java.util.Set;

public final class WardrobeRules {
    private static final Set<String> SETS=Set.of("bruma","solar","duna","violeta","noche","puerto");
    private static final Set<String> SLOTS=Set.of("chest","legs","feet");
    private WardrobeRules(){}
    static boolean validId(String id){return id!=null&&SETS.contains(id);}
    static boolean validSlot(String slot){return slot!=null&&SLOTS.contains(slot);}
    static String id(String choice,String slot){
        if(!validId(choice)||!validSlot(slot))throw new IllegalArgumentException("Conjunto o slot inválido");
        return choice+"_"+slot;
    }
    static boolean validGarment(String id,String slot){
        if(id==null||!validSlot(slot))return false;
        int split=id.lastIndexOf('_');
        return split>0&&validId(id.substring(0,split))&&id.substring(split+1).equals(slot);
    }
    enum Status {EMPTY,OWN,OTHER}
    static boolean canDress(Status chest,Status legs,Status feet){
        return chest!=null&&legs!=null&&feet!=null&&chest!=Status.OTHER&&legs!=Status.OTHER&&feet!=Status.OTHER;
    }
    // A single garment may replace only an empty slot or a previous NekoMC try-on garment.
    static boolean canReplace(Status status){return status==Status.EMPTY||status==Status.OWN;}
    static String uniformSet(String chest,String legs,String feet){
        if(!validGarment(chest,"chest")||!validGarment(legs,"legs")||!validGarment(feet,"feet"))return null;
        String id=chest.substring(0,chest.lastIndexOf('_'));
        return id( id,"legs").equals(legs)&&id(id,"feet").equals(feet)?id:null;
    }
    public static void main(String[] args) {
        int n=0;
        for(String set:SETS)for(String slot:SLOTS){
            if(!validGarment(id(set,slot),slot))throw new AssertionError(set);n++;
            for(String other:SLOTS)if(!other.equals(slot)){
                if(validGarment(id(set,slot),other))throw new AssertionError("wrong slot");n++;
            }
        }
        for(String fake:new String[]{"../bruma_chest","","nekomc:bruma_chest","bruma_bad","Bruma_chest","unknown_chest","bruma_chest_chest",null}){
            if(validGarment(fake,"chest"))throw new AssertionError("invalid accepted");n++;
        }
        for(Status a:Status.values())for(Status b:Status.values())for(Status c:Status.values()){
            boolean expected=a!=Status.OTHER&&b!=Status.OTHER&&c!=Status.OTHER;
            if(canDress(a,b,c)!=expected)throw new AssertionError("guard");n++;
        }
        if(canDress(null,Status.EMPTY,Status.OWN))throw new AssertionError("null");n++;
        for(Status status:Status.values()){
            if(canReplace(status)!=(status!=Status.OTHER))throw new AssertionError("single slot guard");
            n++;
        }
        if(canReplace(null))throw new AssertionError("null status");n++;
        for(String c:SETS)for(String l:SETS)for(String f:SETS){
            String expected=c.equals(l)&&l.equals(f)?c:null;
            if(!java.util.Objects.equals(uniformSet(id(c,"chest"),id(l,"legs"),id(f,"feet")),expected))
                throw new AssertionError("mixed wardrobe persistence");
            n++;
        }
        if(uniformSet("bruma_chest",null,"bruma_feet")!=null)throw new AssertionError("missing slot");n++;
        if(uniformSet("bruma_feet","bruma_legs","bruma_feet")!=null)throw new AssertionError("wrong slot");n++;
        System.out.println("PASS "+n+" wardrobe rule checks");
    }
}
