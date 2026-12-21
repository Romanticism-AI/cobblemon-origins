package origins.qa.lifecycle;
import java.util.*;
import origins.partybond.root.CurrentLifecycleCombatAdmissionBridge;
import static origins.qa.lifecycle.NativeWorkshopPlainWitness.*;
final class NativeWorkshopPlainWitnessTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var codes=new TreeSet<Integer>();for(var x:WorkshopPlainOrders.EXACT){ok(codes.add(x.code())&&WorkshopPlainOrders.classify(x.command())==x&&x.grade()>=1&&x.grade()<=3);}
        ok(codes.equals(Set.of(11,12,13,21,22,23,31,32,33,41,42,43,51,52,53,71,72,73,81,82,83,91,92,93)));
        for(var invalid:new String[]{"trigger owfn_input set 1","trigger owfn_input set 8","trigger owfn_input set 011","trigger owfn_input set +11","trigger owfn_input add 11","/trigger owfn_input set 11","trigger owfn_input set 11 ","minecraft:trigger owfn_input set 11","trigger owfn_input set 94","say secret"})ok(WorkshopPlainOrders.classify(invalid)==null);
        var objective=new Object();var a=new ScoreFrame(objective,0,false,7,1,3,0,99,7,1,3,100);
        var b=new ScoreFrame(objective,11,true,7,1,3,0,99,7,1,3,100);
        ok(acceptedTransition(a,b,11)&&!acceptedTransition(a,b,12)&&!acceptedTransition(b,b,11));
        ok(!acceptedTransition(a,new ScoreFrame(objective,11,false,7,1,3,0,99,7,1,3,100),11));
        ok(!acceptedTransition(a,new ScoreFrame(new Object(),11,true,7,1,3,0,99,7,1,3,100),11));
        ok(!acceptedTransition(a,new ScoreFrame(objective,11,true,8,1,3,0,99,7,1,3,100),11));
        ok(!acceptedTransition(a,new ScoreFrame(objective,11,true,7,1,4,0,99,7,1,3,100),11));
        ok(!acceptedTransition(a,new ScoreFrame(objective,11,true,7,1,3,1,99,7,1,3,100),11));
        ok(!acceptedTransition(a,new ScoreFrame(objective,11,true,7,1,3,0,99,7,1,3,101),11));
        var off=candidateOnly(false,null,null,null);ok(!off.arm(true)&&off.mailbox(null,null,0)==null);
        before(null,null);accepted(null,null,null,11,11);after(null,null);off.close();
        var no=LateNativeLifecycleRegistration.registerWorkshop(false,null,null,null,null,null,null,null,null,null,null);
        ok(!no.active()&&no.savedWorkshopWorld(null,null,0)==null);
        ok(!FabricPrivateLifecycle.workshopInputExecutorOnly(false,null,null,null).arm(true));
        try{FabricPrivateLifecycle.workshopInputExecutorOnly(true,null,no,null);throw new AssertionError();}catch(java.io.IOException expected){}
        var bridge=CurrentLifecycleCombatAdmissionBridge.lateWorkshopCandidateOnly(false,null,null);
        ok(!bridge.latePlainBound(null,null)&&!bridge.lateWorkshopPlainBound(null,null)&&bridge.lateWorkshopPlainSessionId(null,null,null,null,null,0)==null);
        System.out.println("PASS exact 24 32-pack paid command codes, native locked-score transition shape, wrong scope/clock/leave/replay refusal, default OFF no real callback or writer");
    }
}
