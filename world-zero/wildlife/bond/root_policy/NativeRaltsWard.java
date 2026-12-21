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
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.RaltsEmpathicWard.*;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF native F018 cast-to-custom-ward bridge. No stock absorption setter, login, scheduled hook or active mount. */
final class NativeRaltsWard {
    record Scope(Object casterSession,Object life,Object profile,Object currentRalts,UUID pokemon,Affinity affinity,Object exactRoom,
                 Object collider,Object party,boolean fullyKnowParty, boolean nativeCasterAdmitted,
                 class_3222 recipient,Object recipientSession,Object recipientLife,Object consentRevision,boolean independentlyConsentingPartyPeer){}
    record Power(Object exactPrivateEvaluator,int units){}
    interface Authority{
        /** Native party membership, consent and both authenticated current sessions; caller cannot mint scope. */
        Scope exact(MinecraftServer s,class_3218 w,class_3222 priest,int tick);
        boolean acceptedNativeCast(Scope scope,Object accepted,Step phase,int tick);
        /** Independently read canonical H in RaltsWardBank.SCALE health subunits, never inferred from max HP or client. */
        Power exactH(Scope scope,int tick);
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 priest;
    private final Authority authority;
    private final NativeRootBondEligibility ownership;
    private final RaltsWardBank bank;
    private final RaltsEmpathicWard policy;
    private Object cast,lastAim;
    private Scope view;
    private int due=-1;
    private long seq;
    private boolean working,stopped;
    private NativeRaltsWard(MinecraftServer s,class_3218 w,class_3222 priest, Authority a,NativeRootBondEligibility ownership,
                            RaltsWardBank bank,RootBondPolicy roots,Path catalog)throws IOException{
        server=s;world=w;this.priest=priest;authority=a;this.ownership=ownership;this.bank=bank;
        policy=RaltsEmpathicWard.candidateOnly(s!=null,roots,s,priest==null?null:priest.method_5667(),s==null?null:new Native(),catalog);
    }
    static NativeRaltsWard candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 priest,Authority a,
            RaltsWardBank bank,NativeRootBondEligibility.PrivateAdmission admission,Path roots,Path catalog)throws IOException{
        if(!enabled)return new NativeRaltsWard(null,null,null,null,null,null,null,null);
        if(s==null||w==null||priest==null||a==null||bank==null||admission==null||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||priest.method_37908()!=w)throw new IllegalArgumentException("missing exact private F018 scope");
        return new NativeRaltsWard(s,w,priest,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),bank,
                                   RootBondPolicy.readExact(roots),catalog);
    }
    private boolean available(int t){
        return server!=null&&!stopped&&server.method_18854()&&server.method_3780()==t&&present(priest);
    }
    private boolean present(class_3222 p){
        return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p
            &&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;
    }
    private static Result off(){return new Result(State.OFF,null,-1,0);}
    Result update(Object accepted,int tick,Step step){
        if(!available(tick)||step==null||seq==Long.MAX_VALUE||working||step!=Step.CHECK_LINK&&accepted==null)return off();
        if(step==Step.WARD_FINISH&&(accepted!=lastAim||tick!=due))return new Result(State.INVALID,null,-1,0);
        working=true;
        try{
            cast=accepted;
            if(step==Step.WARD_FINISH){lastAim=null;due=-1;}
            var outcome=policy.update(++seq,tick,step);
            if(step==Step.WARD_AIM&&outcome.state()==State.WINDUP){lastAim=accepted;due=outcome.until();}
            return outcome;
        }catch(RuntimeException|LinkageError denied){revoke();return off();}
        finally{cast=null;view=null;working=false;}
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!stopped&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){stopped=true;policy.revoke();lastAim=null;due=-1;}}
    private static boolean same(Scope a,Scope b){
        return a!=null&&b!=null&&a.equals(b)&&a.casterSession!=null&&a.casterSession==b.casterSession&&a.life!=null&&a.life==b.life
            &&a.profile!=null&&a.profile==b.profile&&a.currentRalts!=null&&a.currentRalts==b.currentRalts
            &&(a.affinity==Affinity.PSYCHIC||a.affinity==Affinity.FAIRY)&&a.exactRoom!=null&&a.exactRoom==b.exactRoom
            &&a.collider!=null&&a.collider==b.collider&&a.party==b.party&&a.fullyKnowParty&&a.nativeCasterAdmitted
            &&a.recipient!=null&&a.recipient==b.recipient&&a.recipientSession!=null&&a.recipientSession==b.recipientSession
            &&a.recipientLife!=null&&a.recipientLife==b.recipientLife&&a.consentRevision==b.consentRevision;
    }
    private static V v(class_243 n){return new V(n.field_1352,n.field_1351,n.field_1350);}
    private static class_243 n(V p){return new class_243(p.x(),p.y(),p.z());}
    private RaltsWardBank.Target seat(Scope s){
        return new RaltsWardBank.Target(s.recipient.method_5667(),world,s.recipient,s.recipientSession,s.recipientLife,s.exactRoom,s.party,s.consentRevision);
    }
    private WardRead read(Frame f,Scope s,int tick){
        if(f==null||!same(s,s)||!available(tick)||!present(s.recipient)||f.target().actor()!=s.recipient
            ||f.target().session()!=s.recipientSession||f.target().life()!=s.recipientLife||f.caster().profile()!=s.profile)return null;
        var h=authority.exactH(s,tick);
        int max=RaltsWardBank.units(s.recipient.method_6063());
        if(h==null||h.exactPrivateEvaluator==null||h.units<=0||max<=0||!same(s,authority.exact(server,world,priest,tick)))return null;
        var active=bank.exact(seat(s),tick);
        return new WardRead(h.exactPrivateEvaluator,priest,s.recipient,s.recipientLife,tick,h.units,max,active==null?null:active.ward(),active==null?0:active.remaining());
    }
    private final class Native implements Host{
        @Override public Frame current(UUID owner,int tick,Step step){
            if(!working||!available(tick)||!priest.method_5667().equals(owner))return null;
            var s=authority.exact(server,world,priest,tick);
            if(!same(s,s)||!present(s.recipient)||step!=Step.CHECK_LINK&&!authority.acceptedNativeCast(s,cast,step,tick))return null;
            boolean solo=s.recipient==priest;
            if(solo?(s.party!=null||s.consentRevision!=null||s.casterSession!=s.recipientSession||s.life!=s.recipientLife):
                (s.party==null||s.consentRevision==null||!s.independentlyConsentingPartyPeer))return null;
            var own=ownership.observe(world,priest,tick,s.pokemon);
            if(own.role()!=PlayerClass.PRIEST||own.ownership()==null||own.ownership().session()!=s.casterSession
                ||own.decision().reason()!=Reason.BASE_ELIGIBLE||!"F018".equals(own.decision().family())||!available(tick))return null;
            view=s;
            return new Frame(new Priest(own.ownership(),own.role(),s.affinity,s.pokemon,s.currentRalts,s.life,s.profile,s.exactRoom,
                true,s.party,v(priest.method_33571()),true),
                new Recipient(s.recipient.method_5667(),s.recipient,s.recipientSession,s.recipientLife,s.exactRoom,s.party,s.consentRevision,
                v(s.recipient.method_33571()),true,true,!solo&&s.independentlyConsentingPartyPeer));
        }
        @Override public Ray observeRay(Frame frame,int t){
            var s=view;
            if(frame==null||!working||!available(t)||!same(s,authority.exact(server,world,priest,t))||!present(s.recipient))return null;
            var a=frame.caster().eye();var b=frame.target().contact();
            if(!a.valid()||!b.valid()||a.distance2(b)>100||!a.equals(v(priest.method_33571()))||!b.equals(v(s.recipient.method_33571())))return null;
            var border=world.method_8621();
            if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return null;
            int ax=(int)Math.floor(Math.min(a.x(),b.x()))>>4,bx=(int)Math.floor(Math.max(a.x(),b.x()))>>4;
            int az=(int)Math.floor(Math.min(a.z(),b.z()))>>4,bz=(int)Math.floor(Math.max(a.z(),b.z()))>>4;
            for(int x=ax;x<=bx;x++)for(int z=az;z<=bz;z++)if(world.method_14178().method_21730(x,z)==null)return null;
            boolean clear=priest==s.recipient||world.method_17742(new class_3959(n(a),n(b),class_3959.class_3960.field_17558,
                class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333;
            return new Ray(s.collider,world,s.exactRoom,priest,s.recipient,t,a,b,true,clear);
        }
        @Override public WardRead readPowerAndExistingWard(Frame f,int t){return read(f,view,t);}
        @Override public Commit replaceWardOnce(Plan p){
            var s=view;var t=p.before().tick();
            if(!working||!available(t)||!same(s,authority.exact(server,world,priest,t))||!authority.acceptedNativeCast(s,cast,Step.WARD_FINISH,t))return Commit.REFUSED;
            var sight=observeRay(p.frame(),t);var value=read(p.frame(),s,t);
            if(sight==null||!sight.clear()||value==null||!value.equals(p.before())||value.evaluator()!=p.before().evaluator())return Commit.REFUSED;
            var target=seat(s);var previous=bank.exact(target,t);
            if(!java.util.Objects.equals(previous==null?null:previous.ward(),p.before().currentWard())
               ||(previous==null?0:previous.remaining())!=p.before().remaining())return Commit.REFUSED;
            var owner=new RaltsWardBank.Donor(priest.method_5667(),priest,s.casterSession,s.life,s.currentRalts,s.profile,cast);
            return bank.install(target,owner,previous,p.amount(),p.before().maxHP(),t,p.expires())?Commit.APPLIED:Commit.REFUSED;
        }
    }
}
