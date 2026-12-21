package origins.partybond.root;

import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.UUID;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF per-recipient, per-patch voluntary travel provenance. No movement write, packet admission, or displacement inference. */
final class DewpatchVoluntaryMotionFence {
    enum Kind { ACCEPTED_VOLUNTARY, VERIFIED_STATIONARY, TELEPORT, SHOVE, MOUNT, UNKNOWN }
    record Scope(Object world,Object player,Object connection,UUID account,Object life,Object room,Object partyRevision,UUID patchOwner,long patch,int armsAt,int expires){
        boolean valid(){return world!=null&&player!=null&&connection!=null&&account!=null&&!account.equals(new UUID(0,0))&&life!=null&&room!=null
            &&partyRevision!=null&&patchOwner!=null&&!patchOwner.equals(new UUID(0,0))&&patch>=0&&armsAt>=0&&expires>armsAt;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&world==s.world&&player==s.player&&connection==s.connection&&account.equals(s.account)
            &&life==s.life&&room==s.room&&partyRevision==s.partyRevision&&patchOwner.equals(s.patchOwner)&&patch==s.patch&&armsAt==s.armsAt&&expires==s.expires;}
    }
    record Motion(Object independentClassifier,Object nativeBefore,Object nativeAfter,Object acceptedInput,Scope scope,int tick,V pre,V post,
                  Kind kind,boolean continuousWholeTick,boolean collisionResolved,boolean nativeCorrectionAbsent,
                  boolean noExternalDisplacement,boolean notMounted){}
    interface Authority{
        /** Exact same admitted patch/recipient/life, actual observed current native position. */
        boolean current(Scope scope,V actual,int tick);
        /** Independent accepted native movement hook pair plus full tick displacement provenance, not inferred from packet/position delta. */
        boolean admitted(Motion exact);
    }
    private record PatchAccount(UUID owner,long patch,UUID account){}
    private final Thread worker=Thread.currentThread();private final Authority authority;private final Object evaluator=new Object();
    private final HashSet<PatchAccount> spent=new HashSet<>();private final IdentityHashMap<Object,Boolean> inputs=new IdentityHashMap<>(),callbacks=new IdentityHashMap<>();
    private Scope active;private V lastPosition;private int start,last;private double walked;private boolean closed,busy;
    DewpatchVoluntaryMotionFence(boolean enabled,Authority authority){this.authority=authority;closed=!enabled||authority==null;}
    private boolean thread(){return !closed&&!busy&&Thread.currentThread()==worker;}
    private void clear(){active=null;lastPosition=null;walked=0;}
    boolean begin(Scope scope,V actual,int t){
        if(!thread()||scope==null||!scope.valid()||actual==null||!actual.valid()||t<scope.armsAt||t>=scope.expires||spent.contains(new PatchAccount(scope.patchOwner,scope.patch,scope.account)))return false;
        busy=true;try{if(!authority.current(scope,actual,t))return false;active=scope;lastPosition=actual;start=last=t;walked=0;return true;}
        catch(RuntimeException|LinkageError denied){clear();return false;}finally{busy=false;}
    }
    boolean observe(Motion m){
        if(!thread()||active==null||m==null)return false;busy=true;
        try{
            if(!active.same(m.scope)||m.tick!=last+1||m.tick>=active.expires||m.pre==null||m.post==null||!m.pre.valid()||!m.post.valid()
                ||!lastPosition.equals(m.pre)||m.independentClassifier==null||m.nativeBefore==null||m.nativeAfter==null
                ||m.nativeBefore==m.nativeAfter||m.independentClassifier==m.nativeBefore||m.independentClassifier==m.nativeAfter
                ||!m.continuousWholeTick||!m.collisionResolved||!m.nativeCorrectionAbsent||!m.noExternalDisplacement||!m.notMounted
                ||callbacks.containsKey(m.nativeBefore)||callbacks.containsKey(m.nativeAfter)||callbacks.size()>=131072
                ||!authority.admitted(m)||!authority.current(active,m.post,m.tick)){clear();return false;}
            if(m.kind==Kind.ACCEPTED_VOLUNTARY){
                if(m.acceptedInput==null||m.acceptedInput==m.independentClassifier||m.acceptedInput==m.nativeBefore||m.acceptedInput==m.nativeAfter
                    ||inputs.size()>=65536||inputs.containsKey(m.acceptedInput)){clear();return false;}
                double horizontal=Math.hypot(m.post.x()-m.pre.x(),m.post.z()-m.pre.z());
                if(!Double.isFinite(horizontal)||!Double.isFinite(walked+horizontal)){clear();return false;}
                inputs.put(m.acceptedInput,Boolean.TRUE);walked+=horizontal;
            }else if(m.kind!=Kind.VERIFIED_STATIONARY||m.acceptedInput!=null||!m.pre.equals(m.post)){clear();return false;}
            callbacks.put(m.nativeBefore,Boolean.TRUE);callbacks.put(m.nativeAfter,Boolean.TRUE);
            last=m.tick;lastPosition=m.post;return true;
        }catch(RuntimeException|LinkageError denied){clear();return false;}finally{busy=false;}
    }
    BudewDewpatch.Walk finish(Scope scope,V actual,int t){
        if(!thread()||active==null||!active.same(scope)||actual==null||!actual.equals(lastPosition)||t!=last||t>=active.expires||start>=last||walked<1)return null;
        busy=true;
        try{
            if(!authority.current(active,actual,t)){clear();return null;}
            var key=new PatchAccount(active.patchOwner,active.patch,active.account);
            if(spent.size()>=65536||!spent.add(key)){clear();return null;}
            var result=new BudewDewpatch.Walk(UUID.randomUUID(),evaluator,active.player,active.life,active.room,active.patch,start,last,walked,true,false,false,false);
            clear();return result;
        }catch(RuntimeException|LinkageError denied){clear();return null;}finally{busy=false;}
    }
    void close(){if(Thread.currentThread()==worker){closed=true;clear();}}
}
