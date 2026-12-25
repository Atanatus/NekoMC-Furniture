package nekomc.retirada;
import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
record Pos(int x,int y,int z){ static Pos parse(String s){String[] a=s.split(",",-1);if(a.length!=3)throw new IllegalArgumentException("pos");return new Pos(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]));} public String toString(){return x+","+y+","+z;} }
record Piece(String id,Pos pos,int turn){}
record Plan(String world,Pos min,Pos max,Map<Pos,Piece> pieces){
 boolean contains(Pos p){return p.x()>=min.x()&&p.x()<=max.x()&&p.y()>=min.y()&&p.y()<=max.y()&&p.z()>=min.z()&&p.z()<=max.z();}
 static Plan parse(List<String> lines){String world=null;Pos min=null,max=null;Map<Pos,Piece> pieces=new LinkedHashMap<>();
  for(String l:lines){if(l.isBlank()||l.startsWith("#"))continue;String[] f=l.split("\t",-1);if(f[0].equals("H")&&f.length==8&&world==null){world=f[1];min=Pos.parse(String.join(",",Arrays.copyOfRange(f,2,5)));max=Pos.parse(String.join(",",Arrays.copyOfRange(f,5,8)));if(world.isBlank()||max.x()<min.x()||max.y()<min.y()||max.z()<min.z()||(long)max.x()-min.x()>128||(long)max.y()-min.y()>128||(long)max.z()-min.z()>128)throw new IllegalArgumentException("limites");}
   else if(f[0].equals("F")&&f.length==6&&world!=null){Pos p=Pos.parse(String.join(",",Arrays.copyOfRange(f,2,5)));int r=Integer.parseInt(f[5]);if(!f[1].matches("[a-z0-9_]+")||r<0||r>3||pieces.putIfAbsent(p,new Piece(f[1],p,r))!=null||pieces.size()>1000)throw new IllegalArgumentException("pieza duplicada/invalida");}else throw new IllegalArgumentException("linea invalida");}
  if(world==null||pieces.isEmpty())throw new IllegalArgumentException("plan vacio");Plan p=new Plan(world,min,max,Collections.unmodifiableMap(pieces));if(pieces.keySet().stream().anyMatch(x->!p.contains(x)))throw new IllegalArgumentException("pieza exterior");return p;}
 static String token(Collection<String> rows){try{var digest=MessageDigest.getInstance("SHA-256");rows.stream().sorted().forEach(x->{digest.update(x.getBytes(StandardCharsets.UTF_8));digest.update((byte)0);});return HexFormat.of().formatHex(digest.digest());}catch(NoSuchAlgorithmException e){throw new IllegalStateException(e);}}
 static void compare(Map<Pos,Piece> expected,Map<Pos,String> observed,List<String> errors){for(var e:expected.entrySet())if(!Objects.equals(e.getValue().id(),observed.get(e.getKey())))errors.add("Falta o no coincide "+e.getValue()+" visto="+observed.get(e.getKey()));for(var e:observed.entrySet())if(!expected.containsKey(e.getKey()))errors.add("Extra "+e);}
}
