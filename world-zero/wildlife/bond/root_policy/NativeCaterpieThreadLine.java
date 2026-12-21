package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.IdentityHashMap;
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
import static origins.partybond.root.CaterpieThreadLine.*;

/** OFF F037 exact direct String Shot/Thread Reel and shared typed slow custody; no generic Slowness, displacement or boss control. */
final class NativeCaterpieThreadLine{
    enum Control { NONE, APPLIED, KEPT_STRONGER, TERMINAL }
    record Scope(Object session,Object life,Object profile,Object bond,UUID caterpie,Object room,Object relicRevision,
                 boolean bug,boolean independentlyKnownNoSpool){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&caterpie!=null&&!caterpie.equals(new UUID(0,0))
            &&room!=null&&relicRevision!=null&&bug&&independentlyKnownNoSpool;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond
            &&caterpie.equals(s.caterpie)&&room==s.room&&relicRevision==s.relicRevision;}
    }
    record Shot(UUID id,Object operation,PokemonEntity target,Kind kind,int milliB,Object independentBugClassifier,boolean exactManualDirect,boolean exclusive){
        boolean same(Shot s){return s!=null&&id!=null&&id.equals(s.id)&&operation==s.operation&&target==s.target&&kind==s.kind&&milliB==s.milliB
            &&independentBugClassifier!=null&&independentBugClassifier==s.independentBugClassifier&&exactManualDirect&&s.exactManualDirect&&exclusive&&s.exclusive;}
    }
    record Cooldown(Object independentLedger,Object operation,UUID owner,Skill skill,int liveTick,int until){
        boolean valid(Object op,UUID id,Skill ability,int tick){return independentLedger!=null&&independentLedger!=op&&operation==op&&id!=null&&id.equals(owner)
            &&skill==ability&&liveTick==tick&&until==tick+ability.cd;}
    }
    record Receipt(Object independentObserver,Object operation,class_1282 source,PokemonEntity target,int tick,float amount,boolean accepted,
                   NativeWildDamageEvidence.Evidence field,Control control,boolean exactBugOperation,boolean noForeignProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 hunter,int tick);
        Shot shot(Scope scope,Object cue,Step step,Skill skill,int tick);
        boolean accepted(Scope scope,Shot shot,Object cue,Step step,Skill skill,int tick);
        /** Independently classified current actual target normal/elite/immune/boss and one world-exclusive movement lease ledger. */
        boolean exclusiveSlowLedger(class_3218 world,NativeF023SlowLeaseBank exact,int tick);
        /** Stable saved-world owner/root/skill cooldown custody; never reset on controller recreation or specimen switch. */
        boolean cooldownReady(Scope scope,Skill skill,int tick);
        Cooldown reserveCooldown(Scope scope,Shot shot,Skill skill,int tick,int until);
        boolean retainedCooldown(Cooldown receipt,int tick);
        boolean reserveAttack(Scope scope,Shot shot,class_1282 source,float amount,Skill skill,MarkKind mark,int tick);
        Receipt settled(Scope scope,Shot shot,class_1282 source,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int tick);
    }
    private record Pending(Object cue,Scope scope,Shot shot,Skill skill,int due,Object connection){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final NativeRootBondEligibility eligibility;
    private final Authority authority;private final NativeF023SlowLeaseBank bank;private final CaterpieThreadLine policy;
    private final Object rayIdentity=new Object();private final IdentityHashMap<Object,Boolean> attacks=new IdentityHashMap<>();
    private Object cue,connection;private Scope view;private Shot shot;private Step step;private Skill skill;private Pending pending;private Control lastControl;
    private long serial;private boolean busy,retired;
    private NativeCaterpieThreadLine(MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility e,Authority a,NativeF023SlowLeaseBank b,
        RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;hunter=h;eligibility=e;authority=a;bank=b;policy=CaterpieThreadLine.candidateOnly(s!=null,roots,s,h==null?null:h.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeCaterpieThreadLine candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 h,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeCaterpieThreadLine(null,null,null,null,null,null,null,null);
        if(s==null||w==null||h==null||admitted==null||a==null||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s
            ||h.method_37908()!=w||!a.exclusiveSlowLedger(w,bank,s.method_3780()))throw new IOException("missing private F037 native scope/slow custody");
        return new NativeCaterpieThreadLine(s,w,h,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,bank,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&hunter.method_37908()==world
        &&hunter.method_5805()&&!hunter.method_31481()&&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter
        &&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
    private static Result no(State s){return new Result(s,null,-1,0);}
    private static V v(class_243 q){return new V(q.field_1352,q.field_1351,q.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean target(PokemonEntity e){
        if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e
            ||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null
            &&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
    }
    private boolean scope(Scope s,int t){return live(t)&&(!busy||hunter.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,hunter,t))
        &&authority.exclusiveSlowLedger(world,bank,t);}
    private boolean valid(Scope s,Shot h,int t){
        return h!=null&&h.id!=null&&!h.id.equals(new UUID(0,0))&&h.operation==cue&&h.milliB>0&&h.milliB<=1_000_000
            &&h.independentBugClassifier!=null&&h.independentBugClassifier!=cue&&h.independentBugClassifier!=h.target&&h.exactManualDirect&&h.exclusive
            &&(h.kind==Kind.NORMAL||h.kind==Kind.ELIGIBLE_ELITE||h.kind==Kind.BOSS||h.kind==Kind.IMMUNE)&&target(h.target)&&authority.accepted(s,h,cue,step,skill,t);
    }
    static int nominalMilli(int b,Skill skill,MarkKind mark){return b<=0||b>1_000_000||skill==null?0:(int)((long)b*(skill==Skill.STRING?75:mark==MarkKind.BRACED?165:145)/100);}
    static float nominal(int b,Skill skill,MarkKind mark){double exact=(double)nominalMilli(b,skill,mark)/1000;float x=(float)exact;return x>exact?Math.nextDown(x):x;}
    static boolean reviewedControl(Skill skill,Kind kind,MarkKind mark,int percent,int duration){
        if(skill==Skill.STRING){
            if(kind==Kind.NORMAL)return mark==MarkKind.THREADED&&percent==22&&duration==40;
            if(kind==Kind.ELIGIBLE_ELITE)return mark==MarkKind.THREADED&&percent==10&&duration==20;
            return (kind==Kind.BOSS||kind==Kind.IMMUNE)&&mark==MarkKind.BRACED&&percent==0&&duration==0;
        }
        if(skill==Skill.REEL){
            if(kind==Kind.NORMAL&&mark==MarkKind.THREADED)return percent==35&&duration==30;
            return (kind==Kind.NORMAL||kind==Kind.ELIGIBLE_ELITE||kind==Kind.IMMUNE||kind==Kind.BOSS)&&percent==0&&duration==0;
        }
        return false;
    }
    Result cast(Object input,int t,Step phase,Skill ability){
        if(!live(t)||busy||input==null||phase==null||ability==null||serial==Long.MAX_VALUE)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(phase==Step.FINISH&&(pending==null||pending.cue!=input||pending.due!=t||pending.skill!=ability))return no(State.NOT_READY);
        if(phase==Step.AIM&&pending!=null)return no(State.NOT_READY);
        busy=true;cue=input;step=phase;skill=ability;connection=hunter.field_13987;lastControl=Control.NONE;
        try{
            var r=policy.shoot(++serial,t,phase,ability);
            if(phase==Step.FINISH)pending=null;
            if(r.status()==State.WINDUP)pending=new Pending(cue,view,shot,skill,t+skill.cast,connection);
            if(r.status()==State.UNKNOWN||r.status()==State.OFF)revoke();
            // Existing stronger lease or killed target did not receive a new slow; never display the planned percentage as applied.
            if(r.status()==State.HIT&&r.slowPercent()>0&&lastControl!=Control.APPLIED)return new Result(State.HIT,r.mark(),r.expires(),0);
            return r;
        }catch(RuntimeException|LinkageError unknown){revoke();return no(State.UNKNOWN);}
        finally{busy=false;cue=null;step=null;skill=null;connection=null;view=null;shot=null;}
    }
    int due(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    private V contact(PokemonEntity target,V eye){var b=body(target);return NativeVanilliteIceBeam.contact(eye,v(hunter.method_5828(1)),b.min(),b.max(),skill==Skill.REEL?10:12);}
    private Ray trace(Frame f,int t){
        if(f==null||shot==null||!scope(view,t)||!valid(view,shot,t)||f.target().actor()!=shot.target)return null;
        var eye=v(hunter.method_33571());var point=contact(shot.target,eye);if(!eye.equals(f.hunter().eye())||point==null||!point.equals(f.target().impact()))return null;
        var border=world.method_8621();if(!border.method_35317(eye.x(),eye.z())||!border.method_35317(point.x(),point.z()))return null;
        for(int x=(int)Math.floor(Math.min(eye.x(),point.x()))>>4;x<=((int)Math.floor(Math.max(eye.x(),point.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(eye.z(),point.z()))>>4;z<=((int)Math.floor(Math.max(eye.z(),point.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        double n=Math.sqrt(eye.distance2(point));if(n<=1e-6)return null;
        var dir=new V((point.x()-eye.x())/n,(point.y()-eye.y())/n,(point.z()-eye.z())/n);
        var corridor=new class_238(Math.min(eye.x(),point.x())-.001,Math.min(eye.y(),point.y())-.001,Math.min(eye.z(),point.z())-.001,
            Math.max(eye.x(),point.x())+.001,Math.max(eye.y(),point.y())+.001,Math.max(eye.z(),point.z())+.001);
        for(var e:world.method_8333(hunter,corridor,x->x instanceof class_1309&&x!=shot.target&&x.method_5805())){
            var b=e.method_5829();if(NativeHoothootDreamEater.intersects(eye,dir,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),n))return null;
        }
        var hit=world.method_17742(new class_3959(new class_243(eye.x(),eye.y(),eye.z()),new class_243(point.x(),point.y(),point.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter));
        if(hit.method_17783()!=class_239.class_240.field_1333||!scope(view,t)||!shot.same(authority.shot(view,cue,step,skill,t))
            ||!eye.equals(v(hunter.method_33571()))||!point.equals(contact(shot.target,eye)))return null;
        return new Ray(rayIdentity,hunter,shot.target,view.room,t,eye,point,true,true,true);
    }
    static boolean receipt(Receipt r,Shot h,class_1282 src,float amount,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t){
        return r!=null&&h!=null&&src!=null&&field!=null&&r.independentObserver!=null&&r.independentObserver!=h.operation&&r.independentObserver!=h.independentBugClassifier
            &&r.independentObserver!=src&&r.operation==h.operation&&r.source==src&&r.target==h.target&&r.tick==t&&r.amount==amount&&r.accepted==accepted
            &&r.field==field&&r.control==control&&r.exactBugOperation&&r.noForeignProc&&!field.captureWeakeningProven();
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step phase,Skill ability){
            if(!busy||phase!=step||ability!=skill||!hunter.method_5667().equals(owner))return null;
            var s=authority.current(server,world,hunter,t);if(!scope(s,t))return null;var h=authority.shot(s,cue,step,skill,t);
            if(!valid(s,h,t)||step==Step.AIM&&!authority.cooldownReady(s,skill,t))return null;
            if(step==Step.FINISH&&(pending==null||pending.connection!=connection||!pending.scope.same(s)||!pending.shot.same(h)))return null;
            var o=eligibility.observe(world,hunter,t,s.caterpie);
            if(o.role()!=PlayerClass.HUNTER||o.decision().reason()!=Reason.BASE_ELIGIBLE||!"F037".equals(o.decision().family())||o.ownership()==null
                ||o.ownership().session()!=s.session||!scope(s,t))return null;
            var eye=v(hunter.method_33571());var point=contact(h.target,eye);if(point==null)return null;
            view=s;shot=h;return new Frame(new Hunter(o.ownership(),PlayerClass.HUNTER,true,s.caterpie,s.bond,s.profile,s.life,s.room,eye,true,null),
                new Target(h.target.method_5667(),h.target,s.room,point,h.kind,true,true));
        }
        public Ray firstNativeContact(Frame exact,int t){return trace(exact,t);}
        public Commit settleOnce(Plan p){
            if(p==null||shot==null||step!=Step.FINISH||skill!=p.skill()||!scope(view,p.exact().hunter().root().tick()))return Commit.REFUSED;
            var s=view;var h=shot;int t=p.exact().hunter().root().tick();
            if(p.exact().target().actor()!=h.target||trace(p.exact(),t)==null||!reviewedControl(skill,h.kind,p.mark(),p.slowPercent(),p.slowTicks())
                ||attacks.size()>=65536||attacks.containsKey(h.operation))return Commit.REFUSED;
            var source=skill==Skill.STRING?NativeF023SlowLeaseBank.Source.F037_STRING:NativeF023SlowLeaseBank.Source.F037_REEL;
            NativeF023SlowLeaseBank.Target control=null;
            if(p.slowPercent()>0){
                var attr=h.target.method_5996(class_5134.field_23719);if(attr==null)return Commit.REFUSED;
                control=new NativeF023SlowLeaseBank.Target(world,h.target,h.target.method_5667(),s.room,attr,true);
                if(!bank.canOffer(source,control,p.slowPercent(),p.slowTicks(),t))return Commit.REFUSED;
            }
            var src=hunter.method_48923().method_48802(hunter);
            if(src.method_5526()!=hunter||src.method_5529()!=hunter||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)
                ||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)
                ||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return Commit.REFUSED;
            float amount=nominal(h.milliB,skill,p.mark());if(amount<=0||!authority.reserveAttack(s,h,src,amount,skill,p.mark(),t))return Commit.REFUSED;
            attacks.put(h.operation,Boolean.TRUE);
            // Exact independently durable release cooldown before native write; an ambiguous released hit can never refund/retry.
            var cooldown=authority.reserveCooldown(s,h,skill,t,t+skill.cd);
            if(cooldown==null||!cooldown.valid(h.operation,hunter.method_5667(),skill,t)||!authority.retainedCooldown(cooldown,t)
                ||trace(p.exact(),t)==null||!scope(s,t)){revoke();throw new IllegalStateException("F037 cooldown or final native cast custody unavailable");}
            var before=NativeWildDamageEvidence.observe(world,h.target,t,true);
            if(before==null||!p.exact().target().impact().equals(contact(h.target,v(hunter.method_33571())))){revoke();throw new IllegalStateException("F037 final field scope changed");}
            boolean did=h.target.method_5643(src,amount);
            var after=NativeWildDamageEvidence.observe(world,h.target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            if(field==null){revoke();throw new IllegalStateException("F037 field evidence missing");}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
            if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){
                revoke();throw new IllegalStateException("ambiguous F037 direct native hit");
            }
            Control controlOutcome=Control.NONE;
            if(!miss&&control!=null){
                if(after.worldHealth()==0)controlOutcome=Control.TERMINAL;
                else{
                    var currentShot=authority.shot(s,cue,step,skill,t);
                    if(!h.same(currentShot)||!target(h.target)||h.target.method_5996(class_5134.field_23719)!=control.attribute()){
                        revoke();throw new IllegalStateException("F037 control target changed after hit");
                    }
                    var result=bank.apply(source,control,p.slowPercent(),p.slowTicks(),t);
                    if(result==NativeF023SlowLeaseBank.Result.APPLIED)controlOutcome=Control.APPLIED;
                    else if(result==NativeF023SlowLeaseBank.Result.KEPT)controlOutcome=Control.KEPT_STRONGER;
                    else{revoke();throw new IllegalStateException("F037 exact native slow ambiguous after confirmed hit");}
                }
            }
            var r=authority.settled(s,h,src,amount,did,field,controlOutcome,t);
            if(!scope(s,t)||!authority.retainedCooldown(cooldown,t)||!receipt(r,h,src,amount,did,field,controlOutcome,t)){
                revoke();throw new IllegalStateException("foreign F037 native field/control receipt");
            }
            lastControl=controlOutcome;return miss?Commit.MISS:Commit.HIT;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&hunter==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;cue=null;view=null;shot=null;}}
}
