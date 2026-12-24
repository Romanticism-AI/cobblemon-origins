package origins.nativeproof;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.equipment.*;
import origins.huntxp.*;
import origins.partybond.root.CorrectedCombatRuntimeAssembly;
import origins.partybond.root.CorrectedSupportBondRuntimeAdapter;
import origins.partybond.root.CorrectedAbraTeleportRuntimeAdapter;
import origins.qa.lifecycle.*;
import origins.wilddrops.CorrectedDropHostTransport;
import origins.workshop.CorrectedProfessionEconomyUnit;
import origins.workshop.CorrectedCaptureStockRegistrySpool;
import origins.workshop.CorrectedCaptureNurserySource;
import origins.workshop.CorrectedCaptureProcurementRuntime;
import origins.workshop.CorrectedProfessionEconomyFactory;
import origins.fishing.CorrectedFishingFactory;

/** Typed real ten-unit assembly. All filesystem/key provision is external
 * and independently reviewed. Initial native origin/capture/population clock
 * pulses precede signed worker frames; later candidates use the SAME exact
 * core, unified profiles, progression source, common owner cache and fence.
 * No class-name placeholder or arbitrary Unit callback can fill the roster. */
public final class CorrectedIntegratedUnitFactory implements CorrectedPrivateBootHosts.UnitFactory{
 public record SignatureReview(byte[] reviewRaw,byte[] reviewTag,SecretKey reviewKey,SecretKey request,SecretKey offer,SecretKey moveReviewKey,SecretKey moveVisualKey,byte[] moveReviewRaw,byte[] moveReviewTag,byte[] signatureIndex,byte[] basicVisualIndex,byte[] resource,byte[] data,byte[] pilot,CorrectedSignatureVisualControl.Keys publicKeys){
  public SignatureReview{reviewRaw=reviewRaw.clone();reviewTag=reviewTag.clone();moveReviewRaw=moveReviewRaw.clone();moveReviewTag=moveReviewTag.clone();signatureIndex=signatureIndex.clone();basicVisualIndex=basicVisualIndex.clone();resource=resource.clone();data=data.clone();pilot=pilot.clone();}
  @Override public byte[] reviewRaw(){return reviewRaw.clone();}@Override public byte[] reviewTag(){return reviewTag.clone();}@Override public byte[] moveReviewRaw(){return moveReviewRaw.clone();}@Override public byte[] moveReviewTag(){return moveReviewTag.clone();}
  @Override public byte[] signatureIndex(){return signatureIndex.clone();}@Override public byte[] basicVisualIndex(){return basicVisualIndex.clone();}@Override public byte[] resource(){return resource.clone();}@Override public byte[] data(){return data.clone();}@Override public byte[] pilot(){return pilot.clone();}
 }
 public record GearConfig(AttachmentType<?> virtual,AttachmentType<?> receipt,AttachmentType<?> signature,byte[] basic,byte[] recipes,byte[] roles,CorrectedEquipmentPrivateFactory.Keys keys,Path profiles,Path controls,Path requests,Path responses,SignatureReview signatureReview){
  public GearConfig{basic=basic.clone();recipes=recipes.clone();roles=roles.clone();}
  @Override public byte[] basic(){return basic.clone();}@Override public byte[] recipes(){return recipes.clone();}@Override public byte[] roles(){return roles.clone();}
 }
 public record RewardConfig(CorrectedCharacterProfileFactory.Descriptors descriptors,AttachmentType<?> dropReceipt,byte[] rewardProfile,byte[] xpProfile,byte[] freshOrigin,byte[] rewardReceipt,byte[] xpReceipt,byte[] factionKey,byte[] progressionIngress){
  public RewardConfig{rewardProfile=rewardProfile.clone();xpProfile=xpProfile.clone();freshOrigin=freshOrigin.clone();rewardReceipt=rewardReceipt.clone();xpReceipt=xpReceipt.clone();factionKey=factionKey.clone();progressionIngress=progressionIngress.clone();}
  @Override public byte[] rewardProfile(){return rewardProfile.clone();}@Override public byte[] xpProfile(){return xpProfile.clone();}@Override public byte[] freshOrigin(){return freshOrigin.clone();}@Override public byte[] rewardReceipt(){return rewardReceipt.clone();}@Override public byte[] xpReceipt(){return xpReceipt.clone();}@Override public byte[] factionKey(){return factionKey.clone();}@Override public byte[] progressionIngress(){return progressionIngress.clone();}
 }
 public record Initial(CorrectedCoreRuntimeAssembly.Prepared core,CorrectedCombatRuntimeAssembly.Prepared combat,CorrectedDropNativeFactory.Prepared drop,CorrectedProgressionMailbox progression,GearConfig gear,RewardConfig rewards,CorrectedClassFieldMount classField,CorrectedSupportFieldFactory.Prepared supportField,CorrectedSupportBondRuntimeAdapter supportAdapter,CorrectedAbraTeleportRuntimeAdapter abra,CorrectedGuardianRetirementFactory.Prepared retirement,CorrectedGuardianRetirementStageSpool retirementStage,CorrectedGuardianTerminalRetirementFactory.Prepared terminalRetirement){}
 /** Profession factory supplies its own actual independently reviewed
  * preparation, native marker bootstrap and exact typed unit only. */
 public interface EconomyBootstrap extends AutoCloseable{
  boolean beginNative(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coordinator,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedCoreRuntimeAssembly core);
  boolean pulse(MinecraftServer s,class_3218 w);
  boolean failed();
  CorrectedProfessionEconomyUnit unit();
  /** Native capture stock and economy must share the exact same assembly. */
  default boolean bindCapture(CorrectedCaptureFactory.Assembly capture){return false;}
  default boolean bindFishing(CorrectedFishingFactory.Assembly fishing){return false;}
  default boolean bindNursery(CorrectedCaptureNurserySource nursery){return false;}
  default boolean bindCaptureProcurement(CorrectedProfessionEconomyFactory.Procurement procurement){return false;}
  void close();
 }
 public record Fenced(CorrectedCaptureFactory.Prepared capture,CorrectedOrdinaryFactory.Prepared population,EconomyBootstrap economy,CorrectedCaptureStockRegistrySpool stockRegistry,CorrectedCaptureNurserySource.Prepared nursery,CorrectedCaptureProcurementRuntime.Prepared procurement,CorrectedFishingFactory.Prepared fishing){}
 public record Faction(CorrectedFactionNativeHost.Prepared effect,CorrectedFactionMembershipNative.Prepared membership,String effectPin){}
 /** External provisioner may read only independently reviewed exact paths,
  * keys and immutable book bytes. It may not construct native modules here. */
 public interface Provisioned{
  Initial initial(CorrectedPrivateBootHosts.Preparation b)throws Exception;
  Fenced fenced(CorrectedPrivateBootHosts.Preparation b,CorrectedNativeOwnerFence f,Initial i)throws Exception;
  Faction factionOffThread(CorrectedPrivateBootHosts.Preparation b,Initial i)throws Exception;
  /** These are optional until an actual reviewed class-field / party source
   * exists; the combat engine itself refuses unproved effects. */
  CorrectedCombatRuntimeAssembly.Parties parties();
  CorrectedCombatRuntimeAssembly.FieldWrites fieldWrites();
  CorrectedCombatRuntimeAssembly.Defense defense();
 }
 private record Ticket(CorrectedWoodlandRuntimeComposition.Kind kind,Initial i,Fenced f){}
 private final Provisioned provisioned;private final ScheduledThreadPoolExecutor io=new ScheduledThreadPoolExecutor(2,r->{var t=new Thread(r,"origins-integrated-native-unit-bootstrap");t.setDaemon(true);return t;});private volatile boolean retired;
 private CorrectedIntegratedUnitFactory(Provisioned p){provisioned=p;}
 public static CorrectedIntegratedUnitFactory candidate(boolean explicit,Provisioned p){return !explicit||p==null?null:new CorrectedIntegratedUnitFactory(p);}
 private static Map<CorrectedWoodlandRuntimeComposition.Kind,Object> tickets(Initial i,Fenced f){var map=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,Object>(CorrectedWoodlandRuntimeComposition.Kind.class);for(var k:CorrectedWoodlandRuntimeComposition.Kind.values())map.put(k,new Ticket(k,i,f));return Map.copyOf(map);}
 private static Ticket ticket(Map<CorrectedWoodlandRuntimeComposition.Kind,Object> m){if(!CorrectedPrivateBootHosts.complete(m))return null;var x=m.get(CorrectedWoodlandRuntimeComposition.Kind.ORIGIN);if(!(x instanceof Ticket t))return null;for(var e:m.entrySet())if(!(e.getValue() instanceof Ticket q)||q.kind()!=e.getKey()||q.i()!=t.i()||q.f()!=t.f())return null;return t;}
 private static boolean exact(Initial i){return i!=null&&i.core()!=null&&i.combat()!=null&&i.drop()!=null&&i.progression()!=null&&i.gear()!=null&&i.rewards()!=null;}
 @Override public Map<CorrectedWoodlandRuntimeComposition.Kind,Object> prepareOffThread(CorrectedPrivateBootHosts.Preparation b)throws Exception{if(retired||b==null||Thread.currentThread()==b.nativeThread())return null;var i=provisioned.initial(b);return exact(i)?tickets(i,null):null;}
 @Override public Map<CorrectedWoodlandRuntimeComposition.Kind,Object> prepareFenceOffThread(CorrectedPrivateBootHosts.Preparation b,CorrectedNativeOwnerFence f,Map<CorrectedWoodlandRuntimeComposition.Kind,Object> initial)throws Exception{var t=ticket(initial);if(retired||b==null||Thread.currentThread()==b.nativeThread()||f==null||!b.request().scope().equals(f.scope())||t==null||t.f()!=null)return null;var p=provisioned.fenced(b,f,t.i());return p!=null&&p.capture()!=null&&p.population()!=null&&p.economy()!=null&&p.stockRegistry()!=null&&p.nursery()!=null&&p.procurement()!=null?tickets(t.i(),p):null;}
 private final class Boot{
  final MinecraftServer s;final class_3218 w;final CorrectedPrivateBootHosts.Preparation b;final Initial i;final Fenced f;final Woodland43NativeDeploymentPrerequisite.Permit permit;final Full43NativeInventory.Witness files;final Full43RuntimeCodeWitness.Witness code;final CorrectedNativeOwnerFence fence;final CorrectedOwnerCoordinatorCache common;final CorrectedCoreRuntimeAssembly core;final CorrectedOriginScope scope;
  final AtomicReference<Faction> factionInputs=new AtomicReference<>();final AtomicReference<CorrectedDropHostTransport> dropTransport=new AtomicReference<>();volatile boolean failed,gearPrepared,startedGear,startedDrop,economyBegun;volatile boolean factionReading;boolean classFieldScheduled,signatureBound,supportFieldScheduled,fishingBound;long lastFaction=-1;
  CorrectedEquipmentPrivateFactory.Candidate gear;CorrectedSignatureVisualControl signatureVisual;CorrectedCombatRuntimeAssembly.Candidate combat;CorrectedProgressionProfileSource progression;CorrectedFactionNativeHost faction;CorrectedCaptureFactory.Assembly capture;CorrectedOrdinaryFactory.Assembly population;CorrectedRewardsCompositionUnit rewards;Map<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit> all;
  Boot(MinecraftServer s,class_3218 w,CorrectedPrivateBootHosts.Preparation b,Ticket t,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache common,CorrectedCoreRuntimeAssembly core){this.s=s;this.w=w;this.b=b;i=t.i();f=t.f();this.permit=permit;this.files=files;this.code=code;this.fence=fence;this.common=common;this.core=core;scope=CorrectedOriginScope.from(permit.scope());}
  boolean same(){return !retired&&!failed&&s.method_18854()&&s.method_3788()==0&&fence.accepts(s,b.request().scope())&&code.matches(permit);}
 }
 private volatile Boot boot;
 public Object beginNativeBootstrap(MinecraftServer s,class_3218 w,CorrectedPrivateBootHosts.Preparation b,Map<CorrectedWoodlandRuntimeComposition.Kind,Object> prepared,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache common){
  var t=ticket(prepared);if(retired||boot!=null||t==null||t.f()==null||s==null||w==null||b==null||!s.method_18854()||s.method_3788()!=0||!code.matchesActualClassOrigin(getClass()))return null;
  var c=CorrectedCoreRuntimeAssembly.beginNative(true,s,w,fence,common,permit,files,code,t.i().core());if(c==null)return null;
  if(t.i().retirement()!=null&&!c.partyAssembly().configureRetirement(t.i().retirement(),t.i().retirementStage())){c.close();t.i().retirement().close();if(t.i().terminalRetirement()!=null)t.i().terminalRetirement().close();return null;}
  if(t.i().terminalRetirement()!=null&&!c.partyAssembly().configureTerminalRetirement(t.i().terminalRetirement())){c.close();t.i().terminalRetirement().close();return null;}
  var n=new Boot(s,w,b,t,permit,files,code,fence,common,c);if(n.scope==null||!t.f().stockRegistry().bootstrap(s,w,fence,permit,files,code)||!t.f().capture().bootstrapStage(s,w,permit,files,code)||!t.f().population().bootstrapStage(s,w,permit,files,code)){c.close();return null;}boot=n;return n;
 }
 private void faction(Boot n,long now){if(n.faction!=null||n.factionReading||n.lastFaction>=0&&now-n.lastFaction<5)return;n.lastFaction=now;n.factionReading=true;try{io.execute(()->{try{if(!retired){var f=n.factionInputs.get();if(f==null){f=provisioned.factionOffThread(n.b,n.i);if(f!=null)n.factionInputs.compareAndSet(null,f);}else{f.effect().refreshOffThread();f.membership().refreshOffThread();}}}catch(Exception|LinkageError ignored){}finally{n.factionReading=false;}});}catch(RejectedExecutionException e){n.failed=true;}}
 public boolean nativeBootstrapReady(MinecraftServer s,class_3218 w,CorrectedPrivateBootHosts.Preparation b,Object o){
  if(!(o instanceof CorrectedIntegratedUnitFactory.Boot n)||n!=boot||s!=n.s||w!=n.w||b!=n.b||!n.same())return false;
  if(n.all!=null)return true;
  try{
   n.f.capture().pumpBootstrap(s,w,n.permit,n.files,n.code);n.f.population().pumpBootstrap(s,w,n.permit,n.files,n.code);
   if(!n.f.stockRegistry().pulse()||!n.f.stockRegistry().ready())return false;
   if(!n.core.bootstrapReady()){if(n.core.bootstrapFailed())n.failed=true;return false;}
   faction(n,w.method_8510());
   if(!n.economyBegun){n.economyBegun=n.f.economy().beginNative(s,w,n.fence,n.common,n.permit,n.files,n.code,n.core);if(!n.economyBegun){n.failed=true;return false;}}
   if(n.f.economy().failed()){n.failed=true;return false;}boolean economyReady=n.f.economy().pulse(s,w);
   var g=n.i.gear();
   if(n.gear==null){
    if(g.signatureReview()==null)n.gear=CorrectedEquipmentPrivateFactory.candidate(true,s,w,n.fence,n.common,n.permit,n.files,n.code,n.core.unified(),g.virtual(),g.receipt(),g.signature(),g.basic(),g.recipes(),g.roles(),g.keys());
    else{
     var v=g.signatureReview();var k=g.keys().values();
     n.signatureVisual=CorrectedSignatureVisualControl.candidate(true,s,w,n.fence,n.code,v.reviewRaw(),v.reviewTag(),v.reviewKey(),v.request(),k.get("signaturePayment"),k.get("signatureReceipt"),v.offer(),v.signatureIndex(),v.basicVisualIndex(),v.resource(),v.data(),v.pilot(),v.publicKeys());
     if(n.signatureVisual==null){n.failed=true;return false;}
     var config=new CorrectedEquipmentPrivateFactory.SignatureConfig(n.signatureVisual,null,v.request(),v.offer(),v.moveReviewKey(),v.moveVisualKey(),v.moveReviewRaw(),v.moveReviewTag());
     n.gear=CorrectedEquipmentPrivateFactory.candidateSignature(true,s,w,n.fence,n.common,n.permit,n.files,n.code,n.core.unified(),g.virtual(),g.receipt(),g.signature(),g.basic(),g.recipes(),g.roles(),g.keys(),config);
    }
    if(n.gear==null){if(n.signatureVisual!=null)n.signatureVisual.close();n.failed=true;return false;}
   }
   if(!n.startedGear){n.startedGear=true;io.execute(()->{try{n.gearPrepared=n.gear.prepareWorker(g.profiles(),g.controls(),g.requests(),g.responses(),n.b.actualWorld());if(!n.gearPrepared)n.failed=true;}catch(RuntimeException|LinkageError e){n.failed=true;}});}
   var r=n.i.rewards();
   if(n.progression==null)n.progression=CorrectedProgressionProfileSource.candidate(true,s,w,n.fence,n.code,n.core.character(),n.core.originAdmission(),r.rewardProfile(),r.xpProfile(),r.freshOrigin(),CorrectedWoodlandRuntimeComposition.sha(r.freshOrigin()));
   if(n.progression==null){n.failed=true;return false;}
   if(!n.startedDrop){n.startedDrop=true;var source=n.i.drop().nativeSource(true,s,w,n.fence,n.code,n.scope,n.core.unified(),n.progression,r.progressionIngress());if(source==null){n.failed=true;return false;}io.execute(()->{try{var t=n.i.drop().attachOffThread(true,source);if(t==null)n.failed=true;else n.dropTransport.set(t);}catch(Exception|LinkageError e){n.failed=true;}});}
   if(!n.gearPrepared||!economyReady||n.dropTransport.get()==null)return false;
   var econ=n.f.economy().unit();if(econ==null){n.failed=true;return false;}
   if(n.combat==null){var pins=(Map<?,?>)n.code.fields().get("adapterPins");n.combat=CorrectedCombatRuntimeAssembly.candidate(true,s,w,n.fence,n.permit,n.files,n.code,(String)pins.get("COMBAT_BOND"),n.core.unified(),n.gear.unit(),n.core.combatRooms(),provisioned.parties(),n.i.classField()==null?provisioned.fieldWrites():n.i.classField().writes(),n.i.classField()==null?provisioned.defense():n.i.classField().defense(),n.i.combat());if(n.combat==null){n.failed=true;return false;}}
   if(!n.combat.prepared())return false;
   if(n.signatureVisual!=null&&!n.signatureBound){n.signatureBound=n.gear.bindSignatureAfterCombat(n.combat.unit());if(!n.signatureBound){n.failed=true;return false;}}
   if(!n.f.capture().bootstrapReady(w.method_8510())||!n.f.population().bootstrapReady(w.method_8510()))return false;
   if(n.faction==null){var q=n.factionInputs.get();if(q==null||!q.effect().bootstrapReady(w.method_8510())||!q.membership().bootstrapReady(w.method_8510()))return false;var m=CorrectedFactionMembershipNative.candidate(true,s,w,n.fence,n.permit,n.files,n.code,n.core.character(),n.core.originAdmission(),q.membership());n.faction=CorrectedFactionNativeHost.candidate(true,s,w,n.fence,n.permit,n.files,n.code,n.core.character(),n.core.originAdmission(),q.effect(),q.effectPin());if(m==null||n.faction==null||!n.faction.bindMembership(m)){n.failed=true;return false;}}
   if(n.capture==null){long now=w.method_8510();n.f.nursery().pumpBootstrap(now);n.f.procurement().pumpBootstrap(now);if(!n.f.nursery().bootstrapReady(now)||!n.f.procurement().bootstrapReady(now))return false;n.capture=CorrectedCaptureFactory.candidate(true,s,w,n.permit,n.files,n.code,n.core.unified(),econ,n.f.capture());if(n.capture==null||!n.f.economy().bindCapture(n.capture)){n.failed=true;return false;}
    var nursery=CorrectedCaptureNurserySource.candidate(true,s,w,n.fence,n.core.unified(),n.permit,n.files,n.code,n.f.nursery());
    var procurement=CorrectedCaptureProcurementRuntime.candidate(true,s,w,n.fence,n.core.unified(),nursery,n.capture,n.permit,n.code,n.f.procurement());
    if(nursery==null||procurement==null||!n.f.economy().bindNursery(nursery)||!n.f.economy().bindCaptureProcurement(procurement)){n.failed=true;return false;}
   }
   if(n.f.fishing()!=null&&!n.fishingBound){if(!n.f.fishing().bootstrapPulse(s,w))return false;var fishing=CorrectedFishingFactory.candidate(true,n.f.fishing(),s,w,n.permit,n.files,n.code,n.core,n.common);if(fishing==null||!n.f.economy().bindFishing(fishing)){if(fishing!=null)fishing.close();n.failed=true;return false;}n.fishingBound=true;}
   if(n.i.classField()!=null&&!n.classFieldScheduled){n.classFieldScheduled=n.i.classField().scheduleNative(true,s,w,n.fence,n.permit,n.code,n.combat.unit(),n.capture.regionalReader());if(!n.classFieldScheduled){n.failed=true;return false;}}
   if(n.i.supportField()!=null&&!n.supportFieldScheduled){n.supportFieldScheduled=n.i.supportField().scheduleNative(true,s,w,n.fence,n.permit,n.code,n.combat.unit(),n.capture.regionalReader());if(!n.supportFieldScheduled){n.failed=true;return false;}}
   if(n.population==null)n.population=CorrectedOrdinaryFactory.candidate(true,s,w,n.permit,n.files,n.code,n.core.unified(),n.f.population());
   if(n.rewards==null)n.rewards=CorrectedRewardsFactory.candidateWithSource(true,s,w,n.fence,n.code,n.scope,n.permit.boot(),r.descriptors(),n.core.character(),n.core.originAdmission(),n.progression,n.i.progression(),n.faction,n.dropTransport.get(),r.dropReceipt(),r.rewardProfile(),r.xpProfile(),r.freshOrigin(),r.rewardReceipt(),r.xpReceipt(),r.factionKey());
   if(n.capture==null||n.population==null||n.rewards==null){n.failed=true;return false;}
   var all=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit>(CorrectedWoodlandRuntimeComposition.Kind.class);all.put(CorrectedWoodlandRuntimeComposition.Kind.ORIGIN,n.core.originUnit());all.put(CorrectedWoodlandRuntimeComposition.Kind.CHARACTER_PROFILE,n.core.character());all.put(CorrectedWoodlandRuntimeComposition.Kind.PARTY_DUNGEON,n.core.partyUnit());all.put(CorrectedWoodlandRuntimeComposition.Kind.POPULATION,n.population.unit());all.put(CorrectedWoodlandRuntimeComposition.Kind.CAPTURE,n.capture.unit());all.put(CorrectedWoodlandRuntimeComposition.Kind.PROFESSION_ECONOMY,econ);all.put(CorrectedWoodlandRuntimeComposition.Kind.EQUIPMENT,n.gear.unit());all.put(CorrectedWoodlandRuntimeComposition.Kind.COMBAT_BOND,n.combat.unit());all.put(CorrectedWoodlandRuntimeComposition.Kind.REWARDS,n.rewards);all.put(CorrectedWoodlandRuntimeComposition.Kind.PRESENTATION,n.core.presentation());
   if(all.size()!=10||all.values().stream().anyMatch(x->x==null||!n.code.matchesActualClassOrigin(x.getClass()))||new HashSet<>(all.values()).size()!=10){n.failed=true;return false;}n.all=Map.copyOf(all);return true;
  }catch(Exception|LinkageError denied){n.failed=true;return false;}
 }
 public boolean nativeBootstrapFailed(CorrectedPrivateBootHosts.Preparation b,Object o){return o instanceof CorrectedIntegratedUnitFactory.Boot n&&(n.failed||n.core.bootstrapFailed());}
 @Override public CorrectedWoodlandRuntimeComposition.Unit bindNative(CorrectedWoodlandRuntimeComposition.Kind k,MinecraftServer s,class_3218 w,CorrectedPrivateBootHosts.Preparation b,Object own,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence,Map<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit> dependencies){var n=boot;return n!=null&&n.same()&&n.all!=null&&s==n.s&&w==n.w&&b==n.b&&permit==n.permit&&files==n.files&&code==n.code&&fence==n.fence&&own instanceof Ticket t&&t.kind()==k&&t.i()==n.i&&t.f()==n.f?n.all.get(k):null;}
 @Override public void retireNative(CorrectedPrivateBootHosts.Preparation b,Object o){if(!(o instanceof CorrectedIntegratedUnitFactory.Boot n)||n!=boot)return;retired=true;try{n.core.close();if(n.all!=null)for(var u:n.all.values())u.retire();if(n.faction!=null)n.faction.close();if(n.capture!=null)n.capture.close();if(n.population!=null)n.population.close();if(n.combat!=null)n.combat.close();if(n.gear!=null)n.gear.close();if(n.signatureVisual!=null)n.signatureVisual.close();}finally{if(n.i.classField()!=null)n.i.classField().close();if(n.i.supportField()!=null)n.i.supportField().close();if(n.i.supportAdapter()!=null)n.i.supportAdapter().close();if(n.i.abra()!=null)n.i.abra().close();n.f.economy().close();n.f.stockRegistry().close();n.f.nursery().close();n.f.procurement().close();if(n.f.fishing()!=null)n.f.fishing().close();io.shutdownNow();}}
 @Override public void retired(CorrectedPrivateBootHosts.Preparation b,Map<CorrectedWoodlandRuntimeComposition.Kind,Object> m){retired=true;var t=ticket(m);if(t!=null){t.i().core().close();t.i().drop().close();t.i().progression().close();if(t.i().classField()!=null)t.i().classField().close();if(t.i().supportField()!=null)t.i().supportField().close();if(t.i().supportAdapter()!=null)t.i().supportAdapter().close();if(t.i().abra()!=null)t.i().abra().close();if(t.i().retirement()!=null)t.i().retirement().close();if(t.i().terminalRetirement()!=null)t.i().terminalRetirement().close();if(t.f()!=null){t.f().capture().close();t.f().population().close();t.f().economy().close();t.f().stockRegistry().close();t.f().nursery().close();t.f().procurement().close();if(t.f().fishing()!=null)t.f().fishing().close();}}io.shutdownNow();}
}
