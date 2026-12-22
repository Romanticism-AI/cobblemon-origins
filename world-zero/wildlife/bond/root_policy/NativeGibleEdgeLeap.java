package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F072 low swept leap with one stock server position receipt and first eligible impact. */
final class NativeGibleEdgeLeap{
 enum State{OFF,REFUSED,WINDUP,BLOCKED,MOVED,HIT,UNKNOWN}
 record Input(UUID id,Object cue,int milliB,Object evaluator){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue;} boolean same(Input a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&milliB==a.milliB&&evaluator==a.evaluator;}}
 record Target(PokemonEntity e,UUID entity,UUID pokemon,NativeSouthernDirect.Kind kind,V at){}
 record Plan(V start,V end,Target target,boolean crosses,int pct){}
 record Permit(UUID id,Object op,Input input,Plan plan,class_1282 source,float amount,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,int tick,float amount,boolean accepted,boolean dragon,boolean noProc){}
 record Witness(NativeSouthernDirect.Scope scope,Input input,V origin,float yaw,TideSlidePolicy.Box body,NativeTeleportReceipt.State transport,NativeGibleFissureLine.Shared line){}
 record Pending(Witness witness,int due){}
 record LeapMark(Target target,int until){}
 record Chomp(NativeGibleEdgeLeap original,NativeSouthernDirect.Scope scope,LeapMark mark,boolean bonus){}
 interface Authority{
    NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
    Input input(NativeSouthernDirect.Scope s,Object cue,int t,boolean finish);
    boolean accepted(NativeSouthernDirect.Scope s,Input input,int t,boolean finish);
    boolean exclusive(NativeSouthernDirect.Scope s,NativeGibleFissureLine line,int t);
    NativeSouthernDirect.Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
    Permit reserve(NativeSouthernDirect.Scope s,Input input,Plan plan,class_1282 damage,float amount,int t);
    boolean retained(Permit permit,int t);
    Receipt settled(NativeSouthernDirect.Scope s,Permit permit,NativeWildDamageEvidence.Evidence field,boolean did,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeGibleFissureLine line;private final NativeTeleportReceipt transport;
 private NativeSouthernDirect.Scope bound;private Object connection;private Pending pending;private LeapMark mark;private boolean busy,retired;private int last=-1;
 private final Set<UUID> ids=new HashSet<>(),permits=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeGibleEdgeLeap(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeGibleFissureLine f,NativeTeleportReceipt r){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;line=f;transport=r;}
 static NativeGibleEdgeLeap candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission e,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeGibleFissureLine f,Path roots,Path catalog)throws IOException{
    if(!on)return new NativeGibleEdgeLeap(null,null,null,null,null,null,null,null);
    if(s==null||w==null||p==null||e==null||a==null||l==null||!l.boundWorld(worldId)||f==null||!f.boundLedger(l)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F072 native leap custody");
    return new NativeGibleEdgeLeap(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,e),a,l,f,NativeTeleportReceipt.exact());}
 boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-140&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private boolean scope(NativeSouthernDirect.Scope s,int t){if(!live(t)||busy&&connection!=actor.field_13987||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.GIBLE||!s.same(authority.current(server,world,actor,t))||!authority.exclusive(s,line,t))return false;
    var o=eligibility.observe(world,actor,t,s.root());return o.role()==PlayerClass.ROGUE&&o.decision().reason()==Reason.BASE_ELIGIBLE&&"F072".equals(o.decision().family())&&o.ownership()!=null&&o.ownership().session()==s.session();}
 private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private static TideSlidePolicy.Box body(class_1297 e){var b=e.method_5829();return new TideSlidePolicy.Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);}
 private Witness witness(Object cue,int t,boolean finish){if(!live(t)||!ground())return null;var s=authority.current(server,world,actor,t);if(!scope(s,t))return null;
    var a=authority.input(s,cue,t,finish);if(a==null||!a.valid()||a.cue!=cue||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish))return null;
    var r=transport.read(actor.field_13987);var b=body(actor);var o=v(actor.method_19538());float yaw=actor.method_36454();var f=line.snapshot(server,world,actor,s,t);
    if(!NativeTeleportReceipt.idle(r)||f==null||!b.valid()||!o.valid()||!Float.isFinite(yaw)||Math.abs(o.y()-Math.rint(o.y()))>1e-8||b.x1()-b.x0()>.75||b.z1()-b.z0()>.75||b.y1()-b.y0()<1.7||b.y1()-b.y0()>2.1)return null;
    return new Witness(s,a,o,yaw,b,r,f);}
 private boolean same(Witness a,Witness b,int t){return a!=null&&b!=null&&a.scope.same(b.scope)&&a.input.same(b.input)&&a.origin.equals(b.origin)&&a.yaw==b.yaw&&a.body.equals(b.body)&&NativeTeleportReceipt.sameIdle(a.transport,b.transport)&&line.still(a.line,b.scope,t)&&line.still(b.line,b.scope,t);}
 private static TideSlidePolicy.Box shift(TideSlidePolicy.Box b,double x,double y,double z){return new TideSlidePolicy.Box(b.x0()+x,b.y0()+y,b.z0()+z,b.x1()+x,b.y1()+y,b.z1()+z);}
 private static TideSlidePolicy.Box union(TideSlidePolicy.Box a,TideSlidePolicy.Box b){return new TideSlidePolicy.Box(Math.min(a.x0(),b.x0()),Math.min(a.y0(),b.y0()),Math.min(a.z0(),b.z0()),Math.max(a.x1(),b.x1()),Math.max(a.y1(),b.y1()),Math.max(a.z1(),b.z1()));}
 private static class_238 mc(TideSlidePolicy.Box b){return new class_238(b.x0(),b.y0(),b.z0(),b.x1(),b.y1(),b.z1());}
 private boolean loaded(NativeSouthernDirect.Scope s,TideSlidePolicy.Box b){
    if(!s.room().contains(new V(b.x0(),b.y0(),b.z0()))||!s.room().contains(new V(b.x1(),b.y1(),b.z1())))return false;var border=world.method_8621();
    for(double x:new double[]{b.x0(),b.x1()})for(double z:new double[]{b.z0(),b.z1()})if(!border.method_35317(x,z))return false;
    for(int x=((int)Math.floor(b.x0()))-1;x<=(int)Math.floor(b.x1())+1;x++)for(int z=((int)Math.floor(b.z0()))-1;z<=(int)Math.floor(b.z1())+1;z++)if(world.method_14178().method_21730(x>>4,z>>4)==null)return false;return true;}
 private boolean ray(NativeSouthernDirect.Scope s,V a,V b){var box=new TideSlidePolicy.Box(Math.min(a.x(),b.x())-.001,Math.min(a.y(),b.y())-.001,Math.min(a.z(),b.z())-.001,Math.max(a.x(),b.x())+.001,Math.max(a.y(),b.y())+.001,Math.max(a.z(),b.z())+.001);
    return loaded(s,box)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private boolean dry(NativeSouthernDirect.Scope s,TideSlidePolicy.Box b,int floor){if(!loaded(s,b)||world.method_20812(actor,mc(b)).iterator().hasNext())return false;
    var g=NativePiplupTideSlide.nativeGround(world,actor);for(int x=(int)Math.floor(b.x0());x<=(int)Math.floor(Math.nextDown(b.x1()));x++)for(int z=(int)Math.floor(b.z0());z<=(int)Math.floor(Math.nextDown(b.z1()));z++){
        if(!g.drySupport(x,floor-1,z))return false;for(int y=floor;y<=(int)Math.floor(Math.nextDown(b.y1()));y++)if(!g.dryAir(x,y,z))return false;}return true;}
 private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
    var p=e.getPokemon();return p!=null&&p.getEntity()==e&&p.getUuid()!=null&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
 private Target contact(NativeSouthernDirect.Scope s,PokemonEntity e,V attackOrigin,int t){if(!wild(e))return null;var b=body(e);
    var at=NativeBeldumPolarity.nearest(attackOrigin,new Body(new V(b.x0(),b.y0(),b.z0()),new V(b.x1(),b.y1(),b.z1())));var k=authority.classify(s,e,t);
    return at==null||k==null||k==NativeSouthernDirect.Kind.UNKNOWN||k==NativeSouthernDirect.Kind.EXCLUDED||!ray(s,attackOrigin,at)?null:new Target(e,e.method_5667(),e.getPokemon().getUuid(),k,at);}
 private static boolean sameTarget(Target a,Target b){return a!=null&&b!=null&&a.e==b.e&&a.entity.equals(b.entity)&&a.pokemon.equals(b.pokemon)&&a.kind==b.kind;}
 private Plan route(Witness w,int t){double r=Math.toRadians(w.yaw),dx=-Math.sin(r),dz=Math.cos(r),last=0;var s=w.scope;var o=w.origin;var ground=NativePiplupTideSlide.nativeGround(world,actor);int floor=(int)Math.rint(o.y());if(!dry(s,w.body,floor)||!ground.collisionFree(w.body))return null;
    Target impact=null;
    for(int i=1;i<=40;i++){double d=i/10d,prior=last,arc=.45*Math.sin(Math.PI*d/4),old=.45*Math.sin(Math.PI*prior/4);
        var sweep=union(shift(w.body,dx*prior,old,dz*prior),shift(w.body,dx*d,arc,dz*d));
        if(!dry(s,sweep,floor))break;
        var landing=shift(w.body,dx*d,0,dz*d);if(!dry(s,landing,floor))break;
        var candidates=world.method_8333(actor,mc(union(sweep,landing)),e->e instanceof class_1309&&e.method_5805());
        if(!candidates.isEmpty()){if(candidates.size()!=1||!(candidates.getFirst() instanceof PokemonEntity e))break;
            var eye=new V(o.x()+dx*prior,o.y()+1.3,o.z()+dz*prior);impact=contact(s,e,eye,t);break;}
        if(!ground.collisionFree(landing))break;last=d;}
    var end=new V(o.x()+dx*last,o.y(),o.z()+dz*last);
    if(last<=0)return null;boolean crossing=w.line.line()!=null&&GibleLeapCrossing.crosses(o,end,w.line.line().ends());
    int pct=impact==null?0:105;if(crossing&&impact!=null){var b=body(impact.e);var near=NativeBeldumPolarity.nearest(end,new Body(new V(b.x0(),b.y0(),b.z0()),new V(b.x1(),b.y1(),b.z1())));if(near!=null&&end.distance2(near)<=2.25)pct+=25;}
    return new Plan(o,end,impact,crossing,pct);}
 private void clear(){pending=null;bound=null;connection=null;mark=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}try{var s=authority.current(server,world,actor,t);
    if(!scope(s,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}last=t;if(mark!=null&&(t>=mark.until||!wild(mark.target.e)))mark=null;return true;}catch(RuntimeException|LinkageError ex){retired=true;clear();return false;}}
 State begin(Object cue,int t){if(!live(t)||busy||!advance(t))return State.OFF;if(pending!=null&&t<=pending.due)return State.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,false);if(w==null||ids.contains(w.input.id)||cues.contains(cue)||!ledger.ready(actor.method_5667(),SouthernDirectCooldownLedger.Lane.EDGE_LEAP,world.method_8510())||route(w,t)==null)return State.REFUSED;pending=new Pending(w,t+5);return State.WINDUP;}catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return State.UNKNOWN;}finally{busy=false;}}
 State finish(Object cue,int t){if(!live(t)||busy||!advance(t))return State.OFF;var p=pending;if(p==null||p.due!=t||p.witness.input.cue!=cue)return State.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,true);if(!same(p.witness,w,t)||ids.size()>=65536||cues.size()>=65536||ids.contains(w.input.id)||cues.contains(cue))return State.REFUSED;
        var route=route(w,t);if(route==null)return State.BLOCKED;var a=w.input;Permit permit=null;float amount=0;class_1282 src=null;
        if(route.target!=null){double exact=(double)a.milliB*route.pct/100000;amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return State.REFUSED;
            permit=authority.reserve(w.scope,a,route,src,amount,t);if(permit==null||permit.id==null||permit.op==null||permit.op==cue||permit.input!=a||permit.plan!=route||permit.source!=src||permit.amount!=amount||permit.tick!=t||!permit.exclusive||permits.size()>=65536||!permits.add(permit.id)||ops.size()>=65536||!ops.add(permit.op)||!authority.retained(permit,t))return State.REFUSED;}
        long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,SouthernDirectCooldownLedger.Lane.EDGE_LEAP,now)||!same(w,witness(cue,t,true),t)||!route.equals(route(w,t)))return State.REFUSED;
        ids.add(a.id);cues.add(cue);var cd=ledger.reserve(own,w.scope.root(),SouthernDirectCooldownLedger.Lane.EDGE_LEAP,now);
        if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!same(w,witness(cue,t,true),t)||!route.equals(route(w,t))){retired=true;clear();return State.UNKNOWN;}
        var end=route.end;if(!end.equals(route.start)){actor.method_5859(end.x(),end.y(),end.z());var sent=transport.read(actor.field_13987);
            if(!NativePiplupTideSlideWriter.arrived(new TideSlidePolicy.V(end.x(),end.y(),end.z()),new TideSlidePolicy.V(v(actor.method_19538()).x(),v(actor.method_19538()).y(),v(actor.method_19538()).z()))||!NativeTeleportReceipt.issued(w.transport,sent,new TideSlidePolicy.V(end.x(),end.y(),end.z()))){retired=true;clear();return State.UNKNOWN;}}
        if(route.target==null)return State.MOVED;
        var e=route.target.e;var actual=contact(w.scope,e,new V(end.x(),end.y()+1.3,end.z()),t);
        if(!scope(w.scope,t)||!sameTarget(route.target,actual)||!route.target.at.equals(actual.at)||!authority.retained(permit,t)||world.method_8510()!=now||!ledger.retains(cd,now)){retired=true;clear();return State.UNKNOWN;}
        var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){retired=true;clear();return State.UNKNOWN;}boolean did=e.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
        if(field==null){retired=true;clear();return State.UNKNOWN;}boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
        if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){retired=true;clear();return State.UNKNOWN;}
        var receipt=authority.settled(w.scope,permit,field,did,t);if(receipt==null||receipt.observer==null||receipt.observer==permit.op||receipt.observer==a.evaluator||receipt.permit!=permit||receipt.field!=field||receipt.tick!=t||receipt.amount!=amount||receipt.accepted!=did||!receipt.dragon||!receipt.noProc||!scope(w.scope,t)||!ledger.retains(cd,now)||!authority.retained(permit,t)){retired=true;clear();return State.UNKNOWN;}
        if(!miss&&after.worldHealth()>0&&wild(e))mark=new LeapMark(route.target,t+40);return miss?State.MOVED:State.HIT;
    }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return State.UNKNOWN;}finally{busy=false;}}
 Chomp chomp(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,PokemonEntity target,int t){
    if(server!=s||world!=w||actor!=p||!advance(t)||bound==null||!bound.same(expected))return null;
    return new Chomp(this,bound,mark,mark!=null&&mark.target.e==target&&mark.target.entity.equals(target.method_5667())&&mark.target.pokemon.equals(target.getPokemon().getUuid())&&t<mark.until);}
 boolean still(Chomp c,NativeSouthernDirect.Scope s,PokemonEntity target,int t){var n=chomp(server,world,actor,s,target,t);return n!=null&&c!=null&&n.original==c.original&&n.scope.same(c.scope)&&n.mark==c.mark&&n.bonus==c.bonus;}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
