package nekomc.furniture;
import java.util.*;
/** Model-specific envelopes and handling. Pure, testable logic; no world side-effects. */
final class VehicleProfiles {
    record Profile(String id,String name,String family,double maxForward,double accel,
      boolean canDrift,boolean canReverse,int seats,double halfWidth,double halfLength,double height,
      double seatX,double seatY,double seatZ,boolean legacy,boolean rs,float scaleX,float scaleY,float scaleZ) {
      int clearance(){return (int)Math.ceil(Math.max(height,seatY+1.65));}
      float interactionWidth(){return (float)(2*Math.max(halfWidth,halfLength));}
      float interactionHeight(){return (float)Math.max(height,seatY+1.65);}
      float displayWidth(){return (float)(2*Math.max(halfLength,halfWidth)+.50);}
      float displayHeight(){return (float)(Math.max(height,seatY+1.65)+.6);}
    }
    static final Profile COUPE = new Profile("puerto_coupe","Coupé Puerto 01","coupe",.52,1,true,true,2,1.355000,2.385000,2.160000,0.35,0.19,0.02,true,false,1.473831f,1.460870f,1.693694f);
    static final Profile RS = new Profile("jdm_kairo","Kairo RS","deportivo",.72,1,true,true,2,1.360000,2.373142,2.110000,0.35,0.13,0.02,true,true,1.528479f,1.587609f,1.682116f);
    private static final Set<String> SPORT_IDS=Set.of("jdm_kairo_cobalto","jdm_kairo_lima","jdm_kairo_fucsia");
    private static final Map<String,Profile> NEW=Map.ofEntries(
        Map.entry("transporte_servicio_patrulla",new Profile("transporte_servicio_patrulla","Patrulla Cívica","servicio",0.58,1.05,true,true,2,1.335000,2.371630,2.410000,0.37,0.22,0.07,false,false,1.587786f,1.529699f,1.691678f)),
        Map.entry("transporte_servicio_interceptor",new Profile("transporte_servicio_interceptor","Guardia Urbana SUV","servicio",0.52,0.9,false,true,2,1.460000,2.447228,2.740000,0.39,0.39,0.03,false,false,1.664234f,1.449628f,1.778601f)),
        Map.entry("transporte_compacto_miga",new Profile("transporte_compacto_miga","Miga Urban","compacto",0.4,1.05,true,true,2,1.210000,1.811003,2.120000,0.32,0.16,0.03,false,false,1.566667f,1.474720f,1.605427f)),
        Map.entry("transporte_sedan_vega",new Profile("transporte_sedan_vega","Vega Ejecutivo","sedan",0.53,0.96,true,true,2,1.335000,2.371630,2.180000,0.37,0.22,0.07,false,false,1.587786f,1.526553f,1.691678f)),
        Map.entry("transporte_suv_atlas",new Profile("transporte_suv_atlas","Atlas Touring","suv",0.48,0.78,false,true,2,1.460000,2.447228,2.540000,0.39,0.39,0.03,false,false,1.664234f,1.427338f,1.778601f)),
        Map.entry("transporte_muscle_trueno",new Profile("transporte_muscle_trueno","Trueno GT","muscle",0.62,1.0,true,true,2,1.395000,2.471914,2.100000,0.36,0.15,-0.06,false,false,1.565468f,1.580630f,1.732916f)),
        Map.entry("transporte_clasico_aurora",new Profile("transporte_clasico_aurora","Aurora 68","clasico",0.51,0.85,true,true,2,1.345000,2.321866,2.180000,0.35,0.19,0.0,false,false,1.575940f,1.529995f,1.725936f)),
        Map.entry("transporte_super_vortex",new Profile("transporte_super_vortex","Vórtice X","super",0.82,1.25,true,true,2,1.435000,2.464813,2.020000,0.32,0.045,-0.12,false,false,1.576910f,1.738359f,1.711136f)),
        Map.entry("transporte_todoterreno_cumbre",new Profile("transporte_todoterreno_cumbre","Cumbre 4x4","todoterreno",0.42,0.84,false,true,2,1.475000,2.429522,2.560000,0.39,0.4,0.03,false,false,1.706667f,1.438849f,1.698242f)),
        Map.entry("transporte_furgoneta_prisma",new Profile("transporte_furgoneta_prisma","Prisma Carga","furgoneta",0.42,0.72,false,true,2,1.485000,2.661172,2.720000,0.39,0.42,0.29,false,false,1.705882f,1.467586f,1.875837f)),
        Map.entry("transporte_moto_centella",new Profile("transporte_moto_centella","Centella MX","moto",0.59,1.15,false,false,1,0.465000,1.335000,1.360000,0,0.54,0,false,false,1.581609f,1.130435f,1.089005f)),
        Map.entry("transporte_bicicleta_brisa",new Profile("transporte_bicicleta_brisa","Brisa Urbana","bicicleta",0.26,0.9,false,false,1,0.395000,1.155000,1.180000,0,0.59,0,false,false,1.324138f,0.973913f,1.001117f))
    );
    static boolean vehicleId(String id){return id!=null&&(COUPE.id().equals(id)||SPORT_IDS.contains(id)||NEW.containsKey(id));}
    static boolean sportId(String id){return id!=null&&SPORT_IDS.contains(id);}
    static Profile profile(String id){
      return id==null?COUPE:sportId(id)?RS:NEW.getOrDefault(id,COUPE);
    }
    static String family(String id){return vehicleId(id)?profile(id).family():null;}
    static Set<String> newIds(){return NEW.keySet();}
    static String lore(String id){
       var p=profile(id);
       if(TurboDrive.supported(p))return (p.seats()==1?"1 plaza":"2 plazas")+" | Turbo: Ctrl izq. + W | solo en llano";
       if(p.legacy())return p.rs()?"Kairo RS · JDM biplaza · solo en llano":"Coupé biplaza · solo en llano";
       String text=(p.seats()==1?"1 plaza":"2 plazas")+" · solo en llano";
       if(p.family().equals("servicio"))return text+" · luces fijas (sin sirena)";
       return !p.canReverse()?text+" · sin marcha atrás":text;
    }
    static CoupeDynamics.Drive drive(Profile p,CoupeDynamics.Drive state,boolean w,boolean s,int reverseHold){
      if(p.legacy())return CoupeDynamics.drive(state,w,s,reverseHold,p.rs());
      double speed=state.speed();
      double target, desired, jerk, factor=p.maxForward()/CoupeDynamics.MAX_FORWARD;
      if(w&&!s&&speed>=0){
        target=p.maxForward();desired=(.004+.018*Math.min(1,Math.max(0,(target-speed)/(.19*factor))))*p.accel();
        jerk=.0034*p.accel();
      }else if(p.canReverse()&&s&&!w&&speed<=0&&reverseHold>=CoupeDynamics.REVERSE_DELAY){
        target=-Math.min(.17,.17*factor);desired=-.013*p.accel();jerk=.003*p.accel();
      }else{
        if(speed==0)return CoupeDynamics.STOPPED;
        target=0;
        desired=-Math.copySign(w||s?.065*Math.max(1,factor):.013*Math.max(.65,factor),speed);
        jerk=w||s?.021*Math.max(1,factor):.008*Math.max(.65,factor);
      }
      if(speed==target)return new CoupeDynamics.Drive(speed,0);
      double a=CoupeDynamics.toward(state.acceleration(),desired,jerk);
      if(speed==0&&Math.signum(a)!=Math.signum(target))return CoupeDynamics.STOPPED;
      double next=speed+a;
      if((target>speed&&next>=target)||(target<speed&&next<=target))return new CoupeDynamics.Drive(target,0);
      return new CoupeDynamics.Drive(next,a);
    }
    static CoupeDynamics.Drive handbrake(Profile p,CoupeDynamics.Drive state,boolean drifting){
      if(p.legacy())return CoupeDynamics.handbrake(state,drifting,p.rs());
      double v=state.speed();if(v==0)return CoupeDynamics.STOPPED;
      double ratio=Math.max(.65,p.maxForward()/CoupeDynamics.MAX_FORWARD);
      double desired=-Math.copySign((drifting&&p.canDrift()?.019:.081)*ratio,v);
      double a=CoupeDynamics.toward(state.acceleration(),desired,.037*ratio),next=v+a;
      if(Math.signum(next)!=Math.signum(v))return CoupeDynamics.STOPPED;
      return new CoupeDynamics.Drive(next,a);
    }
    static boolean drifting(Profile p,boolean handbrake,boolean left,boolean right,double speed,double slip){
      return p.canDrift()&&CoupeDynamics.drifting(handbrake,left,right,speed,slip);
    }
    static double handlingSpeed(Profile p,double speed){
      return speed>0&&(!p.legacy()||p.rs())?speed*CoupeDynamics.MAX_FORWARD/p.maxForward():speed;
    }
    static boolean overlapsTile(Profile p,double x,double z,float yaw,int bx,int bz){
      
      double a=Math.toRadians(yaw),c=Math.cos(a),s=Math.sin(a),dx=bx+.5-x,dz=bz+.5-z;
      double ac=Math.abs(c),as=Math.abs(s),h=.49999;
      double w=p.halfWidth(),l=p.halfLength();
      return Math.abs(dx)<w*ac+l*as+h && Math.abs(dz)<w*as+l*ac+h
         &&Math.abs(c*dx+s*dz)<w+h*(ac+as)
         &&Math.abs(-s*dx+c*dz)<l+h*(ac+as);
    }
    static double radius(Profile p){return Math.hypot(p.halfWidth(),p.halfLength());}
    static CoupeDynamics.XZ seatOffset(Profile p,float yaw,boolean driver){
      return CoupeDynamics.offset(yaw,driver?p.seatX():-p.seatX(),p.seatZ());
    }
    static boolean overlap(Profile a,double ax,double az,float ayaw,Profile b,double bx,double bz,float byaw){
      double dx=bx-ax,dz=bz-az;
      
      if(Math.abs(dx)>=radius(a)+radius(b)||Math.abs(dz)>=radius(a)+radius(b))return false;
      double aR=Math.toRadians(ayaw),bR=Math.toRadians(byaw);
      double ac=Math.cos(aR),as=Math.sin(aR),bc=Math.cos(bR),bs=Math.sin(bR);
      double dot=Math.abs(ac*bc+as*bs),cross=Math.abs(ac*bs-as*bc);
      return Math.abs(ac*dx+as*dz)<a.halfWidth()+b.halfWidth()*dot+b.halfLength()*cross
        &&Math.abs(-as*dx+ac*dz)<a.halfLength()+b.halfWidth()*cross+b.halfLength()*dot
        &&Math.abs(bc*dx+bs*dz)<b.halfWidth()+a.halfWidth()*dot+a.halfLength()*cross
        &&Math.abs(-bs*dx+bc*dz)<b.halfLength()+a.halfWidth()*cross+a.halfLength()*dot;
    }
}
