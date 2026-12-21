package origins.partybond.root;
import static origins.partybond.root.NativeShellderSpikeVolley.*;
import static origins.partybond.root.ShellderSpikeVolley.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
public final class NativeShellderSpikeVolleyTest{
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativeShellderSpikeVolley.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.aim(new Object(),0).status()==Status.OFF&&off.impact(new Object(),7,0).status()==Status.OFF);
        ok(nominalMilli(1000,Tier.PRIMARY)==380&&nominalMilli(1000,Tier.FOLLOWUP)==380&&nominalMilli(1000,Tier.SKILL_LINK)==120);
        for(int b:new int[]{1,1000,1001,12345,1_000_000})for(Tier t:Tier.values()){
            double expected=(double)nominalMilli(b,t)/1000;float actual=nominal(b,t);
            ok(actual>=0&&actual<=expected&&expected-actual<=Math.ulp(actual));
        }
        var p=new V(0,1,0);var d=new V(1,0,0);var body=new Body(new V(14,0,-.5),new V(15,2,.5));
        ok(new V(14,1,0).equals(contact(p,d,body)));
        ok(contact(p,new V(-1,0,0),body)==null&&contact(p,new V(2,0,0),body)==null
            &&contact(p,d,new Body(new V(14.01,0,-.5),new V(15,2,.5)))==null);
        ok(!exactReceipt(null,null,null,0,true,20,0,10,0,null));
        ok(CAST==7&&INTERVAL==3&&COOLDOWN==100&&LOCK_TICKS==16&&LINK_CD==160);
        System.out.println("PASS typed F021 OFF, exact 38/12% B, first native body contact/14 range, and absent receipt refused");
    }
}
