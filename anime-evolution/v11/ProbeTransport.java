package nekomc.furniture;
import java.util.*;
final class ProbeTransport {
 static void ok(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void near(double a,double b,String m){ok(Math.abs(a-b)<1e-10,m+" ("+a+" != "+b+")");}
 public static void main(String[] args){
  ok(VehicleProfiles.newIds().size()==12,"twelve new vehicles");
  ok(VehicleProfiles.family("puerto_coupe").equals("coupe"),"legacy coupe family");
  for(String id:List.of("jdm_kairo_cobalto","jdm_kairo_lima","jdm_kairo_fucsia"))ok(VehicleProfiles.family(id).equals("deportivo"),"legacy tuning family");
  ok(!VehicleProfiles.vehicleId(null)&&!VehicleProfiles.vehicleId("other")&&VehicleProfiles.family("other")==null,"reject unknown");
  var families=new HashSet<String>();
  for(String id:VehicleProfiles.newIds()){
   var p=VehicleProfiles.profile(id);ok(VehicleProfiles.vehicleId(id),"recognized "+id);families.add(p.family());
   var d=CoupeDynamics.STOPPED;int ramp=0;boolean cap=false;
   for(int i=0;i<200;i++){
    var n=VehicleProfiles.drive(p,d,true,false,0);
    ok(n.speed()>=d.speed()&&n.speed()<=p.maxForward(),"bounded smooth acceleration "+id);
    ok(n.speed()-d.speed()<.035,"acceleration per tick "+id);
    ok(n.speed()/CoupeDynamics.sweepSteps(n.speed())<=CoupeDynamics.SWEEP_STEP+1e-9,"sweep steps "+id);
    d=n;if(d.speed()==p.maxForward()){ramp=i+1;cap=true;break;}
   }
   ok(cap&&ramp>=12,id+" achieves capped speed in >.6 s");
   var coast=VehicleProfiles.drive(p,d,false,false,0);
   ok(coast.speed()>0&&coast.speed()<d.speed(),"inertia "+id);
   for(int i=0;i<200;i++)coast=VehicleProfiles.drive(p,coast,false,false,0);ok(coast.speed()==0,"coast stops "+id);
   for(int i=0;i<100;i++)d=VehicleProfiles.drive(p,d,false,true,0);ok(d.speed()==0,"S brakes "+id);
   for(int i=0;i<6;i++)ok(VehicleProfiles.drive(p,d,false,true,i).speed()==0,"hold reverse delay "+id);
   for(int i=0;i<100;i++)d=VehicleProfiles.drive(p,d,false,true,7);
   if(p.canReverse()){
    near(d.speed(),-Math.min(.17,.17*p.maxForward()/CoupeDynamics.MAX_FORWARD),"reverse cap "+id);
    ok(p.seats()==2,"2 seats "+id);
   }else{
    ok(d.speed()==0&&p.seats()==1,"single seat, S brake only "+id);
    var a=VehicleProfiles.seatOffset(p,0,true);var b=VehicleProfiles.seatOffset(p,90,true);
    near(a.x(),0,"single centered");near(a.z(),0,"single centered");near(b.x(),0,"single centered rotation");
   }
   d=new CoupeDynamics.Drive(p.maxForward(),0);
   for(int i=0;i<100;i++)d=VehicleProfiles.handbrake(p,d,false);ok(d.speed()==0,"handbrake stops "+id);
   ok(VehicleProfiles.drifting(p,true,true,false,.45,0)==p.canDrift(),"drift policy "+id);
   ok(p.clearance()>=p.height()&&p.clearance()<=3,"height clearance "+id);
   ok(p.scaleX()>0&&p.scaleY()>0&&p.scaleZ()>0,"visual scale "+id);
   if(p.seats()==2){ok(p.halfWidth()>=1.15&&p.halfLength()>=1.7,"car proportion "+id);ok(Math.abs(p.seatX())+.3<p.halfWidth(),"seat within width "+id);ok(p.seatY()+1.65<p.height()+.1,"rider envelope "+id);}
   else ok(p.halfWidth()<.5,"two wheel width "+id);
   for(int yaw=0;yaw<360;yaw+=90){
    ok(VehicleProfiles.overlapsTile(p,0,0,yaw,0,0),"center tile "+id);
    ok(!VehicleProfiles.overlapsTile(p,0,0,yaw,10,10),"far tile "+id);
    ok(VehicleProfiles.overlap(p,0,0,yaw,p,0,0,yaw),"same location collision "+id);
    ok(!VehicleProfiles.overlap(p,0,0,yaw,p,9,9,yaw),"far clear "+id);
    for(double x=-3;x<=3;x+=.5)for(double z=-3;z<=3;z+=.5){
      ok(VehicleProfiles.overlap(p,0,0,yaw,p,x,z,yaw+90)==VehicleProfiles.overlap(p,x,z,yaw+90,p,0,0,yaw),"symmetric overlap "+id);
    }
   }
   double sep=p.halfWidth()*2;
   ok(!VehicleProfiles.overlap(p,0,0,0,p,sep+.001,0,0),"width clear "+id);
   ok(VehicleProfiles.overlap(p,0,0,0,p,sep-.001,0,0),"width collision "+id);
   sep=p.halfLength()*2;
   ok(!VehicleProfiles.overlap(p,0,0,0,p,0,sep+.001,0),"length clear "+id);
   ok(VehicleProfiles.overlap(p,0,0,0,p,0,sep-.001,0),"length collision "+id);
   System.out.printf(Locale.ROOT,"PASS %s %.1f blocks/s; ramp %.2fs; seats %d; reverse %s; clearance %d%n",id,p.maxForward()*20,ramp*.05,p.seats(),p.canReverse(),p.clearance());
  }
  families.add("coupe");families.add("deportivo");ok(families.size()==13,"13 distinct catalogue families");
  for(var p:List.of(VehicleProfiles.COUPE,VehicleProfiles.RS)){
   var a=CoupeDynamics.STOPPED;var b=a;
   for(int i=0;i<170;i++){
    boolean w=i<80,s=i>120;
    a=VehicleProfiles.drive(p,a,w,s,8);b=CoupeDynamics.drive(b,w,s,8,p.rs());
    near(a.speed(),b.speed(),"legacy exact speed");near(a.acceleration(),b.acceleration(),"legacy exact accel");
   }
   a=VehicleProfiles.handbrake(p,a,true);b=CoupeDynamics.handbrake(b,true,p.rs());
   near(a.speed(),b.speed(),"legacy brake exact");
   for(int yaw=0;yaw<360;yaw+=15)
    for(int x=-4;x<4;x++)for(int z=-4;z<4;z++)
     ok(VehicleProfiles.overlapsTile(p,0,0,yaw,x,z)==VehicleProfiles.overlapsTile(p,0,0,yaw+180,x,z),"legacy revised footprint symmetric");
  }
  System.out.println("PASS: 13 families, placement/movement envelopes, braking, input controls, legacy compatibility. Visual collision and real mounts still require a game test.");
 }
}

