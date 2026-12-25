package nekomc.furniture;
import java.util.*;
public final class ProbeCollisionJournal{
 static int n;
 static void ok(boolean b){if(!b)throw new AssertionError("check "+(n+1));n++;}
 public static void main(String[] args){
  UUID a=new UUID(1,1),b=new UUID(1,2),c=new UUID(1,3),d=new UUID(1,4);
  String ids=a+";"+b;
  ok(CollisionJournal.registered(ids,5,5));ok(!CollisionJournal.registered(null,5,5));ok(!CollisionJournal.registered("",5,5));ok(!CollisionJournal.registered(ids,4,5));ok(!CollisionJournal.registered(ids,null,5));
  // Registration survives all auxiliary entities being unloaded.
  ok(CollisionJournal.registered(ids,5,5));
  ok(CollisionJournal.references(ids,a));ok(CollisionJournal.references(ids,b));ok(!CollisionJournal.references(ids,c));ok(!CollisionJournal.references(a+"x",a));
  ok(CollisionJournal.members(ids+";"+a+";BAD").size()==2);
  CollisionJournal j=new CollisionJournal();ok(j.remember(a,c));ok(!j.remember(a,c));ok(!j.remember(a,d));ok(j.retired(a,c.toString()));ok(!j.retired(a,d.toString()));ok(!j.retired(b,c.toString()));ok(!j.retired(a,null));ok(!j.retired(a,"bad"));
  ok(j.remember(b,d));var saved=j.snapshot();var restored=CollisionJournal.restore(saved);ok(restored.size()==2);ok(restored.snapshot().equals(saved));ok(restored.retired(a,c.toString()));ok(restored.retired(b,d.toString()));
  ok(CollisionJournal.restore(Arrays.asList(null,"null","bad;bad",a+";bad",a+";"+c+";x")).size()==0);
  // A loaded owning display rejects stale/unregistered proxies; a caller must never use this if owner is unloaded.
  ok(!CollisionJournal.ownerRejects(ids,5,5,a));ok(CollisionJournal.ownerRejects(ids,5,5,d));ok(CollisionJournal.ownerRejects(ids,4,5,a));ok(CollisionJournal.ownerRejects(null,5,5,a));
  Random r=new Random(42);for(int k=0;k<256;k++){UUID proxy=new UUID(r.nextLong(),r.nextLong());UUID root=new UUID(r.nextLong(),r.nextLong());ok(restored.remember(proxy,root));ok(restored.retired(proxy,root.toString()));ok(!restored.retired(proxy,c.toString()));}
  var again=CollisionJournal.restore(restored.snapshot());ok(again.snapshot().equals(restored.snapshot()));ok(again.size()==258);again.clear();ok(again.size()==0);ok(!again.retired(a,c.toString()));
  System.out.println("PASS "+n+" collision journal checks");
 }
}

