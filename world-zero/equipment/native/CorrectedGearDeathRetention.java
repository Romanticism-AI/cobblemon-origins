package origins.equipment;

import java.util.*;
import java.io.ByteArrayInputStream;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
import origins.nativeproof.Full43RuntimeCodeWitness;

/** OFF candidate. Retains existing marked cells at both exact stock drop+clear sites,
 * then moves original references once during dead actor replacement. Uncertain evidence
 * quarantines the old actor and blocks its respawn instead of recovering/minting a title. */
public final class CorrectedGearDeathRetention{
 public interface DeathInventoryMounted{} public interface DeathActorMounted{} public interface DeathCopyMounted{} public interface DeathRespawnMounted{} public interface DeathManagerMounted{}
 public static boolean transformed(){return DeathInventoryMounted.class.isAssignableFrom(class_1661.class)&&DeathActorMounted.class.isAssignableFrom(class_1657.class)&&DeathCopyMounted.class.isAssignableFrom(class_3222.class)&&DeathRespawnMounted.class.isAssignableFrom(class_3244.class)&&DeathManagerMounted.class.isAssignableFrom(class_3324.class);}
 interface Host{
  boolean exactReviewedDeathRetention(MinecraftServer server,CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code);
  long settledOwnerRevision(class_3218 w,class_3222 actor);
  Path playerdata(class_3218 w);
  /** Immutable pre-drop native save verification; actual worker only. */
  boolean enqueuePrior(DeathStartWork work);
  CorrectedGearReconnectProjection.Signed priorProof(class_3218 w,class_3222 actor,CorrectedGearReconnectProjection.Actual prior,long revision,long observed);
  /** Independent durable death hold, blocks other owner operations through replacement/readback. Nonzero nonce, NO automatic title recovery. */
  boolean beginDeathHold(class_3218 w,class_3222 actor,CorrectedGearReconnectProjection.Actual prior,CorrectedGearDeathProjection.Plan plan,UUID nonce,Proof signedStart);
  boolean nativeDeathHold(UUID nonce,class_3222 oldActor,long revision);
  /** Worker-safe immutable durable hold; no native actor access here. */
  boolean durableDeathHold(UUID nonce,UUID owner,UUID session,long revision);
  /** Main-thread cached exact durable hold projection, including restart hydration. Unknown means held. */
  boolean ownerDeathHeld(UUID owner);
  void quarantine(UUID owner,UUID nonce);
  void enqueueReadback(Work work);
  boolean commitDeath(Proof proof);
 }
 static final String DOMAIN="origins/corrected-woodland-gear-death-retention/1",HOLD_DOMAIN="origins/corrected-woodland-gear-death-hold/1";
 record Proof(byte[] payload,byte[] tag){Proof{payload=payload.clone();tag=tag.clone();}public byte[] payload(){return payload.clone();}public byte[] tag(){return tag.clone();}}
 private static final Map<MinecraftServer,CorrectedGearDeathRetention> INSTALLED=new WeakHashMap<>();
 private record Seen(int slot,class_1799 reference){}
 private static final class Seat{
  final class_3222 old;final UUID owner,session,nonce;final long revision,observed;CorrectedGearReconnectProjection.Actual prior;CorrectedGearDeathProjection.Plan plan;String startSha;final Stage33GearSlotProjection.Snapshot before;final boolean keepAtDeath;
  final Map<class_1799,Seen> refs=new IdentityHashMap<>();final Set<class_1799> pending=Collections.newSetFromMap(new IdentityHashMap<>());
  boolean dropEntered,dropExited,ended,stockKeep,denied,copied,finished,saving,savingPrior,replay,holdQueued,holdReady;class_2799 respawnPacket;volatile boolean settled;volatile Proof replacementReceipt;class_3222 replacement;Stage33GearSlotProjection.Snapshot expected;
  Seat(class_3222 old,UUID sess,UUID nonce,long revision,long observed,Stage33GearSlotProjection.Snapshot before,boolean keep){this.before=before;this.keepAtDeath=keep;this.old=old;owner=old.method_5667();session=sess;this.nonce=nonce;this.revision=revision;this.observed=observed;denied=before==null||nonce==null||revision<0||sess==null;var inv=old.method_31548();for(int i=0;i<41;i++){var s=inv.method_5438(i);if(CorrectedGearTitle.correctedAny(s))refs.put(s,new Seen(i,s));}}

 }
 static final class DeathStartWork{
  final CorrectedGearDeathRetention gate;final Seat seat;final Path dir;final class_7225.class_7874 registry;final Thread nativeThread;private boolean attempted;
  DeathStartWork(CorrectedGearDeathRetention g,Seat s,Path d,class_7225.class_7874 r){gate=g;seat=s;dir=d;registry=r;nativeThread=Thread.currentThread();}
  synchronized boolean begin(){if(attempted)return false;attempted=true;return true;}
  UUID owner(){return seat.owner;}UUID session(){return seat.session;}UUID nonce(){return seat.nonce;}long revision(){return seat.revision;}long observed(){return seat.observed;}
 }
 static final class Work{
  private final CorrectedGearDeathRetention gate;private final Seat seat;private final Path dir;private final class_7225.class_7874 registry;private final long committed;private final double x,y,z;private final float health;private final Thread nativeThread;private boolean attempted;
  Work(CorrectedGearDeathRetention gate,Seat seat,Path dir,class_7225.class_7874 reg,long committed){this.gate=gate;this.seat=seat;this.dir=dir;registry=reg;this.committed=committed;x=seat.replacement.method_23317();y=seat.replacement.method_23318();z=seat.replacement.method_23321();health=seat.replacement.method_6032();nativeThread=Thread.currentThread();}
  synchronized boolean begin(){if(attempted)return false;attempted=true;return true;}
 }
 private final MinecraftServer server;private final CorrectedNativeOwnerFence fence;private final Host host;private final AttachmentType<Map<String,class_1799>> virtual;private final AttachmentType<CorrectedGearReceipt.Mark> receipt;private final AttachmentType<CorrectedSignatureCraftReceipt.Mark> signatureReceipt;private final SecretKey reconnectKey,deathKey;private final java.lang.reflect.Method save,stockDeath;
 private final Map<UUID,Seat> seats=new java.util.concurrent.ConcurrentHashMap<>();
 private CorrectedGearDeathRetention(MinecraftServer s,CorrectedNativeOwnerFence f,Host h,AttachmentType<Map<String,class_1799>> v,AttachmentType<CorrectedGearReceipt.Mark> r,AttachmentType<CorrectedSignatureCraftReceipt.Mark> signature,SecretKey reconnect,SecretKey death,java.lang.reflect.Method save,java.lang.reflect.Method stockDeath){this.stockDeath=stockDeath;signatureReceipt=signature;server=s;fence=f;host=h;virtual=v;receipt=r;reconnectKey=reconnect;deathKey=death;this.save=save;}
 static synchronized CorrectedGearDeathRetention install(boolean requested,MinecraftServer s,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,Host h,AttachmentType<Map<String,class_1799>> v,AttachmentType<CorrectedGearReceipt.Mark> r,SecretKey reconnect,SecretKey death)throws ReflectiveOperationException{return install(requested,s,f,code,h,v,r,null,reconnect,death);}
 static synchronized CorrectedGearDeathRetention install(boolean requested,MinecraftServer s,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,Host h,AttachmentType<Map<String,class_1799>> v,AttachmentType<CorrectedGearReceipt.Mark> r,AttachmentType<CorrectedSignatureCraftReceipt.Mark> signature,SecretKey reconnect,SecretKey death)throws ReflectiveOperationException{
  if(!requested)return null;
  if(s==null||f==null||h==null||!s.method_18854()||s.method_3788()!=0||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,f)||!transformed()||!CorrectedGearScope.STAGE.equals(f.scope().stage())||code==null||!code.matchesActualClassOrigin(CorrectedGearDeathRetention.class)||!h.exactReviewedDeathRetention(s,f.scope(),code)||!CorrectedGearNativeWriter.virtualDescriptor(v)||!CorrectedGearNativeWriter.receiptDescriptor(r)||!CorrectedSignatureNativeWriter.descriptor(signature)||!CorrectedGearAdmissionProof.key(reconnect)||!CorrectedGearAdmissionProof.key(death)||MessageDigest.isEqual(reconnect.getEncoded(),death.getEncoded())||INSTALLED.containsKey(s))return null;
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(!save.trySetAccessible()||save.getReturnType()!=Void.TYPE)return null;var stock=class_1657.class.getDeclaredMethod("method_16078");if(!stock.trySetAccessible()||stock.getReturnType()!=Void.TYPE)return null;var g=new CorrectedGearDeathRetention(s,f,h,v,r,signature,reconnect,death,save,stock);INSTALLED.put(s,g);return g;
 }
 private static CorrectedGearDeathRetention gate(class_1657 p){if(!(p instanceof class_3222)||!(p.method_37908() instanceof class_3218 w))return null;synchronized(CorrectedGearDeathRetention.class){return INSTALLED.get(w.method_8503());}}
 static synchronized boolean installedExact(MinecraftServer server,CorrectedGearDeathRetention g){return g!=null&&INSTALLED.get(server)==g;}
 private boolean heldOwner(UUID owner){var s=seats.get(owner);if(s!=null&&!s.settled)return true;try{return host.ownerDeathHeld(owner);}catch(RuntimeException|LinkageError unknown){return true;}}
 public static boolean frozen(class_1657 player){var g=gate(player);return g!=null&&g.heldOwner(player.method_5667());}
 public static void externalMutation(class_3222 player){var g=gate(player);if(g==null||!g.heldOwner(player.method_5667()))return;var s=g.seats.get(player.method_5667());if(s!=null&&!s.settled)g.deny(s);else try{g.host.quarantine(player.method_5667(),null);}catch(RuntimeException|LinkageError unknown){/* host remains held */}}
 private Stage33GearSlotProjection.Snapshot capture(class_3222 p){
  try{var m=((AttachmentTarget)p).getAttached(virtual);var v=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);if(m!=null)m.forEach((k,s)->v.put(Stage33GearSlotProjection.Slot.valueOf(k),s));var inv=p.method_31548();var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=inv.method_5438(i);return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,a,v);}catch(RuntimeException|LinkageError refused){return null;}
 }
 private boolean anyMarked(class_3222 p){var s=capture(p);if(s==null)return true;if(!s.virtual().isEmpty())return true;for(int i=0;i<41;i++)if(Stage33GearSlotProjection.marked(s.stack(i)))return true;return p.field_7512!=null&&Stage33GearSlotProjection.marked(p.field_7512.method_34255());}
 private void deny(Seat s){s.denied=true;try{host.quarantine(s.owner,s.nonce);}catch(RuntimeException|LinkageError unavailable){/* native respawn/save remains fenced locally */}}
 private boolean exactOld(Seat s){try{return s!=null&&!s.denied&&s.nonce!=null&&s.session!=null&&s.old.method_45163()!=null&&s.session.equals(s.old.method_45163().comp_1085())&&server.method_18854()&&host.nativeDeathHold(s.nonce,s.old,s.revision);}catch(RuntimeException|LinkageError denied){return false;}}
 private boolean actualDead(Seat s){try{return s!=null&&s.old!=null&&server.method_18854()&&server.method_3760().method_14602(s.owner)==s.old&&!s.old.method_5805()&&s.old.method_6032()<=0&&s.old.method_45163()!=null&&s.session.equals(s.old.method_45163().comp_1085())&&s.old.field_13987!=null&&s.old.field_13987.method_32311()==s.old&&s.old.method_37908() instanceof class_3218 w&&w.method_8503()==server;}catch(RuntimeException|LinkageError denied){return false;}}
 /** Defer the entire exact native stock inventory-death method. No ordinary
  * or marked item drops before actual durable common death hold. */
 private boolean begin(class_3222 p){
  var old=seats.get(p.method_5667());if(old!=null&&old.settled)seats.remove(p.method_5667());else if(old!=null){if(old.old!=p){deny(old);return true;}return !old.replay||!old.holdReady||old.ended||old.denied;}if(!anyMarked(p))return heldOwner(p.method_5667());
  if(!(p.method_37908() instanceof class_3218 w))return true;long observed=w.method_8510(),revision=-1;try{revision=host.settledOwnerRevision(w,p);}catch(RuntimeException|LinkageError unavailable){}
  UUID sess=p.method_45163()==null?null:p.method_45163().comp_1085();var before=capture(p);boolean keep=w.method_8450().method_8355(class_1928.field_19389);var seat=new Seat(p,sess,UUID.randomUUID(),revision,observed,before,keep);seats.put(seat.owner,seat);
  try{var cursor=p.field_7512==null?null:p.field_7512.method_34255();if(seat.denied||!actualDead(seat)||fence.frozen(seat.owner)||cursor==null||!cursor.method_7960()||!CorrectedGearSavedProjection.same(before,capture(p)))throw new IllegalStateException("uncertain native death pre-drop inventory");seat.savingPrior=true;try{save.invoke(server.method_3760(),p);}finally{seat.savingPrior=false;}if(!actualDead(seat)||!CorrectedGearSavedProjection.same(before,capture(p))||!host.enqueuePrior(new DeathStartWork(this,seat,host.playerdata(w),w.method_30349())))throw new IllegalStateException("actual pre-drop native save unavailable");}catch(Exception|LinkageError unavailable){deny(seat);}
  return true;
 }
 public static boolean deathHead(class_1657 p){var g=gate(p);return g!=null&&g.begin((class_3222)p);}
 public static boolean dropHead(class_1661 inv){var g=gate(inv.field_7546);if(g==null)return false;var p=(class_3222)inv.field_7546;var s=g.seats.get(p.method_5667());if(s==null)return g.anyMarked(p);if(s.old!=p||!s.replay||!s.holdReady||s.denied||s.dropEntered||!g.exactOld(s)){g.deny(s);return true;}s.dropEntered=true;
  // The stock method removes Vanishing-enchanted mundane items before dropAll.
  // Exact marked refs/positions must still match the pre-drop snapshot.
  var current=g.capture(p);if(current==null||!CorrectedGearReconnectProjection.reconcileCustody(current,s.plan.prior(),((class_3218)p.method_37908()).method_30349())){g.deny(s);return true;}for(var e:s.refs.values())if(inv.method_5438(e.slot())!=e.reference()){g.deny(s);return true;}return false;
 }
 /** Worker-only actual native codec of dead pre-drop save. */
 CorrectedGearReconnectProjection.Actual verifyPrior(DeathStartWork work){
  if(work==null||work.gate!=this||Thread.currentThread()==work.nativeThread||!work.begin())return null;
  try{byte[] raw=forcePrimary(work.dir,work.seat.owner);if(raw==null)return null;var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));if(!root.method_10573("Health",5)||!Float.isFinite(root.method_10583("Health"))||root.method_10583("Health")>0)return null;var snapshot=CorrectedGearSavedProjection.read(root,work.seat.owner,work.registry);String latest=CorrectedGearReconnectProjection.latestPlan(root,work.seat.owner,work.registry);var titles=CorrectedGearReconnectProjection.observed(snapshot,work.registry);if(snapshot==null||titles==null||titles.isEmpty()||!CorrectedGearReceipt.hash(latest)||!CorrectedGearSavedProjection.same(work.seat.before,snapshot))return null;return new CorrectedGearReconnectProjection.Actual(work.seat.owner,hash(raw),CorrectedGearSavedProjection.digest(snapshot,work.registry),latest,snapshot,titles);}catch(Exception|LinkageError unavailable){return null;}
 }
 /** Native accepts actual worker prior, independently signed against durable
  * title/binding custody. Then signs exact death hold; stock remains deferred. */
 boolean preparedPrior(UUID owner,UUID nonce,CorrectedGearReconnectProjection.Actual prior,CorrectedGearReconnectProjection.Signed proof){
  var s=seats.get(owner);if(s==null||s.denied||s.holdQueued||!s.nonce.equals(nonce)||!actualDead(s)||fence.frozen(owner))return false;
  try{var w=(class_3218)s.old.method_37908();if(!CorrectedGearSavedProjection.same(s.before,capture(s.old))||!CorrectedGearSavedProjection.same(s.before,prior.snapshot())||!CorrectedGearReconnectProjection.verify(prior,proof,s.owner,s.session,fence.scope(),s.revision,s.observed,w.method_30349(),reconnectKey))return false;var plan=CorrectedGearDeathProjection.plan(s.before,proof.envelope(),w.method_30349());if(plan==null)return false;var signed=signStartExact(plan,prior,s.nonce,w.method_30349(),deathKey);s.prior=prior;s.plan=plan;s.startSha=hash(signed.payload());s.holdQueued=host.beginDeathHold(w,s.old,prior,plan,nonce,signed);return s.holdQueued;}catch(Exception|LinkageError denied){deny(s);return false;}
 }
 /** Actual durable hold ACK and exact current owner/old actor; replay exact
  * native stock inventory-death method once. No new item creation. */
 boolean durableReady(UUID owner,UUID nonce,String startSha){var s=seats.get(owner);if(s==null||s.denied||!s.holdQueued||s.holdReady||s.replay||!s.nonce.equals(nonce)||!Objects.equals(s.startSha,startSha)||!actualDead(s)||!host.nativeDeathHold(nonce,s.old,s.revision))return false;
  try{var w=(class_3218)s.old.method_37908();if(s.keepAtDeath!=w.method_8450().method_8355(class_1928.field_19389)||!CorrectedGearSavedProjection.same(s.before,capture(s.old))){deny(s);return false;}s.holdReady=true;s.replay=true;stockDeath.invoke(s.old);if(!s.ended||s.denied||!CorrectedGearDeathProjection.oldAfter(s.plan,capture(s.old),s.stockKeep)){deny(s);return false;}if(s.respawnPacket!=null){var packet=s.respawnPacket;s.respawnPacket=null;s.old.field_13987.method_12068(packet);}return true;}catch(Exception|LinkageError error){deny(s);return false;}
 }
 public static boolean retainDrop(class_1661 inv,class_1657 player,class_1799 stack){
  var g=gate(player);if(g==null||inv!=player.method_31548()||!CorrectedGearTitle.correctedAny(stack))return false;
  var s=g.seats.get(player.method_5667());if(s==null)return false;var seen=s.refs.get(stack);if(s.old!=player||!s.dropEntered||seen==null||inv.method_5438(seen.slot())!=stack||!s.pending.add(stack))g.deny(s);return true;
 }
 public static boolean retainClear(class_1661 inv,Object previous){
  var g=gate(inv.field_7546);if(g==null||!(previous instanceof class_1799 stack)||!CorrectedGearTitle.correctedAny(stack))return false;
  var s=g.seats.get(inv.field_7546.method_5667());if(s==null)return false;if(!s.pending.remove(stack))g.deny(s);return true;
 }
 public static void dropReturn(class_1661 inv){var g=gate(inv.field_7546);if(g==null)return;var s=g.seats.get(inv.field_7546.method_5667());if(s==null||!s.replay||!s.dropEntered)return;s.dropExited=true;if(!s.pending.isEmpty()||s.plan==null||!CorrectedGearDeathProjection.oldAfter(s.plan,g.capture(s.old),false))g.deny(s);}
 public static void deathReturn(class_1657 p){var g=gate(p);if(g==null)return;var s=g.seats.get(p.method_5667());if(s==null||!s.replay||!s.holdReady)return;s.ended=true;s.stockKeep=!s.dropEntered;if(s.dropEntered&&!s.dropExited||s.plan==null||!CorrectedGearDeathProjection.oldAfter(s.plan,g.capture(s.old),s.stockKeep))g.deny(s);}
 /** Primary respawn packet and direct PlayerManager replacement must deny unresolved old custody. */
 public static boolean denyRespawn(class_3222 old){var g=gate(old);if(g==null)return false;var s=g.seats.get(old.method_5667());if(s==null)return g.heldOwner(old.method_5667())||g.anyMarked(old);return s.old!=old||!s.holdReady||!s.ended||s.copied||!g.exactOld(s)||!CorrectedGearDeathProjection.oldAfter(s.plan,g.capture(old),s.stockKeep);}
 /** Retain the exact original client respawn request if it arrived during the durable wait. */
 public static boolean deferRespawn(class_3222 old,class_2799 packet){var g=gate(old);if(g==null||!denyRespawn(old))return false;var s=g.seats.get(old.method_5667());if(s!=null&&s.old==old&&!s.denied&&!s.copied&&packet!=null&&packet.method_12119()==class_2799.class_2800.field_12774&&s.respawnPacket==null)s.respawnPacket=packet;return true;}
 /** A late exact durable worker reply cannot replay the native drop/copy.
  * It may release only the already saved exact original replacement. */
 boolean acceptSettled(UUID owner,UUID nonce,byte[] raw,byte[] tag){
  var s=seats.get(owner);if(s==null||s.denied||!s.finished||s.replacement==null||s.expected==null||!s.nonce.equals(nonce)||s.replacementReceipt==null||!Arrays.equals(raw,s.replacementReceipt.payload())||!Arrays.equals(tag,s.replacementReceipt.tag())||!server.method_18854() )return false;var current=server.method_3760().method_14602(owner);if(current==s.replacement&&!CorrectedGearSavedProjection.same(s.expected,capture(s.replacement)))return false;/* A changed/absent session receives no authority; normal exact reconnect must run. */s.settled=true;return true;
 }
 /** Native copyFrom RETURN, original references only; Fabric virtual attachment is checked later. */
 public static void copyReturn(class_3222 replacement,class_3222 old,boolean alive){
  if(alive)return;var g=gate(old);if(g==null)return;var s=g.seats.get(old.method_5667());if(s==null)return;
  if(s.old!=old||!s.ended||s.copied||!g.exactOld(s)||!old.method_5667().equals(replacement.method_5667())||old==replacement||!(replacement.method_37908() instanceof class_3218 w)){g.deny(s);return;}
  var a=g.capture(old);var b=g.capture(replacement);var after=CorrectedGearDeathProjection.replacement(s.plan,a,b,s.stockKeep,w.method_30349());if(after==null){g.deny(s);return;}
  s.copied=true;s.replacement=replacement;s.expected=after;
  var from=old.method_31548();var to=replacement.method_31548();
  // Actual references, not reconstructed new titles. Stock keep already copied exact stacks.
  if(!s.stockKeep)for(int i:s.plan.physical()){var item=from.method_5438(i);if(!class_1799.method_7973(item,after.stack(i))){g.deny(s);return;}if(to.method_5438(i).method_7960())to.method_5447(i,item);}
  to.field_7545=after.selected();if(!CorrectedGearDeathProjection.physicalEquals(after,g.capture(replacement))){g.deny(s);return;}
  for(int i:s.plan.physical())from.method_5447(i,class_1799.field_8037);from.method_5431();to.method_5431();
 }
 public static void managerReturn(class_3222 old,class_3222 replacement,boolean alive){
  if(alive)return;var g=gate(old);if(g==null)return;var s=g.seats.get(old.method_5667());if(s==null)return;
  try{if(!s.copied||s.finished||s.replacement!=replacement||!g.exactOld(s)||g.server.method_3760().method_14602(s.owner)!=replacement||!(replacement.method_37908() instanceof class_3218 w)||!CorrectedGearSavedProjection.same(s.expected,g.capture(replacement))){g.deny(s);return;}
   var m=((AttachmentTarget)replacement).getAttached(g.receipt);var sig=((AttachmentTarget)replacement).getAttached(g.signatureReceipt);if(!s.prior.lastGearPlanSha().equals(CorrectedGearReconnectProjection.latestPlan(m,sig,s.owner))){g.deny(s);return;}
   ((AttachmentTarget)old).removeAttached(g.virtual);s.saving=true;try{g.save.invoke(g.server.method_3760(),replacement);}finally{s.saving=false;}long tick=w.method_8510();if(tick<s.observed){g.deny(s);return;}s.finished=true;g.host.enqueueReadback(new Work(g,s,g.host.playerdata(w),w.method_30349(),tick));
  }catch(Exception|LinkageError refused){g.deny(s);}
 }
 /** Block ordinary replacement saves until exact retained native state is ready and explicit
  * save is called. Old dead retained state itself may be saved; prior valid title file is never
  * overwritten by an empty/ambiguous replacement. */
 public static boolean denySave(class_3222 p){
  var g=gate(p);if(g==null)return false;var s=g.seats.get(p.method_5667());if(s==null)return g.heldOwner(p.method_5667());if(s.settled)return g.heldOwner(p.method_5667());
  if(p==s.old)return !s.savingPrior||s.denied||!g.actualDead(s)||!CorrectedGearSavedProjection.same(s.before,g.capture(p));
  return p!=s.replacement||!s.saving||!s.copied||s.expected==null||!CorrectedGearSavedProjection.same(s.expected,g.capture(p));
 }
 private static String hash(byte[] raw)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
 static Proof signStartExact(CorrectedGearDeathProjection.Plan plan,CorrectedGearReconnectProjection.Actual prior,UUID nonce,class_7225.class_7874 registry,SecretKey deathKey)throws Exception{
  var e=plan.prior();var fields=new TreeMap<String,Object>();fields.put("schema",HOLD_DOMAIN);fields.put("owner",e.owner().toString());fields.put("session",e.session().toString());fields.put("nonce",nonce.toString());fields.put("revision",e.revision());fields.put("observed",e.observed());fields.put("scope",e.fields());fields.put("priorFileSha",prior.fileSha());fields.put("beforeInventorySha",CorrectedGearSavedProjection.digest(plan.before(),registry));fields.put("retainedInventorySha",CorrectedGearSavedProjection.digest(plan.retained(),registry));
  byte[] raw=new com.google.gson.Gson().toJson(fields).getBytes(StandardCharsets.US_ASCII);var mac=Mac.getInstance("HmacSHA256");mac.init(deathKey);mac.update((HOLD_DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return new Proof(raw,mac.doFinal(raw));
 }
 static Proof signReceiptExact(CorrectedGearDeathProjection.Plan plan,CorrectedGearReconnectProjection.Actual prior,UUID nonce,String startSha,long committed,String newFile,Stage33GearSlotProjection.Snapshot actual,boolean stockKeep,class_7225.class_7874 registry,SecretKey deathKey)throws Exception{
  var e=plan.prior();if(!CorrectedGearReceipt.hash(startSha)||!CorrectedGearReceipt.hash(newFile)||newFile.equals(prior.fileSha())||committed<e.observed()||!CorrectedGearSavedProjection.same(actual,stockKeep?plan.before():plan.retained())||!CorrectedGearReconnectProjection.reconcileCustody(actual,e,registry))throw new IllegalArgumentException("actual replacement conservation");
  var fields=new TreeMap<String,Object>();fields.put("schema",DOMAIN);fields.put("owner",e.owner().toString());fields.put("session",e.session().toString());fields.put("nonce",nonce.toString());fields.put("revision",e.revision());fields.put("observed",e.observed());fields.put("committedTick",committed);fields.put("scope",e.fields());fields.put("priorFileSha",prior.fileSha());fields.put("startSha",startSha);fields.put("beforeInventorySha",CorrectedGearSavedProjection.digest(plan.before(),registry));fields.put("retainedInventorySha",CorrectedGearSavedProjection.digest(plan.retained(),registry));fields.put("replacementFileSha",newFile);fields.put("replacementInventorySha",CorrectedGearSavedProjection.digest(actual,registry));fields.put("stockKeep",stockKeep);
  byte[] payload=new com.google.gson.Gson().toJson(fields).getBytes(StandardCharsets.US_ASCII);var mac=Mac.getInstance("HmacSHA256");mac.init(deathKey);mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return new Proof(payload,mac.doFinal(payload));
 }
 private static byte[] forcePrimary(Path dir,UUID owner)throws Exception{
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path f=dir.resolve(owner+".dat");if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)||!f.toRealPath().equals(f)||!Integer.valueOf(1).equals(Files.getAttribute(f,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] raw;
  try(var ch=FileChannel.open(f,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;raw=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.fileKey().equals(b.fileKey())&&a.size()==b.size()&&a.lastModifiedTime().equals(b.lastModifiedTime())&&Arrays.equals(raw,Files.readAllBytes(f))?raw:null;
 }
 boolean verifyAndCommit(Work work){
  if(work==null||work.gate!=this||Thread.currentThread()==work.nativeThread||!work.begin())return false;var s=work.seat;
  try{if(!host.durableDeathHold(s.nonce,s.owner,s.session,s.revision))return false;byte[] raw=forcePrimary(work.dir,s.owner);if(raw==null)throw new IllegalStateException("missing durable replacement");
   var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));var actual=CorrectedGearSavedProjection.read(root,s.owner,work.registry);String latest=CorrectedGearReconnectProjection.latestPlan(root,s.owner,work.registry);
   var pos=root.method_10554("Pos",6);String newFile=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));
   if(newFile.equals(s.prior.fileSha())||!root.method_10573("Health",5)||!(work.health>0)||Float.compare(root.method_10583("Health"),work.health)!=0||pos.size()!=3||Double.compare(pos.method_10611(0),work.x)!=0||Double.compare(pos.method_10611(1),work.y)!=0||Double.compare(pos.method_10611(2),work.z)!=0||!CorrectedGearSavedProjection.same(actual,s.expected)||!s.prior.lastGearPlanSha().equals(latest)||!CorrectedGearReconnectProjection.reconcileCustody(actual,s.plan.prior(),work.registry))throw new IllegalStateException("uncertain native death replacement");
   var receipt=signReceiptExact(s.plan,s.prior,s.nonce,s.startSha,work.committed,newFile,actual,s.stockKeep,work.registry,deathKey);s.replacementReceipt=receipt;if(!host.durableDeathHold(s.nonce,s.owner,s.session,s.revision)||!host.commitDeath(receipt))throw new IllegalStateException("death hold not settled");s.settled=true;return true;
  }catch(Exception|LinkageError failure){try{host.quarantine(s.owner,s.nonce);}catch(RuntimeException|LinkageError unavailable){/* durable hold remains unreleased */}return false;}
 }
}
