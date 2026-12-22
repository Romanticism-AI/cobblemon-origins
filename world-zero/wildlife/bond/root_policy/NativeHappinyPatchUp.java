package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F074 actual capped survival-player healing and Prepared Pouch from confirmed manual Patch Up and Triage healing. */
final class NativeHappinyPatchUp{
    static final int CAST=7,CD=100;
    enum Skill{PATCH,TRIAGE}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HEALED,UNKNOWN}
    record Result(State state,boolean reserve,float grant){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,Object room,Object party,Object revision,boolean known,boolean normal,boolean exclusive){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&revision!=null&&known&&normal&&exclusive;}
        boolean same(Scope s){return s!=null&&s.valid()&&valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room==s.room&&party==s.party&&revision==s.revision;}}
    record Target(class_3222 actor,Object session,Object life,Object room,Object party,Object revision,Object consent,boolean consenting){}
    record Power(Object evaluator,int milliH){}
    record Receipt(Object observer,Object operation,Object cue,Scope owner,Target target,int tick,float before,float after,float max,float grant,boolean noExtraProc){}
    record TriageReceipt(Object observer,Object operation,Object cue,Scope owner,Target target,int tick,float before,float after,float max,float grant,SouthernSupportWardBank.Head ward,boolean kept,boolean noProc){}
    interface Authority{
        Scope current(MinecraftServer server,class_3218 world,class_3222 owner,int t);
        boolean completeReservePolicy(Scope s,int t); // complete direct heal custody; no other eligible heal omitted, no Satchel alternate
        Target currentTarget(Scope s,Object cue,Step step,int t);
        boolean accepted(Scope s,Target target,Object cue,Step step,int t);
        Power power(Scope s,int t);
        Object reserveHeal(Scope s,Target target,Object cue,int t,float grant);
        boolean stillReserved(Object operation,int t);
        boolean exactTriage(Scope s,Target target,Object cue,Step step,SouthernSupportWardBank bank,int t);
        NativeLitwickWicklight.Room signedRoom(Scope s,int t);
        Object reserveTriage(Scope s,Target target,Object cue,int t,float grant,int wardUnits);
        TriageReceipt settledTriage(Scope s,Target target,Object cue,Object operation,int tick,float before,float after,float max,float grant,SouthernSupportWardBank.Head ward,boolean kept);
        Receipt settled(Scope s,Target target,Object cue,Object operation,int tick,float before,float after,float max,float grant);
    }
    record Pending(Scope s,Target target,Object cue,Object ownerConnection,Object targetConnection,int due,Skill skill,SouthernSupportWardBank bank){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final NativeRootBondEligibility.PrivateAdmission admission;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;
    private final HappinyNativePouch reserve=new HappinyNativePouch();private Scope bound;private Object boundConnection;private Pending pending;private boolean busy,retired;private int observedTick=-1;
    private final java.util.IdentityHashMap<Object,Boolean> operations=new java.util.IdentityHashMap<>(),cues=new java.util.IdentityHashMap<>();
    private NativeHappinyPatchUp(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,Authority h,SouthernDirectCooldownLedger l){server=s;world=w;priest=p;admission=a;eligibility=e;authority=h;ledger=l;}
    static NativeHappinyPatchUp candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeHappinyPatchUp(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F074 closed custody");
        return new NativeHappinyPatchUp(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),h,l);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private boolean owner(Scope s,int t){if(!live(t)||s==null||!s.valid()||!s.same(authority.current(server,world,priest,t))||admission.current(server,world,priest,t)!=s.session||!authority.completeReservePolicy(s,t))return false;
        var e=eligibility.observe(world,priest,t,s.root);return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F074".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private void clear(){reserve.clear();bound=null;boundConnection=null;pending=null;}
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}
        busy=true;try{var s=authority.current(server,world,priest,t);if(!owner(s,t)){clear();return false;}if(bound==null||!bound.same(s)||boundConnection!=priest.field_13987||observedTick>=0&&(t<observedTick||t>observedTick+1)){clear();bound=s;boundConnection=priest.field_13987;}observedTick=t;
            reserve.advance(t);if(!owner(s,t)||boundConnection!=priest.field_13987){clear();return false;}return true;
        }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
    private static boolean same(Target a,Target b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.room==b.room&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.consenting==b.consenting;}
    private boolean target(Scope s,Target a,Object cue,Step step,int t){if(!owner(s,t)||a==null||!present(a.actor)||a.session==null||a.life==null||a.room!=s.room||a.revision!=s.revision||a.party!=s.party||admission.current(server,world,a.actor,t)!=a.session||!same(a,authority.currentTarget(s,cue,step,t))||!authority.accepted(s,a,cue,step,t))return false;
        if(a.actor==priest?(a.session!=s.session||a.life!=s.life):s.party==null||a.consent==null||!a.consenting)return false;
        var e=v(priest.method_33571());var q=v(a.actor.method_33571());if(!e.valid()||!q.valid()||e.distance2(q)>144)return false;
        var border=world.method_8621();if(!border.method_35317(e.x(),e.z())||!border.method_35317(q.x(),q.z()))return false;
        for(int x=(int)Math.floor(Math.min(e.x(),q.x()))>>4;x<=((int)Math.floor(Math.max(e.x(),q.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(e.z(),q.z()))>>4;z<=((int)Math.floor(Math.max(e.z(),q.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
        return (a.actor==priest||world.method_17742(new class_3959(priest.method_33571(),a.actor.method_33571(),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333)&&e.equals(v(priest.method_33571()))&&q.equals(v(a.actor.method_33571()));}
    private static boolean samePower(Power a,Power b){return a!=null&&b!=null&&a.evaluator==b.evaluator&&a.milliH==b.milliH;}
    static int amount(int milliH,int missing,boolean spend){return milliH<=0||milliH>1_000_000||missing<=0?0:(int)Math.min(missing,(long)milliH*(spend?115:100)/100);}
    private Result no(State s){return new Result(s,reserve.charged(),0);}
    Result cast(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||t>Integer.MAX_VALUE-280)return no(State.OFF);if(!advance(t))return no(State.REFUSED);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.skill!=Skill.PATCH))return no(State.REFUSED);
        busy=true;try{var s=authority.current(server,world,priest,t);var a=authority.currentTarget(s,cue,step,t);if(!target(s,a,cue,step,t)||!bound.same(s)||priest.field_13987!=boundConnection)return no(State.REFUSED);
            long now=world.method_8510();var u=priest.method_5667();if(!ledger.ready(u,SouthernDirectCooldownLedger.Lane.PATCH,now))return no(State.REFUSED);
            if(step==Step.AIM){if(cues.containsKey(cue)||cues.size()>=65536)return no(State.REFUSED);pending=new Pending(s,a,cue,priest.field_13987,a.actor.field_13987,t+CAST,Skill.PATCH,null);return no(State.WINDUP);}
            var p=pending;pending=null;if(!p.s.same(s)||!same(p.target,a)||p.ownerConnection!=priest.field_13987||p.targetConnection!=a.actor.field_13987||cues.put(cue,Boolean.TRUE)!=null)return no(State.REFUSED);
            var power=authority.power(s,t);if(power==null||power.evaluator==null||power.evaluator==cue)return no(State.REFUSED);boolean charged=reserve.charged();float before=a.actor.method_6032(),max=a.actor.method_6063();
            int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);boolean spend=HappinyNativePouch.spend(charged,a.actor!=priest,before,max);float grant=NativeSeelDivingRescue.healFloat(amount(power.milliH,cap-hp,spend),before,max);if(grant<=0||hp<=0)return no(State.REFUSED);
            var operation=authority.reserveHeal(s,a,cue,t,grant);if(operation==null||operation==cue||operation==power.evaluator||operations.size()>=65536||operations.put(operation,Boolean.TRUE)!=null||!authority.stillReserved(operation,t))return no(State.REFUSED);
            var cd=ledger.reserve(u,s.root,SouthernDirectCooldownLedger.Lane.PATCH,now);if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!target(s,a,cue,step,t)||!samePower(power,authority.power(s,t))||before!=a.actor.method_6032()||max!=a.actor.method_6063()||!authority.stillReserved(operation,t)||p.ownerConnection!=priest.field_13987||p.targetConnection!=a.actor.field_13987){revoke();return no(State.UNKNOWN);}
            a.actor.method_6025(grant);float after=a.actor.method_6032();var r=authority.settled(s,a,cue,operation,t,before,after,max,grant);
            if(r==null||r.observer==null||r.observer==operation||r.observer==cue||r.observer==power.evaluator||r.operation!=operation||r.cue!=cue||!s.same(r.owner)||!same(a,r.target)||r.tick!=t||r.before!=before||r.after!=after||r.max!=max||r.grant!=grant||!r.noExtraProc||!NativeSeelDivingRescue.exactHeal(before,after,max,grant)||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!target(s,a,cue,step,t)||!ledger.retains(cd,now)||charged!=reserve.charged()){revoke();return no(State.UNKNOWN);}
            if(spend&&!reserve.consume()){revoke();return no(State.UNKNOWN);}
            // Only this observed positive native heal participates; failed/overheal/refused and passive healing never enter.
            if(!earn(s,u,now,t)){revoke();return no(State.UNKNOWN);}
            return new Result(State.HEALED,reserve.charged(),grant);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;}}
    private boolean earn(Scope s,UUID u,long now,int t)throws IOException{
        if(reserve.effective(t)&&ledger.ready(u,SouthernDirectCooldownLedger.Lane.POUCH,now)){
            var pouch=ledger.reserve(u,s.root,SouthernDirectCooldownLedger.Lane.POUCH,now);
            if(pouch==null||!ledger.retains(pouch,now)||world.method_8510()!=now||!owner(s,t)||!reserve.charge(t))return false;}
        return true;}
    private boolean triageTarget(Scope s,Target a,Object cue,Step step,int t,SouthernSupportWardBank bank){
        if(!target(s,a,cue,step,t)||a.actor==priest||bank==null||!authority.exactTriage(s,a,cue,step,bank,t))return false;
        var room=authority.signedRoom(s,t);var e=v(priest.method_33571());var q=v(a.actor.method_33571());
        return room!=null&&room.generation()==s.room&&room.contains(e)&&room.contains(q)&&e.distance2(q)<=100&&room.equals(authority.signedRoom(s,t));}
    static int triageAmount(int milliH,int missing){return milliH>0&&milliH<=1_000_000&&missing>0?(int)Math.min(missing,(long)milliH*75/100):0;}
    private SouthernSupportWardBank.Seat seat(Scope s,Target a){return new SouthernSupportWardBank.Seat(a.actor.method_5667(),priest.method_5667(),world,a.actor,a.session,a.life,priest,s.session,s.life,s.bond,s.profile,s.room,s.party,s.revision,a.consent);}
    Result triage(Object cue,int t,Step step,SouthernSupportWardBank bank){
        if(!live(t)||busy||cue==null||step==null||bank==null||t>Integer.MAX_VALUE-280)return no(State.OFF);if(!advance(t))return no(State.REFUSED);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.skill!=Skill.TRIAGE||pending.bank!=bank))return no(State.REFUSED);
        busy=true;SouthernSupportWardBank.Head unsettled=null;
        try{var s=authority.current(server,world,priest,t);var a=authority.currentTarget(s,cue,step,t);
            if(!triageTarget(s,a,cue,step,t,bank)||!bound.same(s)||priest.field_13987!=boundConnection)return no(State.REFUSED);
            long now=world.method_8510();var u=priest.method_5667();if(!ledger.ready(u,SouthernDirectCooldownLedger.Lane.TRIAGE_WRAP,now))return no(State.REFUSED);
            if(step==Step.AIM){if(cues.containsKey(cue)||cues.size()>=65536)return no(State.REFUSED);pending=new Pending(s,a,cue,priest.field_13987,a.actor.field_13987,t+8,Skill.TRIAGE,bank);return no(State.WINDUP);}
            var p=pending;pending=null;if(!p.s.same(s)||!same(p.target,a)||p.ownerConnection!=priest.field_13987||p.targetConnection!=a.actor.field_13987||cues.put(cue,Boolean.TRUE)!=null)return no(State.REFUSED);
            var power=authority.power(s,t);if(power==null||power.evaluator==null||power.evaluator==cue||power.milliH<=0||power.milliH>1_000_000)return no(State.REFUSED);
            float before=a.actor.method_6032(),max=a.actor.method_6063();if(!Float.isFinite(before)||!Float.isFinite(max)||before<=0||before>max)return no(State.REFUSED);
            int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);float grant=NativeSeelDivingRescue.healFloat(triageAmount(power.milliH,cap-hp),before,max);
            int ward=SouthernSupportWardBank.wardUnits(power.milliH,35);var seat=seat(s,a);var old=bank.exact(seat,t);if(ward<=0||!bank.canInstall(seat,t))return no(State.REFUSED);
            var op=authority.reserveTriage(s,a,cue,t,grant,ward);if(op==null||op==cue||op==power.evaluator||operations.size()>=65536||operations.put(op,Boolean.TRUE)!=null||!authority.stillReserved(op,t))return no(State.REFUSED);
            var cd=ledger.reserve(u,s.root,SouthernDirectCooldownLedger.Lane.TRIAGE_WRAP,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!triageTarget(s,a,cue,step,t,bank)||!samePower(power,authority.power(s,t))||before!=a.actor.method_6032()||max!=a.actor.method_6063()||bank.exact(seat,t)!=old||!authority.stillReserved(op,t)||p.ownerConnection!=priest.field_13987||p.targetConnection!=a.actor.field_13987){revoke();return no(State.UNKNOWN);}
            if(grant>0)a.actor.method_6025(grant);float after=a.actor.method_6032();
            if(grant>0?!NativeSeelDivingRescue.exactHeal(before,after,max,grant):after!=before){revoke();return no(State.UNKNOWN);}
            var installed=bank.install(seat,SouthernSupportWardBank.Source.TRIAGE,cue,ward,t);if(installed==SouthernSupportWardBank.Install.REFUSED){revoke();return no(State.UNKNOWN);}
            var head=bank.exact(seat,t);boolean kept=installed==SouthernSupportWardBank.Install.KEPT;
            if(head==null||kept&&(head!=old||head.remaining()<ward)||!kept&&(head.cast()!=cue||head.source()!=SouthernSupportWardBank.Source.TRIAGE||head.remaining()!=ward||head.expires()!=t+60)){revoke();return no(State.UNKNOWN);}
            if(!kept)unsettled=head;
            var r=authority.settledTriage(s,a,cue,op,t,before,after,max,grant,head,kept);
            if(r==null||r.observer==null||r.observer==op||r.observer==power.evaluator||r.operation!=op||r.cue!=cue||!s.same(r.owner)||!same(a,r.target)||r.tick!=t||r.before!=before||r.after!=after||r.max!=max||r.grant!=grant||r.ward!=head||r.kept!=kept||!r.noProc||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!triageTarget(s,a,cue,step,t,bank)||bank.exact(seat,t)!=head||!ledger.retains(cd,now)||!authority.stillReserved(op,t)){revoke();return no(State.UNKNOWN);}
            if(grant>0&&!earn(s,u,now,t)){revoke();return no(State.UNKNOWN);}unsettled=null;return new Result(State.HEALED,reserve.charged(),grant);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{if(unsettled!=null)bank.discard(unsettled);busy=false;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
