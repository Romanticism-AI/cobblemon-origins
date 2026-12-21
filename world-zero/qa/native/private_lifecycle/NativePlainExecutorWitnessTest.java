package origins.qa.lifecycle;
import origins.partybond.root.CurrentLifecycleCombatAdmissionBridge;
final class NativePlainExecutorWitnessTest{
    // A Java method-reference fixture verifies actual hidden Runnable stack visibility without launching the native handler.
    private static final class Probe{
        boolean accepted;
        void merged(){accepted=probe();}
        void executor(){merged();}
        void queued(){Runnable original=this::executor;original.run();}
    }
    private static boolean probe(){
        return StackWalker.getInstance(java.util.Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES))
            .walk(f->NativePlainExecutorWitness.exactFrames(f.skip(1).limit(3).toList(),Probe.class,"merged","()V","executor","()V"));
    }
    public static void main(String[] args)throws Exception{
        var off=NativePlainExecutorWitness.candidateOnly(false,null,null,null,null,null,null);
        if(off.arm(true)||off.exactPlainExecutor(null,null,null,null,null,0)!=null||NativePlainExecutorWitness.exactCaller(java.util.List.of()))throw new AssertionError();
        NativePlainExecutorWitness.observe(null,null);off.close();
        var late=FabricPrivateLifecycle.latePlainExecutorOnly(false,null,null,null,null,null);if(late.arm(true))throw new AssertionError();
        var noRegistration=LateNativeLifecycleRegistration.register(false,null,null,null,null,null,null,null,null,null,null);
        try{FabricPrivateLifecycle.latePlainExecutorOnly(true,null,noRegistration,null,null,null);throw new AssertionError();}catch(java.io.IOException expected){}
        var workshop=FabricPrivateLifecycle.workshopPlainExecutorOnly(false,null,null,null,null,null);if(workshop.arm(true))throw new AssertionError();
        try{FabricPrivateLifecycle.workshopPlainExecutorOnly(true,null,noRegistration,null,null,null);throw new AssertionError();}catch(java.io.IOException expected){}
        var combat=CurrentLifecycleCombatAdmissionBridge.lateCommercialCandidateOnly(false,null,null);
        if(combat.latePlainBound(null,null)||combat.latePlainSession(null,null,null,null,null,0)!=null)throw new AssertionError();
        var s=new Object();var w=new Object();var a=new Object();var h=new Object();var p=new Object();var session=new Object();
        var f=new NativePlainCommandFence(true);var frame=f.enter(s,w,a,h,p,session,5,1L<<34);
        if(frame==null||f.current(s,w,a,h,p,session,5,1L<<34)!=frame||f.current(s,w,a,h,p,new Object(),5,1L<<34)!=null
            ||f.current(s,w,a,h,p,session,6,1L<<34)!=null||f.current(s,w,a,h,p,session,5,(1L<<34)+1)!=null||!f.finish(frame)
            ||f.current(s,w,a,h,p,session,5,1L<<34)!=null||f.enter(s,w,a,h,p,session,6,1L<<34)!=null)throw new AssertionError();
        var packet=new Object();frame=f.enter(s,w,a,h,packet,session,6,1L<<34);
        if(frame==null||f.enter(s,w,a,h,new Object(),session,6,1L<<34)!=null||f.finish(frame))throw new AssertionError();
        var direct=new Probe();direct.executor();if(direct.accepted)throw new AssertionError("non-queued caller accepted");
        var queued=new Probe();queued.queued();if(!queued.accepted)throw new AssertionError("runtime hidden native-shaped method reference unavailable");
        System.out.println("PASS exact registered late native plain executor OFF; original callback identity, session/world clock, replay/reentrancy denied, hidden Runnable-shaped Java fixture");
    }
}
