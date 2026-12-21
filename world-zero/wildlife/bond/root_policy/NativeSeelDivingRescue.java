package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.lang.reflect.Field;
import java.util.List;
import java.util.UUID;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_1934;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.SeelDivingRescue.*;

/** OFF F020 exact ally/self native heal and one independently proven removable stock Slowness.
 * No root-breaking, equipment, displacement, passive proc or cast registration. */
final class NativeSeelDivingRescue {
    record Scope(Object casterSession,Object casterLife,Object profile,UUID seel,Object bond,Object room,Object group,
                 boolean groupKnown,boolean hasAllies,boolean water,class_3222 recipient,Object recipientSession,Object recipientLife,
                 Object consent,boolean independentlyConsenting,boolean exclusiveHealWriter,boolean exclusiveStatusWriter){
        boolean valid(){return casterSession!=null&&casterLife!=null&&profile!=null&&seel!=null&&!seel.equals(new UUID(0,0))
            &&bond!=null&&room!=null&&groupKnown&&water&&recipient!=null&&recipientSession!=null&&recipientLife!=null&&exclusiveHealWriter;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&casterSession==s.casterSession&&casterLife==s.casterLife
            &&profile==s.profile&&seel.equals(s.seel)&&bond==s.bond&&room==s.room&&group==s.group&&hasAllies==s.hasAllies
            &&recipient==s.recipient&&recipientSession==s.recipientSession&&recipientLife==s.recipientLife&&consent==s.consent
            &&independentlyConsenting==s.independentlyConsenting&&exclusiveStatusWriter==s.exclusiveStatusWriter;}
    }
    record Power(Object evaluator,int milliH){}
    record Slow(Object evaluator,boolean complete,UUID id,class_1293 instance,Kind kind,int until,
                boolean debuff,boolean removable,boolean scripted){}
    interface Authority{
        /** Independently admitted exact authenticated Water Priest + consenting same-party recipient or proven no allies. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 priest,int tick);
        boolean acceptedNativeCast(Scope s,Object cue,Step step,int tick);
        /** Independently read actual canonical H in milli-health units, not client-provided or inferred from max HP. */
        Power powerH(Scope s,int tick);
        /** Complete status observation for this narrow native stock Slowness lane; exact native instance and independently approved provenance.
         * Unknown/custom slow makes this candidate refuse rather than guessing status kind or removability. */
        Slow nativeSlow(Scope s,int tick);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;
    private final NativeRootBondEligibility ownership;private final NativeRootBondEligibility.PrivateAdmission admission;
    private final Authority authority;private final SeelDivingRescue policy;private final Field hiddenSlow;private final Object rayIdentity=new Object();
    private Object input,windup,lastStatusEvaluator;private int due=-1;private Scope view,started;private long serial;private boolean busy,retired;
    private NativeSeelDivingRescue(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility own,
                                  NativeRootBondEligibility.PrivateAdmission admitted,Authority a,RootBondPolicy roots,Path catalog,Field hiddenSlow)throws IOException{
        server=s;world=w;priest=p;ownership=own;admission=admitted;authority=a;this.hiddenSlow=hiddenSlow;
        policy=SeelDivingRescue.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeSeelDivingRescue candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,
            NativeRootBondEligibility.PrivateAdmission admitted,Authority a,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeSeelDivingRescue(null,null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IllegalArgumentException("exact private F020 scope");
        return new NativeSeelDivingRescue(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),admitted,a,RootBondPolicy.readExact(roots),catalog,hiddenSlowField());
    }
    /** Exact pinned Yarn hiddenEffect field; read only. Removing active Slowness could otherwise erase a chained foreign/root status. */
    static Field hiddenSlowField()throws IOException{
        try{
            var f=class_1293.class.getDeclaredField("field_21830");
            if(f.getType()!=class_1293.class||!java.lang.reflect.Modifier.isPrivate(f.getModifiers())||!f.trySetAccessible())
                throw new IOException("unverified native hidden status chain");
            return f;
        }catch(ReflectiveOperationException|RuntimeException denied){throw new IOException("unverified native hidden status chain");}
    }
    private boolean unstacked(class_1293 instance){
        try{return hiddenSlow!=null&&instance!=null&&hiddenSlow.get(instance)==null;}
        catch(ReflectiveOperationException|RuntimeException denied){return false;}
    }
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()
        &&p.field_13974.method_14257()==class_1934.field_9216&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private static Result no(Status s){return new Result(s,null,0,false);}
    Result cast(Object exact,int t,Step phase){
        if(!live(t)||busy||exact==null||phase==null||serial==Long.MAX_VALUE)return no(Status.OFF);
        if(phase==Step.FINISH&&(windup!=exact||due!=t||started==null))return no(Status.INVALID);
        if(phase==Step.AIM&&windup!=null){if(t<=due)return no(Status.NOT_READY);windup=null;started=null;due=-1;}
        busy=true;input=exact;
        try{
            if(phase==Step.FINISH){windup=null;due=-1;}
            var r=policy.rescue(++serial,t,phase);
            if(phase==Step.AIM&&r.status()==Status.WINDUP){windup=exact;due=t+WINDUP;started=view;}
            if(phase==Step.FINISH)started=null;
            if(r.status()==Status.UNKNOWN||r.status()==Status.OFF)revoke();
            return r;
        }catch(RuntimeException|LinkageError uncertain){revoke();return no(Status.OFF);}
        finally{input=null;view=null;lastStatusEvaluator=null;busy=false;}
    }
    private Scope scope(int t,Step phase){
        if(!live(t)||!busy)return null;
        var s=authority.current(server,world,priest,t);
        if(s==null||!s.valid()||!present(s.recipient)||!authority.acceptedNativeCast(s,input,phase,t)
            ||phase==Step.FINISH&&(started==null||!started.same(s)))return null;
        boolean self=s.recipient==priest;
        if(self?(s.hasAllies||s.casterSession!=s.recipientSession||s.casterLife!=s.recipientLife)
            :(!s.hasAllies||s.group==null||s.consent==null||!s.independentlyConsenting))return null;
        if(admission.current(server,world,s.recipient,t)!=s.recipientSession)return null;
        return s;
    }
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static class_243 n(V p){return new class_243(p.x(),p.y(),p.z());}
    private boolean sameCurrent(Scope s,int t){
        return s!=null&&s.valid()&&live(t)&&present(s.recipient)&&admission.current(server,world,s.recipient,t)==s.recipientSession
            &&admission.current(server,world,priest,t)==s.casterSession&&s.same(authority.current(server,world,priest,t));
    }
    static float healFloat(int milli,float hp,float max){
        if(milli<=0||!Float.isFinite(hp)||!Float.isFinite(max)||hp<=0||hp>=max)return 0;
        double exact=Math.min((double)milli/1000,(double)max-hp);float out=(float)exact;
        if(out>exact)out=Math.nextDown(out);
        return out>0?out:0;
    }
    static boolean exactHeal(float before,float after,float max,float grant){
        if(!NativeHoothootDreamEater.healingObserved(before,after,max,grant))return false;
        float expected=Math.min(max,before+grant);
        return Math.abs((double)after-expected)<=Math.ulp(expected);
    }
    private Health health(Frame f,Scope s,int t){
        if(f==null||!sameCurrent(s,t)||f.target().actor()!=s.recipient||f.target().session()!=s.recipientSession||f.target().life()!=s.recipientLife)return null;
        var power=authority.powerH(s,t);
        int hp=NativeHoothootDreamEater.milliCeil(s.recipient.method_6032()),max=NativeHoothootDreamEater.milliFloor(s.recipient.method_6063());
        if(power==null||power.evaluator==null||power.milliH<=0||power.milliH>1_000_000||hp<=0||max<hp||!sameCurrent(s,t))return null;
        return new Health(power.evaluator,priest,s.recipient,s.recipientLife,t,hp,max,power.milliH);
    }
    private Effects effects(Frame f,Scope s,int t){
        if(f==null||!sameCurrent(s,t)||f.target().actor()!=s.recipient||f.target().life()!=s.recipientLife)return null;
        var prior=s.recipient.method_6112(class_1294.field_5909);var read=authority.nativeSlow(s,t);
        if(read==null||!read.complete||read.evaluator==null||read.instance!=prior||!sameCurrent(s,t)
            ||prior!=s.recipient.method_6112(class_1294.field_5909))return null;
        if(prior==null)return new Effects(read.evaluator,s.recipient,s.recipientLife,t,true,List.of());
        int duration=prior.method_5584();
        if(read.id==null||read.id.equals(new UUID(0,0))||read.kind==null||duration<=0||duration>Integer.MAX_VALUE-t||read.until!=t+duration
            ||prior.method_5579()!=class_1294.field_5909||read.removable&&read.kind==Kind.SLOW&&!read.scripted&&(!s.exclusiveStatusWriter||!unstacked(prior)))return null;
        return new Effects(read.evaluator,s.recipient,s.recipientLife,t,true,List.of(new Effect(read.id,prior,s.recipient,s.recipientLife,read.kind,read.until,
            read.debuff,read.removable,read.scripted)));
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            if(!priest.method_5667().equals(owner))return null;
            var s=scope(t,step);if(s==null)return null;
            var r=ownership.observe(world,priest,t,s.seel);
            if(r.role()!=PlayerClass.PRIEST||r.decision().reason()!=Reason.BASE_ELIGIBLE||!"F020".equals(r.decision().family())
                ||r.ownership()==null||r.ownership().session()!=s.casterSession||!sameCurrent(s,t))return null;
            view=s;return new Frame(new Priest(r.ownership(),PlayerClass.PRIEST,true,s.seel,s.bond,s.casterLife,s.profile,s.group,s.room,v(priest.method_33571()),
                true,s.hasAllies,true),new Recipient(s.recipient.method_5667(),s.recipient,s.recipientSession,s.recipientLife,s.group,s.room,s.consent,
                v(s.recipient.method_33571()),true,true,s.independentlyConsenting));
        }
        public Ray ray(Frame f,int t){
            var s=view;if(f==null||!sameCurrent(s,t))return null;
            var a=f.priest().eye();var b=f.target().contact();
            if(a.distance2(b)>64||!a.equals(v(priest.method_33571()))||!b.equals(v(s.recipient.method_33571())))return null;
            var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return null;
            for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)
                for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)
                    if(world.method_14178().method_21730(x,z)==null)return null;
            boolean clear=priest==s.recipient||world.method_17742(new class_3959(n(a),n(b),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333;
            if(!sameCurrent(s,t)||!a.equals(v(priest.method_33571()))||!b.equals(v(s.recipient.method_33571())))return null;
            return new Ray(rayIdentity,world,s.room,priest,s.recipient,t,a,b,true,clear);
        }
        public Health nativeHealth(Frame f,int t){return health(f,view,t);}
        public Effects nativeEffects(Frame f,int t){var result=effects(f,view,t);lastStatusEvaluator=result==null?null:result.evaluator();return result;}
        public Commit rescueOnce(Plan plan){
            var s=view;int t=plan.before().tick();
            if(!sameCurrent(s,t)||!authority.acceptedNativeCast(s,input,Step.FINISH,t)||plan.scope().target().actor()!=s.recipient)return Commit.REFUSED;
            var sight=ray(plan.scope(),t);var h=health(plan.scope(),s,t);var e=effects(plan.scope(),s,t);
            if(sight==null||!sight.clear()||h==null||!h.equals(plan.before())||h.evaluator()!=plan.before().evaluator()||e==null||e.evaluator()!=lastStatusEvaluator||e.evaluator()==h.evaluator()||e.evaluator()==rayIdentity)return Commit.REFUSED;
            var slow=plan.remove();var effect=s.recipient.method_6112(class_1294.field_5909);
            if(slow!=null&&(e.statuses().size()!=1||!slow.equals(e.statuses().getFirst())||slow.nativeInstance()!=effect||!s.exclusiveStatusWriter
                ||slow.kind()!=Kind.SLOW||!slow.debuff()||!slow.removable()||slow.scripted()))return Commit.REFUSED;
            if(slow==null&&e.statuses().stream().anyMatch(x->x.kind()==Kind.SLOW&&x.debuff()&&x.removable()&&!x.scripted()))return Commit.REFUSED;
            float hp=s.recipient.method_6032(),max=s.recipient.method_6063(),grant=healFloat(plan.heal(),hp,max);
            if(NativeHoothootDreamEater.milliCeil(hp)!=h.hp()||NativeHoothootDreamEater.milliFloor(max)!=h.max()
                ||plan.heal()>0&&grant<=0||!sameCurrent(s,t)||effect!=s.recipient.method_6112(class_1294.field_5909))return Commit.REFUSED;
            boolean wrote=false;
            if(grant>0){
                s.recipient.method_6025(grant);wrote=true;
                if(!sameCurrent(s,t)||s.recipient.method_6063()!=max||!exactHeal(hp,s.recipient.method_6032(),max,grant)){
                    revoke();throw new IllegalStateException("ambiguous Diving Rescue heal");
                }
            }
            if(slow!=null){
                // Exact instance is rechecked after a possible synchronous heal callback. Never remove all effects.
                var afterHeal=effects(plan.scope(),s,t);
                if(afterHeal==null||afterHeal.evaluator()!=lastStatusEvaluator||afterHeal.statuses().size()!=1||!slow.equals(afterHeal.statuses().getFirst())
                    ||effect!=s.recipient.method_6112(class_1294.field_5909)){
                    if(wrote){revoke();throw new IllegalStateException("heal settled but cleanse witness changed");}
                    return Commit.REFUSED;
                }
                float settledHp=s.recipient.method_6032();
                boolean removed=s.recipient.method_6016(class_1294.field_5909);
                if(!removed||!sameCurrent(s,t)||s.recipient.method_6112(class_1294.field_5909)!=null
                    ||s.recipient.method_6032()!=settledHp||s.recipient.method_6063()!=max){
                    revoke();throw new IllegalStateException("ambiguous Diving Rescue cleanse");
                }
                wrote=true;
            }
            return wrote?Commit.APPLIED:Commit.REFUSED;
        }
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;input=null;windup=null;view=null;started=null;due=-1;policy.revoke();}}
}
