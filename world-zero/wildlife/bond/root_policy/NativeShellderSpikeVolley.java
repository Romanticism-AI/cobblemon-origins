package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.UUID;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_1934;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.ShellderSpikeVolley.*;

/** OFF F021 one target, exact native pulse callbacks, separate followup source with bypasses_cooldown only. */
final class NativeShellderSpikeVolley {
    record Scope(Object session,Object life,Object profile,Object bond,UUID shellder,Object room,PokemonEntity target,
                 int baseMilli,boolean waterHunter,boolean allowedCast,boolean exclusivePulseWriter){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&shellder!=null&&!shellder.equals(new UUID(0,0))
            &&room!=null&&target!=null&&baseMilli>0&&baseMilli<=1_000_000&&waterHunter&&allowedCast&&exclusivePulseWriter;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&shellder.equals(s.shellder)&&room==s.room&&target==s.target&&baseMilli==s.baseMilli;}
    }
    record Permit(UUID id,Object exactOperation,Object cue,class_1282 source,Scope scope,int ordinal,int tick,boolean externalProcs,
                  boolean exclusiveProcRouting){
        boolean valid(Scope s,Object c,class_1282 nativeSource,int slot,int t,boolean primary){
            return id!=null&&!id.equals(new UUID(0,0))&&exactOperation!=null&&cue==c&&source==nativeSource&&scope!=null&&scope.same(s)
                &&ordinal==slot&&tick==t&&externalProcs==primary&&exclusiveProcRouting;
        }
    }
    record Receipt(Object independentObserver,Permit permit,class_1282 source,PokemonEntity target,int tick,
                   boolean accepted,float beforeHp,float beforeAbs,float afterHp,float afterAbs,int routedExternalProcs,boolean foreignOrRecursiveProc,NativeWildDamageEvidence.Evidence fieldEvidence){}
    interface Authority{
        /** Independently attested exact current private fixture archive actually loaded; no generic registry entry or file-existence authority. */
        boolean fixtureLoaded(MinecraftServer s,class_3218 w,String exactFixture,int tick);
        /** Exact current authenticated Water Hunter, own standard Shellder, enrolled target, trusted engine B in milli HP and exclusive pulse routing. */
        Scope current(MinecraftServer s,class_3218 w,class_3222 hunter,int tick);
        boolean accepted(Scope s,Object exactCue,Step step,int ordinal,int tick);
        /** Independent real uninterrupted voluntary self-movement lock; never manufacture brace from stationary position. */
        Brace voluntaryBrace(Scope s,int tick);
        /** Exact per-pulse original damage/proc operation and source identity, independently reserve external first-pulse-only routing. */
        Permit reserve(Scope s,Object cue,class_1282 source,int ordinal,int tick,boolean externalProcs);
        boolean stillReserved(Permit p,int tick);
        /** Independent native receipt for exact invocation and proc observer; foreign/recursive/missing receipt retires. */
        Receipt settled(Permit p,PokemonEntity target,int tick,boolean accepted,float beforeHp,float beforeAbs,float afterHp,float afterAbs,NativeWildDamageEvidence.Evidence fieldEvidence);
    }
    private record Cast(Object cue,long volley,Scope scope,int nextTick,int ordinal,boolean fourth){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final ShellderSpikeVolley policy;
    private final Object traceIdentity=new Object();private final HashSet<UUID> pulseIds=new HashSet<>();private final IdentityHashMap<Object,Boolean> pulseOps=new IdentityHashMap<>();
    private Cast active;private Scope view;private Object input;private int ordinal=-1;private long serial;
    private boolean busy,retired;
    private NativeShellderSpikeVolley(MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility e,Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;hunter=h;eligibility=e;authority=a;
        policy=ShellderSpikeVolley.candidateOnly(s!=null,roots,s,h==null?null:h.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeShellderSpikeVolley candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 h,
            NativeRootBondEligibility.PrivateAdmission admitted,Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeShellderSpikeVolley(null,null,null,null,null,null,null);
        if(s==null||w==null||h==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||h.method_37908()!=w
            ||!a.fixtureLoaded(s,w,NativeSpikeVolleyDamageType.FIXTURE,s.method_3780())||NativeSpikeVolleyDamageType.current(w)==null)
            throw new IOException("missing exact loaded private F021 pulse type/custody");
        return new NativeShellderSpikeVolley(s,w,h,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world
        &&hunter.method_5805()&&!hunter.method_31481()&&hunter.field_13974.method_14257()==class_1934.field_9216
        &&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    private boolean fixture(int t){return live(t)&&authority.fixtureLoaded(server,world,NativeSpikeVolleyDamageType.FIXTURE,t)&&NativeSpikeVolleyDamageType.current(world)!=null;}
    private boolean target(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()
        ||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    static int nominalMilli(int base,Tier tier){return base>0&&base<=1_000_000&&tier!=null?(int)((long)base*(tier==Tier.SKILL_LINK?12:38)/100):0;}
    static float nominal(int base,Tier tier){double exact=(double)nominalMilli(base,tier)/1000;float n=(float)exact;return n>exact?Math.nextDown(n):n;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    static V contact(V p,V direction,Body body){
        if(p==null||direction==null||body==null||!p.valid()||!direction.valid()||!body.min().valid()||!body.max().valid()
            ||Math.abs(Math.sqrt(direction.x()*direction.x()+direction.y()*direction.y()+direction.z()*direction.z())-1)>1e-5)return null;
        double lo=0,hi=14;double[] origin={p.x(),p.y(),p.z()},d={direction.x(),direction.y(),direction.z()},
            a={body.min().x(),body.min().y(),body.min().z()},b={body.max().x(),body.max().y(),body.max().z()};
        for(int i=0;i<3;i++){
            if(a[i]>=b[i])return null;
            if(Math.abs(d[i])<1e-10){if(origin[i]<a[i]||origin[i]>b[i])return null;continue;}
            double u=(a[i]-origin[i])/d[i],v=(b[i]-origin[i])/d[i];
            lo=Math.max(lo,Math.min(u,v));hi=Math.min(hi,Math.max(u,v));if(lo>hi)return null;
        }
        if(lo<=1e-6)return null;
        var hit=new V(p.x()+direction.x()*lo,p.y()+direction.y()*lo,p.z()+direction.z()*lo);
        return body.includes(hit)?hit:null;
    }
    private V targetContact(PokemonEntity victim,V eye,Body body,boolean first){
        if(first)return contact(eye,v(hunter.method_5828(1)),body);
        var center=NativeSwinubMarkSight.aim(body);if(center==null)return null;double d=Math.sqrt(eye.distance2(center));if(d<1e-6)return null;
        return contact(eye,new V((center.x()-eye.x())/d,(center.y()-eye.y())/d,(center.z()-eye.z())/d),body);
    }
    private Scope scope(int t,Step step){
        if(!fixture(t)||!busy||input==null)return null;
        var s=authority.current(server,world,hunter,t);
        if(s==null||!s.valid()||!target(s.target)||active!=null&&!active.scope.same(s)||!authority.accepted(s,input,step,ordinal,t))return null;
        return s;
    }
    private boolean current(Scope s,int t,Step step){
        return s!=null&&fixture(t)&&s.same(authority.current(server,world,hunter,t))&&authority.accepted(s,input,step,ordinal,t)&&target(s.target);
    }
    Result aim(Object cue,int t){
        if(!live(t)||busy||cue==null||serial==Long.MAX_VALUE)return new Result(Status.OFF,-1,false);
        if(active!=null){if(t<=active.nextTick)return new Result(Status.NOT_READY,-1,false);clear();policy.cancelPending();}
        busy=true;input=cue;ordinal=-1;
        try{
            long id=++serial;var r=policy.update(id,t,Step.AIM);
            if(r.status()==Status.AIMING)active=new Cast(cue,id,view,t+CAST,0,false);
            else if(r.status()==Status.OFF||r.status()==Status.UNKNOWN)revoke();
            return r;
        }catch(RuntimeException|LinkageError unknown){revoke();return new Result(Status.OFF,-1,false);}
        finally{input=null;view=null;ordinal=-1;busy=false;}
    }
    Result impact(Object cue,int t,int slot){
        if(!live(t)||busy||serial==Long.MAX_VALUE)return new Result(Status.OFF,-1,false);
        var c=active;if(c==null||c.cue!=cue||slot!=c.ordinal)return new Result(Status.REPLAY,-1,false);
        if(t<c.nextTick)return new Result(Status.NOT_READY,-1,false);
        if(t!=c.nextTick){clear();policy.cancelPending();return new Result(Status.SKIPPED,slot,false);}
        busy=true;input=cue;ordinal=slot;
        try{
            var r=policy.update(++serial,t,Step.IMPACT);
            if(r.status()==Status.HIT&&r.ordinal()==slot){
                if(slot<2||slot==2&&r.fourthArmed())active=new Cast(c.cue,c.volley,c.scope,t+INTERVAL,slot+1,r.fourthArmed());
                else clear();
            }else{
                // A failed/occluded/foreign or ambiguous real pulse never emits another callback.
                clear();policy.cancelPending();
                if(r.status()==Status.UNKNOWN||r.status()==Status.OFF)revoke();
            }
            return r;
        }catch(RuntimeException|LinkageError unknown){revoke();return new Result(Status.OFF,-1,false);}
        finally{input=null;view=null;ordinal=-1;busy=false;}
    }
    private void clear(){active=null;}
    static boolean exactReceipt(Receipt r,Permit p,PokemonEntity victim,int tick,boolean accepted,float hp,float abs,float post,float postAbs,NativeWildDamageEvidence.Evidence fieldEvidence){
        return fieldEvidence!=null&&fieldEvidence.domain()==NativeWildDamageEvidence.Domain.FIELD_ENTITY_ONLY&&!fieldEvidence.captureWeakeningProven()
            &&!fieldEvidence.battleHpProven()&&!fieldEvidence.persistentPokemonHpProven()&&fieldEvidence.sameField(victim,tick,hp,abs,post,postAbs)&&r!=null&&r.fieldEvidence==fieldEvidence&&p!=null&&p.source!=null&&victim!=null&&r.independentObserver!=null&&r.independentObserver!=p.exactOperation&&r.independentObserver!=p.cue&&r.independentObserver!=p.source&&r.independentObserver!=p
            &&r.permit==p&&r.source==p.source&&r.target==victim&&r.tick==tick&&r.accepted==accepted&&r.beforeHp==hp&&r.beforeAbs==abs
            &&r.afterHp==post&&r.afterAbs==postAbs&&!r.foreignOrRecursiveProc&&r.routedExternalProcs>=0&&(p.externalProcs||r.routedExternalProcs==0);
    }
    private final class HostImpl implements Host{
        public Hunter current(UUID owner,int t,Step step){
            if(!hunter.method_5667().equals(owner))return null;
            var s=scope(t,step);if(s==null)return null;
            var o=eligibility.observe(world,hunter,t,s.shellder);
            if(o.role()!=PlayerClass.HUNTER||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F021".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session||!NativeShellderSpikeVolley.this.current(s,t,step))return null;
            var eye=v(hunter.method_33571());var box=body(s.target);var hit=targetContact(s.target,eye,box,step==Step.AIM||ordinal==0);
            if(hit==null)return null;view=s;
            return new Hunter(o.ownership(),PlayerClass.HUNTER,true,s.shellder,s.bond,s.profile,s.life,s.room,v(hunter.method_19538()),eye,true,
                new Target(s.target.method_5667(),s.target,s.room,box,hit,true,true));
        }
        public Trace trace(Hunter h,int t){
            var s=view;var step=ordinal<0?Step.AIM:Step.IMPACT;
            if(h==null||!NativeShellderSpikeVolley.this.current(s,t,step)||h.target().actor()!=s.target)return null;
            var eye=v(hunter.method_33571());var box=body(s.target);var point=targetContact(s.target,eye,box,ordinal<=0);
            if(point==null||!eye.equals(h.eye())||!box.equals(h.target().body())||!point.equals(h.target().impact()))return null;
            var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(point.x(),point.z()))return null;
            for(int x=(int)Math.floor(Math.min(eye.x(),point.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),point.x()))>>4);x++)
                for(int z=(int)Math.floor(Math.min(eye.z(),point.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),point.z()))>>4);z++)
                    if(world.method_14178().method_21730(x,z)==null)return null;
            double d=Math.sqrt(eye.distance2(point));if(d<1e-6||d>14)return null;
            var direction=new V((point.x()-eye.x())/d,(point.y()-eye.y())/d,(point.z()-eye.z())/d);
            var corridor=new class_238(Math.min(eye.x(),point.x())-.001,Math.min(eye.y(),point.y())-.001,Math.min(eye.z(),point.z())-.001,
                Math.max(eye.x(),point.x())+.001,Math.max(eye.y(),point.y())+.001,Math.max(eye.z(),point.z())+.001);
            for(var e:world.method_8333(hunter,corridor,x->x instanceof class_1309&&x!=s.target&&x.method_5805())){
                var b=e.method_5829();
                if(NativeHoothootDreamEater.intersects(eye,direction,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),d))return null;
            }
            var hit=world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(point.x(),point.y(),point.z()),
                class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter));
            if(hit.method_17783()!=class_239.class_240.field_1333||!NativeShellderSpikeVolley.this.current(s,t,step)||!eye.equals(v(hunter.method_33571()))
                ||!box.equals(body(s.target))||!point.equals(targetContact(s.target,eye,box,ordinal<=0)))return null;
            return new Trace(traceIdentity,hunter,s.target,s.room,eye,point,t,true,true,true);
        }
        public Brace movementBrace(Hunter exact,int t){return view==null||!NativeShellderSpikeVolley.this.current(view,t,Step.IMPACT)?null:authority.voluntaryBrace(view,t);}
        public Commit emitOnce(Hunter h,Pulse pulse){
            var s=view;var c=active;int t=pulse.tick();
            if(c==null||!NativeShellderSpikeVolley.this.current(s,t,Step.IMPACT)||pulse.volley()!=c.volley||pulse.ordinal()!=ordinal
                ||pulse.target().actor()!=s.target||pulse.externalProcs()!=(ordinal==0)||trace(h,t)==null)return Commit.REFUSED;
            var entry=NativeSpikeVolleyDamageType.current(world);if(entry==null)return Commit.REFUSED;
            class_1282 source=ordinal==0?hunter.method_48923().method_48802(hunter):NativeSpikeVolleyDamageType.followup(entry,hunter);
            if(source==null||source.method_5526()!=hunter||source.method_5529()!=hunter)return Commit.REFUSED;
            if(ordinal==0&&(!source.method_49708(class_8111.field_42320)||source.method_48789(class_8103.field_42969)
                ||source.method_48789(class_8103.field_42241)||source.method_48789(class_8103.field_42242)||source.method_48789(class_8103.field_42243)
                ||source.method_48789(class_8103.field_42244)||source.method_48789(class_8103.field_42245)||source.method_48789(class_8103.field_43116)))return Commit.REFUSED;
            float amount=nominal(s.baseMilli,pulse.tier());if(amount<=0)return Commit.REFUSED;
            var permit=authority.reserve(s,input,source,ordinal,t,ordinal==0);
            if(permit==null||!permit.valid(s,input,source,ordinal,t,ordinal==0)||pulseIds.contains(permit.id)||pulseOps.containsKey(permit.exactOperation)
                ||pulseIds.size()>=65536||!authority.stillReserved(permit,t))return Commit.REFUSED;
            pulseIds.add(permit.id);pulseOps.put(permit.exactOperation,Boolean.TRUE);
            float hp=s.target.method_6032(),abs=s.target.method_6067();
            if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!NativeShellderSpikeVolley.this.current(s,t,Step.IMPACT)
                ||trace(h,t)==null||!authority.stillReserved(permit,t)||entry!=NativeSpikeVolleyDamageType.current(world)
                ||hp!=s.target.method_6032()||abs!=s.target.method_6067())return Commit.REFUSED;
            // No immunity timer setter, no armor/effect bypass; the native followup DamageType's exact singleton tag is verified.
            var fieldBefore=NativeWildDamageEvidence.observe(world,s.target,t,true);
            if(fieldBefore==null||fieldBefore.worldHealth()!=hp||fieldBefore.worldAbsorption()!=abs)return Commit.REFUSED;
            boolean accepted=s.target.method_5643(source,amount);
            float post=s.target.method_6032(),postAbs=s.target.method_6067();
            var field=NativeWildDamageEvidence.settle(fieldBefore,NativeWildDamageEvidence.observe(world,s.target,t,false));
            if(field==null){revoke();throw new IllegalStateException("unconfirmed field-only Spike Volley PokeData boundary");}
            var receipt=authority.settled(permit,s.target,t,accepted,hp,abs,post,postAbs,field);
            if(!live(t)||s.target.method_37908()!=world||!exactReceipt(receipt,permit,s.target,t,accepted,hp,abs,post,postAbs,field)){
                revoke();throw new IllegalStateException("foreign/missing Spike Volley native receipt");
            }
            if(!accepted&&hp==post&&abs==postAbs)return Commit.MISS;
            if(!NativeRattataSuckerPunch.confirmed(accepted,hp,abs,post,postAbs,amount)){
                revoke();throw new IllegalStateException("ambiguous Spike Volley native damage");
            }
            return Commit.HIT;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&hunter==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();view=null;input=null;policy.revoke();}}
}
