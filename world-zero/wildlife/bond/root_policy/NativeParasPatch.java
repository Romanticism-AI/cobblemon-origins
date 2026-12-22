package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F087 native area healing; one global per-recipient pulse window across approved patch owners. */
final class NativeParasPatch{
 enum Skill{PATCH(8,200,SouthernDirectCooldownLedger.Lane.SPORE_PATCH),BLOOM(13,400,SouthernDirectCooldownLedger.Lane.FUNGAL_BLOOM);
   final int cast,cd;final SouthernDirectCooldownLedger.Lane lane;Skill(int c,int d,SouthernDirectCooldownLedger.Lane l){cast=c;cd=d;lane=l;}}
 enum State{OFF,REFUSED,WINDUP,PLACED,HEALED,CONSUMED,UNKNOWN}
 record Input(UUID id,Object cue,Skill skill,V point,int milliH,Object evaluator){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(skill==Skill.PATCH?point!=null&&point.valid():point==null)&&milliH>0&&milliH<=1_000_000&&evaluator!=null&&evaluator!=cue;} boolean same(Input a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&Objects.equals(point,a.point)&&milliH==a.milliH&&evaluator==a.evaluator;}}
 record Recipient(class_3222 actor,Object session,Object life,Object party,Object revision,Object consent,Object room,boolean eligible){}
 record Admission(boolean complete,Recipient recipient){}
 record Receipt(Object observer,Object operation,Input input,Recipient target,int tick,int ordinal,float before,float after,float max,float grant,boolean noProc){}
 interface Authority{
    NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
    boolean complete(NativeSouthernDirect.Scope s,int t);
    Input input(NativeSouthernDirect.Scope s,Object cue,Skill skill,int t,boolean finish);
    boolean accepted(NativeSouthernDirect.Scope s,Input input,int t,boolean finish);
    Admission recipient(NativeSouthernDirect.Scope s,class_3222 p,int t);
    Object reserve(NativeSouthernDirect.Scope s,Input input,Recipient target,int ordinal,float grant,int t);
    boolean retained(Object operation,int t);
    Receipt settled(NativeSouthernDirect.Scope s,Input input,Recipient target,Object operation,int ordinal,int t,float before,float after,float max,float grant);
 }
 record Patch(Input input,V center,int begin){}
 record Pending(NativeSouthernDirect.Scope scope,Input input,Patch old,int due,Object connection){}
 static final class PulseWindow{
    private final Map<UUID,Long> leases=new HashMap<>();
    boolean ready(UUID recipient,long tick){return recipient!=null&&tick>=0&&tick<=Long.MAX_VALUE-40&&tick>=leases.getOrDefault(recipient,0L);}
    boolean reserve(UUID recipient,long tick){if(!ready(recipient,tick))return false;leases.entrySet().removeIf(e->e.getValue()<=tick);if(leases.size()>=65536)return false;leases.put(recipient,tick+40);return true;}
 }
 // All candidate instances in one native world share one bank, naturally empty after restart because no patches are restored.
 private static final Map<class_3218,PulseWindow> WINDOWS=new WeakHashMap<>();
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final SouthernDirectCooldownLedger ledger;private final Authority authority;private final PulseWindow window;
 private NativeSouthernDirect.Scope bound;private Object connection;private Pending pending;private Patch patch;private int last=-1,lastHealed;private boolean busy,retired;
 private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> ids=new HashSet<>();
 private NativeParasPatch(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,SouthernDirectCooldownLedger l,Authority h,PulseWindow b){server=s;world=w;actor=p;admission=a;eligibility=e;ledger=l;authority=h;window=b;}
 static NativeParasPatch candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
    if(!on)return new NativeParasPatch(null,null,null,null,null,null,null,null);
    if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F087 patch custody");
    PulseWindow win; synchronized(WINDOWS){win=WINDOWS.computeIfAbsent(w,k->new PulseWindow());}return new NativeParasPatch(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),l,h,win);}
 private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-400&&present(actor);}
 private boolean scope(NativeSouthernDirect.Scope s,int t){
    if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.PARAS||!s.same(authority.current(server,world,actor,t))||admission.current(server,world,actor,t)!=s.session()||!authority.complete(s,t))return false;
    var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F087".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private boolean loaded(NativeSouthernDirect.Scope s,V a,V b,double extra){
    var lo=new V(Math.min(a.x(),b.x())-extra,Math.min(a.y(),b.y())-extra,Math.min(a.z(),b.z())-extra);var hi=new V(Math.max(a.x(),b.x())+extra,Math.max(a.y(),b.y())+extra,Math.max(a.z(),b.z())+extra);
    if(!s.room().contains(lo)||!s.room().contains(hi))return false;var border=world.method_8621();
    if(!border.method_35317(lo.x(),lo.z())||!border.method_35317(hi.x(),hi.z())||!border.method_35317(lo.x(),hi.z())||!border.method_35317(hi.x(),lo.z()))return false;
    for(int x=(int)Math.floor(lo.x())>>4;x<=((int)Math.floor(hi.x())>>4);x++)for(int z=(int)Math.floor(lo.z())>>4;z<=((int)Math.floor(hi.z())>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
 private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,a,b,0)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private boolean legal(NativeSouthernDirect.Scope s,V p){if(p==null||!p.valid()||Math.abs(p.y()-Math.rint(p.y()))>1e-8||!loaded(s,p,new V(p.x(),p.y()+2,p.z()),.3))return false;
    var g=NativePiplupTideSlide.nativeGround(world,actor);int x=(int)Math.floor(p.x()),z=(int)Math.floor(p.z()),y=(int)Math.rint(p.y());return g.dryAir(x,y,z)&&g.dryAir(x,y+1,z)&&g.drySupport(x,y-1,z);}
 private boolean visible(NativeSouthernDirect.Scope s,V p){var eye=v(actor.method_33571());return legal(s,p)&&eye.distance2(p)<=100&&ray(s,eye,new V(p.x(),p.y()+.1,p.z()));}
 private static boolean same(Recipient a,Recipient b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.room==b.room&&a.eligible==b.eligible;}
 private Recipient eligible(NativeSouthernDirect.Scope s,class_3222 p,int t){
    var q=authority.recipient(s,p,t);if(q==null||!q.complete)throw new IllegalStateException("incomplete patch ally classifier");var a=q.recipient;if(a==null||!a.eligible)return null;
    if(!present(p)||a.actor!=p||a.session==null||a.life==null||a.room!=s.room().generation()||admission.current(server,world,p,t)!=a.session||(p==actor?(a.session!=s.session()||a.life!=s.life()):(a.party==null||a.revision==null||a.consent==null)))throw new IllegalStateException("invalid admitted recipient");
    return a;}
 static boolean inside(V p,V c,double r){return p!=null&&c!=null&&p.valid()&&c.valid()&&Math.abs(p.y()-c.y())<=1.5&&Math.hypot(p.x()-c.x(),p.z()-c.z())<=r;}
 private List<Recipient> survey(NativeSouthernDirect.Scope s,V center,double radius,int t){
    if(!loaded(s,center,center,radius))return null;var region=new class_238(center.x()-radius,center.y()-1.5,center.z()-radius,center.x()+radius,center.y()+3.3,center.z()+radius);
    var players=new ArrayList<class_3222>();players.add(actor);for(var any:world.method_8333(actor,region,x->x instanceof class_3222))players.add((class_3222)any);
    var out=new TreeMap<UUID,Recipient>();var source=new V(center.x(),center.y()+.1,center.z());
    for(var p:players){if(!inside(v(p.method_19538()),center,radius)||!ray(s,source,v(p.method_33571())))continue;var a=eligible(s,p,t);if(a==null)continue;if(out.putIfAbsent(p.method_5667(),a)!=null||out.size()>64)return null;}
    return List.copyOf(out.values());}
 private static boolean equal(List<Recipient> a,List<Recipient> b){if(a==null||b==null||a.size()!=b.size())return false;for(int i=0;i<a.size();i++)if(!same(a.get(i),b.get(i)))return false;return true;}
 static int amount(int milliH,int pct,int missing){return milliH>0&&milliH<=1_000_000&&missing>0?(int)Math.min(missing,(long)milliH*pct/100):0;}
 private boolean heal(NativeSouthernDirect.Scope s,Input input,V center,double radius,int pct,int ordinal,int t){
    lastHealed=0;var candidates=survey(s,center,radius,t);if(candidates==null||!equal(candidates,survey(s,center,radius,t)))return false;long now=world.method_8510();
    for(var a:candidates){if(!scope(s,t)||!same(a,eligible(s,a.actor,t))||!inside(v(a.actor.method_19538()),center,radius)||!ray(s,new V(center.x(),center.y()+.1,center.z()),v(a.actor.method_33571())))return false;
        float before=a.actor.method_6032(),max=a.actor.method_6063();int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);
        float grant=NativeSeelDivingRescue.healFloat(amount(input.milliH,pct,cap-hp),before,max);if(grant<=0)continue;if(ordinal>0&&!window.ready(a.actor.method_5667(),now))continue;
        var op=authority.reserve(s,input,a,ordinal,grant,t);if(op==null||op==input.cue||op==input.evaluator||ops.size()>=65536||!ops.add(op)||!authority.retained(op,t)||!scope(s,t)||!same(a,eligible(s,a.actor,t))||before!=a.actor.method_6032()||max!=a.actor.method_6063()||world.method_8510()!=now)return false;
        if(ordinal>0&&!window.reserve(a.actor.method_5667(),now))return false;
        a.actor.method_6025(grant);float after=a.actor.method_6032();var r=authority.settled(s,input,a,op,ordinal,t,before,after,max,grant);
        if(r==null||r.observer==null||r.observer==op||r.observer==input.evaluator||r.operation!=op||r.input!=input||!same(r.target,a)||r.tick!=t||r.ordinal!=ordinal||r.before!=before||r.after!=after||r.max!=max||r.grant!=grant||!r.noProc||!NativeSeelDivingRescue.exactHeal(before,after,max,grant)||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!scope(s,t)||!authority.retained(op,t))return false;lastHealed++;}
    return true;}
 private void emit(NativeSouthernDirect.Scope s,V center,int t){
    var recipients=survey(s,center,2.6,t);if(recipients==null)return;var seen=new HashSet<UUID>();
    var players=new ArrayList<class_3222>();players.add(actor);for(var a:recipients)players.add(a.actor);
    for(var p:players){if(!seen.add(p.method_5667()))continue;var eye=v(p.method_33571());for(int i=0;i<12;i++){double angle=i*Math.PI/6;var q=new V(center.x()+2.6*Math.cos(angle),center.y()+.12,center.z()+2.6*Math.sin(angle));if(eye.distance2(q)<=144&&ray(s,eye,q))world.method_14166(p,class_2398.field_11219,false,q.x(),q.y(),q.z(),1,0,0,0,0);}}
 }
 record Share(NativeParasPatch original,NativeSouthernDirect.Scope scope,Patch patch,class_3222 target){}
 boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
 Share share(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,class_3222 target,int t){
    if(server!=s||world!=w||actor!=p||expected==null||target==null||!advance(t)||bound==null||!bound.same(expected)||patch==null||!present(target)||!inside(v(target.method_19538()),patch.center,2.6)||!ray(bound,new V(patch.center.x(),patch.center.y()+.1,patch.center.z()),v(target.method_33571())))return null;
    var a=eligible(bound,target,t);return a==null?null:new Share(this,bound,patch,target);}
 boolean still(Share old,NativeSouthernDirect.Scope s,int t){if(old==null)return false;var n=share(server,world,actor,s,old.target,t);return n!=null&&n.original==old.original&&n.scope.same(old.scope)&&n.patch==old.patch&&n.target==old.target;}
 private void clear(){bound=null;connection=null;pending=null;patch=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;
    try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}
        if(t==last)return true;last=t;if(patch!=null){var p=patch;int age=t-p.begin;if(!legal(s,p.center)||age>120){patch=null;return true;}
            if(age%10==0)emit(s,p.center,t);if(age>0&&age%40==0){if(!heal(s,p.input,p.center,2.6,34,age/40,t)){retired=true;clear();return false;}if(age==120)patch=null;}}
        return true;}catch(RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
 State cast(Object cue,Skill k,int t,boolean finish){if(!live(t)||busy||cue==null||k==null||!advance(t))return State.OFF;
    if(pending!=null&&t>pending.due)pending=null;if(!finish&&pending!=null||finish&&(pending==null||pending.input.cue!=cue||pending.input.skill!=k||pending.due!=t))return State.REFUSED;busy=true;
    try{var s=authority.current(server,world,actor,t);var a=authority.input(s,cue,k,t,finish);
        if(!scope(s,t)||a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.input(s,cue,k,t,finish))||!authority.accepted(s,a,t,finish)||k==Skill.PATCH&&!visible(s,a.point))return State.REFUSED;
        long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,k.lane,now))return State.REFUSED;
        if(!finish){if(cues.contains(cue)||ids.contains(a.id))return State.REFUSED;pending=new Pending(s,a,patch,t+k.cast,connection);return State.WINDUP;}
        var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||old.old!=patch||cues.size()>=65536||ids.size()>=65536||!cues.add(cue)||!ids.add(a.id))return State.REFUSED;
        boolean has=patch!=null;var center=k==Skill.PATCH?a.point:has?patch.center:v(actor.method_19538());if(!visible(s,center))return State.REFUSED;
        var cd=ledger.reserve(own,s.root(),k.lane,now);if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.input(s,cue,k,t,finish))||!authority.accepted(s,a,t,finish)||!visible(s,center)){retired=true;clear();return State.UNKNOWN;}
        if(k==Skill.PATCH){patch=new Patch(a,center,t);emit(s,center,t);return State.PLACED;}patch=null;if(!heal(s,a,center,has?3.5:2,has?65:50,0,t)){retired=true;clear();return State.UNKNOWN;}return lastHealed>0?State.HEALED:State.CONSUMED;
    }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return State.UNKNOWN;}finally{busy=false;}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
