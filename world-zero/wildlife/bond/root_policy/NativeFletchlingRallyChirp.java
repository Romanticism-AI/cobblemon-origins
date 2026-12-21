package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
import net.minecraft.class_1934;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_5134;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.FletchlingGaleWings.Affinity;

/** OFF native F042 exact +18% 60t movement attribute, not Gale Wings voluntary movement provenance. */
final class NativeFletchlingRallyChirp{
    static final int CAST=4,CD=240,LIFE=60;
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,APPLIED,UNKNOWN}
    record Scope(Object session,Object life,Object profile,Object bond,UUID fletchling,Object room,Affinity affinity){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&fletchling!=null&&!fletchling.equals(new UUID(0,0))&&room!=null&&(affinity==Affinity.NORMAL||affinity==Affinity.FLYING);}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&fletchling.equals(s.fletchling)&&room==s.room&&affinity==s.affinity;}}
    record Action(UUID id,Object cue,Object proof,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&proof!=null&&proof==a.proof&&exclusive&&a.exclusive;}}
    record Receipt(Object independentObserver,Action action,NativeF042RallyAttribute.Lease lease,int tick,int until,boolean exact,boolean noGaleProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 h,int t);
        Action action(Scope s,Object cue,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        boolean reserve(Scope s,Action a,int t,int until);
        Receipt settled(Scope s,Action a,NativeF042RallyAttribute.Lease lease,int t,int until);
    }
    private record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    private record Lease(Scope scope,Object connection,NativeF042RallyAttribute.Lease physical,int last,int until){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final NativeRootBondEligibility eligibility;
    private final Authority authority;private final FletchlingRallyLedger ledger;private final IdentityHashMap<Object,Boolean> used=new IdentityHashMap<>();
    private Pending pending;private Lease active;private NativeF042RallyAttribute.Lease cleanup;private boolean retired,busy;
    private NativeFletchlingRallyChirp(MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility e,Authority a,FletchlingRallyLedger l){server=s;world=w;hunter=h;eligibility=e;authority=a;ledger=l;}
    static NativeFletchlingRallyChirp candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,
        FletchlingRallyLedger ledger,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeFletchlingRallyChirp(null,null,null,null,null,null);
        if(s==null||w==null||h==null||admitted==null||a==null||ledger==null||!ledger.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||h.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing independent F042 native custody");
        return new NativeFletchlingRallyChirp(s,w,h,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,ledger);}
    private boolean thread(){return server!=null&&server.method_18854();}
    private boolean live(int t){return !retired&&thread()&&server.method_3780()==t&&hunter.method_37908()==world&&hunter.method_5805()&&!hunter.method_31481()
        &&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    private boolean scope(Scope s,int t){return live(t)&&s!=null&&s.valid()&&s.same(authority.current(server,world,hunter,t));}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,hunter,t,s.fletchling);return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F042".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private void cleanupOwned(){if(cleanup==null)return;try{
        if(!NativeF042RallyAttribute.owns(cleanup)){cleanup=null;return;}
        NativeF042RallyAttribute.remove(cleanup);if(!NativeF042RallyAttribute.owns(cleanup))cleanup=null;
    }catch(RuntimeException|LinkageError ignored){}}
    private boolean clearLease(){if(active!=null){cleanup=active.physical;active=null;}cleanupOwned();return cleanup==null;}
    /** Mandatory exclusive tick cleanup including death/logout/invalid life or missed tick. */
    boolean advance(int t){
        if(!thread()||busy)return false;busy=true;
        try{if(retired){cleanupOwned();return false;}
            if(active==null)return live(t);
            if(t<active.last||t>active.last+1){revoke();return false;}
            if(!live(t)||t>=active.until||hunter.field_13987!=active.connection||!scope(active.scope,t)||!owned(active.scope,t)
                ||hunter.method_5996(class_5134.field_23719)!=active.physical.nativeAttribute()||!NativeF042RallyAttribute.owns(active.physical)){
                if(!clearLease()){revoke();return false;}return live(t);}
            active=new Lease(active.scope,active.connection,active.physical,t,active.until);return true;
        }catch(RuntimeException|LinkageError ex){revoke();return false;}finally{busy=false;}}
    State cast(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||t>Integer.MAX_VALUE-CD||!advance(t))return State.OFF;
        if(pending!=null&&t>pending.due)pending=null;
        if(active!=null||cleanup!=null||step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t))return State.REFUSED;
        busy=true;var connection=hunter.field_13987;
        try{
            var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!owned(s,t))return State.REFUSED;
            var a=authority.action(s,cue,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.proof==null||a.proof==cue||!a.exclusive||!authority.accepted(s,a,cue,step,t))return State.REFUSED;
            if(step==Step.AIM){if(!ledger.ready(hunter.method_5667(),FletchlingRallyLedger.Lane.RALLY,world.method_8510()))return State.REFUSED;
                pending=new Pending(cue,s,a,t+CAST,connection);return State.WINDUP;}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||used.size()>=65536||used.containsKey(cue))return State.REFUSED;
            var attr=hunter.method_5996(class_5134.field_23719);if(attr==null||attr.method_6199(NativeF042RallyAttribute.id())!=null||attr.method_6199(NativeF056StaticAttribute.id())!=null||attr.method_6199(NativeF060GutsAttribute.id())!=null||!authority.reserve(s,a,t,t+LIFE))return State.REFUSED;
            used.put(cue,Boolean.TRUE);long now=world.method_8510();var cd=ledger.reserve(hunter.method_5667(),s.fletchling,FletchlingRallyLedger.Lane.RALLY,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||hunter.field_13987!=connection){revoke();return State.UNKNOWN;}
            var applied=NativeF042RallyAttribute.add(attr,18);if(applied.result()!=NativeF042RallyAttribute.Result.APPLIED){cleanup=applied.lease();revoke();return State.UNKNOWN;}
            active=new Lease(s,connection,applied.lease(),t,t+LIFE);
            var r=authority.settled(s,a,applied.lease(),t,t+LIFE);
            if(r==null||r.independentObserver==null||r.independentObserver==a.proof||r.independentObserver==cue||r.action!=a||r.lease!=applied.lease()
                ||r.tick!=t||r.until!=t+LIFE||!r.exact||!r.noGaleProc||!scope(s,t)||!NativeF042RallyAttribute.owns(applied.lease())
                ||hunter.field_13987!=connection||!ledger.retains(cd,world.method_8510())){revoke();return State.UNKNOWN;}
            return State.APPLIED;
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return State.UNKNOWN;}finally{busy=false;}
    }
    int due(Object cue){return thread()&&!retired&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 h){return !retired&&server!=null&&server==s&&world==w&&hunter==h;}
    void revoke(){if(thread()){retired=true;pending=null;clearLease();}}
}
