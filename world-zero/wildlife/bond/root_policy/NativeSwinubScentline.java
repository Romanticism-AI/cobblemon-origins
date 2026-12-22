package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F028 controlled native Ground/Ice direct/area attacks, unique visible scent and exact native voluntary Snow Cloak. */
final class NativeSwinubScentline{
 enum Skill{SCENT(5,12,70),PROBE(6,9,105),POWDER(6,6,100),SPEAR(10,14,150),TRAIL(7,10,95);
  final int cast,range,pct;final SwinubCooldownLedger.Lane lane;Skill(int c,int r,int p){cast=c;range=r;pct=p;lane=SwinubCooldownLedger.Lane.valueOf(name());}}
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,ARMED,HIT,CONSUMED,UNKNOWN}
 enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
 record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean affinity){
  boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity;}
  boolean same(Scope a){return a!=null&&valid()&&a.valid()&&session==a.session&&life==a.life&&profile==a.profile&&bond==a.bond&&root.equals(a.root)&&room.equals(a.room)&&room.generation()==a.room.generation()&&room.collider()==a.room.collider();}}
 record Action(UUID id,Object cue,Skill k,PokemonEntity target,V point,int milliB,Object classifier,boolean exact){
  boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&k!=null&&milliB>0&&milliB<=1000000&&classifier!=null&&classifier!=cue&&classifier!=target&&exact&&((k==Skill.SCENT||k==Skill.SPEAR)==(target!=null))&&(k==Skill.TRAIL?point!=null&&point.valid():point==null);}
  boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&Objects.equals(point,a.point)&&milliB==a.milliB&&classifier==a.classifier;}}
 record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
 record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int pct,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,int tick,boolean accepted,boolean exactElement,boolean noProc){}
 record Mark(Contact target,int until,V anchor,int started){}
 record Motion(Object event,Object pre,Object post,V from,V to,int tick,boolean complete,boolean voluntary,boolean collisionResolved){}
 record Tracked(PokemonEntity e,UUID entity,UUID pokemon,Body box){}
 record Trail(Scope scope,Action action,DreepyDriftline.Lane lane,int until,SwinubCooldownLedger.Reservation cooldown){}
 record Pending(Scope scope,Action input,Object connection,int due,V anchor){}
 interface Authority{
  Scope current(MinecraftServer s,class_3218 w,class_3222 a,int t);
  Action action(Scope s,Object cue,Skill k,Step step,int t);boolean accepted(Scope s,Action a,Step step,int t);
  Kind classify(Scope s,PokemonEntity e,int t);boolean complete(Scope s,Skill k,int t);
  Motion motion(Scope s,int t);boolean exactMotion(Scope s,Motion m,int t);boolean exactSlow(Scope s,NativeF023SlowLeaseBank bank,int t);
  boolean markSettled(Scope s,Action a,Contact c,int until,int t);
  boolean trailPlaced(Scope s,Trail trail,int t);boolean trailCrossed(Scope s,Trail trail,Tracked before,Tracked now,int t);
  Permit reserveTrail(Scope s,Trail trail,Contact c,class_1282 src,float amount,int t);
  Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int pct,int t);boolean retained(Permit p,int t);
  Receipt settled(Scope s,Permit p,NativeWildDamageEvidence.Evidence f,boolean did,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SwinubCooldownLedger ledger;
 private final Set<UUID> events=new HashSet<>(),permits=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>()),cues=Collections.newSetFromMap(new IdentityHashMap<>());
 private final NativeF023SlowLeaseBank slows;private final NativeTeleportReceipt correction;private NativeTeleportReceipt.State previousCorrection;private V previous;
 private boolean retired,busy;private Scope bound;private Object connection;private int last=-1;private Pending pending;private Mark mark;private Trail trail;private Map<UUID,Tracked> tracked=Map.of();private final Set<UUID> crossed=new HashSet<>();private int cloakUntil=-1;private double walked;
 private NativeSwinubScentline(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility e,Authority h,SwinubCooldownLedger l,NativeF023SlowLeaseBank slows,NativeTeleportReceipt correction){server=s;world=w;hunter=a;eligibility=e;authority=h;ledger=l;this.slows=slows;this.correction=correction;}
 static NativeSwinubScentline candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission,Authority h,SwinubCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank slows,Path roots,Path catalog)throws IOException{
  if(!on)return new NativeSwinubScentline(null,null,null,null,null,null,null,null);
  if(s==null||w==null||a==null||admission==null||h==null||l==null||!l.boundWorld(worldId)||slows==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F028 native scope");
  return new NativeSwinubScentline(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),h,l,slows,NativeTeleportReceipt.exact());}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&hunter==a;}
 private boolean live(int t){return boundTo(server,world,hunter)&&server.method_18854()&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-300&&hunter.method_37908()==world&&hunter.method_5805()&&!hunter.method_31481()&&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
 private boolean scope(Scope s,int t){if(!live(t)||s==null||!s.valid()||!s.same(authority.current(server,world,hunter,t)))return false;var e=eligibility.observe(world,hunter,t,s.root);return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F028".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
 private boolean ground(){return hunter.method_24828()&&!hunter.method_5765()&&!hunter.method_5799()&&hunter.method_5854()==null;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private void clear(){pending=null;mark=null;trail=null;tracked=Map.of();crossed.clear();cloakUntil=-1;walked=0;previous=null;previousCorrection=null;bound=null;connection=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;
  try{var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!authority.exactSlow(s,slows,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=hunter.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=hunter.field_13987;}if(last==t)return true;
   var pos=v(hunter.method_19538());var corr=correction.read(hunter.field_13987);
   if(mark!=null){var kind=authority.classify(s,mark.target.e,t);if(kind==null||kind==Kind.UNKNOWN){revoke();return false;}if(t>=mark.until||!wild(mark.target.e)||!mark.target.pokemon.equals(mark.target.e.getPokemon().getUuid())||kind==Kind.EXCLUDED){mark=null;cloakUntil=-1;walked=0;}
    else if(cloakUntil<0&&t>mark.started&&previous!=null){var m=authority.motion(s,t);boolean exact=m!=null&&m.event!=null&&m.pre!=null&&m.post!=null&&m.pre!=m.post&&m.tick==t&&m.complete&&m.voluntary&&m.collisionResolved&&previous.equals(m.from)&&pos.equals(m.to)&&ground()&&NativeTeleportReceipt.sameIdle(previousCorrection,corr)&&authority.exactMotion(s,m,t);if(exact&&groundPath(s,previous,pos))walked+=Math.sqrt(previous.distance2(pos));else if(!previous.equals(pos))walked=0;
     long now=world.method_8510();if(walked>=2&&ledger.ready(hunter.method_5667(),SwinubCooldownLedger.Lane.SNOW_CLOAK,now)){var cd=ledger.reserve(hunter.method_5667(),s.root,SwinubCooldownLedger.Lane.SNOW_CLOAK,now);if(cd==null||!ledger.retains(cd,now)){revoke();return false;}cloakUntil=t+80;walked=0;}}}
   if(cloakUntil>=0&&t>=cloakUntil)cloakUntil=-1;last=t;previous=pos;previousCorrection=corr;if(!pulse(s,t)){revoke();return false;}if(pending!=null&&t>pending.due)pending=null;return true;
  }catch(IOException|RuntimeException|LinkageError e){clear();return false;}finally{busy=false;}}
 static int percent(Skill k,boolean marked,boolean cloak){return k==null?0:k.pct+(k==Skill.SPEAR&&marked?20:k==Skill.PROBE&&marked&&cloak?12:0);}
 static int slow(Kind k){return k==Kind.NORMAL?20:k==Kind.ELITE?8:0;}
 static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
 static boolean cone(V eye,V at,double yaw){if(eye==null||at==null||!eye.valid()||!at.valid()||!Double.isFinite(yaw))return false;double dx=at.x()-eye.x(),dz=at.z()-eye.z(),n=Math.hypot(dx,dz);if(n<=1e-9||eye.distance2(at)>36)return false;double a=Math.toRadians(yaw);return (-Math.sin(a)*dx+Math.cos(a)*dz)/n>=Math.cos(Math.toRadians(40));}
 private boolean groundPath(Scope s,V from,V to){if(!from.valid()||!to.valid()||from.distance2(to)>81||Math.abs(to.y()-from.y())>1||!s.room.contains(from)||!s.room.contains(to))return false;double n=Math.sqrt(from.distance2(to));int steps=Math.max(1,(int)Math.ceil(n*2));for(int i=0;i<=steps;i++){double f=(double)i/steps,x=from.x()+(to.x()-from.x())*f,y=from.y()+(to.y()-from.y())*f,z=from.z()+(to.z()-from.z())*f;var p=new class_2338((int)Math.floor(x),(int)Math.floor(y)-1,(int)Math.floor(z));if(!loaded(s,box(new V(x,y,z),new V(x,y+1.8,z),.3)))return false;var state=world.method_8320(p);if(!state.method_26227().method_15769()||!state.method_26206(world,p,class_2350.field_11036))return false;}return true;}
 private boolean marked(Scope s,Contact c,int t){if(mark==null||t>=mark.until||mark.target.e!=c.e||!mark.target.pokemon.equals(c.pokemon)||!wild(c.e))return false;var eye=v(hunter.method_33571());var at=NativeSwinubMarkSight.aim(body(c.e));return at!=null&&eye.distance2(at)<=196&&ray(s,eye,at);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,hunter))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(Scope s,PokemonEntity e,int t,int range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(hunter.method_33571());var d=v(hunter.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(hunter,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
 private List<Contact> survey(Scope s,Action a,int t){
  if(a.k==Skill.TRAIL)return trailLane(s,a)!=null?List.of():null;
  if(a.target!=null){var c=direct(s,a.target,t,a.k.range);return c==null?null:List.of(c);}
  var eye=v(hunter.method_33571());var feet=v(hunter.method_19538());double yaw=hunter.method_36454(),angle=Math.toRadians(yaw);var forward=new V(-Math.sin(angle),0,Math.cos(angle));
  var end=new V(eye.x()+9*forward.x(),eye.y(),eye.z()+9*forward.z());var lane=new DreepyDriftline.Lane(eye,end,.7);
  if(a.k==Skill.PROBE&&!ground())return null;
  var bounds=a.k==Skill.PROBE?box(eye,end,1.4):box(eye,eye,6);
  if(!loaded(s,bounds))return null;
  if(a.k==Skill.PROBE)for(double d=.5;d<=9;d+=.5){double x=feet.x()+d*forward.x(),z=feet.z()+d*forward.z();var p=new class_2338((int)Math.floor(x),(int)Math.floor(feet.y())-1,(int)Math.floor(z));var state=world.method_8320(p);if(state.method_26215()||!state.method_26227().method_15769()||!state.method_26206(world,p,class_2350.field_11036)||!ray(s,eye,new V(x,eye.y(),z)))return null;}
  var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
  for(var e:world.method_8333(hunter,bounds,x->x instanceof PokemonEntity)){var p=(PokemonEntity)e;if(!wild(p))continue;var b=body(p);var hit=a.k==Skill.PROBE?DreepyLaneContact.swinubProbeContact(lane,b.min(),b.max()):NativeBeldumPolarity.nearest(eye,b);if(hit==null||a.k==Skill.POWDER&&!cone(eye,hit,yaw)||!ray(s,eye,hit))continue;var k=authority.classify(s,p,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;var c=new Contact(p,p.method_5667(),p.getPokemon().getUuid(),k,hit);if(!ids.add(c.entity)||!mons.add(c.pokemon)||list.size()>=128)return null;list.add(c);}
  list.sort(Comparator.comparingDouble((Contact c)->eye.distance2(c.at)).thenComparing(Contact::entity));return List.copyOf(list);}
 private DreepyDriftline.Lane trailLane(Scope s,Action a){
  var eye=v(hunter.method_33571());var point=a.point;if(point==null||eye.distance2(point)>100||!ray(s,eye,point))return null;double yaw=Math.toRadians(hunter.method_36454());var end=new V(point.x()-4*Math.sin(yaw),point.y(),point.z()+4*Math.cos(yaw));
  return loaded(s,box(point,end,1.5))&&groundPath(s,point,end)&&ray(s,eye,end)?new DreepyDriftline.Lane(new V(point.x(),point.y()+.5,point.z()),new V(end.x(),end.y()+.5,end.z()),.75):null;
 }
 private Map<UUID,Tracked> track(Scope s,Trail tr,int t){var lane=tr.lane;var bounds=box(lane.from(),lane.to(),3);if(!loaded(s,bounds))return null;var all=new HashMap<UUID,Tracked>();var mons=new HashSet<UUID>();for(var any:world.method_8333(hunter,bounds,x->x instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;var v=new Tracked(e,e.method_5667(),e.getPokemon().getUuid(),body(e));if(all.size()>=128||all.put(v.entity,v)!=null||!mons.add(v.pokemon))return null;}return Map.copyOf(all);}
 private boolean pulse(Scope s,int t)throws IOException{
  if(trail==null)return true;var tr=trail;if(t>=tr.until){trail=null;tracked=Map.of();crossed.clear();return true;}
  if(!tr.scope.same(s)||!ledger.retains(tr.cooldown,world.method_8510()))return false;var all=track(s,tr,t);if(all==null)return false;var eye=v(hunter.method_33571());
  for(var now:all.values().stream().sorted(Comparator.comparing(Tracked::entity)).toList()){var prev=tracked.get(now.entity);if(prev==null||crossed.contains(now.entity))continue;if(prev.e!=now.e||!prev.pokemon.equals(now.pokemon))return false;var lane=tr.lane;var at=DreepyLaneContact.swinubTrailContact(lane,now.box.min(),now.box.max());
   if(at==null||DreepyLaneContact.swinubTrailContact(lane,prev.box.min(),prev.box.max())!=null)continue;var prior=NativeSwinubMarkSight.aim(prev.box);var after=NativeSwinubMarkSight.aim(now.box);
   if(prior==null||after==null||prior.distance2(after)>9||!ray(s,prior,after)||!ray(s,eye,at)||!authority.trailCrossed(s,tr,prev,now,t))continue;
   if(crossed.size()>=128||!crossed.add(now.entity))return false;var k=authority.classify(s,now.e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return false;
   var c=new Contact(now.e,now.entity,now.pokemon,k,at);double raw=(double)tr.action.milliB*95/100000;float amount=(float)raw;if(amount>raw)amount=Math.nextDown(amount);var src=hunter.method_48923().method_48802(hunter);
   if(amount<=0||!normalSource(src,hunter))return false;var p=authority.reserveTrail(s,tr,c,src,amount,t);if(p==null||p.id==null||p.operation==null||p.operation==tr.action.cue||p.action!=tr.action||p.contact!=c||p.source!=src||p.amount!=amount||p.pct!=95||p.tick!=t||!p.exclusive||permits.size()>=65536||ops.size()>=65536||!permits.add(p.id)||!ops.add(p.operation)||!authority.retained(p,t))return false;
   var before=NativeWildDamageEvidence.observe(world,now.e,t,true);if(before==null)return false;boolean did=now.e.method_5643(p.source,amount);var post=NativeWildDamageEvidence.observe(world,now.e,t,false);var field=NativeWildDamageEvidence.settle(before,post);if(field==null)return false;
   boolean miss=!did&&before.worldHealth()==post.worldHealth()&&before.worldAbsorption()==post.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),post.worldHealth(),post.worldAbsorption(),amount))return false;
   var receipt=authority.settled(s,p,field,did,t);if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==tr.action.classifier||receipt.permit!=p||receipt.field!=field||receipt.tick!=t||receipt.accepted!=did||!receipt.exactElement||!receipt.noProc||!scope(s,t)||!ledger.retains(tr.cooldown,world.method_8510()))return false;
  }
  tracked=all;return true;
 }
 private static boolean normalSource(class_1282 src,class_3222 a){return src.method_5526()==a&&src.method_5529()==a&&src.method_49708(class_8111.field_42320)&&!src.method_48789(class_8103.field_42969)&&!src.method_48789(class_8103.field_42241)&&!src.method_48789(class_8103.field_42242)&&!src.method_48789(class_8103.field_42243)&&!src.method_48789(class_8103.field_42244)&&!src.method_48789(class_8103.field_42245)&&!src.method_48789(class_8103.field_43116);}
 Contact visibleMark(int t){if(!advance(t)||mark==null)return null;var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!marked(s,mark.target,t))return null;var c=mark.target;var at=NativeSwinubMarkSight.aim(body(c.e));var kind=authority.classify(s,c.e,t);return at!=null&&kind!=null&&kind!=Kind.UNKNOWN&&kind!=Kind.EXCLUDED?new Contact(c.e,c.entity,c.pokemon,kind,at):null;}
 int due(Object cue){return pending!=null&&pending.input.cue==cue?pending.due:-1;}
 State cast(Object cue,int t,Step step,Skill k){if(cue==null||step==null||k==null||!advance(t)||busy)return State.OFF;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.input.cue!=cue||pending.due!=t||pending.input.k!=k))return State.REFUSED;busy=true;
  try{var s=authority.current(server,world,hunter,t);var a=authority.action(s,cue,k,step,t);if(!scope(s,t)||!authority.complete(s,k,t)||a==null||!a.valid()||a.k!=k||a.cue!=cue||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t))return State.REFUSED;var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return State.REFUSED;long now=world.method_8510();UUID owner=hunter.method_5667();if(!ledger.ready(owner,k.lane,now))return State.REFUSED;
   if(step==Step.AIM){if(events.contains(a.id)||cues.contains(cue))return State.REFUSED;pending=new Pending(s,a,connection,t+k.cast,v(hunter.method_19538()));return State.WINDUP;}
   var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||events.size()>=65536||events.contains(a.id)||cues.size()>=65536||cues.contains(cue))return State.REFUSED;
   var pre=new ArrayList<Permit>();var eye=v(hunter.method_33571());var look=v(hunter.method_5828(1));float yaw=hunter.method_36454();boolean cloak=k==Skill.PROBE&&cloakUntil>=0&&t<cloakUntil;var controlled=new HashMap<UUID,NativeF023SlowLeaseBank.Target>();
   for(var c:target){boolean marked=marked(s,c,t);int pct=percent(k,marked,cloak);if(k==Skill.POWDER&&slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return State.REFUSED;var seat=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);if(!slows.canOffer(NativeF023SlowLeaseBank.Source.F028_POWDER_SCATTER,seat,slow(c.kind),duration(c.kind),t))return State.REFUSED;controlled.put(c.entity,seat);}double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);if(amount<=0)return State.REFUSED;var src=hunter.method_48923().method_48802(hunter);if(!normalSource(src,hunter))return State.REFUSED;var p=authority.reserve(s,a,c,src,amount,pct,t);if(p==null||p.id==null||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.pct!=pct||p.tick!=t||!p.exclusive||permits.size()>=65536||ops.size()>=65536||!permits.add(p.id)||!ops.add(p.operation)||!authority.retained(p,t))return State.REFUSED;pre.add(p);}
   events.add(a.id);cues.add(cue);var cd=ledger.reserve(owner,s.root,k.lane,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!target.equals(survey(s,a,t))||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t)){revoke();return State.UNKNOWN;}
   if(k==Skill.TRAIL){var lane=trailLane(s,a);if(lane==null){revoke();return State.UNKNOWN;}var made=new Trail(s,a,lane,t+80,cd);var initial=track(s,made,t);if(initial==null||!authority.trailPlaced(s,made,t)){revoke();return State.UNKNOWN;}trail=made;tracked=initial;crossed.clear();return State.ARMED;}
   if(cloak&&pre.stream().anyMatch(p->p.pct>k.pct))cloakUntil=-1;int hits=0;
   for(var p:pre){var c=p.contact;var e=c.e;if(!scope(s,t)||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||!eye.equals(v(hunter.method_33571()))||!look.equals(v(hunter.method_5828(1)))||yaw!=hunter.method_36454()||!authority.retained(p,t)||authority.classify(s,e,t)!=c.kind||!ray(s,eye,c.at)){revoke();return State.UNKNOWN;}
    if(a.target!=null&&!c.equals(direct(s,e,t,k.range))){revoke();return State.UNKNOWN;}var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return State.UNKNOWN;}boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return State.UNKNOWN;}boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return State.UNKNOWN;}if(!miss&&controlled.containsKey(c.entity)&&after.worldHealth()>0){var seat=controlled.get(c.entity);if(!wild(e)||e.method_5996(class_5134.field_23719)!=seat.attribute()||authority.classify(s,e,t)!=c.kind){revoke();return State.UNKNOWN;}var slow=slows.apply(NativeF023SlowLeaseBank.Source.F028_POWDER_SCATTER,seat,slow(c.kind),duration(c.kind),t);if(slow!=NativeF023SlowLeaseBank.Result.APPLIED&&slow!=NativeF023SlowLeaseBank.Result.KEPT){revoke();return State.UNKNOWN;}}var receipt=authority.settled(s,p,field,did,t);if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==a.classifier||receipt.permit!=p||receipt.field!=field||receipt.tick!=t||receipt.accepted!=did||!receipt.exactElement||!receipt.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}if(!miss){hits++;if(k==Skill.SCENT){mark=null;walked=0;cloakUntil=-1;if(wild(e)){if(!authority.markSettled(s,a,c,t+120,t)){revoke();return State.UNKNOWN;}mark=new Mark(c,t+120,v(hunter.method_19538()),t);walked=0;cloakUntil=-1;}}}}
   return hits>0?State.HIT:State.CONSUMED;
  }catch(IOException|RuntimeException|LinkageError e){revoke();return State.UNKNOWN;}finally{busy=false;}}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
