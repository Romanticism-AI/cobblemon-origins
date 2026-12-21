package origins.reedglass.aron;
import static origins.reedglass.aron.AronShellWindow.Intent.*;
final class AronShellWindowTest {
    static final Object HIT1=new Object(),HIT2=new Object();
    private static int passed;
    private static void need(boolean b){if(!b)throw new AssertionError("case "+(passed+1));passed++;}
    private static boolean hit(AronShellWindow w,int t,Object key,float before,float after,boolean exact){
        w.before(t,key,before,4,exact);
        return w.after(t,key,after,4,4,false,exact);
    }
    private static AronShellWindow first(){
        var w=new AronShellWindow();
        need(hit(w,10,HIT1,16,12,true));
        need(w.worldTick(10,true)==WARN);
        return w;
    }
    private static void steps(AronShellWindow w,int from,int to){
        for(int i=from;i<=to;i++)need(w.worldTick(i,true)==NONE);
    }
    public static void main(String[] args){
        need(AronShellWindow.bed(1749.5,70,806.5));
        need(!AronShellWindow.bed(1748.5,70,806.5));
        for(double x:new double[]{1746.5,1747,1747.5,1748,1748.5})need(AronShellWindow.contact(x,70,806.5));
        need(!AronShellWindow.contact(1745.5,70,806.5));
        need(!AronShellWindow.contact(1749.5,70,806.5));
        need(!AronShellWindow.contact(1748.5,71,806.5));
        need(!AronShellWindow.contact(1748.5,70,805.9));
        need(!AronShellWindow.contact(Double.NaN,70,806.5));
        var w=first();
        need(w.worldTick(10,true)==NONE);
        steps(w,11,19);
        need(hit(w,20,HIT2,12,8,true));
        need(w.worldTick(20,true)==BRACE);
        steps(w,21,50);
        need(!hit(w,51,HIT2,8,4,true));
        var exit=first();
        need(exit.worldTick(11,false)==NONE); // exact adjacent dry exit
        need(!hit(exit,12,HIT2,12,8,true));
        need(exit.worldTick(12,true)==NONE);
        var wait=first();
        steps(wait,11,36);
        need(!hit(wait,37,HIT2,12,8,true));
        need(wait.worldTick(37,true)==NONE);
        var missed=first();
        need(missed.worldTick(12,true)==NONE);
        need(!hit(missed,13,HIT2,12,8,true));
        var prewarn=new AronShellWindow();
        need(hit(prewarn,10,HIT1,16,12,true));
        need(!hit(prewarn,10,HIT2,12,8,true));
        need(prewarn.worldTick(10,true)==NONE);
        var sameTick=first();
        need(!hit(sameTick,10,HIT2,12,8,true));
        need(sameTick.worldTick(11,true)==NONE);
        var stale=first();
        steps(stale,11,19);
        stale.before(20,HIT2,12,4,true);
        need(!stale.after(21,HIT2,8,4,4,false,true));
        need(stale.worldTick(20,true)==NONE);
        var foreign=first();
        steps(foreign,11,19);
        need(!hit(foreign,20,HIT2,12,8,false));
        need(foreign.worldTick(20,true)==NONE);
        var duplicate=first();
        steps(duplicate,11,19);
        duplicate.before(20,HIT2,12,4,true);
        duplicate.before(20,HIT2,12,4,true);
        need(!duplicate.after(20,HIT2,8,4,4,false,true));
        need(duplicate.worldTick(20,true)==NONE);
        var noLoss=first();
        steps(noLoss,11,19);
        need(!hit(noLoss,20,HIT2,12,12,true));
        need(noLoss.worldTick(20,true)==NONE);
        var lethal=first();
        steps(lethal,11,19);
        need(!hit(lethal,20,HIT2,12,0,true));
        need(lethal.worldTick(20,true)==NONE);
        var blocked=first();
        steps(blocked,11,19);
        blocked.before(20,HIT2,12,4,true);
        need(!blocked.after(20,HIT2,8,4,4,true,true));
        need(blocked.worldTick(20,true)==NONE);
        var different=first();
        steps(different,11,19);
        different.before(20,HIT2,12,4,true);
        need(!different.after(20,new Object(),8,4,4,false,true));
        need(different.worldTick(20,true)==NONE);
        var leftAfterHit=first();
        steps(leftAfterHit,11,19);
        need(hit(leftAfterHit,20,HIT2,12,8,true));
        need(leftAfterHit.worldTick(20,false)==NONE);
        need(leftAfterHit.worldTick(21,true)==NONE);
        var timeout=first();
        steps(timeout,11,34);
        need(hit(timeout,35,HIT2,12,8,true));
        need(timeout.worldTick(35,true)==BRACE);
        var noCallback=first();
        steps(noCallback,11,19);
        noCallback.before(20,HIT2,12,4,true);
        need(noCallback.worldTick(20,true)==NONE);
        need(!hit(noCallback,21,HIT2,12,8,true));
        var arithmetic=new AronShellWindow();
        need(!hit(arithmetic,Integer.MAX_VALUE,HIT1,16,12,true));
        need(arithmetic.worldTick(Integer.MAX_VALUE,true)==NONE);
        var empty=new AronShellWindow();
        need(!hit(empty,10,null,16,12,true));
        need(empty.worldTick(10,true)==NONE);
        need(!hit(empty,11,HIT1,16,Float.NaN,true));
        need(empty.worldTick(11,true)==NONE);
        System.out.println(passed+" Aron two-wound warning/retreat/deadline/one-shell and geometry assertion cases passed");
    }
}
