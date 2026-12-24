package nekomc.furniture;
/** Pure arcade turbo: bounded, time-limited, no persistent world state or native control remapping. */
final class TurboDrive {
 static final int ACTIVE_TICKS=60, COOLDOWN_TICKS=100;
 record Pulse(long until,long readyAt){
  boolean active(long now){return now<until;}
  boolean ready(long now){return now>=readyAt;}
  Pulse cancel(long now){return active(now)?new Pulse(now,readyAt):this;}
 }
 static final Pulse READY=new Pulse(0,0);
 static boolean chord(boolean sprint,boolean w,boolean s,boolean brake){return sprint&&w&&!s&&!brake;}
 static boolean newPress(boolean previous,boolean now){return now&&!previous;}
 static boolean supported(VehicleProfiles.Profile p){
  return switch(p.family()){case "moto","super","deportivo","muscle"->true;default->false;};
 }
 static double cap(VehicleProfiles.Profile p){
  return switch(p.family()){case "moto"->1.24;case "super"->1.18;case "deportivo"->1.12;case "muscle"->1.02;default->p.maxForward();};
 }
 static boolean canRequest(VehicleProfiles.Profile p,Pulse pulse,long now,boolean w,boolean s,boolean brake,double speed){
  return supported(p)&&pulse.ready(now)&&w&&!s&&!brake&&speed>=0;
 }
 static Pulse request(VehicleProfiles.Profile p,Pulse pulse,long now,boolean w,boolean s,boolean brake,double speed){
  return canRequest(p,pulse,now,w,s,brake,speed)?new Pulse(now+ACTIVE_TICKS,now+ACTIVE_TICKS+COOLDOWN_TICKS):pulse;
 }
 static CoupeDynamics.Drive drive(VehicleProfiles.Profile p,CoupeDynamics.Drive state,boolean w,boolean s,boolean handbrake,boolean drifting,int hold,boolean active){
  double v=state.speed();
  if(!supported(p))return handbrake?VehicleProfiles.handbrake(p,state,drifting):VehicleProfiles.drive(p,state,w,s,hold);
  if(active&&w&&!s&&!handbrake&&v>=0){
   double limit=cap(p);
   if(v>=limit)return new CoupeDynamics.Drive(limit,0);
   double desired=.025+.040*Math.min(1,(limit-v)/.28);
   double a=CoupeDynamics.toward(Math.max(0,state.acceleration()),desired,.012);
   return v+a>=limit?new CoupeDynamics.Drive(limit,0):new CoupeDynamics.Drive(v+a,a);
  }
  if(active&&(!w||s||handbrake))state=new CoupeDynamics.Drive(v,Math.min(0,state.acceleration()));
  // Release, braking or impact cancels boost. Above normal cap, decelerate without snapping.
  if(v>p.maxForward()){
   if(w&&!s&&!handbrake){
    double next=Math.max(p.maxForward(),v-.045);
    return new CoupeDynamics.Drive(next,next==p.maxForward()?0:-.045);
   }
   state=new CoupeDynamics.Drive(v,Math.min(0,state.acceleration()));
  }
  return handbrake?VehicleProfiles.handbrake(p,state,drifting):VehicleProfiles.drive(p,state,w,s,hold);
 }
}

