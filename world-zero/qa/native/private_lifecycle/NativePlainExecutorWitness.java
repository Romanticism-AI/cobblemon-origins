package origins.qa.lifecycle;

import java.io.IOException;
import java.util.List;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7472;
import net.minecraft.server.MinecraftServer;
import origins.partybond.root.CurrentLifecycleCombatAdmissionBridge;
import static origins.qa.lifecycle.ArrivalClassSnapshot.Scope;
import static origins.qa.lifecycle.PlainTriggerIntent.Intent;

/** Default-OFF pinned noncanceling plain native executor observer. No command writes, account login or registration. */
public final class NativePlainExecutorWitness implements FabricPlainTriggerIntent.NativeIngress{
    interface ScopeAuthority{
        /** Independently selected exact current approved arrival/home-class court scope, not a packet-derived permission. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 actor,class_3244 handler,int tick);
    }
    interface Observer{
        /** Consume/read the original intent synchronously only. Stock native command has not executed yet. */
        void observed(Intent intent);
    }
    private static final String MOD="origins_plain_executor_private_review", WORKSHOP_MOD="origins_workshop_plain_executor_private_review";
    private static volatile NativePlainExecutorWitness active;
    private static boolean mountedOnce;
    private final boolean workshop;private final MinecraftServer server;private final LateNativeLifecycleRegistration.Registered registered;private final CombatLifecycleEvidence evidence;private final CurrentLifecycleCombatAdmissionBridge combat;
    private final ScopeAuthority scopes;private final Observer observer;private final FabricPlainTriggerIntent inspector;private final NativePlainCommandFence fence;
    private boolean retired,busy;
    private NativePlainExecutorWitness(boolean workshop,MinecraftServer s,LateNativeLifecycleRegistration.Registered r,CurrentLifecycleCombatAdmissionBridge c,FabricArrivalClassSnapshot profile,ScopeAuthority a,Observer o){
        this.workshop=workshop;server=s;registered=r;evidence=r==null?null:r.evidence();combat=c;scopes=a;observer=o;fence=new NativePlainCommandFence(s!=null);
        inspector=FabricPlainTriggerIntent.candidateOnly(s!=null,s,profile,s==null?null:this);
    }
    static NativePlainExecutorWitness candidateOnly(boolean on,MinecraftServer s,LateNativeLifecycleRegistration.Registered r,CurrentLifecycleCombatAdmissionBridge c,FabricArrivalClassSnapshot profile,
        ScopeAuthority a,Observer o)throws IOException{
        if(!on)return new NativePlainExecutorWitness(false,null,null,null,null,null,null);
        if(s==null||r==null||c==null||profile==null||a==null||o==null||!s.method_18854()||!r.current(s,r.evidence(),s.method_3780())||!c.latePlainBound(s,r.evidence()))throw new IOException("missing exact registered late plain lifecycle proof");
        return new NativePlainExecutorWitness(false,s,r,c,profile,a,o);
    }
    static NativePlainExecutorWitness workshopCandidateOnly(boolean on,MinecraftServer s,LateNativeLifecycleRegistration.Registered r,CurrentLifecycleCombatAdmissionBridge c,FabricArrivalClassSnapshot profile,
        ScopeAuthority a,Observer o)throws IOException{
        if(!on)return new NativePlainExecutorWitness(true,null,null,null,null,null,null);
        if(s==null||r==null||c==null||profile==null||a==null||o==null||!s.method_18854()||!r.current(s,r.evidence(),s.method_3780())||!c.lateWorkshopPlainBound(s,r.evidence()))
            throw new IOException("missing exact 32 registered plain scope");
        return new NativePlainExecutorWitness(true,s,r,c,profile,a,o);
    }
    private boolean bound(){return workshop?combat.lateWorkshopPlainBound(server,evidence):combat.latePlainBound(server,evidence);}
    /** Separate explicit future private fixture mount. Not called by any initializer; exact staging mod ID and same late combat proof are required. */
    synchronized boolean arm(boolean request){
        if(!request||retired||server==null||!server.method_18854()||!registered.current(server,evidence,server.method_3780())||!bound()||!FabricLoader.getInstance().isModLoaded(workshop?WORKSHOP_MOD:MOD))return false;
        synchronized(NativePlainExecutorWitness.class){if(mountedOnce||active!=null)return false;mountedOnce=true;active=this;return true;}
    }
    /** Requires transformed stock executor calling the merged Mixin observer, not an arbitrary public bridge call. */
    static boolean exactCaller(List<StackWalker.StackFrame> f){
        return exactFrames(f,class_3244.class,"origins$plainExecutorWitness",
            "(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V",
            "method_44356","(Lnet/minecraft/class_7472;)V");
    }
    static boolean exactFrames(List<StackWalker.StackFrame> f,Class<?> owner,String mergedName,String mergedDescriptor,String executorName,String executorDescriptor){
        if(f==null||f.size()<3)return false;
        var merged=f.get(0);var executor=f.get(1);var queued=f.get(2);var lambda=queued.getDeclaringClass();
        return merged.getDeclaringClass()==owner&&merged.getMethodName().contains(mergedName)&&merged.getDescriptor().equals(mergedDescriptor)
            &&executor.getDeclaringClass()==owner&&executor.getMethodName().equals(executorName)&&executor.getDescriptor().equals(executorDescriptor)
            &&lambda.isHidden()&&lambda.getNestHost()==owner.getNestHost()&&lambda.getName().startsWith(owner.getName()+"$$Lambda")
            &&queued.getMethodName().equals("run")&&queued.getDescriptor().equals("()V");
    }
    private static boolean originalCaller(boolean workshop){
        return StackWalker.getInstance(java.util.Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES))
            .walk(frames->{var f=frames.skip(2).limit(3).toList();return exactCaller(f)&&f.getFirst().getMethodName().contains("origins$plainExecutorWitness32")==workshop;});
    }
    /** Called before the single stock method_58590 invocation. No cancellation, command rewrite or native invocation here. */
    public static void observe(class_3244 handler,class_7472 packet){
        var host=active;if(host==null||handler==null||packet==null||!host.server.method_18854())return;
        try{if(!originalCaller(host.workshop)||!host.registered.current(host.server,host.evidence,host.server.method_3780())){host.close();return;}host.inspectOriginal(handler,packet);}
        catch(RuntimeException|LinkageError denied){host.close();}
    }
    private Object session(class_3218 w,class_3222 p,class_3244 h,int t){
        return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&p!=null&&h!=null&&w!=null&&p.field_13987==h&&h.method_32311()==p
            &&p.method_37908()==w&&w.method_8503()==server&&registered.allows(server,evidence,p.method_5667(),t)&&bound()?(workshop?combat.lateWorkshopPlainSession(server,evidence,w,p,h,t):combat.latePlainSession(server,evidence,w,p,h,t)):null;
    }
    private void inspectOriginal(class_3244 h,class_7472 packet){
        if(retired||active!=this)return;if(busy){close();return;}
        // Only the existing closed arrival/class vocabulary; rejected text is neither logged nor retained.
        if(PlainTriggerIntent.classify(packet.comp_808())==null)return;
        busy=true;NativePlainCommandFence.Frame frame=null;Intent intent=null;
        try{
            var p=h.method_32311();if(p==null||!(p.method_37908() instanceof class_3218 w))return;
            int tick=server.method_3780();Object session=session(w,p,h,tick);if(session==null)return;
            var selected=scopes.current(server,w,p,h,tick);if(selected==null||!selected.equals(scopes.current(server,w,p,h,tick))||session(w,p,h,tick)!=session)return;
            frame=fence.enter(server,w,p,h,packet,session,tick,w.method_8510());if(frame==null)return;
            intent=inspector.inspect(h,packet,tick,selected).orElse(null);
            if(intent!=null&&session(w,p,h,tick)==session&&fence.current(server,w,p,h,packet,session,tick,w.method_8510())==frame
                &&selected.equals(scopes.current(server,w,p,h,tick)))observer.observed(intent);
        }finally{
            if(intent!=null)intent.lineage().retire();busy=false;if(frame!=null&&!fence.finish(frame))close();
        }
    }
    /** Only during the exact scoped original callback, with same actual native admission token and saved-world tick. */
    @Override public Object exactPlainExecutor(MinecraftServer s,class_3218 w,class_3222 p,class_3244 h,class_7472 packet,int tick){
        if(!busy||retired||s!=server||w==null||p==null||h==null||packet==null)return null;
        var session=session(w,p,h,tick);var f=session==null?null:fence.current(s,w,p,h,packet,session,tick,w.method_8510());
        return f==null?null:f.witness();
    }
    synchronized void close(){if(server!=null&&server.method_18854()){retired=true;fence.close();if(active==this)active=null;}}
}
