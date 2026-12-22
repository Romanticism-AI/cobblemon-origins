package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.GibleFissureLine.*;

/** F072 OFF line native geometry/private visual and positive incoming melee Rough Skin exact zero-tag source. */
final class NativeGibleFissureLine{
    record Scope(Object session,Object life,Object profile,Object bond,UUID gible,Affinity affinity,NativeLitwickWicklight.Room room){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&gible!=null&&!gible.equals(new UUID(0,0))&&(affinity==Affinity.DRAGON||affinity==Affinity.GROUND)&&room!=null&&room.generation()!=null&&room.collider()!=null;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&gible.equals(s.gible)&&affinity==s.affinity&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}}
    record Move(UUID id,Object callback,PokemonEntity target,V from,V to,Kind kind,int tick,boolean nativeSweep){}
    record Power(Object evaluator,int milliB){}
    record ReflectReceipt(Object observer,Object operation,NativeGibleIncoming.Receipt hit,class_1282 source,PokemonEntity target,float amount,int tick,boolean accepted,NativeWildDamageEvidence.Evidence field,boolean ground,boolean noProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        boolean accepted(Scope s,Object cue,Step phase,int t);
        Pair anchors(Scope s,Object cue,int t);
        Move movement(Scope s,Object cue,int t);
        NativeGibleIncoming.Receipt incoming(Scope s,Object cue,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean exclusiveReflection(Scope s,int t); // complete damage custody, zero-tag no recursive classifier
        Power power(Scope s,int t);
        Object reserveReflection(Scope s,NativeGibleIncoming.Receipt hit,class_1282 source,float amount,int t);
        boolean stillReserved(Object operation,int t);
        ReflectReceipt settled(Scope s,Object operation,NativeGibleIncoming.Receipt hit,class_1282 source,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 rogue;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final SouthernDirectCooldownLedger ledger;private final GibleFissureLine policy;
    private Object cue,pending,connection;private int due=-1,last=-1,lastVisual=-1;private long serial;private boolean busy,retired;
    private Scope bound,view;private Step phase;private Line line;
    private final Set<Object> aims=Collections.newSetFromMap(new IdentityHashMap<>()),operations=Collections.newSetFromMap(new IdentityHashMap<>());
    private NativeGibleFissureLine(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;rogue=p;eligibility=e;authority=a;ledger=l;
        policy=GibleFissureLine.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new HostImpl(),catalog);}
    static NativeGibleFissureLine candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeGibleFissureLine(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||NativeGibleReflectionType.current(w)==null)throw new IOException("missing F072 exact native reflection type/authority");
        return new NativeGibleFissureLine(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,RootBondPolicy.readExact(roots),catalog);}
    private static V v(class_243 q){return new V(q.field_1352,q.field_1351,q.field_1350);}
    private static class_243 mc(V q){return new class_243(q.x(),q.y(),q.z());}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&rogue.method_37908()==world&&rogue.method_5805()&&!rogue.method_31481()
        &&rogue.field_13987!=null&&rogue.field_13987.method_32311()==rogue&&rogue.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(rogue.method_5667())==rogue;}
    private boolean exact(Scope s,int t){return live(t)&&s!=null&&s.valid()&&s.same(authority.current(server,world,rogue,t))&&authority.exclusiveReflection(s,t)&&NativeGibleReflectionType.current(world)!=null;}
    private boolean owned(Scope s,int t){var o=eligibility.observe(world,rogue,t,s.gible);return o.role()==PlayerClass.ROGUE&&o.decision().reason()==Reason.BASE_ELIGIBLE&&"F072".equals(o.decision().family())&&o.ownership()!=null&&o.ownership().session()==s.session;}
    private boolean current(Scope s,int t,Step phase){return exact(s,t)&&connection==rogue.field_13987&&authority.accepted(s,cue,phase,t);}
    private static Result no(Status s){return new Result(s,null,0);}
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;if(!live(t)){revoke();return false;}
        try{var s=authority.current(server,world,rogue,t);if(!exact(s,t)||!owned(s,t)||bound!=null&&(!bound.same(s)||connection!=rogue.field_13987)||last>=0&&(t<last||t>last+1)){revoke();return false;}
            bound=s;connection=rogue.field_13987;last=t;
            if(line!=null&&(t>=line.expires()||!legal(s,line.ends()))){if(t<line.expires()){revoke();return false;}line=null;}
            if(line!=null&&t%10==0&&t!=lastVisual){lastVisual=t;emit(s,line.ends(),t);}
            if(pending!=null&&t>due){pending=null;due=-1;}
            return true;
        }catch(RuntimeException|LinkageError ex){revoke();return false;}}
    boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
    record Shared(NativeGibleFissureLine original,Scope scope,Line line){}
    Shared snapshot(MinecraftServer s,class_3218 w,class_3222 actor,NativeSouthernDirect.Scope expected,int t){
        if(server!=s||world!=w||rogue!=actor||expected==null||expected.family()!=NativeSouthernDirect.Family.GIBLE||!advance(t)||bound==null||expected.session()!=bound.session||expected.life()!=bound.life||expected.profile()!=bound.profile||expected.bond()!=bound.bond||!expected.root().equals(bound.gible)||!expected.room().equals(bound.room))return null;
        return new Shared(this,bound,line);}
    boolean still(Shared snap,NativeSouthernDirect.Scope s,int t){var n=snapshot(server,world,rogue,s,t);return n!=null&&snap!=null&&n.original==snap.original&&n.scope.same(snap.scope)&&n.line==snap.line;}
    Result invoke(Object nativeCue,int t,Step step){
        if(!live(t)||busy||nativeCue==null||step==null||serial==Long.MAX_VALUE||!advance(t))return no(Status.OFF);
        if(step==Step.FINISH&&(nativeCue!=pending||t!=due)||step==Step.AIM&&(pending!=null||aims.contains(nativeCue)||aims.size()>=65536))return no(Status.NOT_READY);
        busy=true;cue=nativeCue;
        try{long now=world.method_8510();var owner=rogue.method_5667();
            if((step==Step.AIM||step==Step.FINISH)&&!ledger.ready(owner,SouthernDirectCooldownLedger.Lane.FISSURE,now)){if(step==Step.FINISH){revoke();return no(Status.UNKNOWN);}return no(Status.NOT_READY);}
            if(step==Step.FINISH){pending=null;due=-1;}
            var r=policy.dispatch(++serial,t,step);
            if(r.status()==Status.AIMING){aims.add(nativeCue);pending=nativeCue;due=t+CAST;}
            if(r.status()==Status.LAID&&r.line()!=null){
                var cd=ledger.reserve(owner,bound.gible,SouthernDirectCooldownLedger.Lane.FISSURE,now);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!current(view,t,step)){revoke();return no(Status.UNKNOWN);}
                line=r.line();emit(view,line.ends(),t);
            }
            if(r.status()==Status.UNKNOWN||r.status()==Status.OFF||r.status()==Status.STALE)revoke();return r;
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(Status.UNKNOWN);}finally{cue=null;view=null;busy=false;}}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static boolean hostile(Kind k){return k==Kind.NORMAL||k==Kind.ELITE||k==Kind.BOSS;}
    static class_238 lane(Pair p){if(p==null||p.a()==null||p.b()==null||!p.a().valid()||!p.b().valid()||p.a().y()!=p.b().y()||Math.abs(p.a().distance2(p.b())-25)>1e-9)return null;
        return new class_238(Math.min(p.a().x(),p.b().x())-.5,p.a().y()+.05,Math.min(p.a().z(),p.b().z())-.5,Math.max(p.a().x(),p.b().x())+.5,p.a().y()+.15,Math.max(p.a().z(),p.b().z())+.5);}
    private static class_238 box(V a,V b){return new class_238(Math.min(a.x(),b.x()),Math.min(a.y(),b.y()),Math.min(a.z(),b.z()),Math.max(a.x(),b.x()),Math.max(a.y(),b.y()),Math.max(a.z(),b.z()));}
    private boolean loaded(Scope s,class_238 b){
        if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return a.valid()&&b.valid()&&loaded(s,box(a,b))&&world.method_17742(new class_3959(mc(a),mc(b),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,rogue)).method_17783()==class_239.class_240.field_1333;}
    private boolean legal(Scope s,Pair p){
        var b=lane(p);if(b==null||!loaded(s,b)||world.method_20812(rogue,b).iterator().hasNext())return false;
        for(int x=(int)Math.floor(b.field_1323);x<=(int)Math.floor(b.field_1320);x++)for(int y=(int)Math.floor(b.field_1322);y<=(int)Math.floor(b.field_1325);y++)for(int z=(int)Math.floor(b.field_1321);z<=(int)Math.floor(b.field_1324);z++)if(!world.method_8320(new class_2338(x,y,z)).method_26227().method_15769())return false;
        for(var q:PrivateIceMarker.silk(p.a(),p.b())){var low=new V(q.x(),q.y()-.55,q.z());if(!loaded(s,box(q,low))||world.method_17742(new class_3959(mc(q),mc(low),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,rogue)).method_17783()!=class_239.class_240.field_1332)return false;}
        return true;}
    private void emit(Scope s,Pair p,int t){
        if(!exact(s,t)||!legal(s,p))return;var eye=v(rogue.method_33571());
        for(var q:PrivateIceMarker.silk(p.a(),p.b()))if(eye.distance2(q)<=100&&ray(s,eye,q))world.method_14166(rogue,class_2398.field_22247,false,q.x(),q.y(),q.z(),1,0,0,0,0);}
    private Move move(Scope s,int t){
        var m=authority.movement(s,cue,t);if(m==null||m.id==null||m.callback!=cue||m.tick!=t||!m.nativeSweep||!wild(m.target)||!hostile(m.kind)||authority.classify(s,m.target,t)!=m.kind||m.from==null||m.to==null||!m.from.valid()||!m.to.valid()
            ||!m.to.equals(v(m.target.method_19538()))||!s.room.contains(m.from)||!s.room.contains(m.to)||m.from.distance2(m.to)>16)return null;
        var eye=v(rogue.method_33571());var hit=v(m.target.method_33571());return eye.distance2(hit)<=100&&ray(s,eye,hit)?m:null;}
    private NativeGibleIncoming.Receipt incoming(Scope s,int t){
        var h=authority.incoming(s,cue,t);return h!=null&&h.event()==cue&&h.tick()==t&&h.victim()==rogue&&h.session()==s.session&&h.current(world,t)&&NativeGibleIncoming.ordinary(h.source(),h.attacker(),world)&&hostile(authority.classify(s,h.attacker(),t))?h:null;}
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            phase=step;if(!busy||!live(t)||!rogue.method_5667().equals(owner))return null;
            var s=authority.current(server,world,rogue,t);if(!NativeGibleFissureLine.this.current(s,t,step)||!owned(s,t))return null;
            var o=eligibility.observe(world,rogue,t,s.gible);var eye=v(rogue.method_33571());if(!s.room.contains(eye))return null;
            Pair p=step==Step.AIM?authority.anchors(s,cue,t):null;var m=step==Step.CROSS?move(s,t):null;var h=step==Step.MELEE?incoming(s,t):null;
            if(step==Step.CROSS&&m==null||step==Step.MELEE&&h==null)return null;view=s;
            Motion motion=m==null?null:new Motion(m.id,cue,m.target.method_5667(),m.target,s.room.generation(),m.kind,m.from,m.to,m.target.method_17681()/2,m.target.method_17682(),t,true,true,true);
            Melee hit=h==null?null:new Melee(h.id(),h.operation(),h.attacker().method_5667(),h.attacker(),rogue,s.room.generation(),t,true,true,false,false);
            return new Frame(new Rogue(o.ownership(),PlayerClass.ROGUE,s.affinity,s.gible,s.bond,s.profile,s.life,s.room.generation(),eye,true),p,motion,hit);}
        public Geometry validateGeometry(Rogue r,Pair p,int t){
            if(!NativeGibleFissureLine.this.current(view,t,phase)||r==null||r.room()!=view.room.generation()||!r.eye().equals(v(rogue.method_33571()))||!legal(view,p))return null;
            boolean placing=phase==Step.AIM||phase==Step.FINISH;
            boolean rays=!placing||ray(view,r.eye(),new V(p.a().x(),p.a().y()+.1,p.a().z()))&&ray(view,r.eye(),new V(p.b().x(),p.b().y()+.1,p.b().z()));
            return rays?new Geometry(view.room.collider(),world,r.room(),p,t,true,true,rays,true):null;}
        public Commit warnOnce(Frame f,Warning w){
            int t=w.motion().tick();var m=move(view,t);if(!NativeGibleFissureLine.this.current(view,t,Step.CROSS)||m==null||m.target!=w.motion().entity()||!m.id.equals(w.motion().id())||!m.to.equals(w.motion().to())||!m.from.equals(w.motion().from())||validateGeometry(f.rogue(),w.line().ends(),t)==null)return Commit.REFUSED;
            var at=v(m.target.method_33571());if(!ray(view,v(rogue.method_33571()),at))return Commit.REFUSED;
            return world.method_14166(rogue,class_2398.field_11205,false,at.x(),at.y(),at.z(),3,0,0,0,0)?Commit.APPLIED:Commit.REFUSED;}
        public Commit reflectOnce(Frame f,Reflection r){
            int t=r.hit().tick();var h=incoming(view,t);
            if(h==null||h.attacker()!=r.hit().source()||h.operation()!=r.hit().action()||!h.id().equals(r.hit().id())||!NativeGibleFissureLine.this.current(view,t,Step.MELEE)||validateGeometry(f.rogue(),r.line().ends(),t)==null)return Commit.REFUSED;
            var e=h.attacker();var pow=authority.power(view,t);if(pow==null||pow.evaluator==null||pow.evaluator==cue||pow.milliB<=0||pow.milliB>1_000_000)return Commit.REFUSED;
            var type=NativeGibleReflectionType.current(world);var src=NativeGibleReflectionType.reflection(type,rogue);if(src==null)return Commit.REFUSED;
            double exact=(double)pow.milliB*15/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            try{
                long now=world.method_8510();var owner=rogue.method_5667();
                if(!ledger.ready(owner,SouthernDirectCooldownLedger.Lane.ROUGH_SKIN,now))return Commit.REFUSED;
                var op=authority.reserveReflection(view,h,src,amount,t);if(op==null||op==cue||op==h.operation()||op==pow.evaluator||operations.size()>=65536||!operations.add(op)||!authority.stillReserved(op,t))return Commit.REFUSED;
                var cd=ledger.reserve(owner,view.gible,SouthernDirectCooldownLedger.Lane.ROUGH_SKIN,now);var power=authority.power(view,t);
                if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!NativeGibleFissureLine.this.current(view,t,Step.MELEE)||incoming(view,t)!=h||power==null||pow.evaluator!=power.evaluator||pow.milliB!=power.milliB||type!=NativeGibleReflectionType.current(world)||!authority.stillReserved(op,t))throw new IllegalStateException("F072 reflection custody changed");
                var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null)throw new IllegalStateException("F072 target lost");
                boolean did=e.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null)throw new IllegalStateException("F072 reflection field unknown");
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount))throw new IllegalStateException("F072 reflection damage ambiguous");
                var receipt=authority.settled(view,op,h,src,amount,did,field,t);
                if(receipt==null||receipt.observer==null||receipt.observer==op||receipt.observer==pow.evaluator||receipt.operation!=op||receipt.hit!=h||receipt.source!=src||receipt.target!=e||receipt.amount!=amount||receipt.tick!=t||receipt.accepted!=did||receipt.field!=field||!receipt.ground||!receipt.noProc||!NativeGibleFissureLine.this.current(view,t,Step.MELEE)||!ledger.retains(cd,now))throw new IllegalStateException("F072 reflection receipt unknown");
                return miss?Commit.REFUSED:Commit.APPLIED;
            }catch(IOException ex){throw new IllegalStateException("F072 durable reflection fault",ex);}
        }
    }
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();line=null;pending=null;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&rogue==p;}
}
