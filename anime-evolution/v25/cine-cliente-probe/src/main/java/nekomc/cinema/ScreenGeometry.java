package nekomc.cinema;

import java.util.Optional;

/** 16:9 player within physical screen: never crop YouTube controls. No world coordinates. */
public record ScreenGeometry(double physicalWidth,double physicalHeight,double viewportWidth,double viewportHeight) {
    public static ScreenGeometry fit(double w,double h){
        if(!Double.isFinite(w)||!Double.isFinite(h)||w<=0||h<=0||w>128||h>128)throw new IllegalArgumentException("geometry");
        double vw=Math.min(w,h*16.0/9.0),vh=vw*9.0/16.0;
        return new ScreenGeometry(w,h,vw,vh);
    }
    public record Pixel(int x,int y){}
    /** World-plane offsets relative to screen center; positive y is up. Letterbox edges are inert. */
    public Optional<Pixel> hit(double x,double y){
        if(!Double.isFinite(x)||!Double.isFinite(y))return Optional.empty();
        double u=x/viewportWidth+.5,v=.5-y/viewportHeight;
        if(u<0||u>=1||v<0||v>=1)return Optional.empty();
        return Optional.of(new Pixel(Math.min(FrameMailbox.WIDTH-1,(int)(u*FrameMailbox.WIDTH)),Math.min(FrameMailbox.HEIGHT-1,(int)(v*FrameMailbox.HEIGHT))));
    }
}
