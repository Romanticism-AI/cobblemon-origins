package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F080 Flame Wheel/Blaze Run and F084 Flame Charge, exact native swept planar movement and deduplicated Fire damage. */
final class NativeSouthernDashStrike{
 enum Skill{WHEEL(NativeSouthernDirect.Family.PONYTA,7,160,4,1.35,100,SouthernDirectCooldownLedger.Lane.FLAME_WHEEL),BLAZE(NativeSouthernDirect.Family.PONYTA,11,340,6,2,155,SouthernDirectCooldownLedger.Lane.BLAZE_RUN),CHARGE(NativeSouthernDirect.Family.TORCHIC,9,160,3.5,1.1,105,SouthernDirectCooldownLedger.Lane.FLAME_CHARGE),FEINT(NativeSouthernDirect.Family.VULPIX,6,180,2.8,0,95,SouthernDirectCooldownLedger.Lane.FLAME_FEINT);final NativeSouthernDirect.Family family;final int cast,cd,pct;final double range,width;final SouthernDirectCooldownLedger.Lane lane;Skill(NativeSouthernDirect.Family f,int c,int d,double r,double w,int p,SouthernDirectCooldownLedger.Lane l){family=f;cast=c;cd=d;range=r;width=w;pct=p;lane=l;}}
 enum State{OFF,REFUSED,WINDUP,BLOCKED,MOVED,HIT,UNKNOWN}
 record Input(UUID id,Object cue,Skill skill,int side,int milliB,Object evaluator){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(skill==Skill.FEINT?side==-1||side==1:side==0)&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue;} boolean same(Input a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&side==a.side&&milliB==a.milliB&&evaluator==a.evaluator;}}
 record Target(PokemonEntity e,UUID entity,UUID pokemon,NativeSouthernDirect.Kind kind,V at,V origin){}
 record Plan(V start,V end,List<Target> targets,boolean crosses,int pct){}
 record Permit(UUID id,Object op,Input input,Plan plan,Target target,class_1282 source,float amount,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,int tick,float amount,boolean accepted,boolean fire,boolean noProc){}
 record Witness(NativeSouthernDirect.Scope scope,Input input,V origin,float yaw,V facing,double eyeHeight,TideSlidePolicy.Box body,NativeTeleportReceipt.State transport,NativePonytaField.GateView gate){}
 record Pending(Witness witness,int due){}
 interface Authority{
    NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
    Input input(NativeSouthernDirect.Scope s,Object cue,int t,boolean finish);
    boolean accepted(NativeSouthernDirect.Scope s,Input input,int t,boolean finish);
    boolean exclusive(NativeSouthernDirect.Scope s,Skill skill,int t);
    NativePonytaField trailGate(NativeSouthernDirect.Scope s,int t);
    boolean exactTrailGate(NativeSouthernDirect.Scope s,NativePonytaField f,int t);
    NativeSouthernDirect.Kind classify(NativeSouthernDirect.Scope s,PokemonEntity e,int t);
    Permit reserve(NativeSouthernDirect.Scope s,Input input,Plan plan,Target target,class_1282 damage,float amount,int t);
    boolean retained(Permit permit,int t);
    Receipt settled(NativeSouthernDirect.Scope s,Permit permit,NativeWildDamageEvidence.Evidence field,boolean did,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final Skill skill;private final NativeTeleportReceipt transport;
 private NativeSouthernDirect.Scope bound;private Object connection;private Pending pending;private boolean busy,retired;private int last=-1;
 private final Set<UUID> ids=new HashSet<>(),permits=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeSouthernDashStrike(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,Skill k,NativeTeleportReceipt r){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;skill=k;transport=r;}
 static NativeSouthernDashStrike candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission e,Authority a,SouthernDirectCooldownLedger l,UUID worldId,Skill k,Path roots,Path catalog)throws IOException{
    if(!on)return new NativeSouthernDashStrike(null,null,null,null,null,null,k,null);
    if(s==null||w==null||p==null||e==null||a==null||l==null||!l.boundWorld(worldId)||k==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing native southern dash custody");
    return new NativeSouthernDashStrike(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,e),a,l,k,NativeTeleportReceipt.exact());}
 boolean boundLedger(SouthernDirectCooldownLedger l){return l!=null&&l==ledger;}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-340&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private boolean scope(NativeSouthernDirect.Scope s,int t){if(!live(t)||busy&&connection!=actor.field_13987||s==null||!s.valid()||s.family()!=skill.family||!s.same(authority.current(server,world,actor,t))||!authority.exclusive(s,skill,t))return false;
    var o=eligibility.observe(world,actor,t,s.root());return o.role()==skill.family.role&&o.decision().reason()==Reason.BASE_ELIGIBLE&&skill.family.id.equals(o.decision().family())&&o.ownership()!=null&&o.ownership().session()==s.session();}
 private boolean ground(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private static TideSlidePolicy.Box body(class_1297 e){var b=e.method_5829();return new TideSlidePolicy.Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);}
 private Witness witness(Object cue,int t,boolean finish){if(!live(t)||!ground())return null;var s=authority.current(server,world,actor,t);if(!scope(s,t))return null;
    var a=authority.input(s,cue,t,finish);if(a==null||!a.valid()||a.cue!=cue||a.skill!=skill||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish))return null;
    var r=transport.read(actor.field_13987);var b=body(actor);var o=v(actor.method_19538());float yaw=actor.method_36454();var facing=v(actor.method_5828(1));double eyeHeight=v(actor.method_33571()).y()-o.y();NativePonytaField.GateView f=null;if(skill==Skill.BLAZE){var controller=authority.trailGate(s,t);if(controller==null||!authority.exactTrailGate(s,controller,t)||(f=controller.gateView(server,world,actor,s,t))==null)return null;}
    if(!NativeTeleportReceipt.idle(r)||!b.valid()||!o.valid()||!Float.isFinite(yaw)||!facing.valid()||!Double.isFinite(eyeHeight)||eyeHeight<=0||eyeHeight>2.1||Math.abs(o.y()-Math.rint(o.y()))>1e-8||b.x1()-b.x0()>.75||b.z1()-b.z0()>.75||b.y1()-b.y0()<1.7||b.y1()-b.y0()>2.1)return null;
    return new Witness(s,a,o,yaw,facing,eyeHeight,b,r,f);}
 private static boolean sameGate(NativePonytaField.GateView a,NativePonytaField.GateView b){return a==null?b==null:b!=null&&a.issuer()==b.issuer()&&a.scope().same(b.scope())&&a.gate()==b.gate();}
 private boolean same(Witness a,Witness b,int t){return a!=null&&b!=null&&a.scope.same(b.scope)&&a.input.same(b.input)&&a.origin.equals(b.origin)&&a.yaw==b.yaw&&a.facing.equals(b.facing)&&a.eyeHeight==b.eyeHeight&&a.body.equals(b.body)&&NativeTeleportReceipt.sameIdle(a.transport,b.transport)&&sameGate(a.gate,b.gate);}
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
 private Target contact(NativeSouthernDirect.Scope s,PokemonEntity e,V start,V end,boolean burst,int t){if(!wild(e))return null;var b=body(e);var target=new Body(new V(b.x0(),b.y0(),b.z0()),new V(b.x1(),b.y1(),b.z1()));
    V origin,at;if(burst){origin=new V(end.x(),end.y()+.9,end.z());at=NativeBeldumPolarity.nearest(origin,target);if(at==null||origin.distance2(at)>2.6*2.6)return null;}
    else{var c=SouthernDashGeometry.closest(new V(start.x(),start.y()+.9,start.z()),new V(end.x(),end.y()+.9,end.z()),target);if(c==null||c.horizontalSquared()>skill.width*skill.width/4+1e-10||Math.abs(c.center().y()-c.at().y())>1.2)return null;origin=c.center();at=c.at();}
    if(!ray(s,origin,at))return null;var k=authority.classify(s,e,t);return k==NativeSouthernDirect.Kind.EXCLUDED?null:new Target(e,e.method_5667(),e.getPokemon().getUuid(),k==null?NativeSouthernDirect.Kind.UNKNOWN:k,at,origin);}
 private V end(Witness w,double max){double r=Math.toRadians(w.yaw),dx=skill==Skill.FEINT?w.input.side*Math.cos(r):-Math.sin(r),dz=skill==Skill.FEINT?w.input.side*Math.sin(r):Math.cos(r),last=0;var s=w.scope;var o=w.origin;var ground=NativePiplupTideSlide.nativeGround(world,actor);int floor=(int)Math.rint(o.y());if(!dry(s,w.body,floor)||!ground.collisionFree(w.body))return null;
    int steps=(int)Math.ceil(max*10);for(int i=1;i<=steps;i++){double d=max*i/steps;var from=shift(w.body,dx*last,0,dz*last);var to=shift(w.body,dx*d,0,dz*d);var sweep=union(from,to);if(!dry(s,sweep,floor)||!ground.collisionFree(sweep)||!world.method_8333(actor,mc(sweep),e->e instanceof class_1309&&e.method_5805()).isEmpty())break;last=d;}
    return last<=0?null:new V(o.x()+dx*last,o.y(),o.z()+dz*last);}
 private record FeintSurvey(boolean complete,Target target){}
 private FeintSurvey feint(Witness w,V end,int t){
   var eye=new V(end.x(),end.y()+w.eyeHeight,end.z());var dir=w.facing;var tip=new V(eye.x()+12*dir.x(),eye.y()+12*dir.y(),eye.z()+12*dir.z());
   var zone=new TideSlidePolicy.Box(Math.min(eye.x(),tip.x())-.001,Math.min(eye.y(),tip.y())-.001,Math.min(eye.z(),tip.z())-.001,Math.max(eye.x(),tip.x())+.001,Math.max(eye.y(),tip.y())+.001,Math.max(eye.z(),tip.z())+.001);if(!loaded(w.scope,zone))return new FeintSurvey(false,null);
   class_1309 first=null;V at=null;double best=Double.POSITIVE_INFINITY;boolean tied=false;
   for(var entity:world.method_8333(actor,mc(zone),x->x instanceof class_1309&&x.method_5805())){var e=(class_1309)entity;var b=body(e);var hit=NativeVanilliteIceBeam.contact(eye,dir,new V(b.x0(),b.y0(),b.z0()),new V(b.x1(),b.y1(),b.z1()),12);if(hit==null)continue;double d=eye.distance2(hit);if(d<=1e-12||!ray(w.scope,eye,hit))continue;
      if(d<best-1e-10){best=d;first=e;at=hit;tied=false;}else if(Math.abs(d-best)<=1e-10)tied=true;}
   if(tied)return new FeintSurvey(false,null);if(!(first instanceof PokemonEntity e)||!wild(e))return new FeintSurvey(true,null);var k=authority.classify(w.scope,e,t);if(k==null||k==NativeSouthernDirect.Kind.UNKNOWN)return new FeintSurvey(false,null);
   return new FeintSurvey(true,k==NativeSouthernDirect.Kind.EXCLUDED?null:new Target(e,e.method_5667(),e.getPokemon().getUuid(),k,at,eye));}
 private Plan route(Witness w,int t){var end=end(w,skill.range);if(end==null)return null;if(skill==Skill.FEINT){var result=feint(w,end,t);return result.complete?new Plan(w.origin,end,result.target==null?List.of():List.of(result.target),false,95):null;}boolean crosses=false;
    if(skill==Skill.BLAZE&&w.gate!=null&&w.gate.gate()!=null&&NativePonytaField.crosses(w.gate.gate().line(),w.origin,end)){
      var shortened=end(w,4);if(shortened==null||!NativePonytaField.crosses(w.gate.gate().line(),w.origin,shortened))return null;end=shortened;crosses=true;}
    double margin=crosses?2.6:skill.width/2;double minX=crosses?end.x():Math.min(w.origin.x(),end.x()),maxX=crosses?end.x():Math.max(w.origin.x(),end.x()),minZ=crosses?end.z():Math.min(w.origin.z(),end.z()),maxZ=crosses?end.z():Math.max(w.origin.z(),end.z());
    var zone=new TideSlidePolicy.Box(minX-margin,w.origin.y()-1.8,minZ-margin,maxX+margin,w.origin.y()+3.3,maxZ+margin);if(!loaded(w.scope,zone))return null;
    var out=new TreeMap<UUID,Target>();var mons=new HashSet<UUID>();for(var e:world.method_8333(actor,mc(zone),x->x instanceof PokemonEntity)){var c=contact(w.scope,(PokemonEntity)e,w.origin,end,crosses,t);if(c==null)continue;if(c.kind==NativeSouthernDirect.Kind.UNKNOWN||out.size()>=128||out.putIfAbsent(c.entity,c)!=null||!mons.add(c.pokemon))return null;}
    return new Plan(w.origin,end,List.copyOf(out.values()),crosses,crosses?125:skill.pct);}
 private void clear(){pending=null;bound=null;connection=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}last=t;return true;}catch(RuntimeException|LinkageError ex){retired=true;clear();return false;}}
 State begin(Object cue,int t){if(!live(t)||busy||!advance(t))return State.OFF;if(pending!=null&&t<=pending.due)return State.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,false);if(w==null||ids.contains(w.input.id)||cues.contains(cue)||!ledger.ready(actor.method_5667(),skill.lane,world.method_8510())||route(w,t)==null)return State.REFUSED;pending=new Pending(w,t+skill.cast);return State.WINDUP;}catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return State.UNKNOWN;}finally{busy=false;}}
 State finish(Object cue,int t){if(!live(t)||busy||!advance(t))return State.OFF;var p=pending;if(p==null||p.due!=t||p.witness.input.cue!=cue)return State.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,true);if(!same(p.witness,w,t)||ids.size()>=65536||cues.size()>=65536||ids.contains(w.input.id)||cues.contains(cue))return State.REFUSED;
        var route=route(w,t);if(route==null)return State.BLOCKED;var a=w.input;var prepared=new ArrayList<Permit>();double exact=(double)a.milliB*route.pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
        for(var target:route.targets){var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return State.REFUSED;var permit=authority.reserve(w.scope,a,route,target,src,amount,t);
            if(permit==null||permit.id==null||permit.op==null||permit.op==cue||permit.input!=a||permit.plan!=route||permit.target!=target||permit.source!=src||permit.amount!=amount||permit.tick!=t||!permit.exclusive||permits.size()>=65536||!permits.add(permit.id)||ops.size()>=65536||!ops.add(permit.op)||!authority.retained(permit,t))return State.REFUSED;prepared.add(permit);}
        long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,skill.lane,now)||!same(w,witness(cue,t,true),t)||!route.equals(route(w,t)))return State.REFUSED;
        ids.add(a.id);cues.add(cue);var cd=ledger.reserve(own,w.scope.root(),skill.lane,now);
        if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!same(w,witness(cue,t,true),t)||!route.equals(route(w,t))){retired=true;clear();return State.UNKNOWN;}
        var end=route.end;actor.method_5859(end.x(),end.y(),end.z());var issued=transport.read(actor.field_13987);
        if(!NativePiplupTideSlideWriter.arrived(new TideSlidePolicy.V(end.x(),end.y(),end.z()),new TideSlidePolicy.V(v(actor.method_19538()).x(),v(actor.method_19538()).y(),v(actor.method_19538()).z()))||!NativeTeleportReceipt.issued(w.transport,issued,new TideSlidePolicy.V(end.x(),end.y(),end.z()))){retired=true;clear();return State.UNKNOWN;}
        int hits=0;for(var permit:prepared){var target=permit.target;var e=target.e;
            if(!scope(w.scope,t)||!(skill==Skill.FEINT?target.equals(feint(w,end,t).target)&&w.facing.equals(v(actor.method_5828(1))):target.equals(contact(w.scope,e,route.start,end,route.crosses,t)))||!v(actor.method_19538()).equals(end)||!issued.equals(transport.read(actor.field_13987))||!authority.retained(permit,t)||world.method_8510()!=now||!ledger.retains(cd,now)){retired=true;clear();return State.UNKNOWN;}
            var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){retired=true;clear();return State.UNKNOWN;}boolean did=e.method_5643(permit.source,permit.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            if(field==null){retired=true;clear();return State.UNKNOWN;}boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),permit.amount)){retired=true;clear();return State.UNKNOWN;}
            var receipt=authority.settled(w.scope,permit,field,did,t);if(receipt==null||receipt.observer==null||receipt.observer==permit.op||receipt.observer==a.evaluator||receipt.permit!=permit||receipt.field!=field||receipt.tick!=t||receipt.amount!=permit.amount||receipt.accepted!=did||!receipt.fire||!receipt.noProc||!scope(w.scope,t)||!ledger.retains(cd,now)||!authority.retained(permit,t)){retired=true;clear();return State.UNKNOWN;}if(!miss)hits++;}
        return hits==0?State.MOVED:State.HIT;
    }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return State.UNKNOWN;}finally{busy=false;}}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
 Skill skill(){return skill;}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
