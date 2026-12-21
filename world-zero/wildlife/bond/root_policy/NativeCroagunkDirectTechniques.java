package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.List;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.Comparator;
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
import net.minecraft.class_5134;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.NativeCroagunkPressureVent.*;

/** OFF actual F039 Drain Punch + Low Sweep direct native technique writers and authentic same-player Pressure receipt handoff. */
final class NativeCroagunkDirectTechniques{
    enum Technique{DRAIN(6,200,130,CroagunkPressureVent.Skill.DRAIN_PUNCH),SWEEP(5,140,100,CroagunkPressureVent.Skill.LOW_SWEEP);
        final int cast,cd,percent;final CroagunkPressureVent.Skill prior;Technique(int c,int d,int p,CroagunkPressureVent.Skill skill){cast=c;cd=d;percent=p;prior=skill;}}
    enum Step{AIM,FINISH}
    enum State{OFF,INVALID,NOT_READY,WINDUP,CONSUMED,HIT,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,NOT_ELIGIBLE,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int effectiveHits,int healed,boolean pressureEarned){}
    record Action(UUID id,Object cue,Technique technique,Object independentFightingClassifier,int milliB,PokemonEntity direct,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&technique==a.technique&&independentFightingClassifier!=null
            &&independentFightingClassifier==a.independentFightingClassifier&&milliB==a.milliB&&direct==a.direct&&exclusive&&a.exclusive;}
    }
    record Cooldown(Object ledger,Object exactCue,UUID owner,Technique technique,int callbackTick,int until){
        boolean valid(Action a,UUID id,int t){return ledger!=null&&ledger!=a.cue&&exactCue==a.cue&&owner!=null&&owner.equals(id)
            &&technique==a.technique&&callbackTick==t&&until==t+a.technique.cd;}
    }
    record Target(PokemonEntity entity,UUID id,Kind kind,V contact,boolean primary){}
    record Permit(UUID id,Object independentOperation,Action action,Target target,class_1282 source,float amount,int tick,boolean exclusiveNoProc){
        boolean valid(Action a,Target target,class_1282 src,float amount,int t){return id!=null&&!id.equals(new UUID(0,0))&&independentOperation!=null
            &&independentOperation!=a.cue&&action==a&&this.target==target&&source==src&&this.amount==amount&&tick==t&&exclusiveNoProc;}
    }
    record DamageReceipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,
                         NativeWildDamageEvidence.Evidence field,Control control,boolean exactFighting,boolean noForeignProc){}
    record HealReceipt(Object observer,Object cue,int tick,class_3222 actor,float before,float after,float max,float grant,boolean exact,boolean noExtraProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 warrior,int tick);
        Action action(Scope scope,Object cue,Technique technique,Step step,int tick);
        boolean accepted(Scope scope,Action action,Object cue,Step step,int tick);
        Kind kind(Scope scope,PokemonEntity target,int tick);
        boolean exclusiveSlowLedger(class_3218 world,NativeF023SlowLeaseBank exact,int tick);
        boolean cooldownReady(Scope scope,Technique technique,int tick);
        Cooldown reserveCooldown(Scope scope,Action action,int tick,int until);
        boolean retained(Cooldown cooldown,int tick);
        Permit reserve(Scope scope,Action action,Target target,class_1282 source,float amount,int tick);
        boolean stillReserved(Permit permit,int tick);
        DamageReceipt settled(Scope scope,Permit permit,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int tick);
        /** Separate exact single self heal and no additional proc, not a new attack. */
        boolean reserveDrainHeal(Scope scope,Action action,float grant,int tick);
        HealReceipt settledDrainHeal(Scope scope,Action action,float before,float after,float max,float grant,int tick);
    }
    private record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    private record Prepared(Target target,Permit permit,class_1282 source,float amount,NativeF023SlowLeaseBank.Target control,int slow,int ticks){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 warrior;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final NativeF023SlowLeaseBank bank;
    private final NativeCroagunkPressureVent pressure;private final NativeCroagunkTechniqueReceiptLedger bridge;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),pulseOps=new IdentityHashMap<>();private final HashSet<UUID> pulseIds=new HashSet<>();
    private Pending pending;private Object cue,connection;private Step step;private Technique technique;private boolean busy,retired;
    private NativeCroagunkDirectTechniques(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,NativeF023SlowLeaseBank b,
        NativeCroagunkPressureVent pressure,NativeCroagunkTechniqueReceiptLedger bridge){server=s;world=w;warrior=p;eligibility=e;authority=a;bank=b;this.pressure=pressure;this.bridge=bridge;}
    static NativeCroagunkDirectTechniques candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,NativeF023SlowLeaseBank bank,NativeCroagunkPressureVent pressure,NativeCroagunkTechniqueReceiptLedger bridge,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeCroagunkDirectTechniques(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||bank==null||pressure==null||bridge==null||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||p.method_37908()!=w||!pressure.boundTo(s,w,p)||!bridge.boundTo(s,w,p)||!a.exclusiveSlowLedger(w,bank,s.method_3780())
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))
            throw new IOException("missing exact F039 native direct/Pressure handoff");
        return new NativeCroagunkDirectTechniques(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,bank,pressure,bridge);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&warrior.method_37908()==world
        &&warrior.method_5805()&&!warrior.method_31481()&&warrior.field_13987!=null&&warrior.field_13987.method_32311()==warrior
        &&warrior.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(warrior.method_5667())==warrior;}
    private static Result no(State s){return new Result(s,0,0,false);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean target(PokemonEntity e){
        if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    private boolean scope(Scope s,int t){return live(t)&&warrior.field_13987==connection&&s!=null&&s.valid()&&s.same(authority.current(server,world,warrior,t))
        &&warrior.method_31548().field_7545==s.selected()&&warrior.method_6047()==s.hand()&&authority.exclusiveSlowLedger(world,bank,t);}
    private boolean valid(Scope s,Action a,int t){
        return a!=null&&a.id!=null&&!a.id.equals(new UUID(0,0))&&a.cue==cue&&a.technique==technique&&a.independentFightingClassifier!=null
            &&a.independentFightingClassifier!=cue&&a.independentFightingClassifier!=a.direct&&a.milliB>0&&a.milliB<=1_000_000&&a.exclusive
            &&(technique==Technique.DRAIN?a.direct!=null:a.direct==null)&&authority.accepted(s,a,cue,step,t);
    }
    static int nominalMilli(int b,Technique t){return b<=0||b>1_000_000||t==null?0:(int)((long)b*t.percent/100);}
    static float nominal(int b,Technique t){double exact=(double)nominalMilli(b,t)/1000;float x=(float)exact;return x>exact?Math.nextDown(x):x;}
    static float drainGrant(float victimBefore,float victimAfter,float actorHp,float actorMax){
        if(!Float.isFinite(victimBefore)||!Float.isFinite(victimAfter)||!Float.isFinite(actorHp)||!Float.isFinite(actorMax)
            ||victimBefore<=victimAfter||victimAfter<0||actorHp<=0||actorHp>=actorMax)return 0;
        double exact=Math.min(Math.min(((double)victimBefore-victimAfter)*.18,(double)actorMax*.04),(double)actorMax-actorHp);
        float out=(float)exact;if(out>exact)out=Math.nextDown(out);return out>0?out:0;
    }
    static boolean sweepCone(V eye,V p,double fx,double fz){
        if(eye==null||p==null||!eye.valid()||!p.valid()||eye.distance2(p)>9||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double dx=p.x()-eye.x(),dz=p.z()-eye.z(),n=Math.hypot(dx,dz);return n>1e-6&&dx*fx+dz*fz>=Math.cos(Math.toRadians(35))*n;
    }
    private boolean loaded(class_238 b,NativeLitwickWicklight.Room room){
        if(!room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;
    }
    private boolean ray(Scope s,V a,V b){
        var box=new class_238(Math.min(a.x(),b.x()),Math.min(a.y(),b.y()),Math.min(a.z(),b.z()),Math.max(a.x(),b.x()),Math.max(a.y(),b.y()),Math.max(a.z(),b.z()));
        return loaded(box,s.room())&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,warrior)).method_17783()==class_239.class_240.field_1333;
    }
    private static boolean eligible(Kind k){return k==Kind.NORMAL||k==Kind.ELITE||k==Kind.BOSS||k==Kind.IMMUNE;}
    private Target direct(Scope s,PokemonEntity e,V eye,int t){
        if(!target(e))return null;var kind=authority.kind(s,e,t);if(!eligible(kind))return null;
        var box=body(e);var d=v(warrior.method_5828(1));var contact=NativeVanilliteIceBeam.contact(eye,d,box.min(),box.max(),3);
        if(contact==null||!ray(s,eye,contact))return null;
        double n=Math.sqrt(eye.distance2(contact));var bounds=new class_238(Math.min(eye.x(),contact.x())-.001,Math.min(eye.y(),contact.y())-.001,Math.min(eye.z(),contact.z())-.001,
            Math.max(eye.x(),contact.x())+.001,Math.max(eye.y(),contact.y())+.001,Math.max(eye.z(),contact.z())+.001);
        for(var other:world.method_8333(warrior,bounds,x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var b=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),n))return null;}
        return new Target(e,e.method_5667(),kind,contact,true);
    }
    private List<Target> survey(Scope s,Action a,int t){
        var eye=v(warrior.method_33571());double yaw=Math.toRadians(warrior.method_36454()),fx=-Math.sin(yaw),fz=Math.cos(yaw);
        if(technique==Technique.DRAIN){var x=direct(s,a.direct,eye,t);return x==null?List.of():List.of(x);}
        var area=new class_238(eye.x()-3,eye.y()-3,eye.z()-3,eye.x()+3,eye.y()+3,eye.z()+3);if(!loaded(area,s.room()))return null;
        var list=new ArrayList<Target>();var ids=new HashSet<UUID>();
        for(var any:world.method_8333(warrior,area,x->x instanceof PokemonEntity)){
            var e=(PokemonEntity)any;if(!target(e))continue;var p=NativeBeldumPolarity.nearest(eye,body(e));
            if(p==null||!sweepCone(eye,p,fx,fz)||!ray(s,eye,p))continue;
            var kind=authority.kind(s,e,t);if(kind==null||kind==Kind.UNKNOWN)return null;if(!eligible(kind))continue;
            if(!ids.add(e.method_5667())||list.size()>=128)return null;list.add(new Target(e,e.method_5667(),kind,p,false));
        }
        list.sort(Comparator.comparingDouble((Target x)->eye.distance2(x.contact)).thenComparing(Target::id));
        if(!list.isEmpty()){var first=list.getFirst();list.set(0,new Target(first.entity,first.id,first.kind,first.contact,true));} // one deterministic primary only
        return scope(s,t)?List.copyOf(list):null;
    }
    private boolean exactDamage(DamageReceipt r,Prepared p,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t){
        return r!=null&&r.observer!=null&&r.observer!=p.permit.independentOperation&&r.observer!=p.permit.action.independentFightingClassifier
            &&r.permit==p.permit&&r.source==p.source&&r.target==p.target.entity&&r.tick==t&&r.amount==p.amount&&r.accepted==accepted&&r.field==field
            &&r.control==control&&r.exactFighting&&r.noForeignProc;
    }
    private int heal(Scope s,Action a,NativeWildDamageEvidence.Evidence field,int t){
        float hp=warrior.method_6032(),max=warrior.method_6063();float grant=drainGrant(field.worldHealthBefore(),field.worldHealthAfter(),hp,max);
        if(grant<=0)return 0;
        if(!scope(s,t)||!authority.reserveDrainHeal(s,a,grant,t)||hp!=warrior.method_6032()||max!=warrior.method_6063()){
            revoke();throw new IllegalStateException("Drain heal preflight changed after actual field hit");}
        warrior.method_6025(grant);float after=warrior.method_6032();var r=authority.settledDrainHeal(s,a,hp,after,max,grant,t);
        if(!scope(s,t)||r==null||r.observer==null||r.observer==a.cue||r.observer==a.independentFightingClassifier||r.cue!=a.cue||r.tick!=t||r.actor!=warrior
            ||r.before!=hp||r.after!=after||r.max!=max||r.grant!=grant||!r.exact||!r.noExtraProc||!NativeSeelDivingRescue.exactHeal(hp,after,max,grant)){
            revoke();throw new IllegalStateException("ambiguous Drain native heal");}
        return NativeHoothootDreamEater.milliFloor(after-hp);
    }
    Result cast(Object exact,int t,Step phase,Technique ability){
        if(!live(t)||busy||exact==null||phase==null||ability==null||t>Integer.MAX_VALUE-300)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(phase==Step.FINISH&&(pending==null||pending.cue!=exact||pending.action.technique!=ability||pending.due!=t))return no(State.NOT_READY);
        if(phase==Step.AIM&&pending!=null)return no(State.NOT_READY);
        busy=true;cue=exact;step=phase;technique=ability;connection=warrior.field_13987;
        try{
            var s=authority.current(server,world,warrior,t);if(!scope(s,t))return no(State.INVALID);var a=authority.action(s,cue,ability,phase,t);
            if(!valid(s,a,t))return no(State.INVALID);
            var e=eligibility.observe(world,warrior,t,s.croagunk());
            if(e.role()!=PlayerClass.WARRIOR||e.decision().reason()!=Reason.BASE_ELIGIBLE||!"F039".equals(e.decision().family())||e.ownership()==null||e.ownership().session()!=s.session())
                return no(State.INVALID);
            var targets=survey(s,a,t);if(targets==null)return no(State.INVALID);
            if(phase==Step.AIM){
                if(!authority.cooldownReady(s,ability,t)||ability==Technique.DRAIN&&targets.isEmpty())return no(State.NOT_READY);
                pending=new Pending(cue,s,a,t+ability.cast,connection);return no(State.WINDUP);
            }
            var old=pending;pending=null;
            if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||ops.size()>=65536||ops.containsKey(a.cue))return no(State.INVALID);
            var eye=v(warrior.method_33571());float yaw=warrior.method_36454();var second=survey(s,a,t);
            if(second==null||!targets.equals(second)||!a.same(authority.action(s,cue,ability,phase,t)))return no(State.INVALID);
            var pre=new ArrayList<Prepared>();float amount=nominal(a.milliB,ability);
            for(var target:targets){
                int slow=ability!=Technique.SWEEP?0:target.kind==Kind.NORMAL?20:target.kind==Kind.ELITE?10:0;
                int ticks=slow==20?30:slow==10?20:0;NativeF023SlowLeaseBank.Target control=null;
                if(slow>0){var attr=target.entity.method_5996(class_5134.field_23719);if(attr==null)return no(State.INVALID);
                    control=new NativeF023SlowLeaseBank.Target(world,target.entity,target.id,s.room().generation(),attr,true);
                    if(!bank.canOffer(NativeF023SlowLeaseBank.Source.F039_LOW_SWEEP,control,slow,ticks,t))return no(State.INVALID);}
                var src=warrior.method_48923().method_48802(warrior);
                if(src.method_5526()!=warrior||src.method_5529()!=warrior||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                    ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)
                    ||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.INVALID);
                var permit=authority.reserve(s,a,target,src,amount,t);
                if(permit==null||!permit.valid(a,target,src,amount,t)||pulseIds.size()>=65536||pulseIds.contains(permit.id)||pulseOps.containsKey(permit.independentOperation)
                    ||!authority.stillReserved(permit,t))return no(State.INVALID);
                pulseIds.add(permit.id);pulseOps.put(permit.independentOperation,Boolean.TRUE);pre.add(new Prepared(target,permit,src,amount,control,slow,ticks));
            }
            ops.put(a.cue,Boolean.TRUE);var cd=authority.reserveCooldown(s,a,t,t+ability.cd);
            if(cd==null||!cd.valid(a,warrior.method_5667(),t)||!authority.retained(cd,t)||!scope(s,t)||!targets.equals(survey(s,a,t))){
                revoke();return no(State.UNKNOWN);}
            int hits=0,healed=0;Prior primary=null;
            for(var item:pre){
                var target=item.target.entity;
                if(!scope(s,t)||!eye.equals(v(warrior.method_33571()))||yaw!=warrior.method_36454()||!target(target)||authority.kind(s,target,t)!=item.target.kind
                    ||!authority.stillReserved(item.permit,t)||!ray(s,eye,item.target.contact)){
                    revoke();return no(State.UNKNOWN);}
                var before=NativeWildDamageEvidence.observe(world,target,t,true);
                var box=body(target);var now=ability==Technique.DRAIN?NativeVanilliteIceBeam.contact(eye,v(warrior.method_5828(1)),box.min(),box.max(),3):
                    NativeBeldumPolarity.nearest(eye,box);
                if(before==null||now==null||!now.equals(item.target.contact)){revoke();return no(State.UNKNOWN);}
                boolean did=target.method_5643(item.source,amount);
                var after=NativeWildDamageEvidence.observe(world,target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                if(field==null){revoke();return no(State.UNKNOWN);}
                boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
                if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
                Control effect=Control.NONE;
                if(!miss&&item.control!=null){
                    if(after.worldHealth()==0)effect=Control.TERMINAL;
                    else{
                        if(!target(target)||authority.kind(s,target,t)!=item.target.kind||target.method_5996(class_5134.field_23719)!=item.control.attribute()){revoke();return no(State.UNKNOWN);}
                        var result=bank.apply(NativeF023SlowLeaseBank.Source.F039_LOW_SWEEP,item.control,item.slow,item.ticks,t);
                        if(result==NativeF023SlowLeaseBank.Result.APPLIED)effect=Control.APPLIED;
                        else if(result==NativeF023SlowLeaseBank.Result.KEPT)effect=Control.KEPT;else{revoke();return no(State.UNKNOWN);}
                    }
                }
                var receipt=authority.settled(s,item.permit,did,field,effect,t);
                if(!scope(s,t)||!authority.retained(cd,t)||!exactDamage(receipt,item,did,field,effect,t)){revoke();return no(State.UNKNOWN);}
                if(!miss){
                    hits++;
                    if(ability==Technique.DRAIN)healed=heal(s,a,field,t);
                    if(item.target.primary&&target(target))primary=new Prior(a.id,a.cue,a.independentFightingClassifier,item.source,ability.prior,Element.FIGHTING,target,t,field,true,true);
                }
            }
            var earned=primary==null?null:bridge.deliver(pressure,s,primary,t);
            return new Result(hits==0?State.CONSUMED:State.HIT,hits,healed,earned!=null&&earned.state()==CroagunkPressureVent.State.PRESSURE);
        }catch(RuntimeException|LinkageError uncertain){revoke();return no(State.UNKNOWN);}
        finally{busy=false;cue=null;step=null;technique=null;connection=null;}
    }
    int due(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&warrior==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;cue=null;connection=null;}}
}
