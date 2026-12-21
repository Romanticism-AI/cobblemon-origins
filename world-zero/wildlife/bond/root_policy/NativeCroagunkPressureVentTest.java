package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.NativeCroagunkPressureVent.*;
import static origins.partybond.root.CroagunkPressureVent.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeCroagunkPressureVentTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeCroagunkPressureVent.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.action(new Object(),0,Step.AIM).state()==State.OFF&&off.action(new Object(),9,Step.VENT).state()==State.OFF&&off.due(new Object())==-1);
        ok(nominalMilli(1000,false)==1250&&nominalMilli(1000,true)==1550&&nominalMilli(0,true)==0);
        var eye=new V(0,1,0);ok(cone(eye,new V(3.5,1,0),1,0)&&!cone(eye,new V(3.501,1,0),1,0));
        ok(cone(eye,new V(2,1,1.99),1,0)&&!cone(eye,new V(1.99,1,2),1,0)&&!cone(eye,new V(-1,1,0),1,0));
        var owner=UUID.randomUUID();var pet=UUID.randomUUID();var a=UUID.randomUUID();var b=UUID.randomUUID();
        var cd=new Cooldown(new Object(),owner,pet,10,210,true,a,b);
        ok(cd.valid(owner,pet,10,true)&&!cd.valid(owner,pet,10,false)&&!cd.validPressure(owner,pet,10,null,null));
        ok(!receipt(null,null,true,null)&&Shape.BASE.cast==9&&PAIR==120&&LIFE==100&&ICD==200&&COOLDOWN==300);
        var custody=NativeCroagunkCooldownCustody.candidateOnly(false,null,null,null,null,null);
        ok(!custody.ready(null,true,0)&&custody.reserveVent(null,null,0,300)==null&&!custody.retains(cd,10));
        System.out.println("PASS typed native F039 OFF: exact 125/155%B, 3.5/±45°, 9t/300t, missing distinct prior/cooldown/receipt denied");
    }
}
