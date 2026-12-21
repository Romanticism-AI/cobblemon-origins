package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F045 virtual Lily Float, direct-only Leaf Rill and Pond Return. Multi-recipient atomic Rill stays closed. */
final class NativeLotadLilyReturn{
    enum Skill{LILY(7,180,LotadLilyCooldownLedger.Lane.LILY),RILL(6,120,LotadLilyCooldownLedger.Lane.RILL),RETURN(8,300,LotadLilyCooldownLedger.Lane.RETURN);
        final int cast,cd;final LotadLilyCooldownLedger.Lane lane;Skill(int c,int d,LotadLilyCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,ARMED,HEALED,EMPTY,CLOSED_POLICY,UNKNOWN}
    enum Affinity{WATER,GRASS}
    record Result(State state,int effective,boolean lily){}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Affinity affinity,Object party,Object revision,Object relicRevision,
                 boolean partyKnown,boolean knownNoLadle,boolean exclusiveNoProc){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null
            &&affinity!=null&&revision!=null&&relicRevision!=null&&partyKnown&&knownNoLadle&&exclusiveNoProc;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)
            &&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&affinity==s.affinity&&party==s.party&&revision==s.revision&&relicRevision==s.relicRevision;}}
    record Member(UUID id,class_3222 actor,Object session,Object life,Object room,Object party,Object revision,Object consent,boolean known,boolean authenticated,boolean consenting){}
    record Roster(Object independentEvaluator,Object revision,List<Member> members,boolean complete){Roster{if(members!=null)members=List.copyOf(members);}}
    record Action(UUID id,Object cue,Skill skill,V position,class_3222 target,boolean exclusive){
        boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(position,a.position)&&target==a.target&&exclusive&&a.exclusive;}}
    record Power(Object evaluator,int milliH){}
    record Permit(Object operation,Action action,Member target,int tick,float grant,boolean noOtherProc){}
    record Receipt(Object observer,Permit permit,class_3222 target,int tick,float hp,float after,float max,float grant,boolean exact,boolean noRainDishOrEcho){}
    record Lily(UUID id,Scope scope,Object connection,V center,int until){}
    private record Pending(Object cue,Scope scope,Action action,Lily lily,int due,Object connection,Object targetConnection){}
    private record Survey(Roster roster,Member target,Object targetConnection,float hp,float max,boolean splitRequired){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step phase,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Roster roster(Scope s,int t);
        Power powerH(Scope s,int t);
        boolean reserveLily(Scope s,Action a,V center,int t,int until);
        boolean lilySettled(Scope s,Action a,V center,int t,int until);
        Permit reserveHeal(Scope s,Action a,Member target,float grant,int t);
        boolean stillReserved(Permit permit,int t);
        Receipt settledHeal(Scope s,Permit p,float hp,float after,float max,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final NativeRootBondEligibility.PrivateAdmission admission;
    private final NativeRootBondEligibility eligibility;private final Authority authority;private final LotadLilyCooldownLedger ledger;
    private Lily lily;private Pending pending;private Object connection;private boolean busy,retired;private int lastCue=-1;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();
    private NativeLotadLilyReturn(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,NativeRootBondEligibility e,Authority a,LotadLilyCooldownLedger l){
        server=s;world=w;priest=p;admission=admitted;eligibility=e;authority=a;ledger=l;}
    static NativeLotadLilyReturn candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,LotadLilyCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeLotadLilyReturn(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F045 exact native custody");
        return new NativeLotadLilyReturn(s,w,p,admitted,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p
        &&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||priest.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,priest,t))
        &&admission.current(server,world,priest,t)==s.session;}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,priest,t,s.root);return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F045".equals(e.decision().family())
        &&e.ownership()!=null&&e.ownership().session()==s.session;}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){
        if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return a.distance2(b)<=128*128&&loaded(s,box(a,b,0))&&(a.equals(b)||world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),
        class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333);}
    private boolean ally(Scope s,Member m,int t){
        if(m==null||m.id==null||m.id.equals(new UUID(0,0))||!m.known||!m.authenticated||!present(m.actor)||!m.id.equals(m.actor.method_5667())||m.session==null||m.life==null||m.room!=s.room.generation()
            ||m.revision!=s.revision||m.party!=s.party||admission.current(server,world,m.actor,t)!=m.session)return false;
        return m.actor==priest?m.session==s.session&&m.life==s.life:s.party!=null&&m.consent!=null&&m.consenting;}
    private Member self(Scope s){return new Member(priest.method_5667(),priest,s.session,s.life,s.room.generation(),s.party,s.revision,null,true,true,true);}
    private boolean nearLily(Scope s,Member m){if(lily==null)return false;var p=v(m.actor.method_19538());return lily.center.distance2(p)<=9&&ray(s,lily.center,v(m.actor.method_33571()));}
    private Survey survey(Scope s,Action a,int t){
        var r=authority.roster(s,t);if(r==null||r.independentEvaluator==null||r.revision!=s.revision||!r.complete||r.members==null||r.members.size()>128)return null;
        var ids=new HashSet<UUID>();var bodies=new IdentityHashMap<class_3222,Boolean>();var members=new ArrayList<Member>();boolean selfListed=false;
        for(var m:r.members){
            if(m==null||m.id==null||!m.known||!ids.add(m.id)||m.actor!=null&&bodies.put(m.actor,Boolean.TRUE)!=null)return null;
            if(m.id.equals(priest.method_5667())){if(!ally(s,m,t))return null;selfListed=true;members.add(m);continue;}
            if(m.actor!=null&&m.authenticated&&m.consenting&&m.room==s.room.generation()&&!ally(s,m,t))return null;
            if(ally(s,m,t))members.add(m);}
        if(!selfListed)members.add(self(s));
        Member main=null;for(var m:members)if(m.actor==a.target){main=m;break;}if(main==null||!ally(s,main,t))return null;
        var eye=v(priest.method_33571());var targetEye=v(main.actor.method_33571());
        if(a.skill==Skill.RILL&&(eye.distance2(targetEye)>100||!ray(s,eye,targetEye)))return null;
        if(a.skill==Skill.RETURN&&(lily==null&&main.actor!=priest||lily!=null&&main.actor!=priest&&!nearLily(s,main)||!ray(s,eye,targetEye)))return null;
        boolean split=false;if(a.skill==Skill.RILL&&nearLily(s,main))for(var m:members)if(m.actor!=main.actor&&nearLily(s,m)&&m.actor.method_6032()<m.actor.method_6063()){split=true;break;}
        float hp=main.actor.method_6032(),max=main.actor.method_6063();if(!Float.isFinite(hp)||!Float.isFinite(max)||hp<=0||hp>max||max<=0)return null;
        return scope(s,t)?new Survey(r,main,main.actor.field_13987,hp,max,split):null;}
    static int nominal(int h,Skill k,boolean lily){if(h<=0||h>1_000_000||k==null)return 0;return (int)((long)h*(k==Skill.RILL?85:k==Skill.RETURN?(lily?105:75):0)/100);}
    private boolean visiblePoint(Scope s,V p){var e=v(priest.method_33571());return p!=null&&p.valid()&&e.distance2(p)>1e-12&&e.distance2(p)<=100&&loaded(s,box(p,p,3))&&ray(s,e,p);}
    private static Result no(State s){return new Result(s,0,false);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-300)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(lily!=null&&(t>=lily.until||lily.connection!=priest.field_13987))lily=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=priest.field_13987;
        try{
            var s=authority.current(server,world,priest,t);if(!scope(s,t)||!owned(s,t))return no(State.REFUSED);if(lily!=null&&!lily.scope.same(s))lily=null;
            var a=authority.action(s,cue,k,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.skill!=k||!a.exclusive
                ||(k==Skill.LILY?a.target!=null||!visiblePoint(s,a.position):a.target==null||a.position!=null)||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var survey=k==Skill.LILY?null:survey(s,a,t);if(k!=Skill.LILY&&(survey==null||!survey.equals(survey(s,a,t))))return no(State.REFUSED);
            long now=world.method_8510();var owner=priest.method_5667();
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now))return no(State.REFUSED);pending=new Pending(cue,s,a,lily,t+k.cast,connection,survey==null?null:survey.targetConnection);return no(State.WINDUP);}
            var old=pending;pending=null;if(old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||k!=Skill.LILY&&(old.lily!=lily||old.targetConnection!=survey.targetConnection)
                ||ops.size()>=65536||ops.containsKey(cue))return no(State.REFUSED);
            // Existing canonical Rill needs one atomic allocation; never silently heal only primary when a real split is due.
            if(survey!=null&&survey.splitRequired)return new Result(State.CLOSED_POLICY,0,lily!=null);
            float grant=0;Power h=null;Permit permit=null;
            if(k==Skill.LILY){if(!authority.reserveLily(s,a,a.position,t,t+200))return no(State.REFUSED);}
            else{
                h=authority.powerH(s,t);if(h==null||h.evaluator==null||h.evaluator==survey.roster.independentEvaluator||h.evaluator==cue||h.milliH<=0||h.milliH>1_000_000)return no(State.REFUSED);
                int amount=nominal(h.milliH,k,lily!=null);grant=NativeSeelDivingRescue.healFloat(amount,survey.hp,survey.max);
                if(grant>0){permit=authority.reserveHeal(s,a,survey.target,grant,t);
                    if(permit==null||permit.operation==null||permit.operation==cue||permit.operation==h.evaluator||permit.action!=a||permit.target!=survey.target||permit.tick!=t||permit.grant!=grant
                        ||!permit.noOtherProc||writeOps.size()>=65536||writeOps.containsKey(permit.operation)||!authority.stillReserved(permit,t))return no(State.REFUSED);writeOps.put(permit.operation,Boolean.TRUE);}
            }
            ops.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)){revoke();return no(State.UNKNOWN);}
            if(k==Skill.LILY){if(!visiblePoint(s,a.position)||!authority.lilySettled(s,a,a.position,t,t+200)||!scope(s,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
                lily=new Lily(a.id,s,connection,a.position,t+200);return new Result(State.ARMED,0,true);}
            var second=survey(s,a,t);if(second==null||!survey.equals(second)||!h.equals(authority.powerH(s,t))){revoke();return no(State.UNKNOWN);}
            if(grant<=0){if(k==Skill.RETURN)lily=null;return new Result(State.EMPTY,0,lily!=null);}
            if(!authority.stillReserved(permit,t)||survey.target.actor.method_6032()!=survey.hp||survey.target.actor.method_6063()!=survey.max){revoke();return no(State.UNKNOWN);}
            survey.target.actor.method_6025(grant);float after=survey.target.actor.method_6032();var r=authority.settledHeal(s,permit,survey.hp,after,survey.max,t);
            if(r==null||r.observer==null||r.observer==permit.operation||r.observer==h.evaluator||r.permit!=permit||r.target!=survey.target.actor||r.tick!=t||r.hp!=survey.hp||r.after!=after
                ||r.max!=survey.max||r.grant!=grant||!r.exact||!r.noRainDishOrEcho||!scope(s,t)||!ally(s,survey.target,t)||survey.target.actor.field_13987!=survey.targetConnection
                ||survey.target.actor.method_6032()!=after||survey.target.actor.method_6063()!=survey.max||!NativeSeelDivingRescue.exactHeal(survey.hp,after,survey.max,grant)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            if(k==Skill.RETURN)lily=null;return new Result(State.HEALED,NativeHoothootDreamEater.milliFloor(after-survey.hp),lily!=null);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    void cueLily(int t){if(!live(t)||busy||lily==null)return;var l=lily;if(t>=l.until||l.connection!=priest.field_13987){lily=null;return;}
        try{var s=authority.current(server,world,priest,t);if(!scope(s,t)||!owned(s,t)||!l.scope.same(s)){lily=null;return;}
            if(t%10==0&&lastCue!=t&&ray(s,v(priest.method_33571()),l.center)){lastCue=t;world.method_14166(priest,class_2398.field_11207,false,l.center.x(),l.center.y(),l.center.z(),1,0,0,0,0);}}
        catch(RuntimeException|LinkageError ex){lily=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;lily=null;}}
}
