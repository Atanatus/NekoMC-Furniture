package nekomc.furniture;
final class KairoTest {
 static void ok(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void main(String[] args){
  var d=CoupeDynamics.STOPPED;
  double sum=0;int t=0;
  while(d.speed()<.72&&t<90){
   var next=CoupeDynamics.drive(d,true,false,0,true);
   ok(next.speed()>d.speed()&&next.speed()-d.speed()<.030,"smooth ramp");
   if(t==0)ok(next.speed()<.01,"soft launch");
   ok(next.speed()<=.72,"sport cap");
   int steps=CoupeDynamics.sweepSteps(next.speed());
   ok(next.speed()/steps<=CoupeDynamics.SWEEP_STEP+1e-10,"bounded road collision sweep");
   d=next;sum+=d.speed();t++;
  }
  ok(t>27&&t<58&&d.speed()==.72&&sum>10,"sport speed achieved progressively "+t);
  var hold=CoupeDynamics.drive(d,false,false,0,true);
  ok(hold.speed()>0&&hold.speed()<d.speed(),"inertia");
  for(int j=0;j<20&&d.speed()>0;j++)d=CoupeDynamics.drive(d,false,true,0,true);
  ok(d.speed()==0,"braking to a halt");
  for(int j=0;j<7;j++)ok(CoupeDynamics.drive(d,false,true,j,true).speed()==0,"reverse hold");
  for(int j=0;j<40;j++)d=CoupeDynamics.drive(d,false,true,7,true);
  ok(d.speed()==-.17,"reverse capped");
  var full=new CoupeDynamics.Drive(.72,0); var brake=full;
  for(int j=0;j<11;j++)brake=CoupeDynamics.handbrake(brake,false,true);
  ok(brake.speed()==0,"emergency straight braking");
  var glide=CoupeDynamics.handbrake(full,true,true);
  ok(glide.speed()>0&&glide.speed()<full.speed(),"handbrake drift");
  System.out.printf("PASS: Kairo RS %.1f blocks/s vs Coupe %.1f; ramp %.2fs; braking, drift, reverse and collision sweep.%n",.72*20,.52*20,t/20.);
 }
}
