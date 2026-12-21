package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.List;
import java.util.ArrayList;
import java.util.TreeMap;
import java.util.IdentityHashMap;
import java.util.HashSet;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1282;
import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.class_9334;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.CroagunkPressureVent.*;

/** OFF base F039 authentic distinct native direct techniques earn Pressure; exact 3.5/±45° Vent, no invented poison status. */
final class NativeCroagunkPressureVent{
    enum Element{POISON,FIGHTING}
    enum Eligible{CONTROLLED_HOSTILE,NOT_ELIGIBLE,UNKNOWN}
    record Scope(Object session,Object life,Object profile,Object bond,UUID croagunk,NativeLitwickWicklight.Room room,Affinity affinity,int selected,
                 class_1799 hand,boolean knownNoGauntlets){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&croagunk!=null&&!croagunk.equals(new UUID(0,0))
            &&room!=null&&room.generation()!=null&&room.collider()!=null&&(affinity==Affinity.POISON||affinity==Affinity.FIGHTING)
            &&selected>=0&&selected<=8&&hand!=null&&knownNoGauntlets;}
        boolean sameRoot(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&croagunk.equals(s.croagunk)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()
            &&affinity==s.affinity;}
        boolean same(Scope s){return sameRoot(s)&&selected==s.selected&&hand==s.hand;}
    }
    record Prior(UUID cast,Object originalOperation,Object classifier,class_1282 source,Skill skill,Element element,PokemonEntity target,
                 int tick,NativeWildDamageEvidence.Evidence field,boolean exactManualDirect,boolean noProcOrTraining){
        boolean valid(class_3222 actor,class_3218 world,Object cue,int t){
            return cast!=null&&!cast.equals(new UUID(0,0))&&originalOperation==cue&&classifier!=null&&classifier!=cue&&classifier!=source&&classifier!=field
                &&source!=null&&source.method_5526()==actor&&source.method_5529()==actor&&source.method_49708(class_8111.field_42320)
                &&(skill==Skill.POISON_JAB&&element==Element.POISON||(skill==Skill.LOW_SWEEP||skill==Skill.DRAIN_PUNCH)&&element==Element.FIGHTING)
                &&target!=null&&tick==t&&field!=null&&field.confirmedTarget(world,target,t)&&exactManualDirect&&noProcOrTraining;
        }
    }
    record Action(UUID id,Object cue,Object independentPoisonClassifier,int milliB,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&independentPoisonClassifier!=null&&independentPoisonClassifier==a.independentPoisonClassifier
            &&milliB==a.milliB&&exclusive&&a.exclusive;}
    }
    record Cooldown(Object ledger,UUID owner,UUID croagunk,int tick,int until,boolean pressure,UUID firstCast,UUID secondCast){
        boolean valid(UUID p,UUID pet,int t,boolean isPressure){return ledger!=null&&owner!=null&&owner.equals(p)&&croagunk!=null&&croagunk.equals(pet)
            &&tick==t&&until==t+(isPressure?ICD:COOLDOWN)&&pressure==isPressure
            &&(isPressure?firstCast!=null&&secondCast!=null&&!firstCast.equals(secondCast):firstCast==null&&secondCast==null); }
        boolean validPressure(UUID p,UUID pet,int t,Prior a,Prior b){return valid(p,pet,t,true)&&a!=null&&b!=null&&firstCast.equals(a.cast)&&secondCast.equals(b.cast)
            &&a.originalOperation!=b.originalOperation&&a.skill!=b.skill&&b.tick-a.tick<=PAIR&&b.tick>=a.tick;}
    }
    record Permit(UUID id,Object independentOperation,Action action,PokemonEntity target,class_1282 source,float amount,boolean empowered,int tick,boolean exclusiveNoProc){
        boolean valid(Action a,PokemonEntity e,class_1282 src,float value,boolean charged,int t){return id!=null&&!id.equals(new UUID(0,0))&&independentOperation!=null
            &&independentOperation!=a.cue&&action==a&&target==e&&source==src&&amount==value&&empowered==charged&&tick==t&&exclusiveNoProc;}
    }
    record Receipt(Object independentObserver,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,boolean exactPoisonOperation,boolean foreignOrRecursiveProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 warrior,int tick);
        Prior prior(Scope scope,Object cue,int tick);
        Action action(Scope scope,Object cue,Step phase,int tick);
        boolean accepted(Scope scope,Object cue,Step phase,int tick);
        Eligible eligible(Scope scope,PokemonEntity entity,int tick);
        boolean ready(Scope scope,boolean pressure,int tick);
        Cooldown reservePressure(Scope scope,Prior first,Prior second,int tick,int until);
        Cooldown reserveVent(Scope scope,Action action,int tick,int until);
        boolean retained(Cooldown exact,int tick);
        Permit reserve(Scope scope,Action action,PokemonEntity target,class_1282 source,float amount,boolean empowered,int tick);
        boolean stillReserved(Permit p,int tick);
        Receipt settled(Scope scope,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field,int tick);
    }
    private record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    private record Prepared(Rival rival,PokemonEntity target,class_1282 source,float amount,Permit permit){}
    private record Pressure(Scope scope,Prior first,Prior second,Cooldown exact){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 warrior;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final CroagunkPressureVent policy;
    private final IdentityHashMap<Object,Boolean> priorOps=new IdentityHashMap<>(),priorFields=new IdentityHashMap<>(),ventOps=new IdentityHashMap<>(),pulseOps=new IdentityHashMap<>();
    private final HashSet<UUID> priorIds=new HashSet<>(),pulseIds=new HashSet<>();private final HashSet<NativeWildDamageEvidence.FieldKey> priorKeys=new HashSet<>();
    private Object cue,connection;private Scope view;private Prior prior,previous;private Scope previousScope;private Action action;private Step phase;private Pending pending;private Pressure pressure;
    private long serial;private int effectiveHits;private boolean busy,retired;
    private NativeCroagunkPressureVent(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;warrior=p;eligibility=e;authority=a;
        policy=CroagunkPressureVent.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeCroagunkPressureVent candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeCroagunkPressureVent(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing exact private F039 base native scope");
        return new NativeCroagunkPressureVent(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&warrior.method_37908()==world
        &&warrior.method_5805()&&!warrior.method_31481()&&warrior.field_13987!=null&&warrior.field_13987.method_32311()==warrior
        &&warrior.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(warrior.method_5667())==warrior;}
    private static Result no(State s){return new Result(s,0,0,null,0);}
    private static V v(class_243 q){return new V(q.field_1352,q.field_1351,q.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean baseWeapon(Scope s){
        var inv=warrior.method_31548();if(inv.field_7545!=s.selected||inv.method_5438(s.selected)!=s.hand||warrior.method_6047()!=s.hand)return false;
        var d=s.hand.method_57824(class_9334.field_49628);if(d==null)return true;var n=d.method_57461();
        return !n.method_10573("origins_equipment",10)||!GAUNTLETS.equals(n.method_10562("origins_equipment").method_10558("item"));
    }
    private boolean scope(Scope s,int t){return live(t)&&(!busy||warrior.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,warrior,t))
        &&baseWeapon(s)&&authority.accepted(s,cue,phase,t);}
    private boolean unowned(PokemonEntity e){
        if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    static int nominalMilli(int b,boolean charged){return b<=0||b>1_000_000?0:(int)((long)b*(charged?155:125)/100);}
    static float nominal(int b,boolean charged){double exact=(double)nominalMilli(b,charged)/1000;float x=(float)exact;return x>exact?Math.nextDown(x):x;}
    static boolean cone(V eye,V point,double fx,double fz){
        if(eye==null||point==null||!eye.valid()||!point.valid()||eye.distance2(point)>12.25||Math.abs(Math.hypot(fx,fz)-1)>1e-6)return false;
        double dx=point.x()-eye.x(),dz=point.z()-eye.z(),n=Math.hypot(dx,dz);
        return n>1e-6&&dx*fx+dz*fz>=Math.cos(Math.toRadians(45))*n;
    }
    Result action(Object input,int t,Step step){
        if(!live(t)||busy||input==null||step==null||serial==Long.MAX_VALUE)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(previous!=null&&t-previous.tick>PAIR)previous=null;
        if(pressure!=null&&(t-pressure.exact.tick>=LIFE||!pressure.scope.sameRoot(authority.current(server,world,warrior,t)))){
            pressure=null;policy.discardUnverifiedPressure();}
        if(previousScope!=null&&!previousScope.sameRoot(authority.current(server,world,warrior,t))){previous=null;previousScope=null;}
        effectiveHits=0;
        if(step==Step.VENT&&(pending==null||pending.cue!=input||pending.due!=t))return no(State.NOT_READY);
        if(step==Step.AIM&&pending!=null)return no(State.NOT_READY);
        busy=true;cue=input;phase=step;connection=warrior.field_13987;
        try{
            var r=policy.update(++serial,t,step);
            if(step==Step.IMPACT&&(r.state()==State.PROGRESS||r.state()==State.PRESSURE)){
                if(r.state()==State.PRESSURE){
                    var old=previous;previous=null;
                    if(old==null||old.skill==prior.skill||prior.tick-old.tick>PAIR||!authority.ready(view,true,t)){
                        policy.discardUnverifiedPressure();return new Result(State.PROGRESS,0,0,null,0);}
                    var cd=authority.reservePressure(view,old,prior,t,t+ICD);
                    if(cd==null||!cd.validPressure(warrior.method_5667(),view.croagunk,t,old,prior)||!authority.retained(cd,t)){
                        policy.discardUnverifiedPressure();return new Result(State.PROGRESS,0,0,null,0);}
                    pressure=new Pressure(view,old,prior,cd);
                }else if(previous==null||previous.skill==prior.skill){previous=prior;previousScope=view;}else{previous=null;previousScope=null;}
            }
            if(step==Step.VENT){pending=null;if(r.state()==State.CONSUMED)pressure=null;}
            if(r.state()==State.WINDUP)pending=new Pending(cue,view,action,t+Shape.BASE.cast,connection);
            if(r.state()==State.UNKNOWN||r.state()==State.OFF)revoke();
            if(r.state()==State.CONSUMED)return new Result(State.CONSUMED,0,r.consumed(),r.shape(),effectiveHits);
            return r;
        }catch(RuntimeException|LinkageError error){revoke();return no(State.UNKNOWN);}
        finally{busy=false;cue=null;phase=null;connection=null;view=null;prior=null;action=null;}
    }
    int due(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    private boolean loaded(class_238 b,NativeLitwickWicklight.Room room){
        if(!room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;
    }
    private boolean ray(Scope s,V a,V b){
        var box=new class_238(Math.min(a.x(),b.x()),Math.min(a.y(),b.y()),Math.min(a.z(),b.z()),Math.max(a.x(),b.x()),Math.max(a.y(),b.y()),Math.max(a.z(),b.z()));
        return loaded(box,s.room)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,warrior)).method_17783()==class_239.class_240.field_1333;
    }
    private boolean samePose(Warrior w){
        double yaw=Math.toRadians(warrior.method_36454());return w.eye().equals(v(warrior.method_33571()))
            &&w.fx()==-Math.sin(yaw)&&w.fz()==Math.cos(yaw);
    }
    private Rival rival(Scope s,PokemonEntity e,Warrior w,int t,boolean requireCone){
        if(!samePose(w)||!unowned(e)||authority.eligible(s,e,t)!=Eligible.CONTROLLED_HOSTILE)return null;
        var p=NativeBeldumPolarity.nearest(w.eye(),body(e));if(p==null||requireCone&&!cone(w.eye(),p,w.fx(),w.fz())||!ray(s,w.eye(),p))return null;
        return new Rival(e.method_5667(),e,s.room.generation(),p,true,true,true,true);
    }
    private List<Rival> survey(Scope s,Warrior w,int t){
        if(!samePose(w))return null;var o=w.eye();double r=3.5;var area=new class_238(o.x()-r,o.y()-r,o.z()-r,o.x()+r,o.y()+r,o.z()+r);
        if(!loaded(area,s.room))return null;var found=new TreeMap<UUID,Rival>();var actors=new IdentityHashMap<Object,Boolean>();
        for(var any:world.method_8333(warrior,area,x->x instanceof PokemonEntity)){
            var e=(PokemonEntity)any;if(!unowned(e))continue;
            var p=NativeBeldumPolarity.nearest(o,body(e));if(p==null||!cone(o,p,w.fx(),w.fz())||!ray(s,o,p))continue;
            var eligible=authority.eligible(s,e,t);if(eligible==null||eligible==Eligible.UNKNOWN)return null;if(eligible==Eligible.NOT_ELIGIBLE)continue;
            var x=new Rival(e.method_5667(),e,s.room.generation(),p,true,true,true,true);
            if(found.putIfAbsent(x.id(),x)!=null||actors.put(e,Boolean.TRUE)!=null||found.size()>128)return null;
        }return scope(s,t)&&samePose(w)?List.copyOf(found.values()):null;
    }
    static boolean receipt(Receipt r,Permit p,boolean accepted,NativeWildDamageEvidence.Evidence field){
        return r!=null&&p!=null&&field!=null&&r.independentObserver!=null&&r.independentObserver!=p.independentOperation&&r.independentObserver!=p.action.independentPoisonClassifier
            &&r.permit==p&&r.source==p.source&&r.target==p.target&&r.tick==p.tick&&r.amount==p.amount&&r.accepted==accepted&&r.field==field&&r.exactPoisonOperation
            &&!r.foreignOrRecursiveProc&&!field.captureWeakeningProven();
    }
    private boolean claim(Prior p){
        if(priorIds.size()>=65536||priorIds.contains(p.cast)||priorOps.containsKey(p.originalOperation)||priorFields.containsKey(p.field)||priorKeys.contains(p.field.fieldKey()))return false;
        priorIds.add(p.cast);priorOps.put(p.originalOperation,Boolean.TRUE);priorFields.put(p.field,Boolean.TRUE);priorKeys.add(p.field.fieldKey());return true;
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            if(!busy||phase!=step||!warrior.method_5667().equals(owner))return null;
            var s=authority.current(server,world,warrior,t);if(!scope(s,t))return null;
            var o=eligibility.observe(world,warrior,t,s.croagunk);
            if(o.role()!=PlayerClass.WARRIOR||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F039".equals(o.decision().family())
                ||o.ownership()==null||o.ownership().session()!=s.session)return null;
            double yaw=Math.toRadians(warrior.method_36454());var w=new Warrior(o.ownership(),PlayerClass.WARRIOR,s.affinity,s.croagunk,s.bond,s.profile,s.life,
                s.room.generation(),v(warrior.method_33571()),-Math.sin(yaw),Math.cos(yaw),true,true,null);view=s;
            if(step==Step.IMPACT){
                var p=authority.prior(s,cue,t);
                if(p==null||!p.valid(warrior,world,cue,t)||!p.field.confirmedTarget(world,p.target,t)||p.field.worldHealthAfter()!=p.target.method_6032()
                    ||p.field.worldAbsorptionAfter()!=p.target.method_6067())return null;
                if(prior==null){if(!claim(p))return null;prior=p;}else if(prior!=p)return null;
                var victim=rival(s,p.target,w,t,false);if(victim==null)return null;
                return new Frame(w,new Hit(p.cast,p.skill,p.classifier,warrior,victim,t,true,true,false),true,List.of());
            }
            var a=authority.action(s,cue,step,t);
            if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.independentPoisonClassifier==null||a.independentPoisonClassifier==cue
                ||a.milliB<=0||a.milliB>1_000_000||!a.exclusive||(step==Step.AIM&&!authority.ready(s,false,t)))return null;
            if(step==Step.VENT&&(pending==null||pending.connection!=connection||!pending.scope.same(s)||!pending.action.same(a)))return null;
            action=a;var enemies=step==Step.VENT?survey(s,w,t):List.<Rival>of();
            return enemies==null?null:new Frame(w,null,true,enemies);
        }
        public Commit ventOnce(Frame exact,Plan plan){
            var s=view;var a=action;int t=exact.warrior().root().tick();
            if(plan==null||a==null||phase!=Step.VENT||plan.shape()!=Shape.BASE||plan.reservedPressure()<0||plan.reservedPressure()>1
                ||!scope(s,t)||ventOps.size()>=65536||ventOps.containsKey(a.cue))return Commit.REFUSED;
            boolean empowered=plan.reservedPressure()==1;
            if(empowered&&(pressure==null||!pressure.scope.sameRoot(s)||!authority.retained(pressure.exact,t)))return Commit.REFUSED;
            var current=survey(s,exact.warrior(),t);
            if(current==null||!current.equals(plan.targets())||!a.same(authority.action(s,cue,phase,t)))return Commit.REFUSED;
            var pre=new ArrayList<Prepared>();float amount=nominal(a.milliB,empowered);
            for(var rival:plan.targets()){
                if(!(rival.actor() instanceof PokemonEntity e))return Commit.REFUSED;
                var source=warrior.method_48923().method_48802(warrior);
                if(source.method_5526()!=warrior||source.method_5529()!=warrior||!source.method_49708(class_8111.field_42320)||source.method_48789(class_8103.field_42969)
                    ||source.method_48789(class_8103.field_42241)||source.method_48789(class_8103.field_42242)||source.method_48789(class_8103.field_42243)
                    ||source.method_48789(class_8103.field_42244)||source.method_48789(class_8103.field_42245)||source.method_48789(class_8103.field_43116))return Commit.REFUSED;
                var permit=authority.reserve(s,a,e,source,amount,empowered,t);
                if(permit==null||!permit.valid(a,e,source,amount,empowered,t)||pulseIds.size()>=65536||pulseIds.contains(permit.id)||pulseOps.containsKey(permit.independentOperation)
                    ||!authority.stillReserved(permit,t))return Commit.REFUSED;
                pulseIds.add(permit.id);pulseOps.put(permit.independentOperation,Boolean.TRUE);pre.add(new Prepared(rival,e,source,amount,permit));
            }
            ventOps.put(a.cue,Boolean.TRUE);
            var cooldown=authority.reserveVent(s,a,t,t+COOLDOWN);
            if(cooldown==null||!cooldown.valid(warrior.method_5667(),s.croagunk,t,false)||!authority.retained(cooldown,t)||!scope(s,t)){
                revoke();throw new IllegalStateException("F039 durable Vent cooldown unconfirmed");
            }
            // Release and cooldown remain consumed even for a complete, valid empty cone.
            var last=survey(s,exact.warrior(),t);if(last==null||!last.equals(plan.targets())){revoke();throw new IllegalStateException("F039 cone changed after release");}
            for(var item:pre){
                var rival=rival(s,item.target,exact.warrior(),t,true);
                if(rival==null||!rival.equals(item.rival)||!scope(s,t)||!authority.stillReserved(item.permit,t)){
                    revoke();throw new IllegalStateException("F039 partial Vent target changed; no retry");}
                var before=NativeWildDamageEvidence.observe(world,item.target,t,true);
                var contact=NativeBeldumPolarity.nearest(exact.warrior().eye(),body(item.target));
                if(before==null||!samePose(exact.warrior())||contact==null||!contact.equals(item.rival.contact())
                    ||!cone(exact.warrior().eye(),contact,exact.warrior().fx(),exact.warrior().fz())){
                    revoke();throw new IllegalStateException("missing or changed final Vent native field/cone proof");}
                boolean did=item.target.method_5643(item.source,amount);
                var after=NativeWildDamageEvidence.observe(world,item.target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
                var r=field==null?null:authority.settled(s,item.permit,did,field,t);
                if(field==null||!receipt(r,item.permit,did,field)||!scope(s,t)||!authority.retained(cooldown,t)){
                    revoke();throw new IllegalStateException("foreign or partial native Vent receipt");}
                if(!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption())continue;
                if(!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){
                    revoke();throw new IllegalStateException("ambiguous Vent field hit");}
                effectiveHits++;
            }
            return Commit.APPLIED;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&warrior==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;pressure=null;prior=null;previous=null;cue=null;view=null;action=null;}}
}
