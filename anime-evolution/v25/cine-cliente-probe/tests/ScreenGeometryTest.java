import nekomc.cinema.*;
public class ScreenGeometryTest{
 public static void main(String[] args){
  var s=ScreenGeometry.fit(20,8);
  if(Math.abs(s.viewportWidth()-128.0/9)>0.00001||Math.abs(s.viewportHeight()-8)>0.00001)throw new AssertionError("fit");
  if(s.hit(8,0).isPresent())throw new AssertionError("side bar active");
  if(s.hit(0,0).orElseThrow().x()!=320||s.hit(0,0).orElseThrow().y()!=180)throw new AssertionError("center");
  if(s.hit(-s.viewportWidth()/2+0.001,s.viewportHeight()/2-0.001).orElseThrow().x()!=0)throw new AssertionError("top left");
  if(s.hit(s.viewportWidth()/2-0.001,-s.viewportHeight()/2+0.001).orElseThrow().y()!=359)throw new AssertionError("bottom");
  if(s.hit(Double.NaN,0).isPresent()||s.hit(0,4.1).isPresent())throw new AssertionError("outside");
  var t=ScreenGeometry.fit(5,12);if(t.hit(0,3).isPresent())throw new AssertionError("top bar");
  try{ScreenGeometry.fit(Double.NaN,8);throw new AssertionError("nonfinite");}catch(IllegalArgumentException expected){}
  System.out.println("PASS: screen 16:9 fit, inactive letterbox, pixel targeting and bounds");
 }
}
