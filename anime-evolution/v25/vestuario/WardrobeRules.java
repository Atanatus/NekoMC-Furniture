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
        System.out.println("PASS "+n+" wardrobe rule checks");
    }
}
