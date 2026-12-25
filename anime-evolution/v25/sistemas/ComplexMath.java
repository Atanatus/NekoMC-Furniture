package nekomc.complejo;
final class ComplexMath {
    static boolean validRoute(double x,double y,double z,double X,double Y,double Z){
        double dx=X-x,dz=Z-z,dy=Math.abs(Y-y),len=Math.hypot(dx,dz);
        return (Math.abs(dx)<.001||Math.abs(dz)<.001)&&len>=4&&len<=30&&dy>=1&&dy<=16&&dy/len<=.8;
    }
    static double step(double current,double target,double limit){return current+Math.max(-limit,Math.min(limit,target-current));}
    static float turn(float yaw,float target,float max){float delta=((target-yaw+540)%360+360)%360-180;return yaw+Math.max(-max,Math.min(max,delta));}
    static double progress(double current,double length,double speed){return Math.min(1,current+speed/Math.max(.001,length));}
    static double dot(double ax,double az,double bx,double bz){return ax*bx+az*bz;}
    static boolean finite(double... a){for(double v:a)if(!Double.isFinite(v))return false;return true;}
    static boolean worldCoord(double x,double y,double z){return finite(x,y,z)&&Math.abs(x)<29_999_980&&Math.abs(z)<29_999_980&&y>=-64&&y<=319;}
    private ComplexMath(){}
}
