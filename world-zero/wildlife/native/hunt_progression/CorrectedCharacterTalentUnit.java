package origins.huntxp;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Actual candidate CHARACTER_PROFILE adapter. Early origin/earned progression
 * host must independently prepare and activate its native profile/save mirror;
 * talent menu alone cannot satisfy CHARACTER_PROFILE readiness. */
public final class CorrectedCharacterTalentUnit implements CorrectedWoodlandRuntimeComposition.Unit {
 interface Host extends CorrectedNineTalentRuntime.Host,CorrectedNineTalentCommand.NativeHost{
  Object prepareNativeCharacterProfile(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact);
  boolean armNativeCharacterProfile(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token active,Object preparation);
  boolean characterProfileReady(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token exact);
  void joinNativeCharacterProfile(class_3222 p,CorrectedWoodlandRuntimeComposition.Token exact);
  void leaveNativeCharacterProfile(class_3222 p,CorrectedWoodlandRuntimeComposition.Token exact);
  void tickNativeCharacterProfile(CorrectedWoodlandRuntimeComposition.Token exact);
  void retireNativeCharacterProfile();
  /** All signed transport results are queued off-thread, then drained on the
   * actual native thread, with exact owner/token/receipt validation. */
  void tickTalentTransport(CorrectedNineTalentRuntime exact,CorrectedWoodlandRuntimeComposition.Token active);
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final Host host;private final CorrectedNineTalentBudget.Book book;
 private final AttachmentType<FiftyHuntXpPersistentProfile> profile;private final AttachmentType<CorrectedNineTalentBudget.Mark> talent;private final SecretKey common,profileKey,nativeKey;
 private CorrectedWoodlandRuntimeComposition.Token token;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedNineTalentRuntime runtime;private boolean retired,armed;
 private CorrectedCharacterTalentUnit(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,Host h,CorrectedNineTalentBudget.Book b,AttachmentType<FiftyHuntXpPersistentProfile> p,AttachmentType<CorrectedNineTalentBudget.Mark> t,SecretKey common,SecretKey profileKey,SecretKey nativeKey){server=s;world=w;fence=f;code=c;host=h;book=b;profile=p;talent=t;this.common=common;this.profileKey=profileKey;this.nativeKey=nativeKey;}
 static CorrectedCharacterTalentUnit candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,Host h,byte[] tree,AttachmentType<FiftyHuntXpPersistentProfile> profile,AttachmentType<CorrectedNineTalentBudget.Mark> talent,SecretKey common,SecretKey profileKey,SecretKey nativeKey){
  if(!requested||s==null||w==null||f==null||c==null||h==null||!c.matchesActualClassOrigin(CorrectedCharacterTalentUnit.class)||!f.accepts(s,f.scope())||!CorrectedNineTalentBudget.STAGE.equals(f.scope().stage())||!FiftyHuntXpNativeSave.descriptor(profile)||!CorrectedNineTalentSave.descriptor(talent)||!CorrectedNineTalentRuntime.distinct(common,profileKey,nativeKey))return null;
  return new CorrectedCharacterTalentUnit(s,w,f,c,h,new CorrectedNineTalentBudget.Book(tree),profile,talent,common,profileKey,nativeKey);
 }
 @Override public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s!=server||w!=world||f!=fence||!f.accepts(s,scope)||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("CHARACTER_PROFILE") instanceof String sha))return null;
  Object receipt=host.prepareNativeCharacterProfile(s,w,scope);if(receipt==null)return null;
  prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.CHARACTER_PROFILE,scope,sha,receipt,f);return prepared;
 }
 @Override public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared exact){
  if(retired||s!=server||w!=world||inactive==null||inactive.active()||prepared==null||exact!=prepared||token!=null)return false;token=inactive;return true;
 }
 private boolean current(CorrectedWoodlandRuntimeComposition.Token t){return !retired&&t!=null&&t==token&&t.current(server,fence.scope());}
 @Override public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token active){
  if(s!=server||!current(active))throw new IllegalStateException("inactive corrected native profile adapter");
  if(!armed){
   try{
    if(s.method_3788()!=0||!host.armNativeCharacterProfile(s,world,active,prepared.receipt())||!host.characterProfileReady(s,world,active))throw new IllegalStateException("actual native earned profile did not arm");
    runtime=CorrectedNineTalentRuntime.candidate(true,s,world,code,fence,host,book,profile,talent,common,profileKey,nativeKey);
    if(runtime==null||!CorrectedNineTalentCommand.nativeInstall(s,active,fence,runtime,host,book))throw new IllegalStateException("actual corrected talent command unavailable");armed=true;
   }catch(Exception|LinkageError error){retire();throw new IllegalStateException("corrected native character profile arming failed",error);}
  }
  if(!activated(active))throw new IllegalStateException("corrected native character authority changed");
  host.tickNativeCharacterProfile(active);host.tickTalentTransport(runtime,active);
 }
 @Override public boolean activated(CorrectedWoodlandRuntimeComposition.Token active){return current(active)&&armed&&runtime!=null&&server.method_3734().method_9235().getRoot().getChild(CorrectedNineTalentCommand.NAME)!=null&&host.characterProfileReady(server,world,active);}
 @Override public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!activated(active))throw new IllegalStateException("unavailable corrected character profile");host.joinNativeCharacterProfile(p,active);}
 @Override public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!activated(active))throw new IllegalStateException("unavailable corrected character profile");if(p!=null)fence.lost(p.method_5667());host.leaveNativeCharacterProfile(p,active);}
 /** Current actual earned profile and exact retained native life/room identities. */
 /** Actual current native identity for other independently authorized
  * routines. A frozen profile may be read, never changed, only with the exact
  * same shared native reservation or write token. */
 public boolean boundTo(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f){return !retired&&s==server&&w==world&&f==fence;}
 CorrectedTalentHost.Progression progression(class_3218 w,class_3222 p,byte[] rewardKey,byte[] xpKey){
  return w==world&&p!=null&&token!=null&&activated(token)&&host instanceof CorrectedTalentHost nativeHost?nativeHost.progression(w,p,rewardKey,xpKey):null;
 }
 public FiftyCurrentHuntProfileProof currentEarnedProof(class_3218 w,class_3222 p){
  return w==world&&p!=null&&token!=null&&activated(token)&&!fence.frozen(p.method_5667())?host.exactProfile(w,p):null;
 }
 public FiftyCurrentHuntProfileProof retainedEarnedProof(class_3218 w,class_3222 p,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(w!=world||p==null||plan==null||token==null||!activated(token)||!plan.owner().equals(p.method_5667())||p.method_45163()==null||!plan.session().equals(p.method_45163().comp_1085()))return null;
  boolean exact=write==null?(fence.reservedExact(p,plan)||fence.startedExactUnclaimed(p,plan)):(write.plan().equals(plan)&&fence.stillFrozen(write));
  return exact?host.exactProfile(w,p):null;
 }
 public origins.nativeproof.CorrectedCaptureActorGate.Profile retainedCaptureBinding(class_3218 w,class_3222 p,int tick,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(w!=world||plan==null||!"CAPTURE_STOCK".equals(plan.lane())||token==null||!activated(token)||!(host instanceof CorrectedTalentHost nativeHost))return null;
  return Stage33RetainedCaptureProfile.observe(server,w,p,tick,fence,plan,write,nativeHost::retainedCaptureState);
 }
 public origins.nativeproof.CorrectedCaptureActorGate.Profile retainedGearBinding(class_3218 w,class_3222 p,int tick,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(w!=world||plan==null||!"GEAR".equals(plan.lane())||token==null||!activated(token)||!(host instanceof CorrectedTalentHost nativeHost))return null;
  return Stage33RetainedCaptureProfile.observe(server,w,p,tick,fence,plan,write,nativeHost::retainedCaptureState);
 }
 public origins.nativeproof.CorrectedCaptureActorGate.Profile retainedSignatureBinding(class_3218 w,class_3222 p,int tick,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken write){
  if(w!=world||plan==null||write==null||!"SIGNATURE_CRAFT".equals(plan.lane())||token==null||!activated(token)||!(host instanceof CorrectedTalentHost nativeHost))return null;
  return Stage33RetainedCaptureProfile.observe(server,w,p,tick,fence,plan,write,nativeHost::retainedCaptureState);
 }
 public record EarnedBinding(Stage33ClassProfileView profile,Object session,Object life,Object combatProfile,Object room){}
 public EarnedBinding earnedBinding(class_3218 w,class_3222 p,int tick){
  return w==world&&token!=null&&activated(token)&&host instanceof CorrectedTalentHost nativeHost?nativeHost.earnedBinding(w,p,tick):null;
 }
 @Override public void retire(){if(retired)return;retired=true;armed=false;if(runtime!=null)runtime.retire();host.retireNativeCharacterProfile();}
}
