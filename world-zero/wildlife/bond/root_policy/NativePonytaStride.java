package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F080 actual consecutive voluntary grounded native movement and recovery-only Stride. */
final class NativePonytaStride{
    record Whole(NativeSouthernDirect.Scope scope,Object classifier,Object pre,Object post,Object input,int tick,V from,V to,boolean complete,boolean grounded,boolean noExternal,boolean collisionResolved){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Whole exact(NativeSouthernDirect.Scope s,class_3222 p,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Whole proof,int t);
        boolean completeCombat(NativeSouthernDirect.Scope s,int t);
    }
    static final class MotionProof{
        private final NativePonytaStride bank;private final NativeSouthernDirect.Scope scope;private final V from,to;private final Object event;private final int tick;
        private MotionProof(NativePonytaStride b,NativeSouthernDirect.Scope s,V from,V to,Object event,int t){bank=b;scope=s;this.from=from;this.to=to;this.event=event;tick=t;}
        V from(){return from;}V to(){return to;}int tick(){return tick;}
    }
    static final class Snapshot{
        private final NativePonytaStride bank;private final NativeSouthernDirect.Scope scope;private final long generation;private final int until;
        private Snapshot(NativePonytaStride b,NativeSouthernDirect.Scope s,long g,int u){bank=b;scope=s;generation=g;until=u;}
        boolean active(int t){return until>t;}
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final NativeRootBondEligibility eligibility;private final SouthernDirectCooldownLedger ledger;private final NativeTeleportReceipt correction;
    private final PonytaRunWindow history=new PonytaRunWindow();private NativeSouthernDirect.Scope scope;private Object connection;private int last=-1,until=-1;private long generation;private boolean busy,retired,validTick;private V previous;private NativeTeleportReceipt.State prior;private MotionProof motion;
    private record Seen(Object event,int tick){}
    private final Set<Object> events=Collections.newSetFromMap(new IdentityHashMap<>());private final ArrayDeque<Seen> recent=new ArrayDeque<>();
    private NativePonytaStride(MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility e,SouthernDirectCooldownLedger l,NativeTeleportReceipt c){server=s;world=w;actor=p;authority=a;eligibility=e;ledger=l;correction=c;}
    static NativePonytaStride candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility.PrivateAdmission admitted,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativePonytaStride(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||admitted==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F080 exact native motion custody");
        return new NativePonytaStride(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),l,NativeTeleportReceipt.exact());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
    private V position(){var p=actor.method_19538();return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean exact(NativeSouthernDirect.Scope s,int t){
        if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.PONYTA||!s.same(authority.current(server,world,actor,t))||!authority.completeCombat(s,t))return false;
        var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F080".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private void reset(){history.clear();scope=null;connection=null;previous=null;prior=null;motion=null;validTick=false;if(until>=0){until=-1;generation++;}}
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;if(!live(t)||t>Integer.MAX_VALUE-140){reset();return false;}
        busy=true;
        try{var s=authority.current(server,world,actor,t);if(!exact(s,t)){reset();return false;}
            var here=position();var state=correction.read(actor.field_13987);
            if(t==last&&scope!=null&&scope.same(s)&&connection==actor.field_13987)return validTick&&here.equals(previous)&&NativeTeleportReceipt.sameIdle(prior,state);
            if(scope==null||!scope.same(s)||connection!=actor.field_13987||t!=last+1){reset();scope=s;connection=actor.field_13987;last=t;previous=here;prior=state;return false;}
            last=t;
            var p=authority.exact(s,actor,t);
            if(p==null||!s.same(p.scope)||p.classifier==null||p.pre==null||p.post==null||p.input==null||p.pre==p.post||p.pre==p.input||p.post==p.input||p.classifier==p.pre||p.classifier==p.post||p.classifier==p.input||p.tick!=t||!previous.equals(p.from)||!here.equals(p.to)||!p.complete||!p.grounded||!p.noExternal||!p.collisionResolved||!ground()||!s.room().contains(p.from)||!s.room().contains(p.to)||!NativeTeleportReceipt.sameIdle(prior,state)||!authority.accepted(s,p,t)||!exact(s,t)||!NativeTeleportReceipt.sameIdle(state,correction.read(actor.field_13987))||!history.advance(t,p.from,p.to)){reset();return false;}
            while(!recent.isEmpty()&&t-recent.getFirst().tick>25)events.remove(recent.removeFirst().event);
            if(!events.add(p.post)){retired=true;reset();return false;}recent.addLast(new Seen(p.post,t));
            motion=new MotionProof(this,s,p.from,p.to,p.post,t);previous=here;prior=state;validTick=true;
            if(t>=until&&until>=0){until=-1;generation++;}
            if(until<0&&history.qualifies(t)){
                long now=world.method_8510();var u=actor.method_5667();
                if(ledger.ready(u,SouthernDirectCooldownLedger.Lane.RUN_AWAY,now)){
                    var cd=ledger.reserve(u,s.root(),SouthernDirectCooldownLedger.Lane.RUN_AWAY,now);
                    if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!exact(s,t)){retired=true;reset();return false;}
                    until=t+80;generation++;history.clear();}}
            return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;reset();return false;}finally{busy=false;}}
    MotionProof motion(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){
        return this.server==s&&this.world==w&&this.actor==p&&expected!=null&&advance(t)&&scope!=null&&scope.same(expected)?motion:null;}
    boolean gate(MotionProof proof,NativeSouthernDirect.Scope s,NativePonytaField.Crossing cross,int t){
        if(proof==null||cross==null||cross.motion()!=proof||cross.tick()!=t||proof.bank!=this||!advance(t)||proof!=motion||!proof.scope.same(s)||until>t)return false;
        try{long now=world.method_8510();var u=actor.method_5667();if(!ledger.ready(u,SouthernDirectCooldownLedger.Lane.RUN_AWAY,now))return false;
            var cd=ledger.reserve(u,s.root(),SouthernDirectCooldownLedger.Lane.RUN_AWAY,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!exact(s,t)){retired=true;reset();return false;}
            until=t+80;generation++;history.clear();return true;
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;reset();return false;}
    }
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    Snapshot snapshot(MinecraftServer server,class_3218 world,class_3222 actor,NativeSouthernDirect.Scope s,int t){
        if(this.server!=server||this.world!=world||this.actor!=actor||s==null||!advance(t)||scope==null||!scope.same(s))return null;return new Snapshot(this,scope,generation,until);}
    boolean still(Snapshot x,NativeSouthernDirect.Scope s,int t){return x!=null&&x.bank==this&&advance(t)&&scope!=null&&scope.same(s)&&x.scope.same(s)&&x.generation==generation&&x.until==until;}
    boolean consume(Snapshot x,NativeSouthernDirect.Scope s,int t){if(!still(x,s,t)||!x.active(t))return false;until=-1;generation++;history.clear();return true;}
    static int recovery(int base,boolean stride){return base<4?0:stride?Math.max(4,base-3):base;}
}
