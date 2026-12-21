package origins.partybond.root;
import static origins.partybond.root.NativeHoothootDreamEater.*;
import static origins.partybond.root.HoothootDreamEater.Outcome;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class NativeHoothootDreamEaterTest {
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativeHoothootDreamEater.candidateOnly(false,null,null,null,null,null,null,null,null);
        ok(!off.beforeImpact(new Object(),null,0)&&off.afterImpact(new Object(),null,true,0)==Outcome.OFF);
        ok(effective(10,5)==5000&&effective(10,10)==0&&effective(10,0)==10000);
        ok(effective(1.0008f,1.0001f)==0&&effective(Float.NaN,0)==0&&effective(1,-1)==0);
        ok(milliFloor(1.0006f)==1000&&milliCeil(1.0006f)==1001);
        ok(healingObserved(18,20,20,2)&&!healingObserved(18,20,20,1)&&!healingObserved(18,18,20,1));
        ok(!healingObserved(18,21,20,3)&&!healingObserved(0,1,20,1)&&!healingObserved(18,Float.NaN,20,1));
        var p=new V(0,1,0);var d=new V(1,0,0);var lo=new V(4,0,-1);var hi=new V(5,2,1);
        ok(intersects(p,d,lo,hi,6)&&!intersects(p,d,lo,hi,3)&&!intersects(p,new V(0,0,1),lo,hi,6));
        ok(intersects(p,d,new V(-1,0,-1),new V(1,2,1),6)); // overlapping intervening living entity
        var pairs=new Pairs();var action=new Object();var event=new Object();
        ok(pairs.claim(action,event)&&!pairs.claim(action,new Object())&&!pairs.claim(new Object(),event));
        ok(!pairs.claim(null,event)&&!pairs.claim(action,action));
        for(int i=1;i<1024;i++)ok(pairs.claim(new Object(),new Object()));
        ok(!pairs.claim(new Object(),new Object()));
        System.out.println("PASS typed F013 OFF, actual HP-only fixed-point loss, intervening-target check and native heal readback");
    }
}
