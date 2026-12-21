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
import static origins.partybond.root.BudewDewbudMend.*;

/** OFF direct native Dewbud Mend, never a Dewpatch activation, poison cleanse, Natural Cure/Favor or revival. */
final class NativeBudewDewbudMend {
    record Scope(Object casterSession,Object casterLife,Object profile,Object bond,UUID budew,Affinity affinity,Object room,Object party,Object partyRevision,
                 boolean partyKnown,class_3222 recipient,Object recipientSession,Object recipientLife,Object recipientParty,Object recipientRevision,
                 Object consent,boolean consenting,boolean exclusiveHeal,boolean noExtraProc){
        boolean valid(){return casterSession!=null&&casterLife!=null&&profile!=null&&bond!=null&&budew!=null&&!budew.equals(new UUID(0,0))
            &&(affinity==Affinity.GRASS||affinity==Affinity.POISON)&&room!=null&&partyRevision!=null&&partyKnown&&recipient!=null
            &&recipientSession!=null&&recipientLife!=null&&recipientRevision!=null&&exclusiveHeal&&noExtraProc;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&casterSession==s.casterSession&&casterLife==s.casterLife&&profile==s.profile&&bond==s.bond
            &&budew.equals(s.budew)&&affinity==s.affinity&&room==s.room&&party==s.party&&partyRevision==s.partyRevision&&recipient==s.recipient
            &&recipientSession==s.recipientSession&&recipientLife==s.recipientLife&&recipientParty==s.recipientParty&&recipientRevision==s.recipientRevision
            &&consent==s.consent&&consenting==s.consenting;}
    }
    record Power(Object independentEvaluator,int milliH){}
    record Receipt(Object independentObserver,Object cue,Scope scope,class_3222 recipient,int tick,float before,float after,float max,float grant,
                   boolean exactHeal,boolean noNaturalCureOrOtherProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 caster,int tick);
        boolean accepted(Scope s,Object cue,Step step,int tick);
        Power powerH(Scope scope,int tick);
        Receipt settled(Scope scope,Object cue,int tick,float before,float after,float max,float grant);
    }
    private record Pending(Object cue,Scope scope,int due,Object casterConnection,Object recipientConnection){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;
    private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final BudewDewbudMend policy;private final Object rayIdentity=new Object();
    private Object cue,casterConnection,recipientConnection;private Scope view;private Step phase;private Pending pending;private long serial;private boolean busy,retired;
    private NativeBudewDewbudMend(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,NativeRootBondEligibility e,
        Authority a,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;priest=p;admission=admitted;eligibility=e;authority=a;
        policy=BudewDewbudMend.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new HostImpl(),catalog);
    }
    static NativeBudewDewbudMend candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,
        Authority a,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeBudewDewbudMend(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing exact private F035 Mend scope");
        return new NativeBudewDewbudMend(s,w,p,admitted,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,RootBondPolicy.readExact(roots),catalog);
    }
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()
        &&p.field_13974.method_14257()==class_1934.field_9216&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private static Result no(State s){return new Result(s,0);}
    private static V v(class_243 q){return new V(q.field_1352,q.field_1351,q.field_1350);}
    Result cast(Object input,int t,Step step){
        if(!live(t)||busy||input==null||step==null||serial==Long.MAX_VALUE)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.FINISH&&(pending==null||pending.cue!=input||pending.due!=t))return no(State.NOT_READY);
        if(step==Step.AIM&&pending!=null)return no(State.NOT_READY);
        busy=true;cue=input;phase=step;casterConnection=priest.field_13987;recipientConnection=null;
        try{
            var r=policy.cast(++serial,t,step);
            if(step==Step.FINISH)pending=null;
            if(r.state()==State.WINDUP)pending=new Pending(cue,view,t+CAST,casterConnection,recipientConnection);
            if(r.state()==State.UNKNOWN||r.state()==State.OFF)revoke();return r;
        }catch(RuntimeException|LinkageError unknown){revoke();return no(State.UNKNOWN);}
        finally{busy=false;cue=null;view=null;phase=null;casterConnection=null;recipientConnection=null;}
    }
    private boolean current(Scope s,int t){
        if(!busy||!live(t)||s==null||!s.valid()||!present(s.recipient)||priest.field_13987!=casterConnection
            ||!s.same(authority.current(server,world,priest,t))||!authority.accepted(s,cue,phase,t)
            ||admission.current(server,world,priest,t)!=s.casterSession||admission.current(server,world,s.recipient,t)!=s.recipientSession)return false;
        if(recipientConnection==null)recipientConnection=s.recipient.field_13987;
        if(recipientConnection!=s.recipient.field_13987||priest.field_13987!=casterConnection)return false;
        if(phase==Step.FINISH&&(pending==null||!pending.scope.same(s)||pending.casterConnection!=casterConnection||pending.recipientConnection!=recipientConnection))return false;
        return s.recipient==priest?s.casterSession==s.recipientSession&&s.casterLife==s.recipientLife&&s.party==s.recipientParty&&s.partyRevision==s.recipientRevision
            :s.party!=null&&s.party==s.recipientParty&&s.partyRevision==s.recipientRevision&&s.consent!=null&&s.consenting;
    }
    private Ray sight(Frame f,Scope s,int t){
        if(f==null||!current(s,t)||f.target().actor()!=s.recipient)return null;
        var a=f.priest().eye();var b=f.target().contact();
        if(!a.equals(v(priest.method_33571()))||!b.equals(v(s.recipient.method_33571()))||a.distance2(b)>100)return null;
        var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return null;
        for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return null;
        boolean clear=priest==s.recipient||world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
            class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333;
        return clear&&current(s,t)&&a.equals(v(priest.method_33571()))&&b.equals(v(s.recipient.method_33571()))?
            new Ray(rayIdentity,world,s.room,priest,s.recipient,a,b,t,true,true):null;
    }
    private Health actualHealth(Frame f,Scope s,int t){
        if(f==null||!current(s,t)||f.target().actor()!=s.recipient||phase!=Step.FINISH)return null;
        var p=authority.powerH(s,t);
        int hp=NativeHoothootDreamEater.milliCeil(s.recipient.method_6032()),max=NativeHoothootDreamEater.milliFloor(s.recipient.method_6063());
        return p!=null&&p.independentEvaluator!=null&&p.independentEvaluator!=rayIdentity&&p.milliH>0&&p.milliH<=1_000_000&&hp>0&&max>=hp&&current(s,t)?
            new Health(p.independentEvaluator,s.recipient,s.recipientLife,t,hp,max,p.milliH):null;
    }
    static boolean receipt(Receipt r,Object cue,Scope s,int t,float before,float after,float max,float grant,Object power,Object ray){
        return r!=null&&s!=null&&r.independentObserver!=null&&r.independentObserver!=cue&&r.independentObserver!=power&&r.independentObserver!=ray
            &&r.cue==cue&&r.scope!=null&&s.same(r.scope)&&r.recipient==s.recipient&&r.tick==t&&r.before==before&&r.after==after&&r.max==max&&r.grant==grant
            &&r.exactHeal&&r.noNaturalCureOrOtherProc;
    }
    private final class HostImpl implements Host{
        public Frame current(UUID owner,int t,Step step){
            if(phase!=step||!priest.method_5667().equals(owner))return null;
            var s=authority.current(server,world,priest,t);if(!NativeBudewDewbudMend.this.current(s,t))return null;
            var r=eligibility.observe(world,priest,t,s.budew);
            if(r.role()!=PlayerClass.PRIEST||r.decision().reason()!=Reason.BASE_ELIGIBLE||!"F035".equals(r.decision().family())
                ||r.ownership()==null||r.ownership().session()!=s.casterSession||!NativeBudewDewbudMend.this.current(s,t))return null;
            view=s;return new Frame(new Priest(r.ownership(),PlayerClass.PRIEST,s.affinity,s.budew,s.bond,s.casterLife,s.profile,s.party,s.partyRevision,s.room,
                v(priest.method_33571()),true),new Recipient(s.recipient.method_5667(),s.recipient,s.recipientSession,s.recipientLife,s.recipientParty,s.recipientRevision,
                s.room,s.consent,v(s.recipient.method_33571()),true,true,s.consenting));
        }
        public Ray ray(Frame exact,int t){return sight(exact,view,t);}
        public Health health(Frame exact,int t){return actualHealth(exact,view,t);}
        public Commit healOnce(Plan p){
            if(p==null||view==null||phase!=Step.FINISH||p.exact().target().actor()!=view.recipient)return Commit.REFUSED;
            var s=view;int t=p.snapshot().tick();var ray=ray(p.exact(),t);var h=health(p.exact(),t);
            if(ray==null||h==null||!h.equals(p.snapshot())||h.evaluator()!=p.snapshot().evaluator()||p.heal()!=amount(h.hPower(),s.recipient==priest,h.max()-h.hp()))
                return Commit.REFUSED;
            float hp=s.recipient.method_6032(),max=s.recipient.method_6063(),grant=NativeSeelDivingRescue.healFloat(p.heal(),hp,max);
            if(grant<=0||NativeHoothootDreamEater.milliCeil(hp)!=h.hp()||NativeHoothootDreamEater.milliFloor(max)!=h.max()
                ||!NativeBudewDewbudMend.this.current(s,t)||hp!=s.recipient.method_6032()||max!=s.recipient.method_6063())return Commit.REFUSED;
            s.recipient.method_6025(grant);
            float after=s.recipient.method_6032();var r=authority.settled(s,cue,t,hp,after,max,grant);
            if(!NativeBudewDewbudMend.this.current(s,t)||s.recipient.method_6032()!=after||s.recipient.method_6063()!=max
                ||!NativeSeelDivingRescue.exactHeal(hp,after,max,grant)||!receipt(r,cue,s,t,hp,after,max,grant,h.evaluator(),rayIdentity)){
                revoke();throw new IllegalStateException("ambiguous native Dewbud Mend/no proc receipt");
            }
            return Commit.APPLIED;
        }
    }
    int due(Object exact){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==exact?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;policy.revoke();pending=null;cue=null;view=null;}}
}
