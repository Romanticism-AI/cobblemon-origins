package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF F014 exact virtual focus, native Fire/Ghost direct and area, one owned scheduled burn per field target. */
final class NativeLitwickField{
 enum Skill{EMBER(5,14,95),WISP(0,0,65),HEX(7,14,135),SNUFF(9,0,105);
  final int cast,range,pct;final LitwickSpellCooldownLedger.Lane lane;Skill(int c,int r,int p){cast=c;range=r;pct=p;lane=LitwickSpellCooldownLedger.Lane.valueOf(name());}}
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,ARMED,HIT,CONSUMED,UNKNOWN}
 enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
 record Action(UUID id,Object cue,Skill k,PokemonEntity target,int milliB,Object classifier,boolean exact){
  boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&k!=null&&milliB>0&&milliB<=1000000&&classifier!=null&&classifier!=cue&&classifier!=target&&exact&&((k==Skill.EMBER||k==Skill.HEX)==(target!=null));}
  boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&k==a.k&&target==a.target&&milliB==a.milliB&&classifier==a.classifier;}}
 record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
 record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int pct,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,int tick,boolean accepted,boolean exactElement,boolean noProc){}
 record Incoming(NativeLitwickWicklight.Scope scope,UUID id,Object operation,int tick,LitwickSpellCooldownLedger.Reservation cooldown){}
 record Burn(NativeLitwickWicklight.Scope scope,Action original,Contact target,int next,int remaining,int milliB,LitwickSpellCooldownLedger.Reservation cast){}
 record Pending(NativeLitwickWicklight.Scope scope,Action input,Object connection,int due){}
 record Plan(List<Contact> targets,NativeLitwickWicklight.FocusView focus,V center){}
 interface Authority{
  NativeLitwickWicklight.Scope current(MinecraftServer s,class_3218 w,class_3222 a,int t);
  Action action(NativeLitwickWicklight.Scope s,Object cue,Skill k,Step step,int t);boolean accepted(NativeLitwickWicklight.Scope s,Action a,Step step,int t);
  Kind classify(NativeLitwickWicklight.Scope s,PokemonEntity e,int t);boolean complete(NativeLitwickWicklight.Scope s,Skill k,int t);
  boolean exactSlow(NativeLitwickWicklight.Scope s,NativeF023SlowLeaseBank bank,int t);boolean exactWicklight(NativeLitwickWicklight.Scope s,NativeLitwickWicklight wick,int t);
  boolean burnAccepted(NativeLitwickWicklight.Scope s,Burn burn,int t);Permit reservePulse(NativeLitwickWicklight.Scope s,Burn burn,Contact c,class_1282 src,float amount,int t);
  Permit reserve(NativeLitwickWicklight.Scope s,Action a,Contact c,class_1282 src,float amount,int pct,int t);boolean retained(Permit p,int t);
  Receipt settled(NativeLitwickWicklight.Scope s,Permit p,NativeWildDamageEvidence.Evidence f,boolean did,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 mage;private final NativeRootBondEligibility eligibility;private final Authority authority;private final LitwickSpellCooldownLedger ledger;
 private final Set<UUID> events=new HashSet<>(),permits=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>()),cues=Collections.newSetFromMap(new IdentityHashMap<>());
 private final NativeF023SlowLeaseBank slows;private final NativeLitwickWicklight wick;private final Map<UUID,Burn> burns=new HashMap<>();private final Set<LitwickWicklight.Focus> fallbackUsed=Collections.newSetFromMap(new IdentityHashMap<>());private Incoming incoming;private int hotUntil=-1;
 private boolean retired,busy;private NativeLitwickWicklight.Scope bound;private Object connection;private int last=-1;private Pending pending;
 private NativeLitwickField(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility e,Authority h,LitwickSpellCooldownLedger l,NativeF023SlowLeaseBank slows,NativeLitwickWicklight wick){server=s;world=w;mage=a;eligibility=e;authority=h;ledger=l;this.slows=slows;this.wick=wick;}
 static NativeLitwickField candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility.PrivateAdmission admission,Authority h,LitwickSpellCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank slows,NativeLitwickWicklight wick,Path roots,Path catalog)throws IOException{
  if(!on)return new NativeLitwickField(null,null,null,null,null,null,null,null);
  if(s==null||w==null||a==null||admission==null||h==null||l==null||!l.boundWorld(worldId)||slows==null||wick==null||!wick.boundTo(s,w,a)||!wick.boundLedger(l)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F014 native scope");
  return new NativeLitwickField(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),h,l,slows,wick);}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&mage==a;}
 private boolean live(int t){return boundTo(server,world,mage)&&server.method_18854()&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-300&&mage.method_37908()==world&&mage.method_5805()&&!mage.method_31481()&&mage.field_13987!=null&&mage.field_13987.method_32311()==mage&&mage.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(mage.method_5667())==mage;}
 private boolean scope(NativeLitwickWicklight.Scope s,int t){if(!live(t)||s==null||!NativeLitwickWicklight.same(s,authority.current(server,world,mage,t)))return false;var e=eligibility.observe(world,mage,t,s.litwick());return e.role()==PlayerClass.MAGE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F014".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.nativeSession();}
 private boolean ground(){return mage.method_24828()&&!mage.method_5765()&&!mage.method_5799()&&mage.method_5854()==null;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private void clear(){pending=null;burns.clear();incoming=null;hotUntil=-1;bound=null;connection=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;try{var s=authority.current(server,world,mage,t);if(!scope(s,t)||!authority.exactSlow(s,slows,t)||!authority.exactWicklight(s,wick,t)||!wick.boundLedger(ledger)){clear();return false;}
  if(bound==null||!NativeLitwickWicklight.same(bound,s)||connection!=mage.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=mage.field_13987;}if(t==last)return true;if(incoming!=null&&t!=incoming.tick){revoke();return false;}last=t;if(hotUntil>=0&&t>=hotUntil)hotUntil=-1;
  if(wick.snapshot(s,t)==null){clear();return false;}for(var b:new ArrayList<>(burns.values())){var e=b.target.e;if(!NativeLitwickWicklight.same(b.scope,s)||!wild(e)||!e.getPokemon().getUuid().equals(b.target.pokemon)||t>b.next){burns.remove(b.target.entity);continue;}if(t==b.next){if(!pulse(s,b,t)){revoke();return false;}if(b.remaining==1||!wild(e))burns.remove(b.target.entity);else burns.put(b.target.entity,new Burn(s,b.original,b.target,t+20,b.remaining-1,b.milliB,b.cast));}}
  if(pending!=null&&t>pending.due)pending=null;return true;}catch(IOException|RuntimeException|LinkageError e){clear();return false;}finally{busy=false;}}
 Incoming beginIncoming(NativeLitwickWicklight.Scope s,UUID id,Object op,int t){
  if(!live(t)||busy||last<0||t<last||t>last+1||bound==null||!NativeLitwickWicklight.same(bound,s)||connection!=mage.field_13987||incoming!=null||id==null||id.equals(new UUID(0,0))||op==null||events.size()>=65536||ops.size()>=65536||events.contains(id)||ops.contains(op)||!scope(s,t))return null;
  busy=true;try{long now=world.method_8510();if(!ledger.ready(mage.method_5667(),LitwickSpellCooldownLedger.Lane.FLASH_FIRE,now))return null;var cd=ledger.reserve(mage.method_5667(),s.litwick(),LitwickSpellCooldownLedger.Lane.FLASH_FIRE,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)){revoke();return null;}events.add(id);ops.add(op);incoming=new Incoming(s,id,op,t,cd);return incoming;}catch(IOException|RuntimeException|LinkageError e){revoke();return null;}finally{busy=false;}}
 boolean finishIncoming(Incoming exact,NativeLitwickWicklight.Scope s,int t){
  if(exact==null||exact!=incoming||!live(t)||busy||exact.tick!=t||!NativeLitwickWicklight.same(s,exact.scope)){revoke();return false;}
  busy=true;try{if(!scope(s,t)||!ledger.retains(exact.cooldown,world.method_8510())){revoke();return false;}incoming=null;hotUntil=t+120;return true;}catch(IOException|RuntimeException|LinkageError e){revoke();return false;}finally{busy=false;}}
 void uncertainIncoming(Incoming exact){if(exact!=null&&exact==incoming)revoke();}
 static int directFlash(Skill k,boolean hot,boolean fallback){return k==Skill.EMBER&&hot?10:!hot&&fallback&&(k==Skill.EMBER||k==Skill.HEX)?5:0;}
 static int percent(Skill k,boolean focus,boolean burn){return k==null?0:k.pct+(k==Skill.HEX&&burn?30:k==Skill.SNUFF&&focus?45:0);}
 static int slow(Kind k){return k==Kind.NORMAL?20:k==Kind.ELITE?10:0;}
 static int duration(Kind k){return k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(NativeLitwickWicklight.Scope s,class_238 b){if(!s.room().contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room().contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(NativeLitwickWicklight.Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,mage))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(NativeLitwickWicklight.Scope s,PokemonEntity e,int t,int range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(mage.method_33571());var d=v(mage.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(mage,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
 private Plan survey(NativeLitwickWicklight.Scope s,Action a,int t){
  var focus=wick.snapshot(s,t);if(focus==null)return null;
  if(a.target!=null){var c=direct(s,a.target,t,a.k.range);return c==null?null:new Plan(List.of(c),focus,v(mage.method_33571()));}
  var eye=v(mage.method_33571());boolean focused=focus.focus()!=null;var center=focused?focus.focus().at():v(mage.method_19538());int radius=focused?3:2;
  var bounds=box(center,center,radius);if(!loaded(s,bounds))return null;var out=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();
  for(var any:world.method_8333(mage,bounds,x->x instanceof PokemonEntity)){var e=(PokemonEntity)any;if(!wild(e))continue;var at=NativeBeldumPolarity.nearest(center,body(e));if(at==null||center.distance2(at)>radius*radius||!ray(s,center,at)||!ray(s,eye,at))continue;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN)return null;if(k==Kind.EXCLUDED)continue;var c=new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,at);if(!ids.add(c.entity)||!mons.add(c.pokemon)||out.size()>=64)return null;out.add(c);}
  out.sort(Comparator.comparingDouble((Contact c)->center.distance2(c.at)).thenComparing(Contact::entity));return new Plan(List.copyOf(out),focus,center);
 }
 private static boolean same(Plan a,Plan b){return a!=null&&b!=null&&a.targets.equals(b.targets)&&a.center.equals(b.center)&&a.focus.same(b.focus);}
 private boolean pulse(NativeLitwickWicklight.Scope s,Burn b,int t)throws IOException{
  var e=b.target.e;var now=world.method_8510();if(!authority.burnAccepted(s,b,t)||!wild(e)||!b.target.pokemon.equals(e.getPokemon().getUuid())||!ledger.recognizes(b.cast,now))return false;
  var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return false;var at=NativeBeldumPolarity.nearest(v(mage.method_33571()),body(e));if(at==null||!s.room().contains(at))return false;var c=new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,at);
  double exact=(double)b.milliB*15/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);var src=mage.method_48923().method_48802(mage);if(amount<=0||!normalSource(src,mage))return false;
  var p=authority.reservePulse(s,b,c,src,amount,t);if(p==null||p.id==null||p.operation==null||p.operation==b.original.cue||p.action!=b.original||p.contact!=c||p.source!=src||p.amount!=amount||p.pct!=15||p.tick!=t||!p.exclusive||permits.size()>=65536||ops.size()>=65536||!permits.add(p.id)||!ops.add(p.operation)||!authority.retained(p,t))return false;
  var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null)return false;boolean did=e.method_5643(p.source,amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null)return false;
  boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount))return false;
  var receipt=authority.settled(s,p,field,did,t);return receipt!=null&&receipt.observer!=null&&receipt.observer!=p.operation&&receipt.observer!=b.original.classifier&&receipt.permit==p&&receipt.field==field&&receipt.tick==t&&receipt.accepted==did&&receipt.exactElement&&receipt.noProc&&scope(s,t);
 }
 private static boolean normalSource(class_1282 src,class_3222 a){return src.method_5526()==a&&src.method_5529()==a&&src.method_49708(class_8111.field_42320)&&!src.method_48789(class_8103.field_42969)&&!src.method_48789(class_8103.field_42241)&&!src.method_48789(class_8103.field_42242)&&!src.method_48789(class_8103.field_42243)&&!src.method_48789(class_8103.field_42244)&&!src.method_48789(class_8103.field_42245)&&!src.method_48789(class_8103.field_43116);}
 int due(Object cue){return pending!=null&&pending.input.cue==cue?pending.due:-1;}
 State cast(Object cue,int t,Step step,Skill k){if(cue==null||step==null||k==null||!advance(t)||busy||incoming!=null)return State.OFF;if(k==Skill.WISP?step!=Step.AIM||pending!=null:step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.input.cue!=cue||pending.due!=t||pending.input.k!=k))return State.REFUSED;busy=true;
  try{var s=authority.current(server,world,mage,t);var a=authority.action(s,cue,k,step,t);if(!scope(s,t)||!authority.complete(s,k,t)||a==null||!a.valid()||a.k!=k||a.cue!=cue||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t))return State.REFUSED;var target=survey(s,a,t);if(target==null||!same(target,survey(s,a,t)))return State.REFUSED;long now=world.method_8510();UUID owner=mage.method_5667();if(!ledger.ready(owner,k.lane,now))return State.REFUSED;
   if(step==Step.AIM&&k!=Skill.WISP){if(events.contains(a.id)||cues.contains(cue))return State.REFUSED;pending=new Pending(s,a,connection,t+k.cast);return State.WINDUP;}
   var old=pending;pending=null;if(k!=Skill.WISP&&(old==null||!NativeLitwickWicklight.same(old.scope,s)||!old.input.same(a)||old.connection!=connection)||events.size()>=65536||events.contains(a.id)||cues.size()>=65536||cues.contains(cue))return State.REFUSED;
   var pre=new ArrayList<Permit>();var eye=v(mage.method_33571());var look=v(mage.method_5828(1));float yaw=mage.method_36454();boolean focused=target.focus.focus()!=null;boolean hot=hotUntil>=0&&t<hotUntil;boolean fallback=!hot&&focused&&!fallbackUsed.contains(target.focus.focus())&&fallbackUsed.size()<65536&&ledger.ready(owner,LitwickSpellCooldownLedger.Lane.FLASH_FIRE,now);int flash=directFlash(k,hot,fallback);var controlled=new HashMap<UUID,NativeF023SlowLeaseBank.Target>();
   for(var c:target.targets){var burn=burns.get(c.entity);int pct=percent(k,focused,burn!=null&&burn.target.e==c.e&&burn.target.pokemon.equals(c.pokemon))+(pre.isEmpty()?flash:0);if(k==Skill.WISP&&slow(c.kind)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return State.REFUSED;var seat=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room().generation(),attr,true);if(!slows.canOffer(NativeF023SlowLeaseBank.Source.F014_WILL_O_WISP,seat,slow(c.kind),duration(c.kind),t))return State.REFUSED;controlled.put(c.entity,seat);}double exact=(double)a.milliB*pct/100000;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);if(amount<=0)return State.REFUSED;var src=mage.method_48923().method_48802(mage);if(!normalSource(src,mage))return State.REFUSED;var p=authority.reserve(s,a,c,src,amount,pct,t);if(p==null||p.id==null||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.pct!=pct||p.tick!=t||!p.exclusive||permits.size()>=65536||ops.size()>=65536||!permits.add(p.id)||!ops.add(p.operation)||!authority.retained(p,t))return State.REFUSED;pre.add(p);}
   events.add(a.id);cues.add(cue);var cd=ledger.reserve(owner,s.litwick(),k.lane,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!same(target,survey(s,a,t))||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,step,t)){revoke();return State.UNKNOWN;}
   if(flash==10&&!pre.isEmpty())hotUntil=-1;else if(flash==5&&!pre.isEmpty()){var flashCd=ledger.reserve(owner,s.litwick(),LitwickSpellCooldownLedger.Lane.FLASH_FIRE,now);if(flashCd==null||!ledger.retains(flashCd,now)||!fallbackUsed.add(target.focus.focus())){revoke();return State.UNKNOWN;}}
   if(k==Skill.SNUFF&&focused&&!wick.consume(target.focus,t)){revoke();return State.UNKNOWN;}int hits=0;
   for(var p:pre){var c=p.contact;var e=c.e;if(!scope(s,t)||!wild(e)||!c.pokemon.equals(e.getPokemon().getUuid())||!eye.equals(v(mage.method_33571()))||!look.equals(v(mage.method_5828(1)))||yaw!=mage.method_36454()||!authority.retained(p,t)||authority.classify(s,e,t)!=c.kind||!ray(s,eye,c.at)){revoke();return State.UNKNOWN;}
    if(a.target!=null&&!c.equals(direct(s,e,t,k.range))||a.target==null&&(!c.at.equals(NativeBeldumPolarity.nearest(target.center,body(e)))||!ray(s,target.center,c.at))){revoke();return State.UNKNOWN;}var before=NativeWildDamageEvidence.observe(world,e,t,true);if(before==null){revoke();return State.UNKNOWN;}boolean did=e.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,e,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return State.UNKNOWN;}boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return State.UNKNOWN;}if(!miss&&controlled.containsKey(c.entity)&&after.worldHealth()>0){var seat=controlled.get(c.entity);if(!wild(e)||e.method_5996(class_5134.field_23719)!=seat.attribute()||authority.classify(s,e,t)!=c.kind){revoke();return State.UNKNOWN;}var slow=slows.apply(NativeF023SlowLeaseBank.Source.F014_WILL_O_WISP,seat,slow(c.kind),duration(c.kind),t);if(slow!=NativeF023SlowLeaseBank.Result.APPLIED&&slow!=NativeF023SlowLeaseBank.Result.KEPT){revoke();return State.UNKNOWN;}}var receipt=authority.settled(s,p,field,did,t);if(receipt==null||receipt.observer==null||receipt.observer==p.operation||receipt.observer==a.classifier||receipt.permit!=p||receipt.field!=field||receipt.tick!=t||receipt.accepted!=did||!receipt.exactElement||!receipt.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}if(!miss){hits++;if(k==Skill.EMBER&&wild(e)){var existing=burns.get(c.entity);if(existing==null||existing.milliB<=a.milliB){if(existing==null&&burns.size()>=64){revoke();return State.UNKNOWN;}burns.put(c.entity,new Burn(s,a,c,t+20,4,a.milliB,cd));}}}}
   return hits>0?State.HIT:State.CONSUMED;
  }catch(IOException|RuntimeException|LinkageError e){revoke();return State.UNKNOWN;}finally{busy=false;}}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
}
