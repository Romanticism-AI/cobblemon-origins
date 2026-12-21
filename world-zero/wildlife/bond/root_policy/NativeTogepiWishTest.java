package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativeTogepiWish.*;
import static origins.partybond.root.TogepiWish.*;
final class NativeTogepiWishTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeTogepiWish.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0,Step.AIM).state()==State.OFF&&off.cast(new Object(),48,Step.RESOLVE).state()==State.OFF
            &&off.pendingDeliveryTick(new Object())==-1);
        ok(amount(1000,true,1000)==600&&amount(1000,false,1000)==850&&amount(1000,false,10)==10);
        ok(amount(1,false,1000)==0&&amount(1000,true,0)==0&&amount(1_000_001,false,10)==0);
        var op=new Object();var ledger=new Object();var who=UUID.randomUUID();var mon=UUID.randomUUID();
        var cooldown=new Cooldown(ledger,op,who,mon,8,348);
        ok(cooldown.valid(op,who,mon,8)&&!cooldown.valid(new Object(),who,mon,8)&&!cooldown.valid(op,who,UUID.randomUUID(),8)
            &&!new Cooldown(op,op,who,mon,8,348).valid(op,who,mon,8));
        ok(!receipt(null,op,null,48,1,2,20,1,new Object(),new Object()));
        var offLedger=NativeWishCooldownCustody.candidateOnly(false,null,null,null,null,null);
        ok(!offLedger.ready(null,0)&&offLedger.reserve(null,op,0,340)==null&&!offLedger.retains(cooldown,40));
        ok(WINDUP==8&&DELAY==40&&COOLDOWN==340);
        System.out.println("PASS typed native F029 OFF, delay 40t/340t cooldown, exact 60/85% H, proposed cooldown identity and absent heal receipt denied");
    }
}
