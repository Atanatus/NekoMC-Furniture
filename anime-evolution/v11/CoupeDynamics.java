
package nekomc.furniture;
final class CoupeDynamics {
    static final double HALF_WIDTH=1.03, HALF_LENGTH=1.66;
    record XZ(double x,double z) {}
    static XZ offset(float yaw,double right,double ahead) {
        double a=Math.toRadians(yaw);
        return new XZ(right*Math.cos(a)-ahead*Math.sin(a),right*Math.sin(a)+ahead*Math.cos(a));
    }
    static final double MAX_FORWARD=.52, MAX_REVERSE=.17;
    static final double MAX_FORWARD_RS=.72;
    static final int REVERSE_DELAY=7;
    static final double SWEEP_STEP=.18;
    record Drive(double speed,double acceleration) {}
    static final Drive STOPPED=new Drive(0,0);
    static Drive drive(Drive state,boolean w,boolean s,int reverseHold) {
        return drive(state,w,s,reverseHold,false);
    }
    static Drive drive(Drive state,boolean w,boolean s,int reverseHold,boolean rs) {
        double v=state.speed();
        boolean accelerating=w&&!s&&v>=0;
        boolean reversing=s&&!w&&v<=0&&reverseHold>=REVERSE_DELAY;
        double target, desired, jerk;
        if(accelerating){
            target=rs?MAX_FORWARD_RS:MAX_FORWARD;
            desired=rs?(.006+.023*Math.min(1,(target-v)/.24)):(.004+.018*Math.min(1,(target-v)/.19));
            jerk=rs?.0048:.0034;
        }else if(reversing){
            target=-MAX_REVERSE;
            desired=-.013;
            jerk=.003;
        }else{
            if(v==0)return STOPPED;
            target=0;
            desired=-Math.copySign(w||s?(rs?.080:.065):(rs?.015:.013),v);
            jerk=w||s?(rs?.025:.021):.008;
        }
        if(v==target)return new Drive(v,0);
        double a=toward(state.acceleration(),desired,jerk);
        if(v==0&&Math.signum(a)!=Math.signum(target))return STOPPED;
        double next=v+a;
        if((target>v&&next>=target)||(target<v&&next<=target))return new Drive(target,0);
        return new Drive(next,a);
    }
    static double toward(double n,double target,double amount){return n>target?Math.max(target,n-amount):Math.min(target,n+amount);}
    static double steering(double current,double v,boolean left,boolean right){
        double speed=Math.abs(v);
        if(speed<.015)return 0;
        double scale=Math.min(1,speed/.14);
        double max=(4.8-2.6*Math.min(1,speed/MAX_FORWARD))*scale;
        double target=left==right?0:max*(right?1:-1)*Math.signum(v);
        return toward(current,target,.54);
    }
    static boolean drifting(boolean handbrake, boolean left, boolean right,double v,double slip) {
        return handbrake&&left!=right&&v>=(Math.abs(slip)>=4?.105:.185);
    }
    static Drive handbrake(Drive state,boolean drifting){
        return handbrake(state,drifting,false);
    }
    static Drive handbrake(Drive state,boolean drifting,boolean rs){
        double v=state.speed();
        if(v==0)return STOPPED;
        double strength=drifting?(rs?.024:.019):(rs?.105:.081);
        double desired=-Math.copySign(strength,v);
        double a=toward(state.acceleration(),desired,.037);
        double next=v+a;
        if(Math.signum(next)!=Math.signum(v))return STOPPED;
        return new Drive(next,a);
    }
    static double driftSteering(double current,double v,boolean right){
        double max=3.0+2.6*Math.min(1,v/MAX_FORWARD);
        return toward(current,(right?1:-1)*max,.92);
    }
    static double slide(double current,double turn,boolean drifting){
        // While sliding, the nose turns faster than the direction of travel.
        if(!drifting)return toward(current,0,3.3);
        return Math.max(-31,Math.min(31,current*.87+turn*.86));
    }
    static int sweepSteps(double speed){return Math.max(2,(int)Math.ceil(Math.abs(speed)/SWEEP_STEP));}
    static boolean overlapsTile(double x,double z,float yaw,int bx,int bz) {
        double a=Math.toRadians(yaw),c=Math.cos(a),s=Math.sin(a),dx=bx+.5-x,dz=bz+.5-z;
        double ac=Math.abs(c),as=Math.abs(s);
        double h=.49999;
        return Math.abs(dx)<HALF_WIDTH*ac+HALF_LENGTH*as+h
            &&Math.abs(dz)<HALF_WIDTH*as+HALF_LENGTH*ac+h
            &&Math.abs(c*dx+s*dz)<HALF_WIDTH+h*(ac+as)
            &&Math.abs(-s*dx+c*dz)<HALF_LENGTH+h*(ac+as);
    }
}
