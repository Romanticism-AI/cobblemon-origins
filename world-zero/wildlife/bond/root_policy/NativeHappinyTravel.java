package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F074 one visible area, 20%H and actual 12% pace for 40t, consenting allies only. */
final class NativeHappinyTravel{
 enum State{OFF,REFUSED,WINDUP,PACED,UNKNOWN}
 record Input(UUID id,Object cue,V center,int milliH,Object evaluator){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&center!=null&&center.valid()&&milliH>0&&milliH<=1_000_000&&evaluator!=null&&evaluator!=cue;} boolean same(Input a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&center.equals(a.center)&&milliH==a.milliH&&evaluator==a.evaluator;}}
 record Recipient(class_3222 actor,Object session,Object life,Object party,Object revision,Object consent,Object room,boolean eligible,boolean outsideScriptedAttack){}
 record Admission(boolean complete,Recipient recipient){}
 record Receipt(Object observer,Object operation,Input input,Recipient target,int tick,float before,float after,float max,float grant,boolean noProc){}
 interface Authority{
    NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
    boolean complete(NativeSouthernDirect.Scope s,int t);
    Input input(NativeSouthernDirect.Scope s,Object cue,int t,boolean finish);
    boolean accepted(NativeSouthernDirect.Scope s,Input input,int t,boolean finish);
    Admission recipient(NativeSouthernDirect.Scope s,class_3222 p,int t);
    Object reserve(NativeSouthernDirect.Scope s,Input input,Recipient target,NativeStage33ClassPaceBank bank,NativeStage33ClassPaceBank.Seat seat,float grant,int t);
    NativeStage33ClassPaceBank pace(NativeSouthernDirect.Scope s,int t);
    boolean exactPace(NativeSouthernDirect.Scope s,Recipient target,NativeStage33ClassPaceBank bank,int t);
    boolean retained(Object operation,int t);
    Receipt settled(NativeSouthernDirect.Scope s,Input input,Recipient target,Object operation,int t,float before,float after,float max,float grant);
 }
 record Pending(NativeSouthernDirect.Scope scope,Input input,int due,Object connection){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility.PrivateAdmission admission;private final NativeRootBondEligibility eligibility;private final SouthernDirectCooldownLedger ledger;private final Authority authority;
 private NativeSouthernDirect.Scope bound;private Object connection;private Pending pending;private NativeStage33ClassPaceBank pace;private int last=-1;private boolean busy,retired;
 private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());private final Set<UUID> ids=new HashSet<>();
 private NativeHappinyTravel(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,NativeRootBondEligibility e,SouthernDirectCooldownLedger l,Authority h){server=s;world=w;actor=p;admission=a;eligibility=e;ledger=l;authority=h;}
 static NativeHappinyTravel candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission a,Authority h,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
    if(!on)return new NativeHappinyTravel(null,null,null,null,null,null,null);
    if(s==null||w==null||p==null||a==null||h==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F074 Travel Care custody");
    return new NativeHappinyTravel(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,a),l,h);}
 private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-400&&present(actor);}
 private boolean scope(NativeSouthernDirect.Scope s,int t){
    if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.HAPPINY||!s.same(authority.current(server,world,actor,t))||admission.current(server,world,actor,t)!=s.session()||!authority.complete(s,t))return false;
    var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.PRIEST&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F074".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private boolean loaded(NativeSouthernDirect.Scope s,V a,V b,double extra){
    var lo=new V(Math.min(a.x(),b.x())-extra,Math.min(a.y(),b.y())-extra,Math.min(a.z(),b.z())-extra);var hi=new V(Math.max(a.x(),b.x())+extra,Math.max(a.y(),b.y())+extra,Math.max(a.z(),b.z())+extra);
    if(!s.room().contains(lo)||!s.room().contains(hi))return false;var border=world.method_8621();
    if(!border.method_35317(lo.x(),lo.z())||!border.method_35317(hi.x(),hi.z())||!border.method_35317(lo.x(),hi.z())||!border.method_35317(hi.x(),lo.z()))return false;
    for(int x=(int)Math.floor(lo.x())>>4;x<=((int)Math.floor(hi.x())>>4);x++)for(int z=(int)Math.floor(lo.z())>>4;z<=((int)Math.floor(hi.z())>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
 private boolean ray(NativeSouthernDirect.Scope s,V a,V b){return loaded(s,a,b,0)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private boolean legal(NativeSouthernDirect.Scope s,V p){if(p==null||!p.valid()||Math.abs(p.y()-Math.rint(p.y()))>1e-8||!loaded(s,p,new V(p.x(),p.y()+2,p.z()),.3))return false;
    var g=NativePiplupTideSlide.nativeGround(world,actor);int x=(int)Math.floor(p.x()),z=(int)Math.floor(p.z()),y=(int)Math.rint(p.y());return g.dryAir(x,y,z)&&g.dryAir(x,y+1,z)&&g.drySupport(x,y-1,z);}
 private boolean visible(NativeSouthernDirect.Scope s,V p){var eye=v(actor.method_33571());return legal(s,p)&&eye.distance2(p)<=81&&ray(s,eye,new V(p.x(),p.y()+.1,p.z()));}
 private static boolean same(Recipient a,Recipient b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.room==b.room&&a.eligible==b.eligible&&a.outsideScriptedAttack==b.outsideScriptedAttack;}
 private Recipient eligible(NativeSouthernDirect.Scope s,class_3222 p,int t){
    var q=authority.recipient(s,p,t);if(q==null||!q.complete)throw new IllegalStateException("incomplete patch ally classifier");var a=q.recipient;if(a==null||!a.eligible||!a.outsideScriptedAttack)return null;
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
 record Prepared(Recipient target,NativeStage33ClassPaceBank.Seat seat,Object operation,float before,float max,float grant){}
 private void clear(){if(pace!=null&&bound!=null)pace.retireDonor(NativeStage33ClassPaceBank.Source.F074_TRAVEL,actor,bound.session());pace=null;bound=null;connection=null;pending=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;
   try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}
    if(t==last)return pace!=null;last=t;var p=authority.pace(s,t);if(p==null||pace!=null&&pace!=p||!p.advance(t)){clear();return false;}pace=p;return true;
   }catch(RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
 State cast(Object cue,int t,boolean finish){if(!live(t)||busy||cue==null||!advance(t))return State.OFF;
   if(pending!=null&&t>pending.due)pending=null;if(!finish&&pending!=null||finish&&(pending==null||pending.input.cue!=cue||pending.due!=t))return State.REFUSED;busy=true;
   try{var s=authority.current(server,world,actor,t);var a=authority.input(s,cue,t,finish);
    if(!scope(s,t)||a==null||!a.valid()||a.cue!=cue||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish)||!visible(s,a.center)||authority.pace(s,t)!=pace)return State.REFUSED;
    long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,SouthernDirectCooldownLedger.Lane.TRAVEL_CARE,now))return State.REFUSED;
    if(!finish){if(cues.contains(cue)||ids.contains(a.id))return State.REFUSED;pending=new Pending(s,a,t+6,connection);return State.WINDUP;}
    var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||cues.size()>=65536||ids.size()>=65536||cues.contains(cue)||ids.contains(a.id))return State.REFUSED;
    var targets=survey(s,a.center,3,t);if(targets==null||targets.isEmpty()||!equal(targets,survey(s,a.center,3,t)))return State.REFUSED;
    var prepared=new ArrayList<Prepared>();
    for(var recipient:targets){var attr=recipient.actor.method_5996(class_5134.field_23719);if(attr==null||!authority.exactPace(s,recipient,pace,t))return State.REFUSED;
      var seat=new NativeStage33ClassPaceBank.Seat(world,actor,recipient.actor,s.session(),s.life(),s.profile(),recipient.session,recipient.life,recipient.party,recipient.revision,recipient.consent,recipient.room,attr);
      if(!pace.canOffer(NativeStage33ClassPaceBank.Source.F074_TRAVEL,seat,12,t))return State.REFUSED;
      float before=recipient.actor.method_6032(),max=recipient.actor.method_6063();int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);
      if(hp<=0||cap<hp)return State.REFUSED;float grant=NativeSeelDivingRescue.healFloat(amount(a.milliH,20,cap-hp),before,max);
      var op=authority.reserve(s,a,recipient,pace,seat,grant,t);
      if(op==null||op==cue||op==a.evaluator||ops.size()>=65536||!ops.add(op)||!authority.retained(op,t))return State.REFUSED;
      prepared.add(new Prepared(recipient,seat,op,before,max,grant));}
    ids.add(a.id);cues.add(cue);var cd=ledger.reserve(own,s.root(),SouthernDirectCooldownLedger.Lane.TRAVEL_CARE,now);
    if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish)||!visible(s,a.center)||authority.pace(s,t)!=pace||!equal(targets,survey(s,a.center,3,t))){retired=true;clear();return State.UNKNOWN;}
    for(var q:prepared){var recipient=q.target;var p=recipient.actor;
      if(!scope(s,t)||!same(recipient,eligible(s,p,t))||!inside(v(p.method_19538()),a.center,3)||!ray(s,new V(a.center.x(),a.center.y()+.1,a.center.z()),v(p.method_33571()))||p.method_6032()!=q.before||p.method_6063()!=q.max||!authority.retained(q.operation,t)||!authority.exactPace(s,recipient,pace,t)||!pace.canOffer(NativeStage33ClassPaceBank.Source.F074_TRAVEL,q.seat,12,t)){retired=true;clear();return State.UNKNOWN;}
      if(q.grant>0)p.method_6025(q.grant);float after=p.method_6032();var r=authority.settled(s,a,recipient,q.operation,t,q.before,after,q.max,q.grant);
      if(r==null||r.observer==null||r.observer==cue||r.observer==q.operation||r.observer==a.evaluator||r.operation!=q.operation||r.input!=a||!same(r.target,recipient)||r.tick!=t||r.before!=q.before||r.after!=after||r.max!=q.max||r.grant!=q.grant||!r.noProc||(q.grant>0?!NativeSeelDivingRescue.exactHeal(q.before,after,q.max,q.grant):after!=q.before)||after!=p.method_6032()||q.max!=p.method_6063()||!scope(s,t)||!authority.retained(q.operation,t)||!authority.exactPace(s,recipient,pace,t)){retired=true;clear();return State.UNKNOWN;}
      var result=pace.apply(NativeStage33ClassPaceBank.Source.F074_TRAVEL,q.seat,12,t);
      if(result!=NativeStage33ClassPaceBank.Result.APPLIED&&result!=NativeStage33ClassPaceBank.Result.KEPT||!scope(s,t)||!same(recipient,eligible(s,p,t))||!authority.retained(q.operation,t)||!ledger.retains(cd,now)){retired=true;clear();return State.UNKNOWN;}}
    return State.PACED;
   }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return State.UNKNOWN;}finally{busy=false;}}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
