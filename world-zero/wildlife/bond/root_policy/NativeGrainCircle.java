package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F077 exact virtual radius3/60t zone; one first pulse heal and immutable ordinary status-linked DoT entry snapshot. */
final class NativeGrainCircle{
 enum State{OFF,REFUSED,WINDUP,PLACED,HEALED,UNKNOWN}
 record Input(UUID id,Object cue,V center,int milliH,Object evaluator){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&center!=null&&center.valid()&&milliH>0&&milliH<=1_000_000&&evaluator!=null&&evaluator!=cue;} boolean same(Input a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&center.equals(a.center)&&milliH==a.milliH&&evaluator==a.evaluator;}}
 record Recipient(class_3222 actor,Object session,Object life,Object party,Object revision,Object consent,Object room,boolean eligible){}
 record Admission(boolean complete,Recipient recipient){}
 record DotStatus(class_6880<class_1291> type,class_1293 instance,Object provenance,int amplifier,boolean ordinary,boolean scripted){}
 record DotSnapshot(boolean complete,List<DotStatus> statuses){}
 record DotHit(UUID id,Object operation,class_1282 source,Recipient recipient,DotStatus status,int tick,boolean exactOrdinary){
   boolean same(DotHit d){return d!=null&&id!=null&&!id.equals(new UUID(0,0))&&id.equals(d.id)&&operation!=null&&operation==d.operation&&source==d.source&&NativeGrainCircle.same(recipient,d.recipient)&&sameStatus(status,d.status)&&tick==d.tick&&exactOrdinary&&d.exactOrdinary;}}
 record Presence(Recipient recipient,List<DotStatus> dots){}
 record Protected(NativeGrainCircle issuer,Patch patch,Presence presence,DotHit hit){}
 record Receipt(Object observer,Object operation,Input input,Recipient target,int tick,int ordinal,float before,float after,float max,float grant,boolean noProc){}
 interface Authority{
    NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
    boolean complete(NativeSouthernDirect.Scope s,int t);
    Input input(NativeSouthernDirect.Scope s,Object cue,int t,boolean finish);
    boolean accepted(NativeSouthernDirect.Scope s,Input input,int t,boolean finish);
    Admission recipient(NativeSouthernDirect.Scope s,class_3222 p,int t);
    DotSnapshot dots(NativeSouthernDirect.Scope s,Recipient target,int t);
    boolean currentDot(NativeSouthernDirect.Scope s,Recipient target,DotStatus exact,int t);
    DotHit dotHit(NativeSouthernDirect.Scope s,Recipient target,class_1282 src,int t);
    boolean exclusiveDot(NativeSouthernDirect.Scope s,Protected p,int t);
    Object reserve(NativeSouthernDirect.Scope s,Input input,Recipient target,int ordinal,float grant,int t);
    boolean retained(Object operation,int t);
    Receipt settled(NativeSouthernDirect.Scope s,Input input,Recipient target,Object operation,int ordinal,int t,float before,float after,float max,float grant);
 }
 record Patch(Input input,NativeSouthernDirect.Scope scope,int begin,SouthernDirectCooldownLedger.Reservation cooldown){}
 record Pending(NativeSouthernDirect.Scope scope,Input input,int due,Object connection){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final SouthernDirectCooldownLedger ledger;private final Authority authority;
 private NativeSouthernDirect.Scope bound;private Object connection;private Pending pending;private Patch patch;private int last=-1;private final Map<UUID,Presence> presentNow=new HashMap<>();private final Set<UUID> everEntered=new HashSet<>();private boolean busy,retired;
 private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> ids=new HashSet<>(),seen=new HashSet<>();
 private NativeGrainCircle(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,SouthernDirectCooldownLedger l,Authority h){server=s;world=w;actor=p;admission=a;eligibility=e;ledger=l;authority=h;}
 static NativeGrainCircle candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
    if(!on)return new NativeGrainCircle(null,null,null,null,null,null,null);
    if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F077 Grain Circle custody");
    return new NativeGrainCircle(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),l,h);}
 private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-400&&present(actor);}
 private boolean scope(NativeSouthernDirect.Scope s,int t){
    if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.NACLI||!s.same(authority.current(server,world,actor,t))||admission.current(server,world,actor,t)!=s.session()||!authority.complete(s,t))return false;
    var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F077".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private boolean loaded(NativeSouthernDirect.Scope s,V a,V b,double extra){
    var lo=new V(Math.min(a.x(),b.x())-extra,Math.min(a.y(),b.y())-extra,Math.min(a.z(),b.z())-extra);var hi=new V(Math.max(a.x(),b.x())+extra,Math.max(a.y(),b.y())+extra,Math.max(a.z(),b.z())+extra);
    if(!s.room().contains(lo)||!s.room().contains(hi))return false;var border=world.method_8621();
    if(!border.method_35317(lo.x(),lo.z())||!border.method_35317(hi.x(),hi.z())||!border.method_35317(lo.x(),hi.z())||!border.method_35317(hi.x(),lo.z()))return false;
    for(int x=(int)Math.floor(lo.x())>>4;x<=((int)Math.floor(hi.x())>>4);x++)for(int z=(int)Math.floor(lo.z())>>4;z<=((int)Math.floor(hi.z())>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
 private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,a,b,0)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private boolean legal(NativeSouthernDirect.Scope s,V p){if(p==null||!p.valid()||Math.abs(p.y()-Math.rint(p.y()))>1e-8||!loaded(s,p,new V(p.x(),p.y()+2,p.z()),.3))return false;
    var g=NativePiplupTideSlide.nativeGround(world,actor);int x=(int)Math.floor(p.x()),z=(int)Math.floor(p.z()),y=(int)Math.rint(p.y());return g.dryAir(x,y,z)&&g.dryAir(x,y+1,z)&&g.drySupport(x,y-1,z);}
 private boolean visible(NativeSouthernDirect.Scope s,V p){var eye=v(actor.method_33571());return legal(s,p)&&eye.distance2(p)<=64&&ray(s,eye,new V(p.x(),p.y()+.1,p.z()));}
 private static boolean same(Recipient a,Recipient b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.room==b.room&&a.eligible==b.eligible;}
 private Recipient eligible(NativeSouthernDirect.Scope s,class_3222 p,int t){
    var q=authority.recipient(s,p,t);if(q==null||!q.complete)throw new IllegalStateException("incomplete patch ally classifier");var a=q.recipient;if(a==null||!a.eligible)return null;
    if(p==actor||!present(p)||a.actor!=p||a.session==null||a.life==null||a.room!=s.room().generation()||admission.current(server,world,p,t)!=a.session||(p==actor?(a.session!=s.session()||a.life!=s.life()):(a.party==null||a.revision==null||a.consent==null)))throw new IllegalStateException("invalid admitted recipient");
    return a;}
 static boolean inside(V p,V c,double r){return p!=null&&c!=null&&p.valid()&&c.valid()&&Math.abs(p.y()-c.y())<=1.5&&Math.hypot(p.x()-c.x(),p.z()-c.z())<=r;}
 private List<Recipient> survey(NativeSouthernDirect.Scope s,V center,double radius,int t){
    if(!loaded(s,center,center,radius))return null;var region=new class_238(center.x()-radius,center.y()-1.5,center.z()-radius,center.x()+radius,center.y()+3.3,center.z()+radius);
    var players=new ArrayList<class_3222>();for(var any:world.method_8333(actor,region,x->x instanceof class_3222))players.add((class_3222)any);
    var out=new TreeMap<UUID,Recipient>();var source=new V(center.x(),center.y()+.1,center.z());
    for(var p:players){if(!inside(v(p.method_19538()),center,radius)||!ray(s,source,v(p.method_33571())))continue;var a=eligible(s,p,t);if(a==null)continue;if(out.putIfAbsent(p.method_5667(),a)!=null||out.size()>64)return null;}
    return List.copyOf(out.values());}
 private static boolean equal(List<Recipient> a,List<Recipient> b){if(a==null||b==null||a.size()!=b.size())return false;for(int i=0;i<a.size();i++)if(!same(a.get(i),b.get(i)))return false;return true;}
 static int amount(int milliH,int pct,int missing){return milliH>0&&milliH<=1_000_000&&missing>0?(int)Math.min(missing,(long)milliH*pct/100):0;}
 private static boolean sameStatus(DotStatus a,DotStatus b){return a!=null&&b!=null&&a.type==b.type&&a.instance==b.instance&&a.provenance==b.provenance&&a.amplifier==b.amplifier&&a.ordinary==b.ordinary&&a.scripted==b.scripted;}
 private List<DotStatus> snapshot(NativeSouthernDirect.Scope s,Recipient a,int t){
    var proof=authority.dots(s,a,t);if(proof==null||!proof.complete||proof.statuses==null||proof.statuses.size()>64)return null;
    var actual=a.actor.method_6088();if(actual.size()!=proof.statuses.size())return null;var seen=Collections.newSetFromMap(new IdentityHashMap<class_6880<class_1291>,Boolean>());var out=new ArrayList<DotStatus>();
    for(var e:proof.statuses){if(e==null||e.type==null||e.instance==null||e.instance.method_5579()!=e.type||actual.get(e.type)!=e.instance||e.instance.method_5578()!=e.amplifier||!seen.add(e.type))return null;if(e.ordinary&&!e.scripted){if(e.provenance==null||!(e.instance.method_5582() instanceof class_2487 raw)||NativeNacliBrineDraw.hidden(raw)||!authority.currentDot(s,a,e,t))return null;out.add(e);}}
    return List.copyOf(out);}
 private boolean entrySurvey(NativeSouthernDirect.Scope s,Patch p,int t){
    var targets=survey(s,p.input.center,3,t);if(targets==null||!equal(targets,survey(s,p.input.center,3,t)))return false;
    var in=new HashSet<UUID>();for(var a:targets){var u=a.actor.method_5667();in.add(u);var old=presentNow.get(u);if(old!=null){if(!same(old.recipient,a))return false;continue;}
        if(everEntered.contains(u))continue;if(everEntered.size()>=128||!everEntered.add(u))return false;var dots=snapshot(s,a,t);if(dots==null)return false;presentNow.put(u,new Presence(a,dots));}
    presentNow.keySet().removeIf(u->!in.contains(u));return true;}
 private boolean heal(NativeSouthernDirect.Scope s,Patch p,int ordinal,int t){
    var candidates=survey(s,p.input.center,3,t);if(candidates==null||!equal(candidates,survey(s,p.input.center,3,t)))return false;long now=world.method_8510();
    for(var a:candidates){var u=a.actor.method_5667();if(seen.contains(u))continue;if(seen.size()>=128||!seen.add(u))return false;
        if(!scope(s,t)||!same(a,eligible(s,a.actor,t))||!inside(v(a.actor.method_19538()),p.input.center,3)||!ray(s,new V(p.input.center.x(),p.input.center.y()+.1,p.input.center.z()),v(a.actor.method_33571())))return false;
        float before=a.actor.method_6032(),max=a.actor.method_6063();int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);float grant=NativeSeelDivingRescue.healFloat(amount(p.input.milliH,25,cap-hp),before,max);if(grant<=0)continue;
        var op=authority.reserve(s,p.input,a,ordinal,grant,t);if(op==null||op==p.input.cue||op==p.input.evaluator||ops.size()>=65536||!ops.add(op)||!authority.retained(op,t)||!scope(s,t)||!same(a,eligible(s,a.actor,t))||before!=a.actor.method_6032()||max!=a.actor.method_6063()||world.method_8510()!=now)return false;
        a.actor.method_6025(grant);float after=a.actor.method_6032();var r=authority.settled(s,p.input,a,op,ordinal,t,before,after,max,grant);
        if(r==null||r.observer==null||r.observer==op||r.observer==p.input.evaluator||r.operation!=op||r.input!=p.input||!same(r.target,a)||r.tick!=t||r.ordinal!=ordinal||r.before!=before||r.after!=after||r.max!=max||r.grant!=grant||!r.noProc||!NativeSeelDivingRescue.exactHeal(before,after,max,grant)||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!scope(s,t)||!authority.retained(op,t))return false;}
    return true;}
 private void emit(NativeSouthernDirect.Scope s,Patch p,int t){var people=new ArrayList<class_3222>();people.add(actor);for(var x:presentNow.values())people.add(x.recipient.actor);var sent=new HashSet<UUID>();for(var player:people){if(!sent.add(player.method_5667()))continue;var eye=v(player.method_33571());for(int i=0;i<12;i++){double angle=i*Math.PI/6;var q=new V(p.input.center.x()+3*Math.cos(angle),p.input.center.y()+.12,p.input.center.z()+3*Math.sin(angle));if(eye.distance2(q)<=144&&ray(s,eye,q))world.method_14166(player,class_2398.field_11207,false,q.x(),q.y(),q.z(),1,0,0,0,0);}}}
 private void clearPatch(){patch=null;seen.clear();everEntered.clear();presentNow.clear();}
 private void clear(){bound=null;connection=null;pending=null;clearPatch();}
 Protected protection(class_3222 victim,class_1282 src,int t){
    if(!live(t)||busy||last!=t||patch==null||t>=patch.begin+60||victim==null||src==null||!scope(patch.scope,t))return null;
    var p=presentNow.get(victim.method_5667());if(p==null||p.recipient.actor!=victim||!same(p.recipient,eligible(patch.scope,victim,t))||!inside(v(victim.method_19538()),patch.input.center,3)||!ray(patch.scope,new V(patch.input.center.x(),patch.input.center.y()+.1,patch.input.center.z()),v(victim.method_33571())))return null;
    var a=authority.dotHit(patch.scope,p.recipient,src,t);if(a==null||!a.same(a)||a.source!=src||a.tick!=t||!same(p.recipient,a.recipient)||a.operation==patch.input.cue)return null;
    if(p.dots.stream().noneMatch(x->sameStatus(x,a.status))||victim.method_6088().get(a.status.type)!=a.status.instance||a.status.instance.method_5578()!=a.status.amplifier||!authority.currentDot(patch.scope,p.recipient,a.status,t))return null;
    var result=new Protected(this,patch,p,a);return authority.exclusiveDot(patch.scope,result,t)?result:null;}
 boolean still(Protected p,class_3222 victim,class_1282 source,int t){var current=protection(victim,source,t);return p!=null&&current!=null&&p.issuer==this&&current.patch==p.patch&&current.presence==p.presence&&current.hit.same(p.hit);}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;
    try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}
        if(t==last)return true;last=t;if(patch!=null){var p=patch;int age=t-p.begin;if(age>60||!p.scope.same(s)||!ledger.retains(p.cooldown,world.method_8510())){clearPatch();return true;}if(!entrySurvey(s,p,t)){retired=true;clear();return false;}
            if(age%10==0)emit(s,p,t);if(age>0&&age%20==0&&!heal(s,p,age/20,t)){retired=true;clear();return false;}if(age==60)clearPatch();}
        return true;}catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
 State cast(Object cue,int t,boolean finish){if(!live(t)||busy||cue==null||!advance(t))return State.OFF;
    if(pending!=null&&t>pending.due)pending=null;if(!finish&&(pending!=null||patch!=null)||finish&&(pending==null||pending.input.cue!=cue||pending.due!=t))return State.REFUSED;busy=true;
    try{var s=authority.current(server,world,actor,t);var a=authority.input(s,cue,t,finish);
        if(!scope(s,t)||a==null||!a.valid()||a.cue!=cue||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish)||!visible(s,a.center))return State.REFUSED;
        long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,SouthernDirectCooldownLedger.Lane.GRAIN_CIRCLE,now))return State.REFUSED;
        if(!finish){if(cues.contains(cue)||ids.contains(a.id))return State.REFUSED;pending=new Pending(s,a,t+9,connection);return State.WINDUP;}
        var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||cues.size()>=65536||ids.size()>=65536||!cues.add(cue)||!ids.add(a.id))return State.REFUSED;
        var candidates=survey(s,a.center,3,t);if(candidates==null||!equal(candidates,survey(s,a.center,3,t)))return State.REFUSED;
        var cd=ledger.reserve(own,s.root(),SouthernDirectCooldownLedger.Lane.GRAIN_CIRCLE,now);if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish)||!visible(s,a.center)||!equal(candidates,survey(s,a.center,3,t))){retired=true;clear();return State.UNKNOWN;}
        clearPatch();patch=new Patch(a,s,t,cd);if(!entrySurvey(s,patch,t)){retired=true;clear();return State.UNKNOWN;}emit(s,patch,t);return State.PLACED;
    }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return State.UNKNOWN;}finally{busy=false;}}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
 boolean worldBound(MinecraftServer s,class_3218 w){return !retired&&server==s&&world==w&&s!=null;}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
