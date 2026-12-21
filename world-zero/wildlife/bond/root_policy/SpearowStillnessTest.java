package origins.partybond.root;
import static origins.partybond.root.SpearowStillness.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class SpearowStillnessTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    static Tick tick(Object c,int t,V p,V q,boolean st){return new Tick(c,new Object(),new Object(),new Object(),t,p,q,st,true,true,true);}
    public static void main(String[] args){var s=new SpearowStillness();var c=new Object();var p=new V(1,64,1);s.begin(c,p,10);for(int t=11;t<=19;t++)ok(s.advance(tick(c,t,p,p,true)));ok(s.exact(c,p,19)&&!s.exact(new Object(),p,19));s.begin(c,p,20);ok(!s.advance(tick(c,22,p,p,true))&&!s.exact(c,p,29));s.begin(c,p,30);ok(!s.advance(tick(c,31,p,p,false)));System.out.println("PASS F059 exact 9 contiguous stationary receipts, no gap, input movement or foreign cue");}
}
