package origins.cindervein.larvitar;

import static origins.cindervein.larvitar.LarvitarDustWindow.Intent.*;

final class LarvitarDustWindowTest {
    static final Object SOURCE=new Object();
    private static int passed;
    private static void need(boolean x){if(!x)throw new AssertionError("case "+(passed+1));passed++;}
    private static LarvitarDustWindow hit(){
        var w=new LarvitarDustWindow();
        w.before(10,SOURCE,18,6,true);
        need(w.after(10,SOURCE,12,6,6,false,true));
        return w;
    }
    private static boolean paired(float before,float expected,float base,float dealt,boolean blocked,boolean exact,Object key,int after){
        var w=new LarvitarDustWindow();
        w.before(10,SOURCE,before,6,true);
        return w.after(after,key,expected,base,dealt,blocked,exact);
    }
    public static void main(String[] args){
        need(LarvitarDustWindow.bed(-1110.5,137,2327.5));
        need(!LarvitarDustWindow.bed(-1110.5,137,2328.5));
        need(LarvitarDustWindow.contact(-1110.5,137,2328.5));
        need(LarvitarDustWindow.contact(-1109.5,137,2328.5));
        need(!LarvitarDustWindow.contact(-1110.5,138,2329.5)); // first dry exit
        need(!LarvitarDustWindow.contact(-1105.5,137,2334.5)); // watch
        need(!LarvitarDustWindow.contact(-1111.2,137,2328.5));
        need(!LarvitarDustWindow.contact(Double.NaN,137,2328.5));
        need(!paired(10,10,5,5,false,true,SOURCE,10)); // no actual HP loss
        need(!paired(10,0,10,10,false,true,SOURCE,10)); // lethal
        need(!paired(10,5,5,5,true,true,SOURCE,10));
        need(!paired(10,5,5,5,false,false,SOURCE,10));
        need(!paired(10,5,5,5,false,true,new Object(),10));
        need(!paired(10,5,5,5,false,true,SOURCE,11));
        need(!paired(10,Float.NaN,5,5,false,true,SOURCE,10));
        need(!paired(10,5,5,Float.POSITIVE_INFINITY,false,true,SOURCE,10));
        var duplicate=new LarvitarDustWindow();
        duplicate.before(10,SOURCE,15,2,true);
        duplicate.before(10,SOURCE,15,2,true);
        need(!duplicate.after(10,SOURCE,13,2,2,false,true));
        need(duplicate.worldTick(10,true)==NONE);
        var w=hit();
        need(w.worldTick(10,true)==WARN);
        need(w.worldTick(10,true)==NONE); // no duplicate warning
        for(int i=11;i<24;i++)need(w.worldTick(i,true)==NONE);
        need(w.worldTick(24,true)==SLOW);
        for(int i=25;i<40;i++)need(w.worldTick(i,true)==NONE);
        var stepped=hit();
        need(stepped.worldTick(10,true)==WARN);
        need(stepped.worldTick(11,false)==NONE); // actual dry exit is out of footprint
        for(int i=12;i<29;i++)need(stepped.worldTick(i,true)==NONE);
        var missed=hit();
        need(missed.worldTick(10,true)==WARN);
        need(missed.worldTick(12,true)==NONE);
        need(missed.worldTick(24,true)==NONE);
        var strike=hit();
        need(strike.worldTick(10,true)==WARN);
        strike.before(11,SOURCE,12,6,true); // second hit or unrelated hit cancels this response
        need(!strike.after(11,SOURCE,6,6,6,false,true));
        need(strike.worldTick(11,true)==NONE);
        need(strike.worldTick(24,true)==NONE);
        var delayed=hit();
        need(delayed.worldTick(12,true)==NONE);
        need(CinderveinNativeLarvitarDust.arm(false,null,null,null,null,null)==null);
        need(CinderveinNativeLarvitarDust.arm(true,null,null,null,null,null)==null);
        System.out.println(passed+" Larvitar distinct nonlethal damage/dust/stay-or-exit/effect-at-most-once and OFF assertions passed");
    }
}
