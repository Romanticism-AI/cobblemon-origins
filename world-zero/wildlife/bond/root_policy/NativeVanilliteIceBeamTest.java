package origins.partybond.root;
import static origins.partybond.root.NativeVanilliteIceBeam.*;
import static origins.partybond.root.VanilliteIceBeam.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeVanilliteIceBeamTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeVanilliteIceBeam.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.action(new Object(),0,Step.AIM).state()==State.OFF&&off.previewVariant(0)==null&&off.due(new Object())==-1);
        ok(nominalMilli(1000,false)==1400&&nominalMilli(1000,true)==1620&&nominalMilli(0,true)==0);
        for(int base:new int[]{1,1000,1337,999999,1000000})for(boolean loaded:new boolean[]{true,false}){
            double exact=(double)nominalMilli(base,loaded)/1000;float out=nominal(base,loaded);ok(out<=exact&&exact-out<=Math.ulp(out));
        }
        var eye=new V(0,1,0);var d=new V(1,0,0);
        ok(new V(15,1,0).equals(contact(eye,d,new V(15,0,-1),new V(16,2,1),15)));
        ok(contact(eye,d,new V(15,0,-1),new V(16,2,1),12)==null&&contact(eye,d,new V(15.01,0,-1),new V(16,2,1),15)==null);
        ok(new V(12,1,0).equals(contact(eye,d,new V(12,0,-1),new V(13,2,1),12)));
        ok(!NativeF030WeaponCustody.verifies(null,0,null,null)&&!receipt(null,null,null,1,true,null,0));
        ok(!new PriorIceReceipt(new Object(),new Object(),null,null,0,null,true,true).valid(null,null,new Object(),null,0));
        var fence=new CasingFence();var proof=new Object();var action=new Object();
        ok(fence.claim(proof,action,"exact-field-1")&&!fence.claim(proof,new Object(),"exact-field-2")
            &&!fence.claim(new Object(),action,"exact-field-2")&&!fence.claim(new Object(),new Object(),new String("exact-field-1"))
            &&fence.claim(new Object(),new Object(),"exact-field-2"));
        ok(Variant.BASE.cast==9&&Variant.NOZZLE.cast==6&&CD==180&&GAIN==40&&EXPIRY==120);
        System.out.println("PASS typed native F030 OFF, exact 140/162% B, 15/12 range and 9/6 cast, absent gear/damage proof refused");
    }
}
