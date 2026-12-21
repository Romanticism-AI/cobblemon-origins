package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1934;
import net.minecraft.class_1282;
import net.minecraft.class_8111;
import net.minecraft.class_1309;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Affinity;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.HoothootDreamEater.*;

/** OFF exact F013 direct-heal settlement only. Does not install an attack, sleep source, coefficient or cast issuer. */
final class NativeHoothootDreamEater {
    record Scope(Object session,Object life,Object profile,Object bond,UUID hoothoot,Affinity affinity,Object room,
                 PokemonEntity victim,Object action,Object event,boolean acceptedDreamEater,boolean exclusiveHealWriter){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&hoothoot!=null&&!hoothoot.equals(new UUID(0,0))
            &&(affinity==Affinity.NORMAL||affinity==Affinity.FLYING)&&room!=null&&victim!=null&&action!=null&&event!=null
            &&event!=action&&acceptedDreamEater&&exclusiveHealWriter;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile
            &&bond==s.bond&&hoothoot.equals(s.hoothoot)&&affinity==s.affinity&&room==s.room&&victim==s.victim&&action==s.action&&event==s.event;}
    }
    record Sleep(Object instance,Object observer,int since,int expires){
        boolean valid(Scope s,int t){return instance!=null&&observer!=null&&observer!=s.action&&observer!=s.event&&since>=0&&since<=t&&t<expires;}
        boolean same(Sleep s){return s!=null&&instance==s.instance&&observer==s.observer&&since==s.since&&expires==s.expires;}
    }
    interface Authority{
        /** Independently authenticated, exactly enrolled hostile, same accepted native synchronous Dream Eater action/return. */
        Scope current(MinecraftServer s,class_3218 w,class_3222 hunter,Object exactAction,int tick,boolean normalReturn);
        /** Independently witnessed current native sleep instance, not a client tag, and not constructed from the damage cue. */
        Sleep sleepBeforeImpact(Scope scope,int tick);
        /** Distinct native receipt must confirm that just this direct attack settled normally. */
        boolean settled(Scope scope,int tick,float nativeBefore,float nativeAfter);
    }
    record Ray(V eye,V contact,Body body){}
    private record Capture(Scope scope,Sleep sleep,Ray ray,class_1282 source,float before,int tick,NativeWildDamageEvidence.Snapshot fieldBefore){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final Rules rules;
    private final HoothootDreamEater policy;
    static final class Pairs{
        private final IdentityHashMap<Object,Boolean> actions=new IdentityHashMap<>(),events=new IdentityHashMap<>();
        boolean claim(Object action,Object event){
            if(action==null||event==null||action==event||actions.containsKey(action)||events.containsKey(event)||actions.size()>=1024)return false;
            actions.put(action,Boolean.TRUE);events.put(event,Boolean.TRUE);return true;
        }
    }
    private final Pairs pairs=new Pairs();
    private Capture pending;private long serial;private boolean busy,retired;
    private NativeHoothootDreamEater(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility e,RootBondPolicy roots,Authority h,Rules r,Path catalog)throws IOException{
        server=s;world=w;actor=a;eligibility=e;authority=h;rules=r;
        policy=HoothootDreamEater.candidateOnly(s!=null,roots,s,a==null?null:a.method_5667(),r,catalog);
    }
    static NativeHoothootDreamEater candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 a,
            NativeRootBondEligibility.PrivateAdmission admission,Authority host,Rules rules,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeHoothootDreamEater(null,null,null,null,null,null,null,null);
        if(s==null||w==null||a==null||admission==null||host==null||rules==null||!rules.valid()||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||a.method_37908()!=w)throw new IllegalArgumentException("exact private Dream Eater scope");
        return new NativeHoothootDreamEater(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),RootBondPolicy.readExact(roots),host,rules,catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world
        &&actor.method_5805()&&!actor.method_31481()&&actor.field_13974.method_14257()==class_1934.field_9216
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean target(PokemonEntity e,boolean alive){
        if(e==null||e.method_37908()!=world||e.method_31481()||world.method_14190(e.method_5667())!=e||alive&&!e.method_5805()
            ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null;
    }
    private Read root(Scope s,int tick){
        if(s==null||!s.valid()||!live(tick))return null;
        var o=eligibility.observe(world,actor,tick,s.hoothoot);
        return o.role()==PlayerClass.HUNTER&&o.decision().reason()==Reason.BASE_ELIGIBLE&&"F013".equals(o.decision().family())
            &&o.ownership()!=null&&o.ownership().session()==s.session?o.ownership():null;
    }
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private Ray ray(PokemonEntity e,int t){
        if(!live(t)||!target(e,true))return null;
        var b=e.method_5829();var eye=actor.method_33571();var p=v(eye);
        var body=new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));
        var center=NativeSwinubMarkSight.aim(body);if(center==null||p.distance2(center)>rules.range()*rules.range())return null;
        double d=Math.sqrt(p.distance2(center));if(d<1e-6||!Double.isFinite(d))return null;
        var dir=new V((center.x()-p.x())/d,(center.y()-p.y())/d,(center.z()-p.z())/d);
        // Conservative body-center contact on the exact independently accepted target vector; no client-supplied contact.
        var border=world.method_8621();if(!border.method_35317(p.x(),p.z())||!border.method_35317(center.x(),center.z()))return null;
        for(int x=(int)Math.floor(Math.min(p.x(),center.x()))>>4;x<=((int)Math.floor(Math.max(p.x(),center.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(p.z(),center.z()))>>4;z<=((int)Math.floor(Math.max(p.z(),center.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        // Long-range Dream Eater is not the short-range Sucker Punch; check stock collider to body center and all intervening living entities.
        var corridor=new class_238(Math.min(p.x(),center.x())-.001,Math.min(p.y(),center.y())-.001,Math.min(p.z(),center.z())-.001,
            Math.max(p.x(),center.x())+.001,Math.max(p.y(),center.y())+.001,Math.max(p.z(),center.z())+.001);
        for(var other:world.method_8333(actor,corridor,x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var box=other.method_5829();
            var low=new V(box.field_1323,box.field_1322,box.field_1321);var high=new V(box.field_1320,box.field_1325,box.field_1324);
            if(intersects(p,dir,low,high,d))return null;
        }
        var hit=world.method_17742(new class_3959(eye,new class_243(center.x(),center.y(),center.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor));
        if(hit.method_17783()!=class_239.class_240.field_1333||!live(t)||!target(e,true)||!eye.equals(actor.method_33571())||!b.equals(e.method_5829()))return null;
        return new Ray(p,center,body);
    }
    static boolean intersects(V p,V dir,V a,V b,double reach){
        if(p==null||dir==null||a==null||b==null||!p.valid()||!dir.valid()||!a.valid()||!b.valid()||!Double.isFinite(reach)||reach<=0)return true;
        double lo=0,hi=reach;
        double[] o={p.x(),p.y(),p.z()},v={dir.x(),dir.y(),dir.z()},min={a.x(),a.y(),a.z()},max={b.x(),b.y(),b.z()};
        for(int i=0;i<3;i++){
            if(min[i]>max[i])return true;
            if(Math.abs(v[i])<1e-10){if(o[i]<min[i]||o[i]>max[i])return false;continue;}
            double l=(min[i]-o[i])/v[i],h=(max[i]-o[i])/v[i];
            lo=Math.max(lo,Math.min(l,h));hi=Math.min(hi,Math.max(l,h));if(lo>hi)return false;
        }
        return true;
    }
    static int milliFloor(float x){return Float.isFinite(x)&&x>=0&&x<=1000?(int)Math.floor((double)x*1000):-1;}
    static int milliCeil(float x){return Float.isFinite(x)&&x>=0&&x<=1000?(int)Math.ceil((double)x*1000):-1;}
    /** Actual observed stock HP loss, conservative at sub-milli boundaries. No absorption conversion. */
    static int effective(float before,float after){
        int a=milliFloor(before),b=milliCeil(after);return a>0&&b>=0&&a>b?a-b:0;
    }
    private static float amount(int milli,float hp,float max){
        if(milli<=0||!Float.isFinite(hp)||!Float.isFinite(max)||hp<=0||hp>=max)return 0;
        double bound=Math.min((double)milli/1000,(double)max-hp);float n=(float)bound;
        if(n>bound)n=Math.nextDown(n);
        return n>0?n:0;
    }
    static boolean healingObserved(float old,float next,float max,float heal){
        return Float.isFinite(old)&&Float.isFinite(next)&&Float.isFinite(max)&&Float.isFinite(heal)&&old>0&&heal>0
            &&next>old&&next<=max&&(double)next-old<=(double)heal+Math.ulp(old);
    }
    private boolean direct(class_1282 source){return source!=null&&source.method_49708(class_8111.field_42320)
        &&source.method_5526()==actor&&source.method_5529()==actor;}
    /** Observe immediately before accepted direct damage. Return says capture recorded, not authorization to damage. */
    boolean beforeImpact(Object action,class_1282 source,int t){
        if(!live(t)||action==null||!direct(source))return false;
        if(busy||pending!=null){revoke();return false;}
        busy=true;
        try{
            var s=authority.current(server,world,actor,action,t,false);
            if(s==null||!s.valid()||s.action!=action||root(s,t)==null||!target(s.victim,true))return false;
            // Conservative native sleep-only lane. Custom MMO sleep requires a separately verified provider and is not mounted.
            var sleep=authority.sleepBeforeImpact(s,t);
            if(sleep==null||!sleep.valid(s,t)||!s.victim.method_6113())return false;
            var path=ray(s.victim,t);float hp=s.victim.method_6032();
            if(path==null||milliFloor(hp)<=0||!s.same(authority.current(server,world,actor,action,t,false))
                ||!sleep.same(authority.sleepBeforeImpact(s,t))||!s.victim.method_6113()||hp!=s.victim.method_6032()||!live(t))return false;
            var fieldBefore=NativeWildDamageEvidence.observe(world,s.victim,t,true);
            if(fieldBefore==null||fieldBefore.worldHealth()!=hp||!pairs.claim(s.action,s.event))return false;
            pending=new Capture(s,sleep,path,source,hp,t,fieldBefore);return true;
        }catch(RuntimeException|LinkageError unknown){revoke();return false;}
        finally{busy=false;}
    }
    /** Original synchronous normal-return only. The hit may wake its target. */
    Outcome afterImpact(Object action,class_1282 source,boolean nativeAccepted,int tick){
        if(!live(tick))return Outcome.OFF;
        if(busy){revoke();return Outcome.OFF;}
        var cap=pending;if(cap==null)return Outcome.INVALID;
        pending=null;if(action!=cap.scope.action||source!=cap.source||!direct(source)||tick!=cap.tick||serial==Long.MAX_VALUE){revoke();return Outcome.OFF;}
        busy=true;
        try{
            var s=cap.scope;float after=s.victim.method_6032();
            var field=NativeWildDamageEvidence.settle(cap.fieldBefore,NativeWildDamageEvidence.observe(world,s.victim,tick,false));
            if(field==null){revoke();return Outcome.OFF;}
            if(!nativeAccepted||!s.same(authority.current(server,world,actor,action,tick,true))||!target(s.victim,false)||
                !authority.settled(s,tick,cap.before,after)||milliCeil(after)<0||after>cap.before)return Outcome.STALE;
            final int loss=effective(cap.before,after);
            final var h=new Hit(s.action,s.event,actor,s.victim,s.victim.method_5667(),s.room,tick,Source.DREAM_EATER,
                milliFloor(cap.before),milliCeil(after),loss);
            final var sleep=new SleepAtImpact(cap.sleep.instance,cap.sleep.observer,s.action,s.victim,s.victim.method_5667(),s.room,
                tick,cap.sleep.since,cap.sleep.expires,true);
            var result=policy.settle(++serial,tick,new Host(){
                public Witness current(){
                    if(!live(tick)||!s.same(authority.current(server,world,actor,action,tick,true))||!target(s.victim,false)
                        ||s.victim.method_6032()!=after||!authority.settled(s,tick,cap.before,after))return null;
                    var r=root(s,tick);if(r==null)return null;
                    return new Witness(r,PlayerClass.HUNTER,s.affinity,s.bond,s.hoothoot,s.room,s.victim,s.victim.method_5667(),
                        Target.CONTROLLED_PVE,cap.ray.eye,cap.ray.contact,cap.ray.body,true,true,milliCeil(actor.method_6032()),milliFloor(actor.method_6063()),h,sleep);
                }
                public boolean healCaster(Witness expected,int milli){
                    var now=current();if(now==null||!expected.same(now))return false;
                    float hp=actor.method_6032(),max=actor.method_6063(),grant=amount(milli,hp,max);
                    if(milliCeil(hp)!=now.health()||milliFloor(max)!=now.maxHealth()||grant<=0||!live(tick))return false;
                    actor.method_6025(grant);
                    if(!live(tick)||actor.method_6063()!=max||!healingObserved(hp,actor.method_6032(),max,grant)){
                        revoke();throw new IllegalStateException("ambiguous Dream Eater native heal");
                    }
                    return true;
                }
            });
            if(result==Outcome.OFF||result==Outcome.EXHAUSTED)revoke();return result;
        }catch(RuntimeException|LinkageError unknown){revoke();return Outcome.OFF;}
        finally{busy=false;}
    }
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;policy.revoke();}}
}
