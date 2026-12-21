package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativeChikoritaSootheWind.*;
import static origins.partybond.root.ChikoritaSootheWind.*;
final class NativeChikoritaSootheWindTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeChikoritaSootheWind.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.START,-1).state()==State.OFF&&off.cast(new Object(),7,Step.PULSE,0).state()==State.OFF);
        ok(amount(1000,true,1000)==200&&amount(1000,false,1000)==350&&amount(1000,false,15)==15);
        ok(CAST==7&&INTERVAL==20&&COOLDOWN==200&&DURABLE_FROM_AIM==207&&Shape.BASE.range==7);
        var cue=new Object();var owner=UUID.randomUUID();var cd=new Cooldown(new Object(),cue,owner,0,207);
        ok(cd.valid(cue,owner,0)&&!cd.valid(new Object(),owner,0));
        var bank=NativeSootheWindCooldownCustody.candidateOnly(false,null,null,null,null,null);
        ok(!bank.ready(null,0)&&bank.reserve(null,cue,0,207)==null&&!bank.retains(cd,27));
        ok(!receipt(null,null,1,2,20));
        System.out.println("PASS typed native F038 OFF: two 7t/20t pulses, exact .35/.20H and base cone, missing party/weapon/heal receipt refused");
    }
}
