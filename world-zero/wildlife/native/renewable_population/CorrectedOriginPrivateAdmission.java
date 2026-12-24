package origins.nativeproof;
import java.util.*;
import java.nio.file.Path;
import java.security.*;
import java.util.concurrent.ArrayBlockingQueue;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.*;

/** Explicit private concrete admission. Actual native callbacks emit immutable
 * receipts; separate reviewed worker calls drain and installs signed frames.
 * No default activation, automatic first-service input, or score-only profile. */
public final class CorrectedOriginPrivateAdmission implements CorrectedOriginCompositionUnit.Admission {
 private record Wire(byte[] raw,byte[] tag){Wire{raw=raw.clone();tag=tag.clone();}}
 private interface Work{void run()throws Exception;}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedNativeOwnerFence fence;
 private final CorrectedOriginNativeAck ack;private final CorrectedOriginWorkerControl control;private final CorrectedOwnerCoordinatorCache coordinator;
 private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final SecretKey common,paidKey,resumeKey;
 private final Map<UUID,class_3222> actors=new HashMap<>();
 private final Map<UUID,CorrectedOriginNativeSave.DurableProof> historical=new HashMap<>(),guardianClasses=new HashMap<>();
 private CorrectedOriginRuntime activeOrigin;private CorrectedStarterServiceRuntime activeStarter;private CorrectedGuardianClassObserver guardianObserver;private GuardianRoomSource guardianRooms;private CorrectedWoodlandRuntimeComposition.Token activeToken;
 private final ArrayBlockingQueue<Wire> outbound=new ArrayBlockingQueue<>(256);
 private final ArrayBlockingQueue<Work> work=new ArrayBlockingQueue<>(100),returned=new ArrayBlockingQueue<>(100);
 public CorrectedOriginPrivateAdmission(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedNativeOwnerFence fence,CorrectedOriginNativeAck ack,CorrectedOriginWorkerControl control,CorrectedOwnerCoordinatorCache coordinator,Full43RuntimeCodeWitness.Witness code,String adapter,SecretKey common,SecretKey paidKey,SecretKey resumeKey){
  if(s==null||w==null||scope==null||!scope.exact()||fence==null||ack==null||control==null||coordinator==null||code==null||!code.matchesActualClassOrigin(getClass())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!Objects.equals(adapter,pins.get("ORIGIN"))||!FiftyRegionalAdmission.digest(adapter)||!ModeCaptureSpawnProof.distinct(common,paidKey,resumeKey)||!ack.exact(s,w,scope,fence)||!ack.distinct(common,paidKey,resumeKey)||!control.exact(scope,ack.boot(),Thread.currentThread())||!control.distinct(ack,common,paidKey,resumeKey)||!coordinator.exact(fence.scope(),ack.boot(),Thread.currentThread()))throw new IllegalArgumentException("explicit exact reviewed origin host");
  server=s;world=w;this.scope=scope;this.fence=fence;this.ack=ack;this.control=control;this.coordinator=coordinator;this.code=code;this.adapter=adapter;this.common=common;this.paidKey=paidKey;this.resumeKey=resumeKey;
 }
 @Override public CorrectedOriginNativeAck nativeAck(){return ack;}
 @Override public boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope f,CorrectedOriginScope o,String a){return s==server&&w==world&&s.method_18854()&&fence.accepts(s,f)&&scope.equals(o)&&adapter.equals(a)&&code.matchesActualClassOrigin(getClass())&&coordinator.ready()&&control.ready(w.method_8510());}
 @Override public boolean currentCorrectedRuntime(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,long t){return s==server&&w==world&&s.method_18854()&&scope.equals(sc)&&world.method_8510()==t&&fence.accepts(s,fence.scope())&&control.ready(t)&&coordinator.ready()&&CorrectedOriginGateAuthority.current(s,w,fence);}
 @Override public boolean currentCorrectedRuntime(class_3218 w,class_3222 a,CorrectedOriginScope sc,long t){return currentCorrectedRuntime(server,w,sc,t)&&ack.actor(a);}
 @Override public boolean noLegacyOrEarned(MinecraftServer s,class_3218 w,class_3222 a){return s==server&&noLegacyOrEarned(w,a);}
 @Override public boolean noLegacyOrEarned(class_3218 w,class_3222 a){return w==world&&ack.noLegacy(a);}
 @Override public boolean noLegacyPaid(class_3218 w,class_3222 a){return noLegacyOrEarned(w,a);}
 private CorrectedOriginWorkerControl.Row row(class_3222 a,long tick){return ack.noLegacy(a)?control.current(a.method_5667(),a.method_45163().comp_1085(),tick):null;}
 @Override public boolean independentFreshOrigin(MinecraftServer s,class_3218 w,class_3222 a){var r=row(a,w.method_8510());if(s!=server||w!=world||!ack.cleanEmpty(a)||r==null||!r.fresh())return false;if(!fence.frozen(a.method_5667()))return true;for(var x:r.permits()){var q=CorrectedOwnerPermit.verify(x.raw(),x.tag(),common);if(q!=null&&"ORIGIN".equals(q.plan().lane())&&coordinator.active(q)&&(fence.reservedExact(a,q.plan())||fence.startedExactUnclaimed(a,q.plan())))return true;}return false;}
 @Override public boolean settledCurrent(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p,long t){var r=row(a,t);return w==world&&p!=null&&r!=null&&r.origin()!=null&&Arrays.equals(p.payload(),r.origin().raw());}
 @Override public boolean independentlySettledField(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p,long t){return p!=null&&"FIELD".equals(p.marker().phase())&&settledCurrent(w,a,p,t);}
 @Override public boolean independentlySettledService(class_3218 w,class_3222 a,CorrectedStarterServiceWriter.Proof p,long t){var r=row(a,t);return w==world&&p!=null&&r!=null&&r.service()!=null&&Arrays.equals(p.custodyPayload(),r.service().custody().raw())&&Arrays.equals(p.payload(),r.service().summary().raw());}
 @Override public CorrectedStarterServiceWriter.Custody exactCustody(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p){
  if(!independentlySettledField(w,a,p,w.method_8510()))return null;var r=row(a,w.method_8510());if(r==null)return null;var inv=CorrectedStarterServiceWriter.inventory(a);int slot=a.method_31548().field_7545;if(slot<0||slot>8)return null;
  CorrectedStarterServiceWriter.Custody found=null;for(var c:r.custody())if(CorrectedStarterServiceWriter.tool(inv[slot],w.method_30349(),c)&&CorrectedStarterServiceWriter.grade(inv[40],w.method_30349(),c.realm(),c.partSha())>=0){if(found!=null)return null;found=c;}return found;
 }
 @Override public boolean exactRespawnRealm(MinecraftServer s,class_3218 w,class_3222 a,int realm){
  if(s!=server||w!=world||!server.method_18854()||a==null||fence.frozen(a.method_5667()))return false;var m=ack.loadedRespawn(a);if(m==null||m.realm()!=realm)return false;
  var r=control.current(a.method_5667(),a.method_45163().comp_1085(),w.method_8510());if(r==null||r.origin()==null||r.fresh())return false;try{var v=com.google.gson.JsonParser.parseString(new String(r.origin().raw(),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();return m.digest().equals(ModeV2DeploymentPermit.str(v,"nativeProfileSha"));}catch(RuntimeException denied){return false;}
 }
 @Override public boolean exactPaidFileCurrent(MinecraftServer s,class_3218 w,class_3222 a,CorrectedPaidStarterProof p){var r=row(a,w.method_8510());if(s!=server||w!=world||p==null||r==null||r.service()==null)return false;var x=r.service().summary();var proof=CorrectedPaidStarterProof.verify(scope,x.raw(),x.tag(),paidKey,w.method_8510());return proof!=null&&proof.same(p);}
 @Override public boolean exactPaidResumeCurrent(MinecraftServer s,class_3218 w,class_3222 a,CorrectedStarterServiceWriter.ResumeProof p){
  if(s!=server||w!=world||p==null||!p.current(s,w,a))return false;var r=row(a,w.method_8510());if(r==null||r.service()==null)return false;var x=r.service().summary();var proof=CorrectedPaidStarterProof.verify(scope,x.raw(),x.tag(),paidKey,w.method_8510());return proof!=null&&p.receiptSha().equals(proof.receiptSha());
 }
 @Override public boolean submitPaidResume(CorrectedStarterServiceWriter.ResumeProof p){if(!server.method_18854()||p==null)return false;var a=actors.get(p.owner());if(!exactPaidResumeCurrent(server,world,a,p))return false;try{return submit(p.payload(),p.seal(resumeKey));}catch(GeneralSecurityException denied){return false;}}
 @Override public boolean settledNoEffect(class_3218 w,CorrectedOriginNativeSave.NoEffectProof p,long t){
  if(w!=world||p==null)return false;var f=p.fields();var owner=UUID.fromString(((String)f.get("owner")).replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));var a=actors.get(owner);var r=row(a,t);if(r==null)return false;
  try{String sha=ModeCaptureSpawnProof.serial(p.payload());for(var x:r.permits()){var q=CorrectedOwnerPermit.verify(x.raw(),x.tag(),common);if(q!=null&&"ORIGIN".equals(q.plan().lane())&&"SETTLED".equals(q.phase())&&sha.equals(q.receipt())&&coordinator.released(q))return true;}}catch(GeneralSecurityException|RuntimeException denied){return false;}return false;
 }
 private boolean submit(byte[] raw,byte[] tag){return raw!=null&&raw.length>0&&raw.length<=4096&&tag!=null&&tag.length==32&&outbound.offer(new Wire(raw,tag));}
 @Override public boolean submitObserved(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitPlannedClass(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitPlannedRoute(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitPlannedGuardian(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitDurable(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitNoEffect(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitStarterPreflight(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public synchronized boolean submitStarterNative(byte[] a,byte[] b,byte[] c,byte[] d){return outbound.remainingCapacity()>=2&&submit(a,b)&&submit(c,d);}
 /** Exact independently retained actual room source, shared with combat. */
 public interface GuardianRoomSource{
  boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  Object originalRoom(class_3218 w,class_3222 p,int tick);
 }
 public boolean configureGuardianRoom(GuardianRoomSource rooms){
  if(!server.method_18854()||server.method_3788()!=0||rooms==null||guardianRooms!=null||guardianObserver!=null||!rooms.exactReviewed(server,world,fence.scope())||!code.matchesActualClassOrigin(CorrectedGuardianClassObserver.class))return false;guardianRooms=rooms;return true;
 }
 private void mountGuardian(){
  if(guardianRooms==null||guardianObserver!=null||activeOrigin==null||server.method_3788()!=0)return;
  guardianObserver=CorrectedGuardianClassObserver.armWoodland(true,server,world,new CorrectedGuardianClassObserver.Host(){
   public CorrectedGuardianClassObserver.Home currentHome(MinecraftServer s,class_3218 w,class_3222 a,int tick){
    if(s!=server||w!=world||a==null||!server.method_18854()||server.method_3780()!=tick||actors.get(a.method_5667())!=a||!ack.noLegacy(a)||!guardianRooms.exactReviewed(s,w,fence.scope())||!CorrectedOriginGateAuthority.current(s,w,fence))return null;
    var p=activeOrigin.guardianHome(a);if(p==null)return null;var room=guardianRooms.originalRoom(w,a,tick);var session=a.method_45163();return room==null||session==null?null:new CorrectedGuardianClassObserver.Home(scope.fields(),a.method_5667(),session.comp_1085(),p.marker().realm(),p.marker().digest(),p,session,a,p.marker(),room);
   }
   public boolean exactSelectedRuntime(MinecraftServer s,class_3218 w,Map<String,String> sc,long tick){return scope.fields().equals(sc)&&currentCorrectedRuntime(s,w,scope,tick);}
   public Object reserve(MinecraftServer s,class_3218 w,class_3222 a,CorrectedGuardianClassObserver.Home h,class_7472 packet,com.mojang.brigadier.context.CommandContext<class_2168> cmd,int t){return null;}
   public boolean plannedMode(){return true;}
   public boolean submitPlanned(CorrectedGuardianClassObserver.Planned p){return activeOrigin.submitGuardianPlanned(p);}
   public Object plannedOperation(CorrectedGuardianClassObserver.Planned p){return activeOrigin.plannedGuardianOperation(p);}
   public boolean retains(MinecraftServer s,class_3218 w,class_3222 a,CorrectedGuardianClassObserver.Home h,Object op,int t){return s==server&&w==world&&server.method_3780()==t&&op instanceof CorrectedOriginRuntime.GuardianReservation r&&r.plan().owner().equals(a.method_5667())&&activeOrigin.guardianReservedExact(r);}
   public void observed(CorrectedGuardianClassObserver.Observation o){if(!activeOrigin.consumeGuardian(o.actor(),o))fence.externalMutation(o.owner());}
   public void uncertain(UUID owner,Object op){fence.externalMutation(owner);}
  },code);
 }
 public void retireGuardian(){if(server.method_18854()&&guardianObserver!=null){guardianObserver.close();guardianObserver=null;}}
 /** Opaque current actual native profile AND independently released saved receipt.
  * Public read-only facade for economy/combat; never returns scoreboard authority. */
 public record ReleasedProfile(CorrectedOriginNativeSave.CurrentProof proof,String receiptSha){}
 public ReleasedProfile currentProfile(class_3222 actor){return actor==null||fence.frozen(actor.method_5667())?null:exactProfile(actor);}
 private ReleasedProfile exactProfile(class_3222 actor){
  if(!server.method_18854()||actor==null||activeOrigin==null||activeToken==null||!activeToken.current(server,fence.scope())||!CorrectedOriginGateAuthority.current(server,world,fence)||actors.get(actor.method_5667())!=actor)return null;
  var r=row(actor,world.method_8510());if(r==null||r.origin()==null)return null;var p=activeOrigin.currentCharacter(actor);if(p==null)return null;
  try{return new ReleasedProfile(p,ModeCaptureSpawnProof.serial(r.origin().raw()));}catch(GeneralSecurityException denied){return null;}
 }
 /** Exact native common RESERVED/STARTED (unclaimed) or claimed token read-only
  * profile joins a specific retained released origin receipt, not an arbitrary frozen actor. */
 private static boolean ordinaryRetainedLane(String lane){return Set.of("TOOL_ISSUE","WORKSHOP","STARTER_REPAIR_CRAFT","TOOL_REPAIR_CRAFT","TOOL_REPAIR_USE","FOOD_HARVEST","COOK","ALCHEMY","ALCHEMY_USE","FROSTIRON_BRACE","FISHING").contains(lane);}
 private static boolean ordinaryRetainedPhase(String lane,Object phase){
  return switch(lane){case "WORKSHOP","TOOL_REPAIR_CRAFT","TOOL_REPAIR_USE","COOK","ALCHEMY","ALCHEMY_USE","FROSTIRON_BRACE","FISHING"->"PAID".equals(phase);case "STARTER_REPAIR_CRAFT"->"FIELD".equals(phase);case "FOOD_HARVEST"->Set.of("CLASS","FIELD","PAID").contains(phase);case "TOOL_ISSUE"->true;default->false;};
 }
 public ReleasedProfile retainedProfile(class_3222 actor,String receiptSha,CorrectedOwnerPermit.Plan plan){
  if(!server.method_18854()||!ack.noLegacy(actor)||plan==null||!ordinaryRetainedLane(plan.lane())||!actor.method_5667().equals(plan.owner())||!Objects.equals(actor.method_45163().comp_1085(),plan.session())||!fence.reservedExact(actor,plan)&&!fence.startedExactUnclaimed(actor,plan))return null;
  var p=exactProfile(actor);return p!=null&&p.receiptSha().equals(receiptSha)&&ordinaryRetainedPhase(plan.lane(),p.proof().fields().get("phase"))?p:null;
 }
 public ReleasedProfile retainedProfile(class_3222 actor,String receiptSha,CorrectedNativeOwnerFence.WriteToken token){
  if(!server.method_18854()||!ack.noLegacy(actor)||token==null||!ordinaryRetainedLane(token.plan().lane())||!actor.method_5667().equals(token.plan().owner())||!Objects.equals(actor.method_45163().comp_1085(),token.plan().session())||!fence.stillFrozen(token))return null;
  var p=exactProfile(actor);return p!=null&&p.receiptSha().equals(receiptSha)&&ordinaryRetainedPhase(token.plan().lane(),p.proof().fields().get("phase"))?p:null;
 }
 /** Exact capture-only retained readback under actual common CAPTURE_STOCK
  * freeze. Not a combat/loadout authority, no earned fallback, PAID origin only. */
 public static final class CaptureBinding {
  private final CorrectedOriginNativeSave.CurrentProof proof;private final CorrectedOriginNativeSave.DurableProof durable;private final String receipt;
  private CaptureBinding(CorrectedOriginNativeSave.CurrentProof proof,CorrectedOriginNativeSave.DurableProof durable,String receipt){this.proof=proof;this.durable=durable;this.receipt=receipt;}
  public CorrectedOriginNativeSave.CurrentProof proof(){return proof;}public CorrectedOriginNativeSave.DurableProof durable(){return durable;}public String receiptSha(){return receipt;}
 }
 public CaptureBinding retainedCaptureProfile(class_3222 actor,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed){return retainedLaneProfile(actor,plan,claimed,"CAPTURE_STOCK",true);}
 /** Separate GEAR-only retained readback; no capture or combat authorization. */
 public CaptureBinding retainedGearProfile(class_3222 actor,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed){return retainedLaneProfile(actor,plan,claimed,"GEAR",false);}
 /** Exact claimed SIGNATURE_CRAFT early Hunter Lv3 source only. */
 public CaptureBinding retainedSignatureProfile(class_3222 actor,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed){
  if(actor==null||plan==null||claimed==null||!"SIGNATURE_CRAFT".equals(plan.lane()))return null;
  var b=retainedLaneProfile(actor,plan,claimed,"SIGNATURE_CRAFT",true);
  return b!=null&&b.durable().marker().role()==3&&Integer.valueOf(3).equals(b.proof().fields().get("characterLevel"))?b:null;
 }
 private CaptureBinding retainedLaneProfile(class_3222 actor,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed,String lane,boolean paidOnly){
  if(!server.method_18854()||!ack.noLegacy(actor)||plan==null||!lane.equals(plan.lane())||!actor.method_5667().equals(plan.owner())||!actor.method_45163().comp_1085().equals(plan.session())||!(claimed==null?fence.reservedExact(actor,plan)||fence.startedExactUnclaimed(actor,plan):plan.equals(claimed.plan())&&fence.stillFrozen(claimed)))return null;
  var p=exactProfile(actor);var r=row(actor,world.method_8510());if(p==null||r==null||!r.emptyTalent()||paidOnly&&!"PAID".equals(p.proof().fields().get("phase")))return null;var d=activeOrigin.currentCombatProof(actor);if(d==null||!d.marker().digest().equals(p.proof().fields().get("nativeProfileSha")))return null;
  if(d.marker().role()==6&&(r.guardianClass()==null||activeOrigin.guardianClass(actor,d,r.guardianClass().raw(),r.guardianClass().tag())==null))return null;return new CaptureBinding(p.proof(),d,p.receiptSha());
 }
 /** Opaque exact early native combat source. Its proof object cannot be
  * caller-created; every read rejoins current signed worker and actual attachment. */
 public static final class CombatBinding{
  private final CorrectedOriginNativeSave reader;private final CorrectedOriginNativeSave.DurableProof durable,guardian;private final boolean empty;
  private CombatBinding(CorrectedOriginNativeSave reader,CorrectedOriginNativeSave.DurableProof p,CorrectedOriginNativeSave.DurableProof g,boolean e){this.reader=reader;durable=p;guardian=g;empty=e;}
  public CorrectedOriginNativeSave reader(){return reader;}public CorrectedOriginNativeSave.DurableProof durable(){return durable;}public CorrectedOriginNativeSave.DurableProof guardianClass(){return guardian;}public boolean emptyTalent(){return empty;}
 }
 /** Exact frozen DUNGEON_REWARD original PAID migration source only.
  * Does not expose an ordinary current combat view or a fresh starter writer. */
 public CombatBinding retainedRewardSource(class_3222 actor,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claimed){
  if(actor==null||plan==null||!"DUNGEON_REWARD".equals(plan.lane()))return null;
  var b=retainedLaneProfile(actor,plan,claimed,"DUNGEON_REWARD",true);if(b==null)return null;
  var r=row(actor,world.method_8510());var reader=activeOrigin.combatReader();
  if(r==null||r.origin()==null||!r.emptyTalent()||reader==null||!Arrays.equals(b.durable().payload(),r.origin().raw()))return null;
  CorrectedOriginNativeSave.DurableProof guardian=null;
  if(b.durable().marker().role()==6){var g=r.guardianClass();if(g==null)return null;guardian=activeOrigin.guardianClass(actor,b.durable(),g.raw(),g.tag());if(guardian==null)return null;}
  return new CombatBinding(reader,b.durable(),guardian,true);
 }
 public CombatBinding currentCombat(class_3222 actor){
  var profile=currentProfile(actor);if(profile==null)return null;var r=row(actor,world.method_8510());if(r==null||r.origin()==null||!r.emptyTalent())return null;var p=activeOrigin.currentCombatProof(actor);var reader=activeOrigin.combatReader();if(p==null||reader==null||!Arrays.equals(p.payload(),r.origin().raw()))return null;
  CorrectedOriginNativeSave.DurableProof guardian=null;if(p.marker().role()==6){var source=r.guardianClass();if(source==null)return null;guardian=activeOrigin.guardianClass(actor,p,source.raw(),source.tag());if(guardian==null)return null;var prior=guardianClasses.get(actor.method_5667());if(prior!=null&&Arrays.equals(prior.payload(),guardian.payload()))guardian=prior;else guardianClasses.put(actor.method_5667(),guardian);}
  return new CombatBinding(reader,p,guardian,true);
 }
 /** Distinct paid phase actual native proof for earned XP migration ingress.
  * Still needs the separately reviewed earned lane and owner permit. */
 public CorrectedOriginNativeSave.FreshFirstServiceProof currentPaidMigration(class_3222 actor)throws GeneralSecurityException{
  var p=currentProfile(actor);return p==null||!"PAID".equals(p.proof().fields().get("phase"))?null:activeOrigin.freshFirstService(actor);
 }
 /** Distinct actual PAID origin lineage after earned installation; no fresh,
  * current origin or inventory write authorization survives this read. */
 public CorrectedOriginNativeSave.DurableProof historicalPaidLineage(class_3222 actor,origins.huntxp.FiftyCurrentHuntProfileProof earned){
  if(!server.method_18854()||actor==null||earned==null||activeOrigin==null||activeToken==null||!activeToken.current(server,fence.scope())||!CorrectedOriginGateAuthority.current(server,world,fence)||actors.get(actor.method_5667())!=actor||!ack.historical(actor)||fence.frozen(actor.method_5667()))return null;
  var r=control.current(actor.method_5667(),actor.method_45163().comp_1085(),world.method_8510());if(r==null||r.fresh()||r.origin()==null)return null;var proof=activeOrigin.historicalPaid(actor,r.origin().raw(),r.origin().tag(),earned);if(proof==null)return null;var prior=historical.get(actor.method_5667());if(prior!=null&&Arrays.equals(prior.payload(),proof.payload()))return prior;historical.put(actor.method_5667(),proof);return proof;
 }
 @Override public void joined(MinecraftServer s,class_3222 a,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact){if(s==server&&exact.current(s,fence.scope())&&(ack.noLegacy(a)||ack.historical(a))&&actors.size()<50){activeOrigin=origin;activeStarter=starter;activeToken=exact;actors.put(a.method_5667(),a);ack.admission(a);}}
 @Override public void left(MinecraftServer s,class_3222 a,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact){if(s==server&&a!=null){actors.remove(a.method_5667(),a);historical.remove(a.method_5667());guardianClasses.remove(a.method_5667());ack.forgetAdmission(a.method_5667());}}
 @Override public boolean submitStarterInput(CorrectedOriginNativeObserver.ServiceInput p){
  if(!server.method_18854()||p==null||activeOrigin==null||activeStarter==null||activeToken==null||!activeToken.current(server,fence.scope())||!CorrectedOriginGateAuthority.current(server,world,fence)||p.tick()!=world.method_8510()||actors.get(p.actor().method_5667())!=p.actor()||!ack.noLegacy(p.actor())||!p.session().equals(p.actor().method_45163().comp_1085())||fence.frozen(p.actor().method_5667()))return false;
  try{var prior=activeOrigin.currentField(p.actor());return prior!=null&&prior.marker().realm()==p.realm()&&activeStarter.preparePlanned(p.actor(),prior,UUID.randomUUID(),world.method_8510()+20)!=null;}catch(GeneralSecurityException denied){return false;}
 }
 /** Explicit call from separately reviewed native interaction, never auto-service on approach. */
 public CorrectedStarterServiceWriter.Preview requestService(class_3222 a,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact)throws GeneralSecurityException{
  if(!CorrectedStarterServiceInput.actualPath()||a==null||actors.get(a.method_5667())!=a||!exact.current(server,fence.scope())||fence.frozen(a.method_5667()))return null;var p=origin.currentField(a);return p==null?null:starter.preparePlanned(a,p,UUID.randomUUID(),world.method_8510()+20);
 }
 @Override public void pump(MinecraftServer s,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact){
  if(s!=server||!exact.current(s,fence.scope()))return;CorrectedOriginGateAuthority.enforce(s,world,fence);activeOrigin=origin;activeStarter=starter;activeToken=exact;mountGuardian();long t=world.method_8510();if(t%4==0)ack.clock();if(!CorrectedOriginGateAuthority.current(s,world,fence)){for(var a:List.copyOf(actors.values()))if(t%10==0)ack.admission(a);return;}
  Work done;while((done=returned.poll())!=null){try{done.run();}catch(Exception|LinkageError denied){/* retained lock stays closed */}}
  for(var a:List.copyOf(actors.values())){
   if(!ack.noLegacy(a)){if(t%10==0&&ack.historical(a))ack.admission(a);continue;}if(t%10==0)ack.admission(a);var r=row(a,t);if(r==null)continue;
   if(r.origin()!=null)origin.recoverCurrent(a,r.origin().raw(),r.origin().tag());
   if(r.service()!=null){var p=origin.currentField(a);if(p!=null){starter.recover(a,p,r.service().custody().raw(),r.service().custody().tag(),r.service().summary().raw(),r.service().summary().tag());try{var paid=starter.currentPaid(a);if(paid!=null)origin.consumePaid(a,paid);else{var resume=starter.resume(a);if(resume!=null)origin.consumePaidResume(a,resume);}}catch(GeneralSecurityException denied){/* no new origin authority */}}}
   for(var wire:r.permits()){
    try{var q=CorrectedOwnerPermit.verify(wire.raw(),wire.tag(),common);if(q==null||!q.plan().owner().equals(a.method_5667())||!q.plan().session().equals(a.method_45163().comp_1085()))continue;boolean o="ORIGIN".equals(q.plan().lane());
     switch(q.phase()){
      case "RESERVED" -> {if(!coordinator.active(q))continue;if(t>q.plan().expires()){if(o){if(!origin.proveGuardianUnstarted(wire.raw(),wire.tag()))origin.proveUnstarted(wire.raw(),wire.tag());}else if("FIELD_USE".equals(q.plan().lane()))starter.proveUnstarted(wire.raw(),wire.tag());continue;}if(o){if(!origin.reservePlannedGuardian(wire.raw(),wire.tag())&&!origin.reservePlannedClass(wire.raw(),wire.tag())&&!origin.reservePlannedRoute(wire.raw(),wire.tag()))origin.reserve(wire.raw(),wire.tag());}else if("FIELD_USE".equals(q.plan().lane()))starter.reserve(wire.raw(),wire.tag());}
      case "STARTED" -> {if(!coordinator.active(q)||work.remainingCapacity()==0)continue;if(o){
       origin.startPlannedGuardian(wire.raw(),wire.tag());origin.startPlannedClass(wire.raw(),wire.tag());origin.startPlannedRoute(wire.raw(),wire.tag());var ticket=origin.start(wire.raw(),wire.tag());if(ticket!=null)work.offer(()->{var p=origin.verifyWorker(ticket);if(p!=null)returned.put(()->origin.readback(ticket,p));});
       else {var maybe=origin.missedGuardian(a.method_5667());if(maybe==null)maybe=origin.missedPlanned(a.method_5667());final var missed=maybe;if(missed!=null)work.offer(()->{var p=origin.verifyMissedWorker(missed);if(p!=null)returned.put(()->origin.readbackMissed(missed,p));});}
      }else if("FIELD_USE".equals(q.plan().lane())){var ticket=starter.start(wire.raw(),wire.tag());if(ticket!=null)work.offer(()->{var p=starter.verifyWorker(ticket);if(p!=null)returned.put(()->starter.readback(ticket,p));});}}
      case "SETTLED" -> {if(!coordinator.released(q))continue;if(o){if(!origin.settle(wire.raw(),wire.tag()))origin.settleMissed(wire.raw(),wire.tag());}else if("FIELD_USE".equals(q.plan().lane()))starter.settle(wire.raw(),wire.tag());}
      case "EXPIRED" -> {if(coordinator.released(q)){if(o){if(!origin.expireGuardianUnstarted(wire.raw(),wire.tag(),guardianObserver))origin.expirePlanned(wire.raw(),wire.tag());}else if("FIELD_USE".equals(q.plan().lane()))starter.expireUnstarted(wire.raw(),wire.tag());}}
      default -> {}
     }
    }catch(Exception|LinkageError denied){/* native owner fence retains unresolved custody */}
   }
   if(guardianObserver!=null)guardianObserver.offer(a);
  }
  if(guardianObserver!=null)guardianObserver.pump();
 }
 /** Actual worker only: file publication and native player-file fsync/readback.
  * Does not invoke game methods or hold native thread waiting for I/O. */
 public synchronized int drain(Path directory)throws Exception{
  if(server.method_18854())return 0;int n=ack.drain(directory);Work next;while((next=work.poll())!=null)next.run();
  Wire e;while((e=outbound.peek())!=null){byte[] b=CorrectedOriginWire.canonical(Map.of("raw",Base64.getEncoder().encodeToString(e.raw),"tag",HexFormat.of().formatHex(e.tag)));RenewableNativeReceiptSpool.publishModeV2Exact(directory,ModeCaptureSpawnProof.serial(b),b);outbound.remove();n++;}return n;
 }
}
