package origins.partybond.root;

import java.io.IOException;
import net.minecraft.class_3218;
import net.minecraft.class_1934;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.DewpatchVoluntaryMotionFence.*;

/** OFF actual player/handler/position/correction readback bridge. Independent whole-tick provenance provider required; no hook registration or movement writer. */
final class NativeDewpatchMotionCustody {
    record WholeTick(Object independentClassifier,Object nativeBefore,Object nativeAfter,Object acceptedInput,Scope scope,int tick,V pre,V post,Kind kind,
                     boolean completeAllSources,boolean collisionResolved,boolean noExternalDisplacement){}
    interface Authority{
        /** Exact independently admitted patch owner/recipient/life and original world-room custody. */
        boolean current(Scope scope,class_3218 w,class_3222 p,int tick);
        /** Independent original accepted native movement callbacks, normal return and all other displacement sources in the tick. */
        WholeTick exactWholeTick(Scope scope,class_3222 recipient,int tick);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 recipient;private final Authority authority;
    private final NativeTeleportReceipt corrections;private final DewpatchVoluntaryMotionFence fence;
    private Scope active;private V last;private int clock;private NativeTeleportReceipt.State previousCorrection;private WholeTick proof;private Motion original;
    private boolean busy,retired;
    private NativeDewpatchMotionCustody(MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeTeleportReceipt c){
        server=s;world=w;recipient=p;authority=a;corrections=c;
        fence=new DewpatchVoluntaryMotionFence(s!=null,s==null?null:new DewpatchVoluntaryMotionFence.Authority(){
            public boolean current(Scope scope,V actual,int tick){return nativeCurrent(scope,tick)&&actual.equals(position());}
            public boolean admitted(Motion m){return busy&&original==m&&proof!=null&&m.scope()==proof.scope&&m.tick()==proof.tick&&m.nativeBefore()==proof.nativeBefore
                &&m.nativeAfter()==proof.nativeAfter&&m.acceptedInput()==proof.acceptedInput&&m.independentClassifier()==proof.independentClassifier;}
        });
    }
    static NativeDewpatchMotionCustody candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,Authority a)throws IOException{
        if(!enabled)return new NativeDewpatchMotionCustody(null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing private Dewpatch motion custody");
        return new NativeDewpatchMotionCustody(s,w,p,a,NativeTeleportReceipt.exact());
    }
    private V position(){var p=recipient.method_19538();return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean nativeCurrent(Scope s,int t){
        return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&recipient.method_37908()==world
            &&recipient.method_5805()&&!recipient.method_31481()&&recipient.field_13974.method_14257()==class_1934.field_9216&&recipient.method_5854()==null&&recipient.field_13987!=null
            &&recipient.field_13987.method_32311()==recipient&&server.method_3760().method_14602(recipient.method_5667())==recipient
            &&s!=null&&s.valid()&&s.world()==world&&s.player()==recipient&&s.connection()==recipient.field_13987&&s.account().equals(recipient.method_5667())
            &&authority.current(s,world,recipient,t);
    }
    boolean begin(Scope scope,int t){
        if(busy||!nativeCurrent(scope,t))return false;
        busy=true;try{
            var correction=corrections.read(recipient.field_13987);var here=position();
            if(!NativeTeleportReceipt.idle(correction)||!fence.begin(scope,here,t))return false;
            active=scope;last=here;clock=t;previousCorrection=correction;return true;
        }catch(RuntimeException|LinkageError denied){retire();return false;}finally{busy=false;}
    }
    boolean observe(int t){
        if(busy||active==null||!nativeCurrent(active,t)||t!=clock+1){retire();return false;}
        busy=true;try{
            var now=corrections.read(recipient.field_13987);
            if(!NativeTeleportReceipt.sameIdle(previousCorrection,now)){retire();return false;}
            proof=authority.exactWholeTick(active,recipient,t);
            var here=position();
            if(proof==null||proof.scope==null||!active.same(proof.scope)||proof.tick!=t||!last.equals(proof.pre)||!here.equals(proof.post)
                ||!proof.completeAllSources||!proof.collisionResolved||!proof.noExternalDisplacement||!nativeCurrent(active,t)
                ||!NativeTeleportReceipt.sameIdle(now,corrections.read(recipient.field_13987))){retire();return false;}
            original=new Motion(proof.independentClassifier,proof.nativeBefore,proof.nativeAfter,proof.acceptedInput,proof.scope,t,proof.pre,proof.post,
                proof.kind,true,true,true,true,true);
            if(!fence.observe(original)){retire();return false;}
            last=here;clock=t;previousCorrection=now;return true;
        }catch(RuntimeException|LinkageError denied){retire();return false;}finally{busy=false;proof=null;original=null;}
    }
    BudewDewpatch.Walk finish(Scope scope,int t){
        if(busy||active==null||!active.same(scope)||!nativeCurrent(scope,t)||t!=clock)return null;
        busy=true;try{
            if(!NativeTeleportReceipt.sameIdle(previousCorrection,corrections.read(recipient.field_13987)))return null;
            var result=fence.finish(scope,position(),t);
            if(result!=null)active=null;return result;
        }catch(RuntimeException|LinkageError denied){retire();return null;}finally{busy=false;}
    }
    void retire(){if(server!=null&&server.method_18854()){retired=true;active=null;last=null;previousCorrection=null;fence.close();}}
}
