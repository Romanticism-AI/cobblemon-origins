package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF native periodic Spore Bed collective coordinator. No local per-caster independent healing loop. */
final class NativeShroomishSporeBed{
    static final int CAST=6,CD=160,LIFE=120,INTERVAL=40;
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,PLACED,UNKNOWN}
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,Object party,Object revision,boolean partyKnown,boolean grass){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&partyKnown&&revision!=null&&grass;}
        boolean sameCast(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&party==s.party;}
        boolean same(Scope s){return sameCast(s)&&revision==s.revision;}}
    record Action(UUID id,Object cue,Object evaluator,V point,boolean exclusive){boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&evaluator!=null&&evaluator==a.evaluator&&point.equals(a.point)&&exclusive&&a.exclusive;}}
    record Member(UUID account,class_3222 actor,Object session,Object life,NativeLitwickWicklight.Room room,Object party,Object revision,Object consent,boolean known,boolean authenticated,boolean consenting){}
    record Roster(Object evaluator,Object revision,boolean complete,List<Member> members){Roster{if(members!=null)members=List.copyOf(members);}}
    record Power(Object evaluator,int milliH){}
    record Target(Member member,Object connection,float hp,float max,V feet){}
    record Bed(UUID id,UUID owner,NativeShroomishSporeBed source,Scope scope,Object connection,V point,int start){int end(){return start+LIFE;}int due(int t){for(int n=1;n<=3;n++)if(start+n*INTERVAL>=t)return start+n*INTERVAL;return -1;}}
    record Survey(Bed bed,Scope scope,Roster roster,Power power,List<Target> targets){}
    record Permit(UUID id,Object operation,Bed bed,Member target,int t,float amount,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_3222 target,int tick,float before,float after,float max,float amount,boolean exactPeriodic,boolean noDirectProc){}
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        boolean exclusiveBank(Bank bank,int t);
        Action action(Scope s,Object cue,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        boolean reservePlacement(Scope s,Action a,int t,int until);
        boolean placed(Scope s,Action a,Bed bed,int t);
        Roster roster(Scope s,int t);
        Power powerH(Scope s,int t);
        Permit reserve(Bed bed,Scope s,Member m,int t,float grant);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Bed bed,Scope s,Permit p,int t,float before,float after,float max);
    }
    interface BankAuthority{
        /** Independent exact single-world callback, complete membership of all active admitted F057 beds and explicit arbitration semantics. */
        boolean admitted(Bank bank,MinecraftServer s,class_3218 w,int t);
        boolean strongestActivePolicy(Bank bank,int t);
    }
    private record Pending(Object cue,Scope scope,Action action,int due,Object connection){}
    private record Pick(ShroomishBedPulseBoard.Offer offer,Survey survey,Target target){}
    private record Prepared(Pick pick,Permit permit,float grant){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;
    private final Authority authority;private final ShroomishCombatCooldownLedger ledger;private final Bank bank;private Pending pending;private boolean busy,retired;private final IdentityHashMap<Object,Boolean> spent=new IdentityHashMap<>();
    private NativeShroomishSporeBed(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,Authority h,ShroomishCombatCooldownLedger l,Bank b){
        server=s;world=w;priest=p;admission=a;eligibility=e;authority=h;ledger=l;bank=b;}
    static NativeShroomishSporeBed candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,ShroomishCombatCooldownLedger l,UUID worldId,Bank b,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeShroomishSporeBed(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||b==null||!b.bound(s,w)||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||roots==null||catalog==null||!h.exclusiveBank(b,s.method_3780())
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F057 one-bank custody");
        return new NativeShroomishSporeBed(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),h,l,b);}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13974.method_14257()==class_1934.field_9216
        &&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest)&&authority.exclusiveBank(bank,t);}
    private boolean owned(Scope s,int t){if(!live(t)||s==null||!s.valid()||!s.same(authority.current(server,world,priest,t)))return false;var e=eligibility.observe(world,priest,t,s.root);
        return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F057".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private boolean loaded(Scope s,V a,V b){if(a==null||b==null||!a.valid()||!b.valid()||!s.room.contains(a)||!s.room.contains(b))return false;var border=world.method_8621();
        if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return false;
        for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean sight(Scope s,V a,V b){return loaded(s,a,b)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333;}
    private boolean free(Scope s,V p){if(!loaded(s,p,p))return false;var bp=class_2338.method_49637(p.x(),p.y(),p.z());return world.method_8320(bp).method_26218(world,bp).method_1110();}
    private boolean placement(Scope s,V p){var eye=v(priest.method_33571());return free(s,p)&&eye.distance2(p)<=81&&eye.distance2(p)>1e-12&&sight(s,eye,p);}
    private Scope current(Bed b,int t){if(b==null||b.source!=this||b.connection!=priest.field_13987||!live(t))return null;var s=authority.current(server,world,priest,t);return s!=null&&b.scope.sameCast(s)&&owned(s,t)&&free(s,b.point)?s:null;}
    private boolean definitelyGone(Bed b,int t){if(retired||!present(priest)||priest.field_13987!=b.connection)return true;var s=authority.current(server,world,priest,t);return s!=null&&s.valid()&&!b.scope.sameCast(s);}
    State cast(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||t>Integer.MAX_VALUE-CD||!bank.ready(t))return State.OFF;
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t))return State.REFUSED;
        busy=true;var conn=priest.field_13987;try{var s=authority.current(server,world,priest,t);if(!owned(s,t))return State.REFUSED;
            var a=authority.action(s,cue,step,t);if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.cue!=cue||a.evaluator==null||a.evaluator==cue||!a.exclusive||!placement(s,a.point)||!authority.accepted(s,a,cue,step,t))return State.REFUSED;
            var owner=priest.method_5667();long now=world.method_8510();if(!ledger.ready(owner,ShroomishCombatCooldownLedger.Lane.BED,now))return State.REFUSED;
            if(step==Step.AIM){pending=new Pending(cue,s,a,t+CAST,conn);return State.WINDUP;}
            var old=pending;pending=null;if(old.connection!=conn||!old.scope.sameCast(s)||!old.action.same(a)||spent.containsKey(cue)||spent.size()>=65536||!bank.canInstall(owner,a.id,t)||!authority.reservePlacement(s,a,t,t+LIFE))return State.REFUSED;
            spent.put(cue,Boolean.TRUE);var cd=ledger.reserve(owner,s.root,ShroomishCombatCooldownLedger.Lane.BED,now);if(cd==null||!ledger.retains(cd,now)||!owned(s,t)||!placement(s,a.point)||priest.field_13987!=conn){revoke();return State.UNKNOWN;}
            var bed=new Bed(a.id,owner,this,s,conn,a.point,t);if(!authority.placed(s,a,bed,t)||!bank.install(bed,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}return State.PLACED;
        }catch(IOException|RuntimeException|LinkageError e){revoke();return State.UNKNOWN;}finally{busy=false;}}
    private static boolean memberSame(Member a,Member b){return a!=null&&b!=null&&a.equals(b)&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.room==b.room&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent;}
    private Survey survey(Bed b,int t){var s=current(b,t);if(s==null)return null;var r=authority.roster(s,t);var h=authority.powerH(s,t);
        if(r==null||r.evaluator==null||r.revision!=s.revision||!r.complete||r.members==null||r.members.size()>128||h==null||h.evaluator==null||h.evaluator==r.evaluator||h.milliH<=0||h.milliH>1000000)return null;
        var ids=new HashSet<UUID>();var body=new IdentityHashMap<class_3222,Boolean>();var chosen=new TreeMap<UUID,Target>();var rows=new ArrayList<Member>(r.members);boolean self=false;
        for(var m:rows){if(m==null||m.account==null||m.account.equals(new UUID(0,0))||!m.known||m.party!=s.party||m.revision!=s.revision||!ids.add(m.account)||s.party==null&&!m.account.equals(b.owner))return null;
            if(m.account.equals(b.owner)){if(m.actor!=priest||m.session!=s.session||m.life!=s.life||!m.authenticated||m.room!=s.room)return null;self=true;}}
        if(!self)rows.add(new Member(b.owner,priest,s.session,s.life,s.room,s.party,s.revision,null,true,true,true));
        for(var m:rows){if(m.actor==null){if(m.authenticated)return null;continue;}if(!m.actor.method_5667().equals(m.account)||body.put(m.actor,Boolean.TRUE)!=null)return null;
            if(m.actor!=priest&&(!m.authenticated||!m.consenting||m.consent==null||m.room!=s.room||!m.actor.method_5805()||m.actor.method_31481()||m.actor.method_37908()!=world))continue;
            if(!present(m.actor)||m.session==null||m.life==null||admission.current(server,world,m.actor,t)!=m.session)return null;var feet=v(m.actor.method_19538());
            float hp=m.actor.method_6032(),max=m.actor.method_6063();if(!Float.isFinite(hp)||!Float.isFinite(max)||hp<=0||max<hp)return null;
            if(hp<max&&feet.distance2(b.point)<=9&&sight(s,b.point,v(m.actor.method_33571())))chosen.put(m.account,new Target(m,m.actor.field_13987,hp,max,feet));}
        return owned(s,t)?new Survey(b,s,r,h,List.copyOf(chosen.values())):null;}
    private static boolean sameSurvey(Survey a,Survey b){if(a==null||b==null||a.bed!=b.bed||!a.scope.same(b.scope)||a.roster.evaluator!=b.roster.evaluator||a.power.evaluator!=b.power.evaluator||a.power.milliH!=b.power.milliH||a.targets.size()!=b.targets.size()||a.roster.members.size()!=b.roster.members.size())return false;
        for(int i=0;i<a.roster.members.size();i++)if(!memberSame(a.roster.members.get(i),b.roster.members.get(i)))return false;
        for(int i=0;i<a.targets.size();i++){var x=a.targets.get(i);var y=b.targets.get(i);if(!memberSame(x.member,y.member)||x.connection!=y.connection||x.hp!=y.hp||x.max!=y.max||!x.feet.equals(y.feet))return false;}return true;}
    private static boolean competitive(Survey before,Survey after,UUID member){
        if(before==null||after==null||before.bed!=after.bed||!before.scope.same(after.scope)||before.roster.evaluator!=after.roster.evaluator||before.power.evaluator!=after.power.evaluator||before.power.milliH!=after.power.milliH||before.roster.members.size()!=after.roster.members.size())return false;
        for(int i=0;i<before.roster.members.size();i++)if(!memberSame(before.roster.members.get(i),after.roster.members.get(i)))return false;
        Target a=null,b=null;for(var q:before.targets)if(member.equals(q.member.account))a=q;for(var q:after.targets)if(member.equals(q.member.account))b=q;
        return a==null||b==null?a==b:memberSame(a.member,b.member)&&a.connection==b.connection&&a.hp==b.hp&&a.max==b.max&&a.feet.equals(b.feet);
    }
    private boolean retained(Survey check,Target target,int t){var s=current(check.bed,t);if(s==null||!check.scope.same(s)||!present(target.member.actor)||target.member.actor.field_13987!=target.connection||admission.current(server,world,target.member.actor,t)!=target.member.session||!v(target.member.actor.method_19538()).equals(target.feet)
        ||target.member.actor.method_6032()!=target.hp||target.member.actor.method_6063()!=target.max||!sight(s,check.bed.point,v(target.member.actor.method_33571())))return false;
        if(target.member.actor==priest)return target.member.life==s.life;var r=authority.roster(s,t);if(r==null||!r.complete||r.revision!=s.revision||r.members==null)return false;
        int n=0;for(var m:r.members)if(m!=null&&target.member.account.equals(m.account)){if(!memberSame(target.member,m))return false;n++;}return n==1;}
    static int nominal(int h){return h>0&&h<=1000000?(int)((long)h*18/100):0;}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;bank.remove(this);}}
    static final class Bank{
        private final MinecraftServer server;private final class_3218 world;private final BankAuthority host;private final Map<UUID,Bed> beds=new HashMap<>();private final Set<UUID> ids=new HashSet<>(),permitIds=new HashSet<>();private final IdentityHashMap<Object,Boolean> operations=new IdentityHashMap<>();private final ShroomishBedPulseBoard board=new ShroomishBedPulseBoard();
        private int clock=-1;private boolean busy,closed;
        Bank(boolean on,MinecraftServer s,class_3218 w,BankAuthority h){if(on&&(s==null||w==null||h==null||!s.method_18854()||w.method_8503()!=s))throw new IllegalArgumentException("missing complete F057 shared native bank");server=s;world=w;host=h;closed=!on;}
        boolean bound(MinecraftServer s,class_3218 w){return !closed&&server!=null&&server==s&&world==w;}
        private boolean nativeTick(int t){return !closed&&server!=null&&server.method_18854()&&server.method_3780()==t&&host.admitted(this,server,world,t)&&host.strongestActivePolicy(this,t);}
        boolean ready(int t){return !busy&&nativeTick(t)&&clock==t;}
        boolean canInstall(UUID owner,UUID id,int t){return ready(t)&&owner!=null&&id!=null&&!beds.containsKey(owner)&&!ids.contains(id)&&beds.size()<128&&ids.size()<65536;}
        boolean install(Bed b,int t){if(b==null||b.start!=t||b.source.bank!=this||!canInstall(b.owner,b.id,t)||b.source.current(b,t)==null)return false;ids.add(b.id);beds.put(b.owner,b);return true;}
        void remove(NativeShroomishSporeBed b){if(server!=null&&server.method_18854()&&!busy)beds.values().removeIf(x->x.source==b);}
        private boolean stop(){closed=true;beds.clear();return false;}
        boolean advance(int t){
            if(server==null||!server.method_18854()||busy||closed)return false;busy=true;
            try{if(!nativeTick(t)||t<clock||clock>=0&&t>clock+1)return stop();if(t==clock)return true;clock=t;
                for(var it=beds.values().iterator();it.hasNext();){var b=it.next();if(t>b.end()||b.source.definitelyGone(b,t)){it.remove();continue;}if(b.source.current(b,t)==null)return stop();}
                if(beds.values().stream().noneMatch(b->b.due(t)==t))return true;
                var offers=new ArrayList<ShroomishBedPulseBoard.Offer>();var picks=new IdentityHashMap<ShroomishBedPulseBoard.Offer,Pick>();var snapshots=new ArrayList<Survey>();
                for(var b:beds.values()){var q=b.source.survey(b,t);if(q==null||!sameSurvey(q,b.source.survey(b,t)))return stop();snapshots.add(q);int milli=nominal(q.power.milliH);if(milli<=0)continue;
                    for(var item:q.targets){var o=new ShroomishBedPulseBoard.Offer(b.id,b.owner,item.member.account,item.member.actor,item.connection,item.member.life,milli,b.due(t),b.due(t)==t);
                        offers.add(o);picks.put(o,new Pick(o,q,item));}}
                var selected=board.select(offers,t);if(selected==null)return stop();var pre=new ArrayList<Prepared>();
                for(var o:selected){var pick=picks.get(o);if(pick==null)return stop();var b=pick.survey.bed;var trg=pick.target;int hp=NativeHoothootDreamEater.milliCeil(trg.hp),max=NativeHoothootDreamEater.milliFloor(trg.max);
                    if(hp<=0||max<hp)return stop();if(max==hp)continue;float grant=NativeSeelDivingRescue.healFloat(Math.min(o.milli(),max-hp),trg.hp,trg.max);if(grant<=0)continue;
                    var p=b.source.authority.reserve(b,pick.survey.scope,trg.member,t,grant);if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==b||p.bed!=b||p.target!=trg.member||p.t!=t||p.amount!=grant||!p.exclusive||permitIds.size()>=65536||!permitIds.add(p.id)||operations.put(p.operation,Boolean.TRUE)!=null||!b.source.authority.stillReserved(p,t))return stop();
                    pre.add(new Prepared(pick,p,grant));}
                for(var q:snapshots)if(!sameSurvey(q,q.bed.source.survey(q.bed,t)))return stop();
                for(var z:pre){var pick=z.pick;var q=pick.survey;var trg=pick.target;var player=trg.member.actor;var source=q.bed.source;
                    if(!nativeTick(t)||!source.retained(q,trg,t)||!source.authority.stillReserved(z.permit,t))return stop();
                    for(var competitor:snapshots)if(!competitive(competitor,competitor.bed.source.survey(competitor.bed,t),trg.member.account))return stop();
                    player.method_6025(z.grant);float after=player.method_6032();var receipt=source.authority.settled(q.bed,q.scope,z.permit,t,trg.hp,after,trg.max);
                    if(!NativeSeelDivingRescue.exactHeal(trg.hp,after,trg.max,z.grant)||receipt==null||receipt.observer==null||receipt.observer==z.permit.operation||receipt.observer==q.roster.evaluator||receipt.permit!=z.permit||receipt.target!=player||receipt.tick!=t||receipt.before!=trg.hp||receipt.after!=after||receipt.max!=trg.max||receipt.amount!=z.grant||!receipt.exactPeriodic||!receipt.noDirectProc||after<=trg.hp||!board.paid(pick.offer,t))return stop();}
                beds.values().removeIf(b->t>=b.end());return true;
            }catch(RuntimeException|LinkageError e){return stop();}finally{busy=false;}}
    }
}
