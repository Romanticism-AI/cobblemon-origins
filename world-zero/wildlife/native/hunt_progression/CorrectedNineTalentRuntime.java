package origins.huntxp;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Actual native corrected menu→durable reserve→STARTED→same-file save→worker
 * receipt→settled coordinator. Only independently admitted host may attach. */
final class CorrectedNineTalentRuntime{
 interface Host extends CorrectedNineTalentMenu.Host,CorrectedNineTalentSave.Host{
  FiftyCurrentHuntProfileProof exactProfile(class_3218 w,class_3222 p);
  default CorrectedNineTalentMenu.View earlyView(class_3218 w,class_3222 p){return null;}
  boolean submitIntent(byte[] marker,byte[] profile,byte[] profileSeal);
  boolean submitNative(byte[] receipt,byte[] signature);
  boolean independentlySettled(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m,String fileSha,String receiptSha);
 }
 enum Phase{REQUESTED,RESERVED,WORKER,READBACK,FAILED}
 private static final class Pending{
  final class_3222 actor;final CorrectedNineTalentBudget.Mark mark;Phase phase=Phase.REQUESTED;CorrectedOwnerPermit.Plan plan;CorrectedNineTalentSave.Ticket ticket;Proof proof;
  Pending(class_3222 p,CorrectedNineTalentBudget.Mark m){actor=p;mark=m;}
 }
 record Proof(CorrectedNineTalentSave.Ticket ticket,CorrectedNineTalentSave.Durable durable,String receiptSha){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Host host;private final CorrectedNineTalentMenu menu;private final CorrectedNineTalentSave writer;
 private final AttachmentType<FiftyHuntXpPersistentProfile> profile;private final AttachmentType<CorrectedNineTalentBudget.Mark> talent;
 private final SecretKey common,profileKey,nativeKey;private final Map<UUID,Pending> pending=new HashMap<>();private final Set<CorrectedNineTalentSave.Ticket> worker=ConcurrentHashMap.newKeySet();
 private volatile boolean retired;
 private CorrectedNineTalentRuntime(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Host h,CorrectedNineTalentMenu m,CorrectedNineTalentSave writer,AttachmentType<FiftyHuntXpPersistentProfile> p,AttachmentType<CorrectedNineTalentBudget.Mark> t,SecretKey common,SecretKey profileKey,SecretKey nativeKey){server=s;world=w;fence=f;host=h;menu=m;this.writer=writer;profile=p;talent=t;this.common=common;this.profileKey=profileKey;this.nativeKey=nativeKey;}
 static boolean distinct(SecretKey...keys){if(keys==null||keys.length!=3)return false;var exact=new HashSet<String>();for(var k:keys)if(!CorrectedNineTalentCombatProof.key(k)||!exact.add(HexFormat.of().formatHex(k.getEncoded())))return false;return true;}
 static CorrectedNineTalentRuntime candidate(boolean requested,MinecraftServer s,class_3218 w,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence f,Host h,CorrectedNineTalentBudget.Book book,AttachmentType<FiftyHuntXpPersistentProfile> p,AttachmentType<CorrectedNineTalentBudget.Mark> t,SecretKey common,SecretKey prof,SecretKey nativeKey)throws Exception{
  if(!requested||s==null||w==null||w.method_8503()!=s||f==null||h==null||code==null||!code.matchesActualClassOrigin(CorrectedNineTalentRuntime.class)||!f.accepts(s,f.scope())||!CorrectedNineTalentBudget.STAGE.equals(f.scope().stage())||!distinct(common,prof,nativeKey))return null;
  return new CorrectedNineTalentRuntime(s,w,f,h,CorrectedNineTalentMenu.candidate(true,h,book,p,t),CorrectedNineTalentSave.candidate(true,f,h,t,p,book),p,t,common,prof,nativeKey);
 }
 private boolean main(){return !retired&&server.method_18854()&&Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence);}
 CorrectedNineTalentMenu.View view(class_3222 p){if(!main()||p==null)return null;var a=menu.view(world,p);return a!=null?a:host.earlyView(world,p);}
 boolean request(class_3222 p,int code,long revision)throws Exception{
  if(!main()||p==null||pending.size()>=50||pending.containsKey(p.method_5667()))return false;
  var req=menu.request(world,p,code,revision);if(req==null)return false;var m=req.mark();var proof=host.exactProfile(world,p);if(proof==null||!menu.current(world,p,req))return false;var fields=proof.fields();var c=m.choice();
  if(!c.profileSha().equals(fields.get("nativeProfileSha"))||!Integer.valueOf(c.role()).equals(fields.get("role"))||!Integer.valueOf(c.level()).equals(fields.get("characterLevel"))||!Integer.valueOf(c.xp()).equals(fields.get("xp"))||!Long.valueOf(c.profileRevision()).equals(fields.get("profileRevision"))||!Long.valueOf(c.tick()).equals(fields.get("observed")))return false;
  var state=new Pending(p,m);pending.put(p.method_5667(),state);
  if(!host.submitIntent(req.intent(),DungeonRewardCommitWire.canonical(fields),proof.seal(profileKey))){state.phase=Phase.FAILED;return false;}return true;
 }
 static boolean matches(CorrectedNineTalentBudget.Mark m,CorrectedOwnerPermit.Plan p){
  if(!CorrectedNineTalentBudget.valid(m)||p==null)return false;var s=m.scope();var c=m.choice();
  return s.owner().equals(p.owner())&&s.world().equals(p.world())&&s.deployment().equals(p.deployment())&&s.session().equals(p.session())&&s.nonce().equals(p.nonce())&&s.stage().equals(p.stage())&&s.geometry().equals(p.geometry())&&s.packset().equals(p.packset())&&"TALENT".equals(p.lane())&&p.revision()>0&&c.tick()==p.observed()&&p.expires()>=p.observed()&&p.expires()-p.observed()<=40&&CorrectedNineTalentBudget.sha(CorrectedNineTalentBudget.wire(m,null)).equals(p.intent());
 }
 private boolean retained(Pending p){
  if(p==null||p.actor.method_37908()!=world||p.actor.method_45163()==null||!p.actor.method_45163().comp_1085().equals(p.mark.scope().session())||!host.legacyTalentWriterOff(world,p.actor)||!host.legacyWritersOff(world,p.actor))return false;
  var a=(AttachmentTarget)p.actor;var b=a.getAttached(profile);var old=a.getAttached(talent);return b!=null&&p.mark.choice().profileSha().equals(CorrectedNineTalentBudget.profileSha(b))&&CorrectedNineTalentBudget.previous(old,p.mark)&&host.independentlyExactCurrentProfile(world,p.actor,p.mark,b)&&host.priorSettled(world,p.actor,old);
 }
 boolean reserve(byte[] raw,byte[] tag){if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null||!"RESERVED".equals(q.phase()))return false;var p=pending.get(q.plan().owner());if(p==null||p.phase!=Phase.REQUESTED||!matches(p.mark,q.plan())||!retained(p)||!fence.installReserved(raw,tag,p.actor))return false;p.plan=q.plan();p.phase=Phase.RESERVED;return true;}
 CorrectedNineTalentSave.Ticket start(byte[] raw,byte[] tag)throws Exception{
  if(!main())return null;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null||!"STARTED".equals(q.phase()))return null;
  var p=pending.get(q.plan().owner());if(p==null||p.phase!=Phase.RESERVED||!q.plan().equals(p.plan)||!matches(p.mark,p.plan)||!retained(p)||!fence.advance(raw,tag)||!fence.startedExactUnclaimed(p.actor,p.plan))return null;
  try{p.ticket=writer.begin(world,p.actor,p.mark);if(p.ticket==null){p.phase=Phase.FAILED;return null;}p.phase=Phase.WORKER;worker.add(p.ticket);return p.ticket;}catch(Exception|LinkageError e){p.phase=Phase.FAILED;throw e;}
 }
 static String commonReceipt(byte[] raw,byte[] tag){
  try{var md=MessageDigest.getInstance("SHA-256");md.update("origins/corrected-woodland-common-nine-talent/1\0".getBytes(StandardCharsets.US_ASCII));md.update(raw);md.update(tag);return HexFormat.of().formatHex(md.digest());}catch(GeneralSecurityException e){throw new IllegalStateException(e);}
 }
 Proof verifyWorker(CorrectedNineTalentSave.Ticket t)throws Exception{
  if(retired||t==null||server.method_18854()||!worker.remove(t))return null;
  try{var d=writer.verify(t);if(d==null||!d.mark().equals(t.mark())){fence.quarantine(t.token());return null;}var raw=CorrectedNineTalentBudget.wire(d.mark(),d.sha(),d.committedTick());var tag=CorrectedNineTalentSave.seal(d,nativeKey);if(tag==null||!host.submitNative(raw,tag)){fence.quarantine(t.token());return null;}return new Proof(t,d,commonReceipt(raw,tag));}catch(Exception|LinkageError e){fence.quarantine(t.token());throw e;}
 }
 boolean readback(Proof q){
  if(!main()||q==null||!fence.stillFrozen(q.ticket().token()))return false;var p=pending.get(q.ticket().mark().scope().owner());
  if(p==null||p.phase!=Phase.WORKER||p.ticket!=q.ticket()||!p.mark.equals(q.durable().mark()))return false;p.proof=q;p.phase=Phase.READBACK;return true;
 }
 boolean settle(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,common);if(q==null)return false;var p=pending.get(q.plan().owner());if(p==null||!q.plan().equals(p.plan)||!matches(p.mark,p.plan))return false;
  if("EXPIRED".equals(q.phase())){if(p.phase!=Phase.RESERVED||!fence.release(raw,tag))return false;pending.remove(q.plan().owner());return true;}
  if(!"SETTLED".equals(q.phase())||p.phase!=Phase.READBACK||p.proof==null||!p.proof.receiptSha().equals(q.receipt())||!host.independentlySettled(world,p.actor,p.mark,p.proof.durable().sha(),q.receipt())||!fence.release(raw,tag))return false;pending.remove(q.plan().owner());return true;
 }
 void retire(){retired=true;for(var t:worker)fence.quarantine(t.token());for(var p:pending.values())fence.lost(p.mark.scope().owner());worker.clear();}
}
