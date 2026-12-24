package nekomc.furniture;
import java.util.*;
final class ProbeTurbo {
 static void ok(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void near(double a,double b,String m){ok(Math.abs(a-b)<1e-10,m+" ("+a+" != "+b+")");}
 public static void main(String[] args){
  var all=new ArrayList<VehicleProfiles.Profile>();for(String id:VehicleProfiles.newIds())all.add(VehicleProfiles.profile(id));all.add(VehicleProfiles.COUPE);all.add(VehicleProfiles.RS);
  int supported=0;
  ok(!TurboDrive.chord(true,false,false,false),"Ctrl alone does not trigger");
  ok(!TurboDrive.chord(false,true,false,false),"W alone does not trigger");
  ok(!TurboDrive.chord(true,true,true,false),"backward blocks combo");
  ok(!TurboDrive.chord(true,true,false,true),"brake blocks combo");
  ok(TurboDrive.chord(true,true,false,false),"Ctrl+W");
  ok(TurboDrive.newPress(false,true),"first combination triggers");
  ok(!TurboDrive.newPress(true,true),"held key never repeats");
  ok(!TurboDrive.newPress(true,false)&&!TurboDrive.newPress(false,false),"release does not trigger");
  ok(TurboDrive.newPress(false,true),"release and repeat triggers");
  System.out.println("PASS: Ctrl+W edge detection, no repeated pulse while held, incompatible input rejected.");
  for(var p:all){
   var d=CoupeDynamics.STOPPED;
   for(int i=0;i<200;i++){
    var original=VehicleProfiles.drive(p,d,true,false,0);
    var baseline=TurboDrive.drive(p,d,true,false,false,false,0,false);
    near(original.speed(),baseline.speed(),"baseline "+p.id());near(original.acceleration(),baseline.acceleration(),"baseline accel");d=baseline;
   }
   var pulse=TurboDrive.request(p,TurboDrive.READY,100,true,false,false,d.speed());
   if(!TurboDrive.supported(p)){ok(pulse.equals(TurboDrive.READY),"unsupported request "+p.id());continue;}
   supported++;ok(pulse.active(100)&&pulse.active(159)&&!pulse.active(160),"duration");
   ok(!pulse.ready(259)&&pulse.ready(260),"cooldown");
   ok(TurboDrive.request(p,pulse,101,true,false,false,d.speed()).equals(pulse),"spam blocked");
   ok(TurboDrive.request(p,TurboDrive.READY,100,false,false,false,d.speed()).equals(TurboDrive.READY),"no forward");
   ok(TurboDrive.request(p,TurboDrive.READY,100,true,true,false,d.speed()).equals(TurboDrive.READY),"braking");
   ok(TurboDrive.request(p,TurboDrive.READY,100,true,false,true,d.speed()).equals(TurboDrive.READY),"handbrake");
   ok(TurboDrive.request(p,TurboDrive.READY,100,true,false,false,-.1).equals(TurboDrive.READY),"reverse");
   double max=0;int ramp=0;for(int i=0;i<TurboDrive.ACTIVE_TICKS;i++){
    var n=TurboDrive.drive(p,d,true,false,false,false,0,true);
    ok(n.speed()>=d.speed()&&n.speed()<=TurboDrive.cap(p),"speed cap");
    ok(n.speed()-d.speed()<=.0650001,"smooth bounded acceleration");
    ok(n.speed()/CoupeDynamics.sweepSteps(n.speed())<=CoupeDynamics.SWEEP_STEP+1e-10,"swept movement");
    d=n;if(d.speed()==TurboDrive.cap(p)&&ramp==0)ramp=i+1;max=Math.max(max,d.speed());
   }
   ok(ramp>4&&ramp<60,"turbo ramps to cap");ok(max>p.maxForward()*1.25,"meaningful boost");
   // At maximum speed, a full block barrier is detected by existing OBB sweep before the destination.
   int steps=CoupeDynamics.sweepSteps(max);boolean hit=false;
   for(int i=1;i<=steps;i++){double z=max*i/steps;if(VehicleProfiles.overlapsTile(p,0,z,0,0,(int)Math.ceil(p.halfLength()+.45)))hit=true;}
   ok(hit,"sweep collision envelope "+p.id());ok(steps<=7,"bounded sweep work");
   var coast=d;for(int i=0;i<100;i++){var n=TurboDrive.drive(p,coast,true,false,false,false,0,false);ok(n.speed()<=coast.speed()+1e-10,"deceleration to normal");coast=n;if(coast.speed()==p.maxForward())break;}near(coast.speed(),p.maxForward(),"normal cap restored");
   var brake=d;for(int i=0;i<100;i++){var n=TurboDrive.drive(p,brake,false,true,false,false,0,false);ok(n.speed()<=brake.speed()+1e-10,"braking");brake=n;if(brake.speed()==0)break;}near(brake.speed(),0,"brake stops");
   var hard=d;for(int i=0;i<100;i++){var n=TurboDrive.drive(p,hard,true,false,true,false,0,false);ok(n.speed()<=hard.speed()+1e-10,"handbrake");hard=n;if(hard.speed()==0)break;}near(hard.speed(),0,"handbrake stops");
   var start=CoupeDynamics.STOPPED;
   for(int i=0;i<60;i++)start=TurboDrive.drive(p,start,true,false,false,false,0,true);
   near(start.speed(),TurboDrive.cap(p),"boost from standstill reaches cap");
   var early=CoupeDynamics.STOPPED;
   for(int i=0;i<5;i++)early=TurboDrive.drive(p,early,true,false,false,false,0,true);
   var earlyBrake=TurboDrive.drive(p,early,false,true,false,false,0,true);
   ok(earlyBrake.speed()<=early.speed(),"early boost braking does not accelerate");
   var earlyHand=TurboDrive.drive(p,early,true,false,true,false,0,true);
   ok(earlyHand.speed()<=early.speed(),"early boost handbrake does not accelerate");
   var cancelled=pulse.cancel(120);ok(!cancelled.active(120)&&!cancelled.ready(121)&&cancelled.ready(260),"cancel preserves cooldown");
   System.out.printf(Locale.ROOT,"PASS %s normal %.1f blocks/s -> TURBO %.1f blocks/s; ramp %.2fs; max %d sweep steps%n",p.id(),p.maxForward()*20,max*20,ramp*.05,steps);
  }
  ok(supported==4,"four performance profiles");
  System.out.println("PASS: baseline, bounded pulse, cooldown, brake, handbrake, reverse rejection, cancellation, collision sweep.");
 }
}

