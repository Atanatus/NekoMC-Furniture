package nekomc.complejo;
class ComplexMathTest {
    static int checks;
    static void ok(boolean b){checks++;if(!b)throw new AssertionError("case "+checks);}
    public static void main(String[] args){
        ok(ComplexMath.validRoute(0,63,0,14,70,0));ok(ComplexMath.validRoute(14,70,0,0,63,0));ok(!ComplexMath.validRoute(0,63,0,4,70,0));ok(!ComplexMath.validRoute(0,63,0,14,70,1));ok(!ComplexMath.validRoute(0,63,0,31,70,0));ok(!ComplexMath.validRoute(0,63,0,14,63,0));
        for(int i=-720;i<=720;i+=5)for(int j=-360;j<=360;j+=15){float k=ComplexMath.turn(i,j,18);ok(Math.abs(k-i)<=18.01);}
        double p=0;for(int i=0;i<1000;i++){p=ComplexMath.progress(p,14,.12);ok(p>=0&&p<=1);}ok(p==1);
        ok(ComplexMath.step(0,1,.18)==.18);ok(ComplexMath.step(0,-1,.18)==-.18);ok(ComplexMath.step(0,.1,.18)==.1);
        ok(!ComplexMath.worldCoord(Double.NaN,0,0));ok(!ComplexMath.worldCoord(0,400,0));ok(!ComplexMath.worldCoord(30000000,62,0));ok(ComplexMath.worldCoord(-97,63,67));
        System.out.println("PASS "+checks+" pure path/motion tests");
    }
}
