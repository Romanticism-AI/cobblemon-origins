package origins.huntxp;

import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.nativeproof.CorrectedWoodlandRuntimeOperator;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** Native character/talent runtime adapter. No main-thread external I/O, no score-only
 * profile, no caller-directed native save. Readiness requires independent profile
 * recovery, current signed worker and actual command executor transform. */
final class CorrectedTalentHost implements CorrectedCharacterTalentUnit.Host,CorrectedNineTalentCombatProof.Authority {
 record Profile(FiftyHuntXpNativeSave.DurableProof durable,FiftyHuntXpScoreMirror.MirrorProof mirror){}
 interface Profiles extends Stage33SelectedEarnedCombatView.Host {
  Object prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  boolean arm(Object prepared,CorrectedWoodlandRuntimeComposition.Token active);
  boolean ready(CorrectedWoodlandRuntimeComposition.Token active);
  void join(class_3222 p);void leave(class_3222 p);void tick();void retire();
  Profile exact(class_3218 w,class_3222 p);
  default CorrectedNineTalentMenu.View earlyView(class_3218 w,class_3222 p){return null;}
  boolean legacyWritersOff(class_3218 w,class_3222 p);
 }
 interface Transport {
  boolean prepared(CorrectedNativeOwnerFence.Scope scope);boolean ready();void close();
  boolean profile(byte[] profile,byte[] seal,String marker);
  boolean intent(byte[] marker,byte[] profile,byte[] seal);
  boolean reserved(CorrectedOwnerPermit.Plan plan,byte[] raw,byte[] seal,long observed);
  boolean expired(CorrectedOwnerPermit.Plan plan,byte[] raw,byte[] seal,long observed);
  boolean released(CorrectedOwnerPermit.Plan plan,byte[] raw,byte[] seal,long observed);
  boolean nativeReceipt(byte[] receipt,byte[] seal);
  List<Wire> permits();
  CorrectedNineTalentCombatProof.Signed current(UUID owner);
  boolean settled(UUID owner,String marker,String file,String receipt);
 }
 record Wire(byte[] raw,byte[] seal){Wire{raw=raw.clone();seal=seal.clone();}public byte[] raw(){return raw.clone();}public byte[] seal(){return seal.clone();}}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Profiles profiles;private final Transport transport;
 private final AttachmentType<FiftyHuntXpPersistentProfile> profile;private final AttachmentType<CorrectedNineTalentBudget.Mark> talent;private final AttachmentType<Stage33NineTalentBudget.Mark> old;
 private final SecretKey profileKey,common;private final Stage33SelectedEarnedCombatView.Host viewHost;private final CorrectedNineTalentCombatProof proof;
 private final Path playerdata;private final Map<UUID,class_3222> players=new HashMap<>();
 private final Map<UUID,CorrectedNineTalentCombatProof.Signed> retained=new HashMap<>();

 private final ConcurrentLinkedQueue<CorrectedNineTalentRuntime.Proof> completed=new ConcurrentLinkedQueue<>();
 private final ExecutorService worker=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(8),r->{var t=new Thread(r,"origins-talent-saved-readback");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private CorrectedWoodlandRuntimeComposition.Token active;private CorrectedTalentCommandInput input;private volatile boolean retired;private Object preparation;
 CorrectedTalentHost(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Profiles profiles,Transport t,AttachmentType<FiftyHuntXpPersistentProfile> p,AttachmentType<CorrectedNineTalentBudget.Mark> mark,AttachmentType<Stage33NineTalentBudget.Mark> old,SecretKey profileKey,SecretKey proofKey,SecretKey common){
  if(s==null||w==null||f==null||profiles==null||t==null||!FiftyHuntXpNativeSave.descriptor(p)||!CorrectedNineTalentSave.descriptor(mark)||!Stage33NineTalentSave.descriptor(old)||!CorrectedNineTalentRuntime.distinct(profileKey,proofKey,common))throw new IllegalArgumentException("exact separately reviewed native profile and worker");
  server=s;world=w;fence=f;this.profiles=profiles;transport=t;profile=p;talent=mark;this.old=old;this.profileKey=profileKey;this.common=common;proof=CorrectedNineTalentCombatProof.candidate(true,this,mark,p,proofKey);
  playerdata=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize();
  viewHost=new Stage33SelectedEarnedCombatView.Host(){
   public boolean exactCurrentDurableProfile(class_3218 z,class_3222 a,FiftyHuntXpNativeSave.DurableProof b,long t){return profiles.exactCurrentDurableProfile(z,a,b,t);}
   public boolean exactSelectedScopeCurrent(class_3218 z,class_3222 a,FiftyHuntXpNativeSave.DurableProof b,long t){return profiles.exactSelectedScopeCurrent(z,a,b,t);}
   public Stage33NineTalentCombatView.Identity exactClassIdentity(class_3218 z,class_3222 a,int t){return profiles.exactClassIdentity(z,a,t);}
   public boolean legacyTalentWriterOff(class_3218 z,class_3222 a){return CorrectedTalentHost.this.legacyTalentWriterOff(z,a);}
   public CorrectedNineTalentCombatProof.Verified exactCorrectedTalentCustody(class_3218 z,class_3222 a,FiftyHuntXpNativeSave.DurableProof b,int t){return exactCurrent(z,a,z.method_8510());}
   public origins.nativeproof.CorrectedOriginNativeSave.DurableProof exactGuardianOriginLineage(class_3218 z,class_3222 a,FiftyHuntXpNativeSave.DurableProof b,int t){return profiles.exactGuardianOriginLineage(z,a,b,t);}
  };
 }
 private boolean on(){return !retired&&active!=null&&active.current(server,fence.scope())&&Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence)&&input!=null&&input.ready();}
 private boolean actor(class_3218 w,class_3222 p){return on()&&w==world&&p!=null&&players.get(p.method_5667())==p&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,w,p);}
 private CorrectedNineTalentBudget.Mark marker(class_3222 p){return ((AttachmentTarget)p).getAttached(talent);}
 private static String markSha(CorrectedNineTalentBudget.Mark m){return m==null?"none":CorrectedNineTalentBudget.sha(CorrectedNineTalentBudget.wire(m,null));}
 public Object prepareNativeCharacterProfile(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact){
  if(s!=server||w!=world||!fence.accepts(s,exact)||retired||preparation!=null||!transport.prepared(exact)||!transport.ready()||!CorrectedTalentCommandInput.Mounted.class.isAssignableFrom(class_3244.class))return null;
  return preparation=profiles.prepare(s,w,exact);
 }
 public boolean armNativeCharacterProfile(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token token,Object prepared){
  if(s!=server||w!=world||retired||prepared==null||prepared!=preparation||active!=null||!token.current(s,fence.scope())||!profiles.arm(prepared,token))return false;
  input=CorrectedTalentCommandInput.mount(s,w);if(input==null)return false;active=token;return on();
 }
 public boolean characterProfileReady(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token token){return s==server&&w==world&&token==active&&on()&&profiles.ready(token)&&transport.ready();}
 public void joinNativeCharacterProfile(class_3222 p,CorrectedWoodlandRuntimeComposition.Token t){if(t!=active||p==null||!on()||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,p)||players.size()>=50||players.putIfAbsent(p.method_5667(),p)!=null)throw new IllegalStateException("exact original profile session required");profiles.join(p);}
 public void leaveNativeCharacterProfile(class_3222 p,CorrectedWoodlandRuntimeComposition.Token t){if(t!=active||p==null)return;players.remove(p.method_5667(),p);retained.remove(p.method_5667());profiles.leave(p);}
 public boolean directAuthenticatedCommand(class_2168 src,class_3222 p){return actor(world,p)&&!fence.frozen(p.method_5667())&&input.current(src,p);}
 public boolean takeChoice(class_2168 src,class_3222 p,int node,int branch,long rev){return directAuthenticatedCommand(src,p)&&input.take(src,p,node,branch,rev);}
 public boolean historicalTalentAttachmentAbsent(class_3218 w,class_3222 p){return actor(w,p)&&((AttachmentTarget)p).getAttached(old)==null;}
 public boolean legacyWritersOff(class_3218 w,class_3222 p){return historicalTalentAttachmentAbsent(w,p)&&profiles.legacyWritersOff(w,p)&&profiles.legacyTalentWriterOff(w,p);}
 public boolean legacyTalentWriterOff(class_3218 w,class_3222 p){return legacyWritersOff(w,p);}
 public CorrectedNineTalentMenu.View earlyView(class_3218 w,class_3222 p){return actor(w,p)&&!fence.frozen(p.method_5667())?profiles.earlyView(w,p):null;}
 public FiftyCurrentHuntProfileProof exactProfile(class_3218 w,class_3222 p){if(!legacyWritersOff(w,p))return null;var v=profiles.exact(w,p);return v==null?null:FiftyCurrentHuntProfileProof.observe(w,p,v.durable(),v.mirror(),profile,profiles);}
 record Progression(Profile original,DungeonRewardCommitWire.Wire reward,DungeonRewardCommitWire.Wire xp){}
 /** Exact current sole earned native marker, separately signed for each
  * progression journal. Never constructed from caller-provided profile fields. */
 Progression progression(class_3218 w,class_3222 p,byte[] rewardKey,byte[] xpKey){
  if(!legacyWritersOff(w,p)||rewardKey==null||xpKey==null||Arrays.equals(rewardKey,xpKey))return null;
  try{var original=profiles.exact(w,p);if(original==null)return null;var a=FiftyCurrentHuntProfileProof.rewardProfile(w,p,original.durable(),original.mirror(),profile,profiles,rewardKey);var b=SelectedHuntXpCommitWire.profile(w,p,original.durable(),original.mirror(),profile,profiles,xpKey);var again=profiles.exact(w,p);
   return a!=null&&b!=null&&again!=null&&again.durable()==original.durable()?new Progression(original,a,b):null;
  }catch(Exception|LinkageError refused){return null;}
 }

 public CorrectedNineTalentCombatProof.Signed current(class_3218 w,class_3222 p,FiftyHuntXpPersistentProfile exact,CorrectedNineTalentBudget.Mark m,long now){
  if(!legacyWritersOff(w,p)||exact==null||!exact.equals(((AttachmentTarget)p).getAttached(profile))||!Objects.equals(m,marker(p)))return null;
  var s=fence.frozen(p.method_5667())?retained.get(p.method_5667()):transport.current(p.method_5667());if(s==null)s=retained.get(p.method_5667());return s!=null&&CorrectedNineTalentCombatProof.fresh(s.claim().observed(),now)?s:null;
 }
 public CorrectedNineTalentCombatProof.Verified exactCurrent(class_3218 w,class_3222 p,long tick){return proof.exact(w,p,tick);}
 public Stage33ClassProfileView earnedView(class_3218 w,class_3222 p){
  if(!legacyWritersOff(w,p)||fence.frozen(p.method_5667()))return null;var x=profiles.exact(w,p);if(x==null)return null;
  return Stage33SelectedEarnedCombatView.observe(w,p,x.durable(),x.mirror(),profile,old,viewHost);
 }
 Stage33RetainedCaptureProfile.State retainedCaptureState(class_3218 w,class_3222 p,int tick,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(!Stage33RetainedCaptureProfile.exactPlan(server,w,p,tick,fence,plan,write))return null;
  var proof=exactProfile(w,p);var id=profiles.exactClassIdentity(w,p,tick);var b=((AttachmentTarget)p).getAttached(profile);var m=marker(p);
  if(proof==null||id==null||!id.valid()||b==null)return null;List<Integer> choices=CorrectedNineTalentBudget.EMPTY;long revision=0;
  if(m!=null){var sc=m.scope();var c=m.choice();if(!CorrectedNineTalentBudget.valid(m)||!sc.owner().equals(b.owner())||!sc.world().equals(b.world())||!sc.deployment().equals(b.deployment())||c.role()!=b.role()||c.xp()>b.xp()||c.profileRevision()>b.revision()||c.profileRevision()==b.revision()&&!c.profileSha().equals(proof.fields().get("nativeProfileSha"))||!CorrectedNineTalentBudget.vector(c.after(),b.level()))return null;choices=c.after();revision=c.revision();}
  return new Stage33RetainedCaptureProfile.State(proof.fields(),choices,revision,id.admittedSession(),id.life(),id.combatProfile(),id.room(),false);
 }
 CorrectedCharacterTalentUnit.EarnedBinding earnedBinding(class_3218 w,class_3222 p,int tick){
  if(!actor(w,p)||server.method_3780()!=tick)return null;var a=earnedView(w,p);var id=profiles.exactClassIdentity(w,p,tick);
  return a!=null&&id!=null&&id.valid()&&a.current(server,w,p,id.admittedSession(),id.life(),id.combatProfile(),id.room(),tick)?new CorrectedCharacterTalentUnit.EarnedBinding(a,id.admittedSession(),id.life(),id.combatProfile(),id.room()):null;
 }
 public UUID issueUniqueNonce(class_3218 w,class_3222 p,long tick){if(!actor(w,p)||fence.frozen(p.method_5667())||w.method_8510()!=tick||proof.exact(w,p,tick)==null)return null;var prior=current(w,p,((AttachmentTarget)p).getAttached(profile),marker(p),tick);if(prior==null)return null;retained.put(p.method_5667(),prior);return UUID.randomUUID();}
 public boolean independentlyExactCurrentProfile(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m,FiftyHuntXpPersistentProfile b){var x=exactProfile(w,p);return x!=null&&Objects.equals(b,((AttachmentTarget)p).getAttached(profile))&&m.choice().profileSha().equals(x.fields().get("nativeProfileSha"))&&Long.valueOf(m.choice().profileRevision()).equals(x.fields().get("profileRevision"));}
 public boolean priorSettled(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark previous){if(!legacyWritersOff(w,p)||!Objects.equals(previous,marker(p)))return false;var q=proof.exact(w,p,w.method_8510());return q!=null&&(previous==null?q.revision()==0:q.revision()==previous.choice().revision()&&q.choices().equals(previous.choice().after()));}
 public boolean stillFrozen(CorrectedNineTalentSave.Ticket t){return t!=null&&fence.stillFrozen(t.token());}
 public class_2487 witness(class_3218 w,class_3222 p){if(!actor(w,p))return null;try{return p.method_5647(new class_2487());}catch(RuntimeException|LinkageError refused){return null;}}
 public Path playerdata(class_3218 w){return w==world?playerdata:null;}
 public void quarantine(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m){if(w==world&&p!=null&&m!=null&&p.method_5667().equals(m.scope().owner()))fence.lost(p.method_5667());}
 public boolean submitIntent(byte[] marker,byte[] p,byte[] tag){return on()&&transport.intent(marker,p,tag);}
 public boolean submitNative(byte[] receipt,byte[] tag){return !server.method_18854()&&!retired&&transport.nativeReceipt(receipt,tag);}
 public boolean independentlySettled(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m,String file,String receipt){return actor(w,p)&&m.equals(marker(p))&&transport.settled(p.method_5667(),markSha(m),file,receipt);}
 public void tickNativeCharacterProfile(CorrectedWoodlandRuntimeComposition.Token t){
  if(t!=active||!on())throw new IllegalStateException("character host retired");profiles.tick();long now=world.method_8510();
  if(now%5!=0)return;for(var p:List.copyOf(players.values()))if(actor(world,p)&&!fence.frozen(p.method_5667()))try{
    var b=exactProfile(world,p);if(b!=null){transport.profile(DungeonRewardCommitWire.canonical(b.fields()),b.seal(profileKey),markSha(marker(p)));}
  }catch(Exception|LinkageError refused){/* current signed proof will expire, no authorization */}
 }
 public void tickTalentTransport(CorrectedNineTalentRuntime runtime,CorrectedWoodlandRuntimeComposition.Token t){
  if(t!=active||!on())throw new IllegalStateException("talent worker retired");
  for(CorrectedNineTalentRuntime.Proof r;(r=completed.poll())!=null;)runtime.readback(r);
  for(var msg:transport.permits()){var permit=CorrectedOwnerPermit.verify(msg.raw(),msg.seal(),common);if(permit==null||!permit.plan().lane().equals("TALENT"))continue;var owner=permit.plan().owner();var p=players.get(owner);if(!actor(world,p))continue;
   try{switch(permit.phase()){
    case "RESERVED" -> {long now=world.method_8510();if(now>permit.plan().expires()){if(fence.expiredUnstartedExact(p,permit.plan()))transport.expired(permit.plan(),msg.raw(),msg.seal(),now);break;}if(!fence.reservedExact(p,permit.plan())){if(proof.exact(world,p,now)==null||!runtime.reserve(msg.raw(),msg.seal()))break;}if(fence.reservedExact(p,permit.plan()))transport.reserved(permit.plan(),msg.raw(),msg.seal(),now);}
    case "STARTED" -> {var ticket=runtime.start(msg.raw(),msg.seal());if(ticket!=null)try{worker.execute(()->{try{var r=runtime.verifyWorker(ticket);if(r!=null)completed.add(r);}catch(Exception|LinkageError uncertain){fence.quarantine(ticket.token());}});}catch(RejectedExecutionException overflow){fence.quarantine(ticket.token());}}
    case "SETTLED","EXPIRED" -> {if(runtime.settle(msg.raw(),msg.seal())){retained.remove(owner);if(!fence.frozen(owner))transport.released(permit.plan(),msg.raw(),msg.seal(),world.method_8510());}}
   }}catch(Exception|LinkageError uncertain){if(fence.frozen(owner))fence.lost(owner);}
  }
 }
 public void retireNativeCharacterProfile(){if(retired)return;retired=true;if(input!=null)input.close();for(var p:players.values())fence.lost(p.method_5667());profiles.retire();transport.close();players.clear();retained.clear();worker.shutdown();}
}
