package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF directly witnessed F048 Wool Dressing + distinct effective-only Fleece credit; no ring/ward or terrain immunity. */
final class NativeMareepWoolDressing{
    static final int CAST=4,CD=100;
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HEALED,EMPTY,UNKNOWN}
    record Result(State state,int effective,int charges){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Object party,Object revision,boolean partyKnown,boolean electric,
                 class_3222 target,Object targetSession,Object targetLife,Object targetParty,Object targetRevision,Object consent,boolean consenting){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&revision!=null&&partyKnown&&electric&&target!=null&&targetSession!=null&&targetLife!=null&&targetRevision!=null;}
        boolean rootSame(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)
            &&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&party==s.party&&revision==s.revision;}
        boolean same(Scope s){return rootSame(s)&&target==s.target&&targetSession==s.targetSession&&targetLife==s.targetLife&&targetParty==s.targetParty&&targetRevision==s.targetRevision
            &&consent==s.consent&&consenting==s.consenting;}}
    record Power(Object evaluator,int milliH){}
    record Receipt(Object observer,Object cue,Scope scope,class_3222 target,int t,float before,float after,float max,float grant,boolean exact,boolean directNoOtherProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 priest,int t);
        boolean accepted(Scope s,Object cue,Step step,int t);
        Power powerH(Scope s,int t);
        boolean reserve(Scope s,Object cue,float grant,int t);
        Receipt settled(Scope s,Object cue,float hp,float after,float max,float grant,int t);
    }
    private record Pending(Object cue,Scope scope,int due,Object connection,Object targetConnection){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final NativeRootBondEligibility.PrivateAdmission admission;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final MareepCombatCooldownLedger ledger;private final MareepFleeceHistory history;
    private Pending pending;private Scope chargeScope;private Object connection,targetConnection,chargeConnection;private int charges;private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> used=new IdentityHashMap<>();
    private NativeMareepWoolDressing(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,NativeRootBondEligibility e,Authority a,MareepCombatCooldownLedger l,MareepFleeceHistory h){
        server=s;world=w;priest=p;admission=admitted;eligibility=e;authority=a;ledger=l;history=h;}
    static NativeMareepWoolDressing candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,MareepCombatCooldownLedger l,MareepFleeceHistory h,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeMareepWoolDressing(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||h==null||!l.boundWorld(worldId)||!h.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing independent F048 heal/Fleece history");
        return new NativeMareepWoolDressing(s,w,p,admitted,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,h);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p
        &&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||priest.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,priest,t))&&present(s.target)
        &&(!busy||s.target.field_13987==targetConnection)&&admission.current(server,world,priest,t)==s.session&&admission.current(server,world,s.target,t)==s.targetSession
        &&(s.target==priest?s.session==s.targetSession&&s.life==s.targetLife&&s.party==s.targetParty&&s.revision==s.targetRevision:s.party!=null&&s.party==s.targetParty&&s.revision==s.targetRevision&&s.consent!=null&&s.consenting);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,priest,t,s.root);return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F048".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean sight(Scope s){
        var a=v(priest.method_33571());var b=v(s.target.method_33571());if(a.distance2(b)>100||!s.room.contains(a)||!s.room.contains(b))return false;
        var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return false;
        for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
        return priest==s.target||world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest))
            .method_17783()==class_239.class_240.field_1333;}
    static int nominal(int h){return h<=0||h>1_000_000?0:(int)((long)h*83/100);}
    private void resetCharges(Scope s){if(chargeScope==null||!chargeScope.rootSame(s)||chargeConnection!=priest.field_13987){charges=0;chargeScope=s;chargeConnection=priest.field_13987;}}
    private int credit(Scope s,long now,int t)throws IOException{
        resetCharges(s);if(charges>=2)return charges;var owner=priest.method_5667();
        if(s.target==priest){
            if(s.party!=null||!ledger.ready(owner,MareepCombatCooldownLedger.Lane.SOLO_FLEECE,now))return charges;
            var r=ledger.reserve(owner,s.root,MareepCombatCooldownLedger.Lane.SOLO_FLEECE,now);if(r==null||!ledger.retains(r,now)||!scope(s,t))throw new IOException("ambiguous solo Fleece");
        }else{
            var k=new MareepFleeceHistory.Key(owner,s.target.method_5667());if(!history.ready(k,now))return charges;var r=history.reserve(k,now);
            if(r==null||!history.retains(r,now)||!scope(s,t))throw new IOException("ambiguous distinct Fleece credit");}
        return ++charges;}
    private static Result no(State s){return new Result(s,0,0);}
    Result cast(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||t>Integer.MAX_VALUE-200)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t))return no(State.REFUSED);
        busy=true;connection=priest.field_13987;
        try{var s=authority.current(server,world,priest,t);if(s==null||s.target==null)return no(State.REFUSED);targetConnection=s.target.field_13987;
            if(!scope(s,t)||!owned(s,t)||!authority.accepted(s,cue,step,t)||!sight(s))return no(State.REFUSED);resetCharges(s);
            long now=world.method_8510();var owner=priest.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,MareepCombatCooldownLedger.Lane.WOOL,now))return no(State.REFUSED);pending=new Pending(cue,s,t+CAST,connection,targetConnection);return new Result(State.WINDUP,0,charges);}
            var old=pending;pending=null;if(old.connection!=connection||old.targetConnection!=targetConnection||!old.scope.same(s)||used.size()>=65536||used.containsKey(cue))return no(State.REFUSED);
            var h=authority.powerH(s,t);float hp=s.target.method_6032(),max=s.target.method_6063();
            if(h==null||h.evaluator==null||h.evaluator==cue||h.milliH<=0||h.milliH>1_000_000||!Float.isFinite(hp)||!Float.isFinite(max)||hp<=0||hp>max||max<=0)return no(State.REFUSED);
            float grant=NativeSeelDivingRescue.healFloat(nominal(h.milliH),hp,max);
            if(grant>0&&!authority.reserve(s,cue,grant,t))return no(State.REFUSED);
            used.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,MareepCombatCooldownLedger.Lane.WOOL,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!h.equals(authority.powerH(s,t))||hp!=s.target.method_6032()||max!=s.target.method_6063()||!sight(s)){revoke();return no(State.UNKNOWN);}
            if(grant<=0)return new Result(State.EMPTY,0,charges);
            s.target.method_6025(grant);float after=s.target.method_6032();var r=authority.settled(s,cue,hp,after,max,grant,t);
            if(r==null||r.observer==null||r.observer==cue||r.observer==h.evaluator||r.cue!=cue||!s.same(r.scope)||r.target!=s.target||r.t!=t||r.before!=hp||r.after!=after||r.max!=max||r.grant!=grant
                ||!r.exact||!r.directNoOtherProc||!scope(s,t)||s.target.method_6032()!=after||s.target.method_6063()!=max||!NativeSeelDivingRescue.exactHeal(hp,after,max,grant)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            int restored=NativeHoothootDreamEater.milliFloor(after-hp);if(after>hp)credit(s,now,t);
            return new Result(State.HEALED,restored,charges);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;targetConnection=null;}}
    int charges(int t){if(!live(t)||busy)return 0;try{var s=authority.current(server,world,priest,t);if(!scope(s,t)||!owned(s,t))return 0;resetCharges(s);return charges;}
        catch(RuntimeException|LinkageError ex){revoke();return 0;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;charges=0;chargeScope=null;chargeConnection=null;}}
}
