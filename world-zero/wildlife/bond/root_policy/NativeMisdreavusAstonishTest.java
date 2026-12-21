package origins.partybond.root;
import static origins.partybond.root.NativeMisdreavusAstonish.*;
import static origins.partybond.root.MisdreavusAstonish.*;

public final class NativeMisdreavusAstonishTest {
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativeMisdreavusAstonish.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.strike(new Object(),0).state()==State.OFF);
        ok(nominalMilli(1000,Tier.NORMAL)==950&&nominalMilli(1000,Tier.REAR)==1200);
        ok(nominalMilli(1001,Tier.NORMAL)==950&&nominalMilli(1001,Tier.REAR)==1201);
        ok(nominalMilli(0,Tier.NORMAL)==0&&nominalMilli(1_000_001,Tier.REAR)==0&&nominalMilli(1000,null)==0);
        for(int i:new int[]{1,11,101,1000,1001,12345,1_000_000})for(var tier:Tier.values()){
            float actual=nominal(i,tier);double exact=(double)nominalMilli(i,tier)/1000;
            ok(actual>=0&&actual<=exact&&exact-actual<=Math.ulp(actual));
        }
        ok(COOLDOWN==100&&RANGE==3);
        System.out.println("PASS typed F015 OFF, exact agent-reviewed 95/120 percent B, conservative float and exclusive single native hit boundary");
    }
}
