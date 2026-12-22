package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F031 native mirage placement/movement, exact rear/wedge damage and bounded ordinary slow. No image entity or AI target mutation. */
final class NativeZoruaMirage{
 enum Skill{FALSE_TRAIL(6,6,0),WRONG_SIDE(4,6,0),NIGHT_SLASH(4,3,115),SHADOW_SWIPE(5,3,120),REVERSAL(8,3,145);
  final int cast,range,pct;final ZoruaCooldownLedger.Lane lane;Skill(int c,int r,int p){cast=c;range=r;pct=p;lane=ZoruaCooldownLedger.Lane.valueOf(name());}}
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,ARMED,HIT,CONSUMED,UNKNOWN}
 enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
 record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean affinity){
  boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity;}
  boolean same(Scope a){return a!=null&&valid()&&a.valid()&&session==a.session&&life==a.life&&profile==a.profile&&bond==a.bond&&root.equals(a.root)&&room.equals(a.room)&&room.generation()==a.room.generation()&&room.collider()==a.room.collider();}}
 record Action(UUID id,Object cue,Skill k,PokemonEntity target,V point,int milliB,Object classifier,boolean exact){
  boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&k!=null&&(k==Skill.FALSE_TRAIL||k==Skill.WRONG_SIDE?milliB==0:milliB>0&&milliB<=1000000)&&classifier!=null&&classifier!=cue&&classifier!=target&&exact&&((k==Skill.NIGHT_SLASH||k==Skill.SHADOW_SWIPE)==(target!=null))&&(k==Skill.FALSE_TRAIL?point!=null&&point.valid():point==null);}
  boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&Objects.equals(point,a.point)&&milliB==a.milliB&&classifier==a.classifier;}}
 record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
 record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int pct,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,int tick,boolean accepted,boolean exactElement,boolean noProc){}
 record Image(UUID original,V point,int expires){}
 record Pending(Scope scope,Action input,Object connection,int due,V anchor,Image image,NativeTeleportReceipt.State transport){}
 record Basic(UUID id,Object operation,PokemonEntity target,class_1282 source,float stock,int milliB,int tick,boolean ordinary,boolean exclusive,boolean gearNeutral){
  boolean same(Basic b){return b!=null&&id!=null&&id.equals(b.id)&&operation!=null&&operation==b.operation&&target==b.target&&source==b.source&&stock==b.stock&&milliB==b.milliB&&tick==b.tick&&ordinary&&b.ordinary&&exclusive&&b.exclusive&&gearNeutral&&b.gearNeutral;}}
 record BasicPermit(Basic original,Scope scope,float amount,NativeWildDamageEvidence.Snapshot before){}
 record BasicReceipt(Object observer,BasicPermit permit,NativeWildDamageEvidence.Evidence field,boolean accepted,boolean originalSingleHit){}
 record MoveProof(Image image,V from,V to,int tick,NativeTeleportReceipt.State transport){}
 interface Authority{
  Scope current(MinecraftServer s,class_3218 w,class_3222 a,int t);
  Action action(Scope s,Object cue,Skill k,Step step,int t);boolean accepted(Scope s,Action a,Step step,int t);
  Kind classify(Scope s,PokemonEntity e,int t);boolean complete(Scope s,Skill k,int t);
  boolean exactSlow(Scope s,NativeF023SlowLeaseBank bank,int t);boolean unrooted(Scope s,int t);boolean movementAllowed(Scope s,Action a,int t);
  Basic ordinary(Scope s,Object nativeEvent,int t);boolean ordinaryRetained(Scope s,Basic original,int t);BasicReceipt ordinarySettled(Scope s,BasicPermit permit,NativeWildDamageEvidence.Evidence field,boolean accepted,int t);
  boolean imagePlaced(Scope s,Action a,Image image,int t);boolean moved(Scope s,Action a,MoveProof proof,int t);
  Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int pct,int t);boolean retained(Permit p,int t);
  Receipt settled(Scope s,Permit p,NativeWildDamageEvidence.Evidence f,boolean did,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 rogue;private final NativeRootBondEligibility eligibility;private final Authority authority;private final ZoruaCooldownLedger ledger;
 private final Set<UUID> events=new HashSet<>(),permits=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>()),cues=Collections.newSetFromMap(new IdentityHashMap<>());
 private final NativeF023SlowLeaseBank slows;private final NativeTeleportReceipt correction;
 private boolean retired,busy;private Scope bound;private Object connection;private int last=-1;private Pending pending;private Image image;private BasicPermit basicPending;private int reversalUntil=-1,illusionUntil=-1,lastCue=-1;
 private NativeZoruaMirage(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility e,Authority h,ZoruaCooldownLedger l,NativeF023SlowLeaseBank slows,NativeTeleportReceipt correction){server=s;world=w;rogue=a;eligibility=e;authority=h;ledger=l;this.slows=slows;this.correction=correction;}
 static NativeZoruaMirage candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission,Authority h,ZoruaCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank slows,Path roots,Path catalog)throws IOException{
  if(!on)return new NativeZoruaMirage(null,null,null,null,null,null,null,null);
  if(s==null||w==null||a==null||admission==null||h==null||l==null||!l.boundWorld(worldId)||slows==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F031 native scope");
  return new NativeZoruaMirage(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),h,l,slows,NativeTeleportReceipt.exact());}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&rogue==a;}
 private boolean live(int t){return boundTo(server,world,rogue)&&server.method_18854()&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-300&&rogue.method_37908()==world&&rogue.method_5805()&&!rogue.method_31481()&&rogue.field_13987!=null&&rogue.field_13987.method_32311()==rogue&&rogue.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(rogue.method_5667())==rogue;}
 private boolean scope(Scope s,int t){if(!live(t)||s==null||!s.valid()||!s.same(authority.current(server,world,rogue,t)))return false;var e=eligibility.observe(world,rogue,t,s.root);return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F031".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
 private boolean ground(){return rogue.method_24828()&&!rogue.method_5765()&&!rogue.method_5799()&&rogue.method_5854()==null;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private void clear(){pending=null;image=null;basicPending=null;reversalUntil=-1;illusionUntil=-1;bound=null;connection=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;try{var s=authority.current(server,world,rogue,t);if(!scope(s,t)||!authority.exactSlow(s,slows,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=rogue.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=rogue.field_13987;}if(basicPending!=null&&basicPending.original.tick!=t){revoke();return false;}last=t;
   if(image!=null&&(t>=image.expires||!visible(s,image.point)))image=null;if(reversalUntil>=0&&t>=reversalUntil)reversalUntil=-1;if(illusionUntil>=0&&t>=illusionUntil)illusionUntil=-1;
   if(image!=null&&t%10==0&&lastCue!=t){lastCue=t;var q=image.point;for(double h:new double[]{.25,.65,1.1,1.55})world.method_14166(rogue,class_2398.field_11207,false,q.x(),q.y()+h,q.z(),1,0,0,0,0);}
   if(pending!=null&&t>pending.due)pending=null;return true;}catch(RuntimeException|LinkageError e){clear();return false;}finally{busy=false;}}
 static int percent(Skill k,boolean rear,boolean imageUsed){return k==null?0:k.pct+(k==Skill.NIGHT_SLASH&&rear?25:k==Skill.REVERSAL&&imageUsed?30:0);}
 static boolean rear(V origin,V target,float yaw){if(origin==null||target==null||!origin.valid()||!target.valid()||!Float.isFinite(yaw))return false;double dx=origin.x()-target.x(),dz=origin.z()-target.z(),n=Math.hypot(dx,dz),a=Math.toRadians(yaw);return n>1e-6&&(-Math.sin(a)*dx+Math.cos(a)*dz)/n<0;}
 static boolean wedge(V eye,V at,float yaw,double half){if(eye==null||at==null||!eye.valid()||!at.valid()||!Float.isFinite(yaw)||eye.distance2(at)>9)return false;double dx=at.x()-eye.x(),dz=at.z()-eye.z(),n=Math.hypot(dx,dz),a=Math.toRadians(yaw);return n>1e-6&&(-Math.sin(a)*dx+Math.cos(a)*dz)/n>=Math.cos(Math.toRadians(half));}
 private boolean visible(Scope s,V p){var eye=v(rogue.method_33571());return p!=null&&p.valid()&&eye.distance2(p)<=36&&ray(s,eye,p);}
 private boolean validImage(Scope s,V point){return point!=null&&visible(s,point)&&loaded(s,box(point,new V(point.x(),point.y()+1.8,point.z()),.3));}
 private NativeDiglettBurrow.PathProof movement(Scope s,Action a,int t){
  if(image==null||!validImage(s,image.point)||!ground()||!authority.unrooted(s,t)||!authority.movementAllowed(s,a,t))return null;
  var current=v(rogue.method_19538());var p=image.point;double dx=p.x()-current.x(),dz=p.z()-current.z(),n=Math.hypot(dx,dz);if(n<1e-6||Math.abs(p.y()-current.y())>1e-8)return null;double length=Math.min(n,4);var dest=new V(current.x()+dx*length/n,current.y(),current.z()+dz*length/n);
  var b=rogue.method_5829();var lo=s.room.min();var hi=s.room.max();var body=new TideSlidePolicy.Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324);
  var leash=new TideSlidePolicy.Box(lo.x(),lo.y(),lo.z(),hi.x(),hi.y(),hi.z());var base=NativePiplupTideSlide.nativeGround(world,rogue);
  var checked=new TideSlidePolicy.Ground(){public boolean loaded(int x,int z){return base.loaded(x,z);}public boolean drySupport(int x,int y,int z){return base.drySupport(x,y,z);}public boolean dryAir(int x,int y,int z){return base.dryAir(x,y,z);}public boolean collisionFree(TideSlidePolicy.Box q){return base.collisionFree(q)&&world.method_8333(rogue,new class_238(q.x0(),q.y0(),q.z0(),q.x1(),q.y1(),q.z1()),e->e instanceof class_1309&&e.method_5805()).isEmpty();}};
  var path=NativeDiglettBurrow.zoruaSweep(new TideSlidePolicy.V(current.x(),current.y(),current.z()),body,leash,new TideSlidePolicy.V(dest.x(),dest.y(),dest.z()),checked);return path!=null&&Math.abs(path.distance()-length)<=1e-8?path:null;
 }
 private boolean armIllusion(Scope s,int t)throws IOException{long now=world.method_8510();if(!ledger.ready(rogue.method_5667(),ZoruaCooldownLedger.Lane.ILLUSION,now))return true;var permit=ledger.reserve(rogue.method_5667(),s.root,ZoruaCooldownLedger.Lane.ILLUSION,now);if(permit==null||!ledger.retains(permit,now))return false;illusionUntil=t+60;return true;}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,rogue))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(Scope s,PokemonEntity e,int t,int range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(rogue.method_33571());var d=v(rogue.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(rogue,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
 private List<Contact> survey(Scope s,Action a,int t){
  if(a.k==Skill.FALSE_TRAIL)return validImage(s,a.point)?List.of():null;
  if(a.k==Skill.WRONG_SIDE)return movement(s,a,t)!=null?List.of():null;
  var eye=v(rogue.method_33571());float yaw=rogue.method_36454();
  if(a.k==Skill.SHADOW_SWIPE){var c=direct(s,a.target,t,3);return c==null?null:List.of(c);}
  var bounds=box(eye,eye,3);if(!loaded(s,bounds))return null;var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
  for(var any:world.method_8333(rogue,bounds,x->x instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var at=NativeBeldumPolarity.nearest(eye,body(e));if(at==null||!wedge(eye,at,yaw,a.k==Skill.NIGHT_SLASH?60:30)||!ray(s,eye,at))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;var c=new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,at);if(!ids.add(c.entity)||!mons.add(c.pokemon)||out.size()>=64)return null;out.add(c);}
  out.sort(Comparator.comparingDouble((Contact c)->eye.distance2(c.at)).thenComparing(Contact::entity));
  if(a.k==Skill.NIGHT_SLASH)return out.isEmpty()||out.getFirst().e!=a.target?null:List.of(out.getFirst());return List.copyOf(out);
 }
 private static boolean normalSource(class_1282 src,class_3222 a){return src.method_5526()==a&&src.method_5529()==a&&src.method_49708(class_8111.field_42320)&&!src.method_48789(class_8103.field_42969)&&!src.method_48789(class_8103.field_42241)&&!src.method_48789(class_8103.field_42242)&&!src.method_48789(class_8103.field_42243)&&!src.method_48789(class_8103.field_42244)&&!src.method_48789(class_8103.field_42245)&&!src.method_48789(class_8103.field_43116);}
 /** Original ordinary native hit's amount only; there is deliberately no second damage writer here. */
 BasicPermit beginBasic(Object nativeEvent,int t){
  if(nativeEvent==null||!advance(t)||busy||basicPending!=null||pending!=null||illusionUntil<0||t>=illusionUntil)return null;
  busy=true;try{var s=authority.current(server,world,rogue,t);var b=authority.ordinary(s,nativeEvent,t);if(!scope(s,t)||b==null||b.id==null||b.id.equals(new UUID(0,0))||b.operation==null||b.tick!=t||!b.ordinary||!b.exclusive||!b.gearNeutral||!Float.isFinite(b.stock)||b.stock<=0||b.milliB<=0||b.milliB>1000000||!wild(b.target)||b.source==null||!normalSource(b.source,rogue)||!b.same(authority.ordinary(s,nativeEvent,t))||!authority.ordinaryRetained(s,b,t)||events.size()>=65536||events.contains(b.id)||ops.size()>=65536||ops.contains(b.operation))return null;
   var k=authority.classify(s,b.target,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;var before=NativeWildDamageEvidence.observe(world,b.target,t,true);if(before==null)return null;
   double desired=(double)b.stock+(double)b.milliB*12/100000;float amount=(float)desired;if(amount>desired)amount=Math.nextDown(amount);if(!Float.isFinite(amount)||amount<=b.stock)return null;
   events.add(b.id);ops.add(b.operation);illusionUntil=-1;basicPending=new BasicPermit(b,s,amount,before);return basicPending;
  }catch(RuntimeException|LinkageError e){revoke();return null;}finally{busy=false;}}
 boolean finishBasic(BasicPermit exact,Object nativeEvent,boolean accepted,int t){
  if(exact==null||exact!=basicPending||nativeEvent==null||busy||!live(t)){revoke();return false;}busy=true;
  try{var s=authority.current(server,world,rogue,t);var b=exact.original;if(!scope(s,t)||!s.same(exact.scope)||!b.same(authority.ordinary(s,nativeEvent,t))||!authority.ordinaryRetained(s,b,t))return false;var after=NativeWildDamageEvidence.observe(world,b.target,t,false);var field=NativeWildDamageEvidence.settle(exact.before,after);if(field==null)return false;boolean miss=!accepted&&exact.before.worldHealth()==after.worldHealth()&&exact.before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(accepted,exact.before.worldHealth(),exact.before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),exact.amount))return false;
   var receipt=authority.ordinarySettled(s,exact,field,accepted,t);if(receipt==null||receipt.observer==null||receipt.observer==b.operation||receipt.permit!=exact||receipt.field!=field||receipt.accepted!=accepted||!receipt.originalSingleHit||!scope(s,t))return false;basicPending=null;return true;
  }catch(RuntimeException|LinkageError e){return false;}finally{if(basicPending!=null)revoke();busy=false;}}
 int due(Object cue){return pending!=null&&pending.input.cue==cue?pending.due:-1;}
 State cast(Object cue,int t,Step step,Skill k){if(cue==null||step==null||k==null||!advance(t)||busy||basicPending!=null)return State.OFF;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.input.cue!=cue||pending.due!=t||pending.input.k!=k))return State.REFUSED;busy=true;
  try{var s=authority.current(server,world,rogue,t);var a=authority.action(s,cue,k,step,t);if(!scope(s,t)||!authority.complete(s,k,t)||a==null||!a.valid()||a.k!=k||a.cue!=cue||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t))return State.REFUSED;var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return State.REFUSED;long now=world.method_8510();UUID owner=rogue.method_5667();if(!ledger.ready(owner,k.lane,now))return State.REFUSED;
   if(step==Step.AIM){if(events.contains(a.id)||cues.contains(cue))return State.REFUSED;pending=new Pending(s,a,connection,t+k.cast,v(rogue.method_19538()),image,correction.read(rogue.field_13987));return State.WINDUP;}
   var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||events.size()>=65536||events.contains(a.id)||cues.size()>=65536||cues.contains(cue)||k==Skill.WRONG_SIDE&&(old.image!=image||!NativeTeleportReceipt.sameIdle(old.transport,correction.read(rogue.field_13987))))return State.REFUSED;
   var pre=new ArrayList<Permit>();var eye=v(rogue.method_33571());var look=v(rogue.method_5828(1));float yaw=rogue.method_36454();boolean reversal=k==Skill.REVERSAL&&reversalUntil>=0&&t<reversalUntil;var controlled=new HashMap<UUID,NativeF023SlowLeaseBank.Target>();
   for(var c:target){int pct=percent(k,rear(v(rogue.method_19538()),v(c.e.method_19538()),c.e.method_36454()),reversal);if(k==Skill.SHADOW_SWIPE&&c.kind==Kind.NORMAL){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return State.REFUSED;var seat=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);if(!slows.canOffer(NativeF023SlowLeaseBank.Source.F031_SHADOW_SWIPE,seat,15,40,t))return State.REFUSED;controlled.put(c.entity,seat);}double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);if(amount<=0)return State.REFUSED;var src=rogue.method_48923().method_48802(rogue);if(!normalSource(src,rogue))return State.REFUSED;var p=authority.reserve(s,a,c,src,amount,pct,t);if(p==null||p.id==null||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.pct!=pct||p.tick!=t||!p.exclusive||permits.size()>=65536||ops.size()>=65536||!permits.add(p.id)||!ops.add(p.operation)||!authority.retained(p,t))return State.REFUSED;pre.add(p);}
   events.add(a.id);cues.add(cue);var cd=ledger.reserve(owner,s.root,k.lane,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!target.equals(survey(s,a,t))||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t)){revoke();return State.UNKNOWN;}
   if(k==Skill.FALSE_TRAIL){var created=new Image(a.id,a.point,t+100);if(!validImage(s,a.point)||!authority.imagePlaced(s,a,created,t)){revoke();return State.UNKNOWN;}image=created;return State.ARMED;}
   if(k==Skill.WRONG_SIDE){var path=movement(s,a,t);if(path==null||!NativeTeleportReceipt.sameIdle(old.transport,correction.read(rogue.field_13987))){revoke();return State.UNKNOWN;}var from=v(rogue.method_19538());var end=new V(path.arrival().x(),path.arrival().y(),path.arrival().z());var used=image;rogue.method_5784(class_1313.field_6308,new class_243(end.x()-from.x(),0,end.z()-from.z()));var changed=correction.read(rogue.field_13987);if(end.distance2(v(rogue.method_19538()))>1e-12||!NativeTeleportReceipt.sameIdle(old.transport,changed)||!scope(s,t)||!ledger.retains(cd,now)||!authority.moved(s,a,new MoveProof(used,from,end,t,changed),t)){revoke();return State.UNKNOWN;}image=null;reversalUntil=t+60;if(end.distance2(used.point)<=.0225&&!armIllusion(s,t)){revoke();return State.UNKNOWN;}return State.ARMED;}
   if(k==Skill.REVERSAL)reversalUntil=-1;int hits=0;
   for(var p:pre){var c=p.contact;var e=c.e;if(!scope(s,t)||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||!eye.equals(v(rogue.method_33571()))||!look.equals(v(rogue.method_5828(1)))||yaw!=rogue.method_36454()||!authority.retained(p,t)||authority.classify(s,e,t)!=c.kind||!ray(s,eye,c.at)){revoke();return State.UNKNOWN;}
    if(k==Skill.SHADOW_SWIPE&&!c.equals(direct(s,e,t,k.range))){revoke();return State.UNKNOWN;}boolean rearHit=rear(v(rogue.method_19538()),v(e.method_19538()),e.method_36454());if(k==Skill.NIGHT_SLASH&&p.pct!=percent(k,rearHit,false)){revoke();return State.UNKNOWN;}var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return State.UNKNOWN;}boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return State.UNKNOWN;}boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return State.UNKNOWN;}if(!miss&&controlled.containsKey(c.entity)&&after.worldHealth()>0){var seat=controlled.get(c.entity);if(!wild(e)||e.method_5996(class_5134.field_23719)!=seat.attribute()||authority.classify(s,e,t)!=c.kind){revoke();return State.UNKNOWN;}var slow=slows.apply(NativeF023SlowLeaseBank.Source.F031_SHADOW_SWIPE,seat,15,40,t);if(slow!=NativeF023SlowLeaseBank.Result.APPLIED&&slow!=NativeF023SlowLeaseBank.Result.KEPT){revoke();return State.UNKNOWN;}}var receipt=authority.settled(s,p,field,did,t);if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==a.classifier||receipt.permit!=p||receipt.field!=field||receipt.tick!=t||receipt.accepted!=did||!receipt.exactElement||!receipt.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}if(!miss){hits++;if(rearHit&&!armIllusion(s,t)){revoke();return State.UNKNOWN;}}}
   return hits>0?State.HIT:State.CONSUMED;
  }catch(IOException|RuntimeException|LinkageError e){revoke();return State.UNKNOWN;}finally{busy=false;}}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
