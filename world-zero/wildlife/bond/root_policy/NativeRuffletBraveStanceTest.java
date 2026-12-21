package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.RuffletBraveStance.*;
import static origins.partybond.root.NativeRuffletBraveStance.*;
public final class NativeRuffletBraveStanceTest {
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativeRuffletBraveStance.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.arm(new Object(),1)==Arm.OFF&&off.beforeNativeAbsorption(null,8,0)==8&&!off.afterNativeDamage(null,0));
        var scope=new Scope(new Object(),new Object(),new Object(),new Object(),UUID.randomUUID(),new Object());
        var seat=new Seat(scope,Affinity.FLYING,true,true);
        ok(seat.same(new Seat(scope,Affinity.FLYING,true,true))&&!seat.same(new Seat(scope,Affinity.NORMAL,true,true)));
        ok(!seat.same(new Seat(scope,Affinity.FLYING,true,false))&&!new Seat(scope,Affinity.OTHER,true,true).valid());
        for(float stock:new float[]{.0625f,1,8,20,512}){
            float out=reduced(stock);ok(out<stock&&out>0&&stock-(double)out<=stock*.15d);
        }
        ok(sane(20,2,16,0,6)&&!sane(20,2,15,0,6));
        System.out.println("PASS typed F019 OFF, exact exclusive Warrior scope, conservative frontal stock reduction and paired readback");
    }
}
