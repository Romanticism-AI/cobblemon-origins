package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F077: one exact ordinary native debuff removal and real capped heal; independently exclusive Purifying Salt ward. */
final class NativeNacliBrineDraw{
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,DRAWN,UNKNOWN}
    record Result(State state,int pct,float grant,String removed,boolean ward){}
    record Party(Object party,Object revision,boolean known){boolean valid(){return party!=null&&revision!=null&&known;}boolean same(Party p){return p!=null&&valid()&&p.valid()&&party==p.party&&revision==p.revision;}}
    record Target(class_3222 actor,Object session,Object life,Object room,Object party,Object revision,Object consent,boolean consenting){}
    record Power(Object evaluator,int milliH){boolean valid(){return evaluator!=null&&milliH>0&&milliH<=1_000_000;}boolean same(Power p){return p!=null&&valid()&&p.valid()&&evaluator==p.evaluator&&milliH==p.milliH;}}
    record Origin(UUID id,Object observer,Object operation,int priority,boolean ordinary,boolean purgable,boolean bossOrScript){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&observer!=null&&operation!=null&&observer!=operation&&priority>=0&&!(bossOrScript&&(ordinary||purgable));}
        boolean same(Origin b){return b!=null&&valid()&&b.valid()&&id.equals(b.id)&&observer==b.observer&&operation==b.operation&&priority==b.priority&&ordinary==b.ordinary&&purgable==b.purgable&&bossOrScript==b.bossOrScript;}}
    record Effect(class_6880<class_1291> type,class_1293 instance,class_2520 serialized,String key,Origin origin,boolean eligible){}
    record Statuses(List<Effect> all,Effect pick){}
    record Pending(NativeSouthernDirect.Scope scope,Target target,Party party,Object cue,Object ownerConnection,Object targetConnection,int due){}
    record Receipt(Object observer,Object operation,Object cue,Target target,int tick,Effect removed,float hp,float after,float max,float grant,SouthernSupportWardBank.Head ward,boolean exactNoOtherStatus,boolean noProc){}
    interface Authority{
        NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Party party(NativeSouthernDirect.Scope s,int t);
        Target target(NativeSouthernDirect.Scope s,Object cue,Step step,int t);
        boolean accepted(NativeSouthernDirect.Scope s,Target target,Object cue,Step step,int t);
        boolean complete(NativeSouthernDirect.Scope s,Target target,int t); // exact ordinary-vs-boss native taxonomy including hidden effects; no Sifter alternate
        Origin classify(NativeSouthernDirect.Scope s,Target target,class_6880<class_1291> key,class_1293 exact,int t);
        Power power(NativeSouthernDirect.Scope s,int t);
        boolean exclusive(NativeSouthernDirect.Scope s,Target target,SouthernSupportWardBank bank,int t);
        Object reserve(NativeSouthernDirect.Scope s,Target target,Object cue,Effect remove,float grant,int t);
        boolean stillReserved(Object operation,int t);
        Receipt settled(NativeSouthernDirect.Scope s,Target target,Object cue,Object operation,int tick,Effect removed,float hp,float after,float max,float grant,SouthernSupportWardBank.Head ward);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 priest;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final SouthernDirectCooldownLedger ledger;private final NacliPurifyCooldownLedger purify;private final SouthernSupportWardBank bank;
    private Pending pending;private boolean busy,retired;private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),operations=Collections.newSetFromMap(new IdentityHashMap<>());
    private NativeNacliBrineDraw(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,Authority h,SouthernDirectCooldownLedger l,NacliPurifyCooldownLedger pair,SouthernSupportWardBank b){server=s;world=w;priest=p;admission=a;eligibility=e;authority=h;ledger=l;purify=pair;bank=b;}
    static NativeNacliBrineDraw candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,NacliPurifyCooldownLedger pair,SouthernSupportWardBank bank,UUID worldId,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeNacliBrineDraw(null,null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||h==null||l==null||pair==null||!l.boundWorld(worldId)||!pair.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F077 native cleanse custody");
        return new NativeNacliBrineDraw(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),h,l,pair,bank);}
    private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&present(priest);}
    private boolean owner(NativeSouthernDirect.Scope s,int t){if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.NACLI||!s.same(authority.current(server,world,priest,t))||admission.current(server,world,priest,t)!=s.session())return false;
        var e=eligibility.observe(world,priest,t,s.root());return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F077".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static boolean same(Target a,Target b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.room==b.room&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.consenting==b.consenting;}
    private boolean target(NativeSouthernDirect.Scope s,Party party,Target a,Object cue,Step step,int t){
        if(!owner(s,t)||party==null||!party.valid()||!party.same(authority.party(s,t))||a==null||a.actor==priest||!present(a.actor)||a.session==null||a.life==null||a.room!=s.room().generation()||a.revision!=party.revision||a.party!=party.party||a.consent==null||!a.consenting||admission.current(server,world,a.actor,t)!=a.session||!same(a,authority.target(s,cue,step,t))||!authority.accepted(s,a,cue,step,t)||!authority.complete(s,a,t))return false;
        var e=v(priest.method_33571());var q=v(a.actor.method_33571());if(!s.room().contains(e)||!s.room().contains(q)||e.distance2(q)>100)return false;
        var border=world.method_8621();if(!border.method_35317(e.x(),e.z())||!border.method_35317(q.x(),q.z()))return false;
        for(int x=(int)Math.floor(Math.min(e.x(),q.x()))>>4;x<=((int)Math.floor(Math.max(e.x(),q.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(e.z(),q.z()))>>4;z<=((int)Math.floor(Math.max(e.z(),q.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
        return world.method_17742(new class_3959(priest.method_33571(),a.actor.method_33571(),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,priest)).method_17783()==class_239.class_240.field_1333&&e.equals(v(priest.method_33571()))&&q.equals(v(a.actor.method_33571()));}
    static boolean reviewedKey(String key){return Set.of("minecraft:slowness","minecraft:poison","minecraft:weakness","minecraft:mining_fatigue","minecraft:blindness","minecraft:nausea").contains(key);}
    static boolean hidden(class_2520 tag){return !(tag instanceof class_2487 c)||c.method_10541().contains("hidden_effect");}
    private Statuses statuses(NativeSouthernDirect.Scope s,Target a,int t){
        var nativeMap=a.actor.method_6088();if(nativeMap==null||nativeMap.size()>64)return null;var list=new ArrayList<Effect>();var ids=new HashSet<UUID>();var observed=Collections.newSetFromMap(new IdentityHashMap<class_1293,Boolean>());
        for(var entry:nativeMap.entrySet()){
            var k=entry.getKey();var effect=entry.getValue();if(k==null||effect==null||effect.method_5579()!=k||!observed.add(effect)||k.method_40230().isEmpty())return null;
            var key=k.method_40230().orElseThrow().method_29177().toString();var origin=authority.classify(s,a,k,effect,t);if(origin==null||!origin.valid()||!ids.add(origin.id))return null;
            var raw=effect.method_5582();if(!(raw instanceof class_2487 c))return null;
            boolean eligible=reviewedKey(key)&&effect.method_5584()>0&&!effect.method_48559()&&!hidden(c)&&origin.ordinary&&origin.purgable&&!origin.bossOrScript;
            list.add(new Effect(k,effect,c.method_10553(),key,origin,eligible));}
        list.sort(Comparator.comparing(Effect::key));Effect best=null;
        for(var e:list)if(e.eligible&&(best==null||e.origin.priority>best.origin.priority||e.origin.priority==best.origin.priority&&e.origin.id.compareTo(best.origin.id)<0))best=e;
        return new Statuses(List.copyOf(list),best);}
    private static boolean sameEffect(Effect a,Effect b){return a==null||b==null?a==b:a.type==b.type&&a.instance==b.instance&&a.serialized.equals(b.serialized)&&a.key.equals(b.key)&&a.origin.same(b.origin)&&a.eligible==b.eligible;}
    private static boolean sameStatuses(Statuses a,Statuses b){if(a==null||b==null||a.all.size()!=b.all.size()||!sameEffect(a.pick,b.pick))return false;
        for(int i=0;i<a.all.size();i++)if(!sameEffect(a.all.get(i),b.all.get(i)))return false;return true;}
    private static boolean afterStatus(Statuses prior,Statuses current,Effect remove){
        if(prior==null||current==null)return false;var expected=prior.all.stream().filter(e->e!=remove).toList();
        if(expected.size()!=current.all.size())return false;for(int i=0;i<expected.size();i++)if(!sameEffect(expected.get(i),current.all.get(i)))return false;return true;}
    static int pct(boolean removed){return removed?40:55;}
    private SouthernSupportWardBank.Seat seat(NativeSouthernDirect.Scope s,Target a){return new SouthernSupportWardBank.Seat(a.actor.method_5667(),priest.method_5667(),world,a.actor,a.session,a.life,priest,s.session(),s.life(),s.bond(),s.profile(),s.room().generation(),a.party,a.revision,a.consent);}
    private static Result no(State s){return new Result(s,0,0,null,false);}
    Result draw(Object cue,int t,Step step){
        if(!live(t)||busy||cue==null||step==null||t>Integer.MAX_VALUE-240)return no(State.OFF);
        if(pending!=null&&t>pending.due)pending=null;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t))return no(State.REFUSED);
        busy=true;SouthernSupportWardBank.Head unsettled=null;
        try{var s=authority.current(server,world,priest,t);var p=authority.party(s,t);var a=authority.target(s,cue,step,t);if(!target(s,p,a,cue,step,t))return no(State.REFUSED);
            long now=world.method_8510();var owner=priest.method_5667();var recipient=a.actor.method_5667();if(!ledger.ready(owner,SouthernDirectCooldownLedger.Lane.BRINE_DRAW,now))return no(State.REFUSED);
            if(step==Step.AIM){if(cues.size()>=65536||cues.contains(cue))return no(State.REFUSED);pending=new Pending(s,a,p,cue,priest.field_13987,a.actor.field_13987,t+8);return no(State.WINDUP);}
            var old=pending;pending=null;if(!old.scope.same(s)||!old.party.same(p)||!same(old.target,a)||old.ownerConnection!=priest.field_13987||old.targetConnection!=a.actor.field_13987||!cues.add(cue))return no(State.REFUSED);
            var scan=statuses(s,a,t);var power=authority.power(s,t);if(scan==null||power==null||!power.valid()||power.evaluator==cue||!sameStatuses(scan,statuses(s,a,t)))return no(State.REFUSED);
            var selected=scan.pick;float hp=a.actor.method_6032(),max=a.actor.method_6063();int before=NativeHoothootDreamEater.milliCeil(hp),cap=NativeHoothootDreamEater.milliFloor(max);
            int pct=pct(selected!=null);int amount=(int)Math.min(Math.max(0,cap-before),(long)power.milliH*pct/100);float grant=NativeSeelDivingRescue.healFloat(amount,hp,max);if(hp<=0||!Float.isFinite(hp)||!Float.isFinite(max)||max<hp||selected==null&&grant<=0)return no(State.REFUSED);
            boolean ward=selected!=null&&purify.ready(owner,recipient,NacliPurifyCooldownLedger.Lane.PURIFY,now);var seat=seat(s,a);
            int wardAmount=SouthernSupportWardBank.wardUnits(power.milliH,25);
            if(ward&&(wardAmount<=0||!authority.exclusive(s,a,bank,t)||!bank.canInstall(seat,t)))return no(State.REFUSED);
            var op=authority.reserve(s,a,cue,selected,grant,t);if(op==null||op==cue||op==power.evaluator||operations.size()>=65536||!operations.add(op)||!authority.stillReserved(op,t))return no(State.REFUSED);
            var cd=ledger.reserve(owner,s.root(),SouthernDirectCooldownLedger.Lane.BRINE_DRAW,now);
            var salt=ward?purify.reserve(owner,recipient,s.root(),NacliPurifyCooldownLedger.Lane.PURIFY,now):null;
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||ward&&(salt==null||!purify.retains(salt,now))||!target(s,p,a,cue,step,t)||!power.same(authority.power(s,t))||!sameStatuses(scan,statuses(s,a,t))||hp!=a.actor.method_6032()||max!=a.actor.method_6063()||!authority.stillReserved(op,t)){retired=true;return no(State.UNKNOWN);}
            if(selected!=null){if(a.actor.method_6112(selected.type)!=selected.instance||!a.actor.method_6016(selected.type)||a.actor.method_6112(selected.type)!=null||!afterStatus(scan,statuses(s,a,t),selected)||hp!=a.actor.method_6032()||max!=a.actor.method_6063()){retired=true;return no(State.UNKNOWN);}}
            if(grant>0)a.actor.method_6025(grant);float after=a.actor.method_6032();
            if(grant>0?!NativeSeelDivingRescue.exactHeal(hp,after,max,grant):after!=hp){retired=true;return no(State.UNKNOWN);}
            SouthernSupportWardBank.Head head=null;
            if(ward){if(!authority.exclusive(s,a,bank,t)){retired=true;return no(State.UNKNOWN);}
                var installed=bank.install(seat,SouthernSupportWardBank.Source.PURIFY,cue,wardAmount,t);if(installed==SouthernSupportWardBank.Install.REFUSED){retired=true;return no(State.UNKNOWN);}
                head=bank.exact(seat,t);if(head==null){retired=true;return no(State.UNKNOWN);}if(installed==SouthernSupportWardBank.Install.APPLIED)unsettled=head;}
            var r=authority.settled(s,a,cue,op,t,selected,hp,after,max,grant,head);
            if(r==null||r.observer==null||r.observer==op||r.observer==power.evaluator||r.operation!=op||r.cue!=cue||!same(a,r.target)||r.tick!=t||r.removed!=selected||r.hp!=hp||r.after!=after||r.max!=max||r.grant!=grant||r.ward!=head||!r.exactNoOtherStatus||!r.noProc||!target(s,p,a,cue,step,t)||!afterStatus(scan,statuses(s,a,t),selected)||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!ledger.retains(cd,now)||ward&&(!purify.retains(salt,now)||bank.exact(seat,t)!=head)){retired=true;return no(State.UNKNOWN);}
            unsettled=null;return new Result(State.DRAWN,pct,grant,selected==null?null:selected.key,ward);
        }catch(IOException|RuntimeException|LinkageError ex){retired=true;pending=null;return no(State.UNKNOWN);}finally{if(unsettled!=null)bank.discard(unsettled);busy=false;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&priest==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
