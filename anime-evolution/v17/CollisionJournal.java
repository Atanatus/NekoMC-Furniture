package nekomc.furniture;
import java.util.*;
/** Persistent explicit retirement records, keyed by auxiliary UUID and owning display UUID.
 * Never interprets an unloaded entity as deleted. No world access. */
final class CollisionJournal {
    private final Map<UUID,UUID> pending=new HashMap<>();
    static UUID uid(String s){try{if(s==null)return null;UUID u=UUID.fromString(s);return u.toString().equalsIgnoreCase(s)?u:null;}catch(IllegalArgumentException ex){return null;}}
    static boolean registered(String ids,Integer stored,int epoch){return ids!=null&&!ids.isBlank()&&Integer.valueOf(epoch).equals(stored);}
    static boolean references(String ids,UUID proxy){if(ids==null||proxy==null)return false;for(String s:ids.split(";"))if(proxy.equals(uid(s)))return true;return false;}
    static Set<UUID> members(String ids){Set<UUID> out=new LinkedHashSet<>();if(ids!=null)for(String s:ids.split(";")){UUID u=uid(s);if(u!=null)out.add(u);}return Set.copyOf(out);}
    boolean remember(UUID proxy,UUID owner){Objects.requireNonNull(proxy);Objects.requireNonNull(owner);UUID existing=pending.putIfAbsent(proxy,owner);return existing==null;}
    boolean retired(UUID proxy,String owner){UUID parsed=uid(owner);return parsed!=null&&parsed.equals(pending.get(proxy));}
    static boolean ownerRejects(String ids,Integer ownerEpoch,int epoch,UUID proxy){return !registered(ids,ownerEpoch,epoch)||!references(ids,proxy);}
    int size(){return pending.size();}
    void clear(){pending.clear();}
    List<String> snapshot(){return pending.entrySet().stream().map(e->e.getKey()+";"+e.getValue()).sorted().toList();}
    static CollisionJournal restore(List<String> lines){
        CollisionJournal j=new CollisionJournal();
        for(String line:lines){if(line==null)continue;String[] s=line.split(";",-1);if(s.length!=2)continue;UUID p=uid(s[0]),o=uid(s[1]);if(p!=null&&o!=null)j.remember(p,o);}
        return j;
    }
}

