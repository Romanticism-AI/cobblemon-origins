package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F079 native Aromatic Guard/Sunleaf Infusion, shared actual Grain and exclusive support ward. */
final class NativePetililWard{
    enum Skill{AROMATIC(7,280,SouthernDirectCooldownLedger.Lane.AROMATIC_GUARD,SouthernSupportWardBank.Source.AROMATIC),INFUSION(12,360,SouthernDirectCooldownLedger.Lane.SUNLEAF_INFUSION,SouthernSupportWardBank.Source.INFUSION);
        final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;final SouthernSupportWardBank.Source source;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l,SouthernSupportWardBank.Source s){cast=c;cd=d;lane=l;source=s;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,WARD,UNKNOWN}
    record Result(State state,int pct,int consumed,int expires){}
    record Party(Object party,Object revision,boolean known){boolean valid(){return revision!=null&&known;}boolean same(Party p){return p!=null&&valid()&&p.valid()&&party==p.party&&revision==p.revision;}}
    record Target(class_3222 actor,Object session,Object life,Object room,Object party,Object revision,Object consent,boolean consenting){}
    record Power(Object evaluator,int milliB){boolean valid(){return evaluator!=null&&milliB>0&&milliB<=1_000_000;}boolean same(Power p){return p!=null&&valid()&&p.valid()&&evaluator==p.evaluator&&milliB==p.milliB;}}
    record Pending(NativeSouthernDirect.Scope scope,Target target,Party party,Object cue,Skill skill,Object ownerConnection,Object targetConnection,int due){}
    record Receipt(Object observer,Object operation,Object cue,Target target,int tick,int pct,int grains,SouthernSupportWardBank.Head head,boolean exactNoProc){}
    static final class SpendProof{
        private final class_3222 owner;private final SouthernSupportWardBank.Head head;private final int count,tick;
        private SpendProof(class_3222 owner,SouthernSupportWardBank.Head head,int count,int tick){this.owner=owner;this.head=head;this.count=count;this.tick=tick;}
        class_3222 owner(){return owner;}SouthernSupportWardBank.Head head(){return head;}int count(){return count;}int tick(){return tick;}}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Party party(NativeSouthernDirect.Scope s,int t);
        Target target(NativeSouthernDirect.Scope s,Object cue,Skill skill,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Target target,Object cue,Skill skill,Step step,int t);
        boolean complete(NativeSouthernDirect.Scope s,Target target,int t);
        boolean exclusive(NativeSouthernDirect.Scope s,Target target,SouthernSupportWardBank bank,int t);
        Power power(NativeSouthernDirect.Scope s,int t);
        PetililNativeGrainBank grains(NativeSouthernDirect.Scope s,int t);
        Object reserve(NativeSouthernDirect.Scope s,Target target,Object cue,int pct,int amount,int grains,int t);
        boolean stillReserved(Object operation,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Target target,Object cue,Object operation,int pct,int grains,SouthernSupportWardBank.Head head,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeSouthernDirect direct;private final SouthernSupportWardBank bank;
    private Pending pending;private boolean busy,retired;private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),operations=Collections.newSetFromMap(new IdentityHashMap<>());
    private NativePetililWard(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,Authority h,SouthernDirectCooldownLedger l,NativeSouthernDirect d,SouthernSupportWardBank b){server=s;world=w;priest=p;admission=a;eligibility=e;authority=h;ledger=l;direct=d;bank=b;}
    static NativePetililWard candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,NativeSouthernDirect d,SouthernSupportWardBank b,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativePetililWard(null,null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||d==null||b==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F079 shared ward/Grain custody");
        return new NativePetililWard(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),h,l,d,b);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private boolean owner(NativeSouthernDirect.Scope s,int t){if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.PETILIL||!s.same(authority.current(server,world,priest,t))||admission.current(server,world,priest,t)!=s.session())return false;
        var e=eligibility.observe(world,priest,t,s.root());return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F079".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static boolean same(Target a,Target b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.room==b.room&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.consenting==b.consenting;}
    private boolean target(NativeSouthernDirect.Scope s,Party party,Target a,Object cue,Skill k,Step step,int t){
        if(!owner(s,t)||party==null||!party.valid()||!party.same(authority.party(s,t))||a==null||!present(a.actor)||a.session==null||a.life==null||a.room!=s.room().generation()||a.revision!=party.revision||a.party!=party.party||admission.current(server,world,a.actor,t)!=a.session||!same(a,authority.target(s,cue,k,step,t))||!authority.accepted(s,a,cue,k,step,t)||!authority.complete(s,a,t)||!authority.exclusive(s,a,bank,t))return false;
        if(a.actor==priest?(a.session!=s.session()||a.life!=s.life()):party.party==null||a.consent==null||!a.consenting)return false;
        var e=v(priest.method_33571());var q=v(a.actor.method_33571());if(!s.room().contains(e)||!s.room().contains(q)||e.distance2(q)>100)return false;
        var border=world.method_8621();if(!border.method_35317(e.x(),e.z())||!border.method_35317(q.x(),q.z()))return false;
        for(int x=(int)Math.floor(Math.min(e.x(),q.x()))>>4;x<=((int)Math.floor(Math.max(e.x(),q.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(e.z(),q.z()))>>4;z<=((int)Math.floor(Math.max(e.z(),q.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
        return (a.actor==priest||world.method_17742(new class_3959(priest.method_33571(),a.actor.method_33571(),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333)&&e.equals(v(priest.method_33571()))&&q.equals(v(a.actor.method_33571()));}
    static int pct(Skill k,int grains){return k==null||grains<0||grains>3?0:k==Skill.AROMATIC?95:75+35*grains;}
    private SouthernSupportWardBank.Seat seat(NativeSouthernDirect.Scope s,Target a){return new SouthernSupportWardBank.Seat(a.actor.method_5667(),priest.method_5667(),world,a.actor,a.session,a.life,priest,s.session(),s.life(),s.bond(),s.profile(),s.room().generation(),a.party,a.revision,a.consent);}
    private static Result no(State s){return new Result(s,0,0,0);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-360)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.skill!=k||pending.due!=t))return no(State.REFUSED);
        busy=true;SouthernSupportWardBank.Head unsettled=null;
        try{var s=authority.current(server,world,priest,t);var party=authority.party(s,t);var a=authority.target(s,cue,k,step,t);if(!target(s,party,a,cue,k,step,t))return no(State.REFUSED);
            var grains=direct.sharedGrains(server,world,priest,s,t);if(grains==null||authority.grains(s,t)!=grains||!grains.bind(s,priest,world,ledger,t))return no(State.REFUSED);
            long now=world.method_8510();var owner=priest.method_5667();if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            if(step==Step.AIM){if(cues.size()>=65536||cues.contains(cue))return no(State.REFUSED);pending=new Pending(s,a,party,cue,k,priest.field_13987,a.actor.field_13987,t+k.cast);return no(State.WINDUP);}
            var old=pending;pending=null;if(!old.scope.same(s)||!old.party.same(party)||!same(old.target,a)||old.ownerConnection!=priest.field_13987||old.targetConnection!=a.actor.field_13987||!cues.add(cue))return no(State.REFUSED);
            var snapshot=grains.snapshot(s,t);var power=authority.power(s,t);if(snapshot==null||power==null||!power.valid()||power.evaluator==cue)return no(State.REFUSED);
            int count=k==Skill.INFUSION?snapshot.count():0,pct=pct(k,count),amount=SouthernSupportWardBank.wardUnits(power.milliB,pct);var seat=seat(s,a);
            if(amount<=0||!bank.canInstall(seat,t))return no(State.REFUSED);
            var existing=bank.exact(seat,t);if(existing!=null&&existing.remaining()>=amount)return no(State.REFUSED); // no weaker layer or wasted Grain
            var op=authority.reserve(s,a,cue,pct,amount,count,t);if(op==null||op==cue||op==power.evaluator||operations.size()>=65536||!operations.add(op)||!authority.stillReserved(op,t))return no(State.REFUSED);
            var cd=ledger.reserve(owner,s.root(),k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!target(s,party,a,cue,k,step,t)||!power.same(authority.power(s,t))||!grains.still(snapshot,s,t)||bank.exact(seat,t)!=existing||!authority.stillReserved(op,t)){retired=true;return no(State.UNKNOWN);}
            if(bank.install(seat,k.source,cue,amount,t)!=SouthernSupportWardBank.Install.APPLIED){retired=true;return no(State.UNKNOWN);}
            var head=bank.exact(seat,t);if(head==null||head.cast()!=cue||head.source()!=k.source||head.remaining()!=amount||head.expires()!=t+k.source.life){retired=true;return no(State.UNKNOWN);}unsettled=head;
            if(k==Skill.INFUSION&&!grains.spend(snapshot,s,new SpendProof(priest,head,count,t),t)){retired=true;return no(State.UNKNOWN);}
            var r=authority.settled(s,a,cue,op,pct,count,head,t);
            if(r==null||r.observer==null||r.observer==op||r.observer==power.evaluator||r.operation!=op||r.cue!=cue||!same(a,r.target)||r.tick!=t||r.pct!=pct||r.grains!=count||r.head!=head||!r.exactNoProc||!target(s,party,a,cue,k,step,t)||bank.exact(seat,t)!=head||!ledger.retains(cd,now)){retired=true;return no(State.UNKNOWN);}
            unsettled=null;return new Result(State.WARD,pct,count,head.expires());
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;pending=null;return no(State.UNKNOWN);}finally{if(unsettled!=null)bank.discard(unsettled);busy=false;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
