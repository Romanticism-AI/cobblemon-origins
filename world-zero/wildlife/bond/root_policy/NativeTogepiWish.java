package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.class_1934;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.TogepiWish.*;

/** OFF F029 delayed exact recipient native healing. No revive, retarget, free reset, Favor, or registration. */
final class NativeTogepiWish {
    record Scope(Object casterSession,Object casterLife,Object profile,Object bond,UUID togepi,Object room,Object party,Object partyRevision,boolean knownParty,
                 boolean fairy,class_3222 recipient,Object recipientSession,Object recipientLife,Object recipientParty,Object recipientPartyRevision,Object consent,
                 boolean independentlyConsenting,boolean exclusiveHeal,boolean noFavorRouting){
        boolean valid(){return casterSession!=null&&casterLife!=null&&profile!=null&&bond!=null&&togepi!=null&&!togepi.equals(new UUID(0,0))
            &&room!=null&&partyRevision!=null&&recipientPartyRevision!=null&&knownParty&&fairy&&recipient!=null&&recipientSession!=null&&recipientLife!=null&&exclusiveHeal&&noFavorRouting;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&casterSession==s.casterSession&&casterLife==s.casterLife&&profile==s.profile
            &&bond==s.bond&&togepi.equals(s.togepi)&&room==s.room&&party==s.party&&partyRevision==s.partyRevision&&recipient==s.recipient&&recipientSession==s.recipientSession
            &&recipientLife==s.recipientLife&&recipientParty==s.recipientParty&&recipientPartyRevision==s.recipientPartyRevision&&consent==s.consent&&independentlyConsenting==s.independentlyConsenting;}
    }
    record Power(Object evaluator,int milliH){}
    record Cooldown(Object independentLedger,Object cue,UUID owner,UUID togepi,int accepted,int until){
        boolean valid(Object expected,UUID account,UUID pokemon,int tick){
            return independentLedger!=null&&independentLedger!=expected&&cue==expected&&owner!=null&&owner.equals(account)
                &&togepi!=null&&togepi.equals(pokemon)&&accepted==tick&&until==tick+COOLDOWN;
        }
    }
    record Receipt(Object evaluator,Object cue,Scope scope,class_3222 recipient,int tick,float before,float after,float max,float grant,
                   boolean exactNativeHeal,boolean noFavor){}
    interface Authority {
        /** Independently admitted Fairy Priest, same real MMO party and consenting authenticated recipient, exact no-Favor route. */
        Scope current(MinecraftServer s,class_3218 w,class_3222 priest,int tick);
        /** AIM/FINISH are accepted input; RESOLVE is independent server-delay callback with same original immutable cue and due tick. */
        boolean accepted(Scope s,Object cue,Step phase,int tick);
        Power powerH(Scope scope,int tick);
        /** Independently stable owner/root cooldown ledger, surviving controller retirement/rebind. Never infer READY from a new controller. */
        boolean cooldownReady(Scope scope,int tick);
        Cooldown reserveCooldown(Scope scope,Object cue,int acceptedTick,int until);
        boolean retainedCooldown(Cooldown exact,int tick);
        /** Independent exact native writer/readback route. Favor never receives any grant from this heal. */
        Receipt settled(Scope scope,Object cue,int tick,float before,float after,float max,float grant);
    }
    private record Pending(Object cue,Scope scope,int due,Cooldown cooldown,Object casterConnection,Object recipientConnection){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;
    private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;
    private final Authority authority;private final TogepiWish policy;private final Object rayIdentity=new Object();
    private Pending windup,delivery;private Object cue,phaseCasterConnection,phaseRecipientConnection;private Scope view;private Step phase;private long serial;private boolean busy,retired;
    private NativeTogepiWish(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,NativeRootBondEligibility e,
        Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;priest=p;admission=admitted;eligibility=e;authority=a;
        policy=TogepiWish.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeTogepiWish candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeTogepiWish(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing exact private F029 native scope");
        return new NativeTogepiWish(s,w,p,admitted,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()
        &&p.field_13974.method_14257()==class_1934.field_9216&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private static V v(class_243 q){return new V(q.field_1352,q.field_1351,q.field_1350);}
    private static Result no(State s){return new Result(s,-1,0);}
    Result cast(Object input,int t,Step step){
        if(!live(t)||busy||input==null||step==null||serial==Long.MAX_VALUE)return no(State.OFF);
        if(windup!=null&&t>windup.due)windup=null;
        if(delivery!=null&&t>delivery.due)delivery=null; // no late replay; policy preserves cooldown
        var expected=step==Step.FINISH?windup:delivery;
        if(step!=Step.AIM&&(expected==null||input!=expected.cue||t!=expected.due))return no(State.NOT_READY);
        if(step==Step.AIM&&(windup!=null||delivery!=null))return no(State.NOT_READY);
        busy=true;cue=input;phase=step;phaseCasterConnection=priest.field_13987;phaseRecipientConnection=null;
        try{
            var r=policy.wish(++serial,t,step);
            if(step==Step.FINISH)windup=null;
            if(step==Step.RESOLVE)delivery=null;
            if(r.state()==State.WINDUP)windup=new Pending(cue,view,r.due(),null,phaseCasterConnection,phaseRecipientConnection);
            if(r.state()==State.PENDING){
                var s=view;var cooldown=authority.reserveCooldown(s,cue,t,t+COOLDOWN);
                if(cooldown==null||!cooldown.valid(cue,priest.method_5667(),s.togepi,t)||!authority.retainedCooldown(cooldown,t)||!current(s,t)){
                    revoke();return no(State.UNKNOWN);
                }
                delivery=new Pending(cue,s,r.due(),cooldown,phaseCasterConnection,phaseRecipientConnection);
            }
            if(r.state()==State.UNKNOWN||r.state()==State.OFF)revoke();
            return r;
        }catch(RuntimeException|LinkageError uncertain){revoke();return no(State.UNKNOWN);}
        finally{busy=false;cue=null;view=null;phase=null;phaseCasterConnection=null;phaseRecipientConnection=null;}
    }
    private boolean current(Scope s,int t){
        if(!live(t)||!busy||s==null||!s.valid()||!present(s.recipient)||!s.same(authority.current(server,world,priest,t))
            ||admission.current(server,world,priest,t)!=s.casterSession||admission.current(server,world,s.recipient,t)!=s.recipientSession
            ||!authority.accepted(s,cue,phase,t))return false;
        if(priest.field_13987!=phaseCasterConnection)return false;
        if(phaseRecipientConnection==null)phaseRecipientConnection=s.recipient.field_13987;
        if(phaseRecipientConnection!=s.recipient.field_13987)return false;
        var expected=phase==Step.FINISH?windup:phase==Step.RESOLVE?delivery:null;
        if(expected!=null&&(!expected.scope.same(s)||expected.casterConnection!=phaseCasterConnection||expected.recipientConnection!=phaseRecipientConnection))return false;
        if(phase==Step.AIM&&!authority.cooldownReady(s,t)||phase==Step.RESOLVE&&(delivery==null||delivery.cooldown==null
            ||!authority.retainedCooldown(delivery.cooldown,t)))return false;
        return s.recipient==priest?s.casterSession==s.recipientSession&&s.casterLife==s.recipientLife&&s.party==s.recipientParty&&s.partyRevision==s.recipientPartyRevision
            :s.party!=null&&s.party==s.recipientParty&&s.partyRevision==s.recipientPartyRevision&&s.consent!=null&&s.independentlyConsenting;
    }
    private Ray ray(Frame f,Scope s,int t){
        if(f==null||!current(s,t)||f.exactRecipient().actor()!=s.recipient)return null;
        var a=f.priest().eye();var b=f.exactRecipient().contact();
        if(!a.equals(v(priest.method_33571()))||!b.equals(v(s.recipient.method_33571()))||a.distance2(b)>(phase==Step.RESOLVE?144:100))return null;
        var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return null;
        for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        boolean clear=priest==s.recipient||world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333;
        return clear&&current(s,t)&&a.equals(v(priest.method_33571()))&&b.equals(v(s.recipient.method_33571()))?
            new Ray(rayIdentity,world,s.room,priest,s.recipient,a,b,t,true,true):null;
    }
    private Health health(Frame f,Scope s,int t){
        if(f==null||phase!=Step.RESOLVE||!current(s,t)||f.exactRecipient().actor()!=s.recipient)return null;
        var power=authority.powerH(s,t);
        int hp=NativeHoothootDreamEater.milliCeil(s.recipient.method_6032()),max=NativeHoothootDreamEater.milliFloor(s.recipient.method_6063());
        if(power==null||power.evaluator==null||power.evaluator==rayIdentity||power.milliH<=0||power.milliH>1_000_000||hp<=0||max<hp||!current(s,t))return null;
        return new Health(power.evaluator,priest,s.recipient,s.recipientLife,t,hp,max,power.milliH);
    }
    static int amount(int milliH,boolean self,int missing){
        return milliH<=0||milliH>1_000_000||missing<=0?0:(int)Math.min((long)milliH*(self?60:85)/100,missing);
    }
    static boolean receipt(Receipt r,Object cue,Scope s,int t,float before,float after,float max,float grant,Object power,Object ray){
        return r!=null&&s!=null&&r.evaluator!=null&&r.evaluator!=power&&r.evaluator!=ray&&r.evaluator!=cue
            &&r.cue==cue&&r.scope!=null&&s.same(r.scope)&&r.recipient==s.recipient&&r.tick==t&&r.before==before&&r.after==after&&r.max==max
            &&r.grant==grant&&r.exactNativeHeal&&r.noFavor;
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            if(step!=phase||!priest.method_5667().equals(owner))return null;
            var s=authority.current(server,world,priest,t);
            if(!NativeTogepiWish.this.current(s,t))return null;
            var r=eligibility.observe(world,priest,t,s.togepi);
            if(r.role()!=PlayerClass.PRIEST||r.decision().reason()!=Reason.BASE_ELIGIBLE||!"F029".equals(r.decision().family())
                ||r.ownership()==null||r.ownership().session()!=s.casterSession||!NativeTogepiWish.this.current(s,t))return null;
            view=s;return new Frame(new Priest(r.ownership(),PlayerClass.PRIEST,true,s.togepi,s.bond,s.casterLife,s.profile,s.party,s.room,
                v(priest.method_33571()),true,true),new Recipient(s.recipient.method_5667(),s.recipient,s.recipientSession,s.recipientLife,
                s.recipientParty,s.room,s.consent,v(s.recipient.method_33571()),true,true,s.independentlyConsenting));
        }
        public Ray observeRay(Frame f,int t){return ray(f,view,t);}
        public Health observeEffectiveHealthAndPower(Frame f,int t){return health(f,view,t);}
        public Commit settleWishOnce(Plan p){
            if(p==null||phase!=Step.RESOLVE||p.allowFavor()||delivery==null||p.exact().exactRecipient().actor()!=view.recipient)return Commit.REFUSED;
            var s=view;int t=p.snapshot().tick();
            var ray=observeRay(p.exact(),t);var h=health(p.exact(),s,t);
            if(ray==null||h==null||!h.equals(p.snapshot())||h.truth()!=p.snapshot().truth()||p.hp()!=amount(h.powerH(),s.recipient==priest,h.max()-h.hp()))return Commit.REFUSED;
            float hp=s.recipient.method_6032(),max=s.recipient.method_6063(),grant=NativeSeelDivingRescue.healFloat(p.hp(),hp,max);
            if(grant<=0||NativeHoothootDreamEater.milliCeil(hp)!=h.hp()||NativeHoothootDreamEater.milliFloor(max)!=h.max()
                ||!NativeTogepiWish.this.current(s,t)||hp!=s.recipient.method_6032()||max!=s.recipient.method_6063())return Commit.REFUSED;
            s.recipient.method_6025(grant); // exactly one native heal; no status, Favor, revive or second recipient
            float after=s.recipient.method_6032();
            var r=authority.settled(s,cue,t,hp,after,max,grant);
            if(!NativeTogepiWish.this.current(s,t)||s.recipient.method_6063()!=max||s.recipient.method_6032()!=after
                ||!NativeSeelDivingRescue.exactHeal(hp,after,max,grant)||!receipt(r,cue,s,t,hp,after,max,grant,h.truth(),rayIdentity)){
                revoke();throw new IllegalStateException("ambiguous Wish native heal/no-Favor receipt");
            }
            return Commit.APPLIED;
        }
    }
    int pendingDeliveryTick(Object exactCue){
        return server!=null&&!retired&&server.method_18854()&&delivery!=null&&delivery.cue==exactCue
            &&server.method_3780()<=delivery.due?delivery.due:-1;
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();windup=null;delivery=null;cue=null;view=null;}}
}
