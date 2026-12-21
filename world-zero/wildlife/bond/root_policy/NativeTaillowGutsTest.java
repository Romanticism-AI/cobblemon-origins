package origins.partybond.root;
import static origins.partybond.root.NativeTaillowGuts.*;
final class NativeTaillowGutsTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.activate(null,null)==State.OFF&&!off.advance(1)&&off.read(1)==null&&!off.retains(null,1)&&SPEED==15&&DAMAGE==8&&LIFE==80&&CD==440);
        System.out.println("PASS F060 Guts exact +15% native speed and 8% direct token/80t/440t, OFF no forged threshold or direct lease");}
}
