package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F027 native Flying manual direct attacks, one stationary Rhythm and independent ordinary-hit Keen Eye. */
final class NativeStarlyFlockline{
 enum Skill{GUST(5,14,105),DIVE(6,12,110),RHYTHM(7,0,0),CROSSFIRE(9,8,125),HORIZON(9,16,155);
  final int cast,range,pct;final StarlyCooldownLedger.Lane lane;Skill(int c,int r,int p){cast=c;range=r;pct=p;lane=StarlyCooldownLedger.Lane.valueOf(name());}}
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,ARMED,HIT,CONSUMED,UNKNOWN}
 enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
 record Scope(Object session,Object life,Object profile,Object bond,UUID root,NativeLitwickWicklight.Room room,boolean affinity){
  boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinity;}
  boolean same(Scope a){return a!=null&&valid()&&a.valid()&&session==a.session&&life==a.life&&profile==a.profile&&bond==a.bond&&root.equals(a.root)&&room.equals(a.room)&&room.generation()==a.room.generation()&&room.collider()==a.room.collider();}}
 record Action(UUID id,Object cue,Skill k,PokemonEntity target,int milliB,Object classifier,boolean exact){
  boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&k!=null&&(k==Skill.RHYTHM?milliB==0:milliB>0&&milliB<=1000000)&&classifier!=null&&classifier!=cue&&classifier!=target&&exact&&((k==Skill.GUST||k==Skill.HORIZON)==(target!=null));}
  boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&milliB==a.milliB&&classifier==a.classifier;}}
 record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
 record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int pct,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,int tick,boolean accepted,boolean flying,boolean noProc){}
 record Basic(UUID id,Object operation,class_1282 source,PokemonEntity target,NativeWildDamageEvidence.Evidence field,int tick,boolean exactOrdinary,boolean noProc){}
 record Rhythm(V anchor,int until){}
 record Keen(V anchor,int firstTick,int until){}
 record Pending(Scope scope,Action input,Object connection,int due,V anchor){}
 interface Authority{
  Scope current(MinecraftServer s,class_3218 w,class_3222 a,int t);
  Action action(Scope s,Object cue,Skill k,Step step,int t);boolean accepted(Scope s,Action a,Step step,int t);
  Kind classify(Scope s,PokemonEntity e,int t);boolean complete(Scope s,Skill k,int t);
  boolean ordinaryBasic(Scope s,Basic b,int t);boolean rhythmSettled(Scope s,Action a,Rhythm r,int t);
  Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int pct,int t);boolean retained(Permit p,int t);
  Receipt settled(Scope s,Permit p,NativeWildDamageEvidence.Evidence f,boolean did,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 hunter;private final NativeRootBondEligibility eligibility;private final Authority authority;private final StarlyCooldownLedger ledger;
 private final Set<UUID> events=new HashSet<>(),permits=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>()),cues=Collections.newSetFromMap(new IdentityHashMap<>());
 private final Set<NativeWildDamageEvidence.FieldKey> basicFields=new HashSet<>();
 private boolean retired,busy;private Scope bound;private Object connection;private int last=-1;private Pending pending;private Rhythm rhythm;private Keen keen;
 private NativeStarlyFlockline(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility e,Authority h,StarlyCooldownLedger l){server=s;world=w;hunter=a;eligibility=e;authority=h;ledger=l;}
 static NativeStarlyFlockline candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission,Authority h,StarlyCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
  if(!on)return new NativeStarlyFlockline(null,null,null,null,null,null);
  if(s==null||w==null||a==null||admission==null||h==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F027 native scope");
  return new NativeStarlyFlockline(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),h,l);}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&hunter==a;}
 private boolean live(int t){return boundTo(server,world,hunter)&&server.method_18854()&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-300&&hunter.method_37908()==world&&hunter.method_5805()&&!hunter.method_31481()&&hunter.field_13987!=null&&hunter.field_13987.method_32311()==hunter&&hunter.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(hunter.method_5667())==hunter;}
 private boolean scope(Scope s,int t){if(!live(t)||s==null||!s.valid()||!s.same(authority.current(server,world,hunter,t)))return false;var e=eligibility.observe(world,hunter,t,s.root);return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F027".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
 private boolean ground(){return hunter.method_24828()&&!hunter.method_5765()&&!hunter.method_5799()&&hunter.method_5854()==null;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private void clear(){pending=null;rhythm=null;keen=null;bound=null;connection=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;try{var s=authority.current(server,world,hunter,t);if(!scope(s,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=hunter.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=hunter.field_13987;}last=t;var pos=v(hunter.method_19538());if(rhythm!=null&&(!ground()||pos.distance2(rhythm.anchor)>2.25||t>=rhythm.until))rhythm=null;if(keen!=null&&(!ground()||pos.distance2(keen.anchor)>2.25||t>=keen.until))keen=null;if(pending!=null&&(t>pending.due||pending.input.k==Skill.RHYTHM&&(!ground()||pos.distance2(pending.anchor)>2.25)))pending=null;return true;}catch(RuntimeException|LinkageError e){clear();return false;}finally{busy=false;}}
 static int percent(Skill k,double distance2,boolean rhythm,boolean keen){return k==null?0:k.pct+(k==Skill.GUST&&rhythm&&distance2>=64?18:k==Skill.HORIZON&&distance2>=121?15:k==Skill.DIVE&&keen?12:0);}
 static boolean crossfire(V eye,V at,double yaw){if(eye==null||at==null||!eye.valid()||!at.valid()||!Double.isFinite(yaw))return false;double dx=at.x()-eye.x(),dz=at.z()-eye.z(),n=Math.hypot(dx,dz);if(n<=1e-9||eye.distance2(at)>64)return false;for(double side:new double[]{-25,25}){double a=Math.toRadians(yaw+side);if((-Math.sin(a)*dx+Math.cos(a)*dz)/n>=Math.cos(Math.toRadians(18)))return true;}return false;}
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
  if(a.k==Skill.RHYTHM)return ground()?List.of():null;
  if(a.target!=null){var c=direct(s,a.target,t,a.k.range);return c==null?null:List.of(c);}
  var eye=v(hunter.method_33571());var feet=v(hunter.method_19538());double yaw=hunter.method_36454(),angle=Math.toRadians(yaw);var forward=new V(-Math.sin(angle),0,Math.cos(angle));
  var end=new V(eye.x()+12*forward.x(),eye.y(),eye.z()+12*forward.z());var lane=new DreepyDriftline.Lane(eye,end,.8);
  if(a.k==Skill.DIVE&&!ground())return null;
  var bounds=a.k==Skill.DIVE?box(eye,end,1.6):box(eye,eye,8);
  if(!loaded(s,bounds))return null;
  if(a.k==Skill.DIVE)for(double d=.5;d<=12;d+=.5){double x=feet.x()+d*forward.x(),z=feet.z()+d*forward.z();var p=new class_2338((int)Math.floor(x),(int)Math.floor(feet.y())-1,(int)Math.floor(z));var state=world.method_8320(p);if(state.method_26215()||!state.method_26227().method_15769()||!state.method_26206(world,p,class_2350.field_11036)||!ray(s,eye,new V(x,eye.y(),z)))return null;}
  var list=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
  for(var e:world.method_8333(hunter,bounds,x->x instanceof PokemonEntity)){var p=(PokemonEntity)e;if(!wild(p))continue;var b=body(p);var hit=a.k==Skill.DIVE?DreepyLaneContact.starlyDiveContact(lane,b.min(),b.max()):NativeBeldumPolarity.nearest(eye,b);if(hit==null||a.k==Skill.CROSSFIRE&&!crossfire(eye,hit,yaw)||!ray(s,eye,hit))continue;var k=authority.classify(s,p,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;var c=new Contact(p,p.method_5667(),p.getPokemon().getUuid(),k,hit);if(!ids.add(c.entity)||!mons.add(c.pokemon)||list.size()>=128)return null;list.add(c);}
  list.sort(Comparator.comparingDouble((Contact c)->eye.distance2(c.at)).thenComparing(Contact::entity));return List.copyOf(list);}
 private static boolean normalSource(class_1282 src,class_3222 a){return src.method_5526()==a&&src.method_5529()==a&&src.method_49708(class_8111.field_42320)&&!src.method_48789(class_8103.field_42969)&&!src.method_48789(class_8103.field_42241)&&!src.method_48789(class_8103.field_42242)&&!src.method_48789(class_8103.field_42243)&&!src.method_48789(class_8103.field_42244)&&!src.method_48789(class_8103.field_42245)&&!src.method_48789(class_8103.field_43116);}
 boolean observeBasic(Basic b,int t){if(!advance(t)||busy||b==null||b.id==null||b.operation==null||b.source==null||!normalSource(b.source,hunter)||b.field==null||b.tick!=t||!b.exactOrdinary||!b.noProc||!ground()||!wild(b.target)||events.size()>=65536||ops.size()>=65536||events.contains(b.id)||ops.contains(b.operation)||basicFields.size()>=65536||basicFields.contains(b.field.fieldKey()))return false;
  busy=true;try{var s=authority.current(server,world,hunter,t);if(!scope(s,t)||!authority.ordinaryBasic(s,b,t)||!b.field.confirmedTarget(world,b.target,t))return false;events.add(b.id);ops.add(b.operation);basicFields.add(b.field.fieldKey());var pos=v(hunter.method_19538());long now=world.method_8510();if(keen!=null&&keen.firstTick<0)return true;if(keen!=null&&t-keen.firstTick<=60&&ledger.ready(hunter.method_5667(),StarlyCooldownLedger.Lane.KEEN_EYE,now)){var r=ledger.reserve(hunter.method_5667(),s.root,StarlyCooldownLedger.Lane.KEEN_EYE,now);if(r==null||!ledger.retains(r,now)){revoke();return false;}keen=new Keen(keen.anchor,-1,t+80);}else keen=new Keen(pos,t,t+61);return true;}catch(IOException|RuntimeException|LinkageError e){revoke();return false;}finally{busy=false;}}
 int due(Object cue){return pending!=null&&pending.input.cue==cue?pending.due:-1;}
 State cast(Object cue,int t,Step step,Skill k){if(cue==null||step==null||k==null||!advance(t)||busy)return State.OFF;if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.input.cue!=cue||pending.due!=t||pending.input.k!=k))return State.REFUSED;busy=true;
  try{var s=authority.current(server,world,hunter,t);var a=authority.action(s,cue,k,step,t);if(!scope(s,t)||!authority.complete(s,k,t)||a==null||!a.valid()||a.k!=k||a.cue!=cue||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t))return State.REFUSED;var target=survey(s,a,t);if(target==null||!target.equals(survey(s,a,t)))return State.REFUSED;long now=world.method_8510();UUID owner=hunter.method_5667();if(!ledger.ready(owner,k.lane,now))return State.REFUSED;
   if(step==Step.AIM){if(events.contains(a.id)||cues.contains(cue))return State.REFUSED;pending=new Pending(s,a,connection,t+k.cast,v(hunter.method_19538()));return State.WINDUP;}
   var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||events.size()>=65536||events.contains(a.id)||cues.size()>=65536||cues.contains(cue)||k==Skill.RHYTHM&&(!ground()||old.anchor.distance2(v(hunter.method_19538()))>2.25))return State.REFUSED;
   var pre=new ArrayList<Permit>();var eye=v(hunter.method_33571());var look=v(hunter.method_5828(1));float yaw=hunter.method_36454();boolean r=k==Skill.GUST&&rhythm!=null&&!target.isEmpty()&&eye.distance2(target.getFirst().at)>=64;boolean q=k==Skill.DIVE&&keen!=null&&keen.firstTick<0;
   for(var c:target){int pct=percent(k,eye.distance2(c.at),r,q&&pre.isEmpty());double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);if(amount<=0)return State.REFUSED;var src=hunter.method_48923().method_48802(hunter);if(!normalSource(src,hunter))return State.REFUSED;var p=authority.reserve(s,a,c,src,amount,pct,t);if(p==null||p.id==null||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.pct!=pct||p.tick!=t||!p.exclusive||permits.size()>=65536||ops.size()>=65536||!permits.add(p.id)||!ops.add(p.operation)||!authority.retained(p,t))return State.REFUSED;pre.add(p);}
   events.add(a.id);cues.add(cue);var cd=ledger.reserve(owner,s.root,k.lane,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!target.equals(survey(s,a,t))||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t)){revoke();return State.UNKNOWN;}
   if(k==Skill.RHYTHM){var armed=new Rhythm(old.anchor,t+100);if(!authority.rhythmSettled(s,a,armed,t)){revoke();return State.UNKNOWN;}rhythm=armed;return State.ARMED;}
   if(r)rhythm=null;if(q)keen=null;int hits=0;
   for(var p:pre){var c=p.contact;var e=c.e;if(!scope(s,t)||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||!eye.equals(v(hunter.method_33571()))||!look.equals(v(hunter.method_5828(1)))||yaw!=hunter.method_36454()||!authority.retained(p,t)||authority.classify(s,e,t)!=c.kind||!ray(s,eye,c.at)){revoke();return State.UNKNOWN;}
    if(a.target!=null&&!c.equals(direct(s,e,t,k.range))){revoke();return State.UNKNOWN;}var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return State.UNKNOWN;}boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return State.UNKNOWN;}boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return State.UNKNOWN;}var receipt=authority.settled(s,p,field,did,t);if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==a.classifier||receipt.permit!=p||receipt.field!=field||receipt.tick!=t||receipt.accepted!=did||!receipt.flying||!receipt.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}if(!miss)hits++;}
   return hits>0?State.HIT:State.CONSUMED;
  }catch(IOException|RuntimeException|LinkageError e){revoke();return State.UNKNOWN;}finally{busy=false;}}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
