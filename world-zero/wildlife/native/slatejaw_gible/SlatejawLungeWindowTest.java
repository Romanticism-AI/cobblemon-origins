package origins.slatejaw.gible;
import static origins.slatejaw.gible.SlatejawLungeWindow.*;
final class SlatejawLungeWindowTest {
    private static int passed;
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(passed+1));passed++;}
    private static SlatejawLungeWindow warned(){
        var w=new SlatejawLungeWindow();
        for(int i=0;i<5;i++)need(w.tick(i,true,true,false)==Decision.NONE);
        need(w.tick(5,true,true,false)==Decision.WARNING);return w;
    }
    public static void main(String[] args){
        need(approach(-771.5,134,2291.5));
        need(!approach(-765.5,134,2292.5)); // watch
        need(!approach(-749.5,137,2303.5)); // screened retreat
        need(!approach(-773.5,133,2289.5)); // never launch on a player inside mouth
        need(!approach(Double.NaN,134,2291.5));
        need(centered(-774.5,133,2289.5,DEN));
        need(!centered(-774.5,133,2289.5,SILL));
        need(!centered(-774.5,133,2289.5,null));
        var w=warned();
        need(w.tick(5,true,true,false)==Decision.NONE);
        for(int i=6;i<13;i++)need(w.tick(i,true,true,false)==Decision.NONE);
        need(w.tick(13,true,true,false)==Decision.LUNGE);
        need(w.tick(13,true,true,false)==Decision.NONE);
        w.completed(true,true);
        for(int i=14;i<22;i++)need(w.tick(i,true,false,true)==Decision.NONE);
        for(int i=22;i<32;i++)need(w.tick(i,false,false,true)==Decision.NONE);
        need(w.tick(32,true,false,true)==Decision.NONE); // approaching again resets quiet
        for(int i=33;i<52;i++)need(w.tick(i,false,false,true)==Decision.NONE);
        need(w.tick(52,false,false,true)==Decision.RETURN);
        w.completed(false,true);
        for(int i=53;i<90;i++)need(w.tick(i,true,true,false)==Decision.NONE);
        var fled=warned();
        need(fled.tick(6,false,true,false)==Decision.NONE);
        for(int i=7;i<17;i++)need(fled.tick(i,true,true,false)==Decision.NONE);
        var missed=warned();
        need(missed.tick(7,true,true,false)==Decision.NONE);
        for(int i=8;i<17;i++)need(missed.tick(i,true,true,false)==Decision.NONE);
        var wrongOrigin=warned();
        need(wrongOrigin.tick(6,true,false,true)==Decision.NONE);
        var unable=warned();
        for(int i=6;i<13;i++)need(unable.tick(i,true,true,false)==Decision.NONE);
        need(unable.tick(13,true,true,false)==Decision.LUNGE);
        unable.completed(true,false);
        for(int i=14;i<36;i++)need(unable.tick(i,false,false,true)==Decision.NONE);
        need(unable.tick(Integer.MAX_VALUE,true,true,false)==Decision.NONE);
        need(SlatejawNativeGibleLunge.arm(false,null,null,null,null,null)==null);
        need(SlatejawNativeGibleLunge.arm(true,null,null,null,null,null)==null);
        System.out.println(passed+" Gible one-shot warning/ambush/return, retreat, missed tick and native OFF assertions passed");
    }
}
