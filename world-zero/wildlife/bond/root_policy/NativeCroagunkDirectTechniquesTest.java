package origins.partybond.root;
import static origins.partybond.root.NativeCroagunkDirectTechniques.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeCroagunkDirectTechniquesTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Technique.DRAIN).state()==State.OFF);
        ok(Technique.DRAIN.cast==6&&Technique.DRAIN.cd==200&&nominalMilli(1000,Technique.DRAIN)==1300);
        ok(Technique.SWEEP.cast==5&&Technique.SWEEP.cd==140&&nominalMilli(1000,Technique.SWEEP)==1000);
        ok(drainGrant(10,0,10,20)>.799&&drainGrant(10,0,10,20)<=.8);
        ok(drainGrant(10,9,10,20)>.179&&drainGrant(10,9,10,20)<=.18);
        ok(drainGrant(10,0,19.875f,20)==.125f&&drainGrant(10,10,10,20)==0&&drainGrant(10,0,0,20)==0);
        ok(drainGrant(Float.NaN,0,10,20)==0&&drainGrant(10,-1,10,20)==0&&drainGrant(1,0,10,20)<=.18);
        var eye=new V(0,1,0);
        ok(sweepCone(eye,new V(3,1,0),1,0)&&!sweepCone(eye,new V(3.01,1,0),1,0));
        ok(sweepCone(eye,new V(2,1,1),1,0)&&!sweepCone(eye,new V(2,1,1.5),1,0));
        var bridge=NativeCroagunkTechniqueReceiptLedger.candidateOnly(false,null,null,null);
        ok(bridge.current(null,new Object(),1)==null&&bridge.deliver(null,null,null,1)==null);
        System.out.println("PASS F039 closed direct 130/100%B, 6/5t, 200/140t, 70-degree 3-block cone, actual loss 18% heal capped 4%, no closed receipt");
    }
}
