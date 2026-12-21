package origins.partybond.root;
import static origins.partybond.root.NativeZubatSupersonic.*;
import static origins.partybond.root.ZubatSupersonic.*;
final class NativeZubatSupersonicTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeZubatSupersonic.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.action(new Object(),0,Phase.SEND_AIM).status()==Status.OFF&&off.action(new Object(),17,Phase.RETURN).status()==Status.OFF
            &&off.pendingDue(new Object())==-1&&off.returnDue(new Object())==-1);
        ok(nominalMilli(1000,Phase.SEND,false)==650&&nominalMilli(1000,Phase.LOCK,false)==1400&&nominalMilli(1000,Phase.LOCK,true)==1750);
        ok(nominalMilli(1000,Phase.RETURN,false)==0&&nominalMilli(1000,Phase.SEND,true)==0);
        for(int b:new int[]{1,1000,12345,1000000})for(Phase p:new Phase[]{Phase.SEND,Phase.LOCK})for(boolean empowered:new boolean[]{false,true}){
            double exact=(double)nominalMilli(b,p,empowered)/1000;float actual=nominal(b,p,empowered);ok(actual<=exact&&exact-actual<=Math.ulp(actual));
        }
        ok(!receipt(null,null,null,1,true,null,0)&&SEND_CAST==4&&SEND_CD==140&&ECHO_LIFE==80&&LOCK_CAST==8&&LOCK_CD==260);
        System.out.println("PASS typed native F032 OFF: exact 65/140/175% B, 4t/8t casts, absent return/hit/Fletch proof denied");
    }
}
