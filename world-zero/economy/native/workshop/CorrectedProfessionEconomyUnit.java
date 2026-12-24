package origins.workshop;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Actual typed corrected profession source unit: inert attach; active source
 * constructors require this composition's opaque current zero-client seat.
 * No automatic datapack enable, key generation, transport, or alpha claim. */
public final class CorrectedProfessionEconomyUnit implements CorrectedWoodlandRuntimeComposition.Unit{
 interface Admission extends CorrectedStarterToolCommonHost.Independent,CorrectedStarterHarvestCommonHost.Independent,CorrectedStarterHarvestContinuationCommonHost.Independent,CorrectedRoutineHarvestCommonHost.Independent,CorrectedRecurringToolCommonHost.Independent,CorrectedFrostironBraceCommonHost.Independent,CorrectedFrostironCommercialCommonHost.Independent,CorrectedFrostironNativeObserver.Host,CorrectedStarterKitCommonHost.Independent,CorrectedWorkshopCommonHost.Independent,CorrectedCookCommonHost.Independent,CorrectedAlchemyCommonHost.Independent,CorrectedSalveCommonHost.Independent,CorrectedFoodCommonHost.Independent,CorrectedLockbankCommonHost.Independent,CorrectedCaptureStockCommonHost.Independent,CorrectedCaptureReturnCommonHost.Independent,CorrectedResourceMarkerHost.Host,CorrectedCaptureNurseryHarvestObserver.Host,CorrectedCaptureNurseryProtection.Host{
  CorrectedStarterHarvestObserver.Host starterHitSource();
  CorrectedFoodNativeObserver.Host foodHitSource();
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter);
  boolean exactCurrentOwner(class_3218 w,class_3222 p,CorrectedNativeOwnerFence.Scope scope);
  boolean independentlyReconciledProfessionHead(class_3218 w,class_3222 p,CorrectedNativeOwnerFence.Scope scope,long tick);
  void quarantineReconnect(class_3218 w,class_3222 p);
  void joined(MinecraftServer s,class_3222 p,CorrectedProfessionEconomyUnit unit,CorrectedWoodlandRuntimeComposition.Token active);
  void left(MinecraftServer s,class_3222 p,CorrectedProfessionEconomyUnit unit,CorrectedWoodlandRuntimeComposition.Token active);
  void pump(MinecraftServer s,CorrectedProfessionEconomyUnit unit,CorrectedWoodlandRuntimeComposition.Token active);
 }
 record Attachments(AttachmentType<CorrectedStarterToolReceipt.Mark> issue,AttachmentType<CorrectedStarterHarvestReceipt.Mark> harvest,AttachmentType<CorrectedStarterHarvestContinuationReceipt.Mark> continuation,AttachmentType<CorrectedStarterKitReceipt.Mark> kit,AttachmentType<CorrectedWorkshopPaidReceipt.Mark> workshop,AttachmentType<WorkshopFabricReceipt.Mark> legacyWorkshop,AttachmentType<Stage33WorkshopPaidReceipt.Mark> historicalWorkshop,AttachmentType<CorrectedCookPaidReceipt.Mark> cook,AttachmentType<CorrectedAlchemyPaidReceipt.Mark> alchemy,AttachmentType<CorrectedFoodHarvestReceipt.Mark> food,AttachmentType<CorrectedLockbankPaidReceipt.Mark> lockbank,AttachmentType<CorrectedCaptureStockReceipt.Mark> stock,AttachmentType<CorrectedCaptureReturnReceipt.Mark> returned,AttachmentType<CorrectedRecurringToolReceipt.Mark> routineKit,AttachmentType<CorrectedRecurringToolReceipt.Mark> routineRepair,AttachmentType<CorrectedRoutineHarvestReceipt.Mark> routineHarvest,AttachmentType<CorrectedFrostironBraceReceipt.Mark> brace,AttachmentType<CorrectedFrostironCommercialReceipt.Mark> commercial,AttachmentType<CorrectedSalveUseReceipt.Mark> salve){
  boolean valid(){return CorrectedStarterToolReceipt.descriptor(issue)&&CorrectedStarterHarvestReceipt.descriptor(harvest)&&CorrectedStarterHarvestContinuationReceipt.descriptor(continuation)&&CorrectedStarterKitReceipt.descriptor(kit)&&CorrectedWorkshopPaidReceipt.descriptor(workshop)&&WorkshopFabricReceipt.descriptor(legacyWorkshop)&&Stage33WorkshopPaidReceipt.descriptor(historicalWorkshop)&&CorrectedCookPaidReceipt.descriptor(cook)&&CorrectedAlchemyPaidReceipt.descriptor(alchemy)&&CorrectedFoodHarvestReceipt.descriptor(food)&&CorrectedLockbankPaidReceipt.descriptor(lockbank)&&CorrectedCaptureStockReceipt.descriptor(stock)&&CorrectedCaptureReturnReceipt.descriptor(returned)&&CorrectedRecurringToolReceipt.descriptor(routineKit,true)&&CorrectedRecurringToolReceipt.descriptor(routineRepair,false)&&CorrectedRoutineHarvestReceipt.descriptor(routineHarvest)&&CorrectedFrostironBraceReceipt.descriptor(brace)&&CorrectedFrostironCommercialReceipt.descriptor(commercial)&&CorrectedSalveUseReceipt.descriptor(salve);}
 }
 record Runtime(CorrectedStarterToolWriter issue,CorrectedStarterHarvestWriter harvest,CorrectedStarterHarvestContinuationWriter continuation,CorrectedStarterKitWriter kit,CorrectedWorkshopPaidWriter workshop,CorrectedCookPaidWriter cook,CorrectedAlchemyPaidWriter alchemy,CorrectedFoodHarvestWriter food,CorrectedLockbankPaidWriter lockbank,CorrectedCaptureStockWriter stock,CorrectedCaptureReturnWriter returned,CorrectedStarterHarvestObserver starterObserver,CorrectedFoodNativeObserver foodObserver,CorrectedCaptureNurseryHarvestObserver nurseryObserver,CorrectedResourceMarkerHost marker,CorrectedCaptureStockCommonHost stockHost,CorrectedCaptureReturnCommonHost returnHost,CorrectedCaptureStockRegistryProof.Proof registry,CorrectedRecurringToolWriter recurring,CorrectedRoutineHarvestWriter routineHarvest,CorrectedFrostironBraceWriter brace,CorrectedFrostironCommercialWriter commercial,CorrectedFrostironNativeObserver commercialObserver,CorrectedSalveUseWriter salve){}
 private record Proof(String adapter,String stockSource,int nurserySites,int resourceSeats){}
 private record Ready(class_3222 player,Object session,Object handler){}
 static final class Seat{
  private final CorrectedProfessionEconomyUnit owner;
  private Seat(CorrectedProfessionEconomyUnit u){owner=u;}
  boolean current(){return owner.current();}
  boolean worker(){return !owner.retired&&owner.token!=null&&owner.token.active();}
  boolean accepts(class_3218 w,String runtime){return current()&&w==owner.world&&owner.scope.runtime().equals(runtime);}
  boolean acceptsActor(class_3218 w,class_3222 p,String runtime){return accepts(w,runtime)&&owner.actorReady(p);}
  CorrectedNativeOwnerFence.Scope scope(){return owner.scope;}
 }
 static final Set<String> KEYS=Set.of("issue","harvest","harvest-hit","food","food-hit","workshop","cook","alchemy","lockbank","lockbank-hit","kit","stock","stock-debit","stock-registry","stock-hit","stock-reservation","return-pre","return-miss","return-save","resource-marker","resource-save","routine-kit","routine-repair","routine-harvest","frostiron-brace","frostiron-qualification","frostiron-commercial-hit","frostiron-commercial-save","salve-use");
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final Attachments attachments;private final Admission admission;private final Map<String,SecretKey> keys;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Token token;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private Seat seat;private Runtime runtime;private origins.fishing.CorrectedFishingFactory.Assembly fishing;private volatile boolean retired;private TransportBinding transportBinding;private CorrectedProfessionRuntimePump pump;
 private final Map<UUID,Ready> ready=new HashMap<>();private final Map<UUID,Long> attempted=new HashMap<>();
 CorrectedProfessionEconomyUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String adapter,Attachments attachments,Admission admission,Map<String,SecretKey> keys){this.permit=permit;this.files=files;this.code=code;this.adapter=adapter;this.attachments=attachments;this.admission=admission;this.keys=keys==null?Map.of():Map.copyOf(keys);}
  /** Private independently provisioned actual transport. Source cannot report
  * active with absent worker pump. Root directory identity validated off-thread
  * by CorrectedProfessionNativeTransport.readPrivateRoot before binding. */
 record TransportBinding(CorrectedProfessionNativeTransport.Host host,SecretKey request,SecretKey ack,java.nio.file.Path root,Object rootKey,UUID boot,java.util.concurrent.Executor executor){}
 boolean bindNativeTransport(TransportBinding b){
  if(retired||prepared!=null||transportBinding!=null||b==null||b.host()==null||b.root()==null||b.rootKey()==null||b.boot()==null||permit==null||!permit.boot().equals(b.boot())||b.executor()==null)return false;
  var seen=new HashSet<String>();for(var k:keys.values())if(k!=null&&k.getEncoded()!=null)seen.add(HexFormat.of().formatHex(k.getEncoded()));
  for(var k:Arrays.asList(b.request(),b.ack()))if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||Arrays.equals(k.getEncoded(),new byte[32])||!seen.add(HexFormat.of().formatHex(k.getEncoded())))return false;
  transportBinding=b;return true;
 }
 /** Independent commercial rank cache binding, before zero-user prepare.
  * The caller supplies a distinct operator-approved key; no automatic key
  * creation, grant, policy pin, or activation. Private mailbox is read only by
  * the retained profession worker executor. */
 private byte[] paidStarterKey,commercialRankKey,recurringKey,clockKey,foodKey,cookKey,alchemyKey,salveKey,braceKey;private CorrectedProfessionRuntimeClock runtimeClock;private CorrectedProfessionCommandIngress commandIngress;
 public boolean bindFrostironRuntime(origins.huntxp.CorrectedCharacterTalentUnit character,SecretKey key){
  if(retired||prepared!=null||transportBinding==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||character==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded()))return false;
  if(Arrays.equals(encoded,paidStarterKey)||!source.bindFrostironMailbox(character,key,transportBinding.boot(),transportBinding.root(),transportBinding.executor()))return false;commercialRankKey=encoded.clone();return true;
 }
 /** Same real custody frame powers starter harvest, Articuno first repair,
  * Zapdos/Moltres paid Workshop, and exact loaded marker evidence. */
 public boolean bindStarterWorkshopRuntime(SecretKey key){
  if(retired||prepared!=null||transportBinding==null||attachments==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded())||!source.bindStarterWorkshopMailbox(key,transportBinding.boot(),transportBinding.root(),transportBinding.executor(),attachments.issue()))return false;
  paidStarterKey=encoded.clone();return true;
 }
 private CorrectedStarterHarvestObserver.Host starterHitSource(){return transportBinding!=null&&transportBinding.host() instanceof CorrectedStarterProvisionHost source&&source.starterHitSource()!=null?source.starterHitSource():admission.starterHitSource();}
 /** Separately signed unspent part receipt cache, after starter and earned
  * character sources have bound. No implicit grade or repair authority. */
 public boolean bindRecurringRepairRuntime(SecretKey key){
  if(retired||prepared!=null||paidStarterKey==null||commercialRankKey==null||recurringKey!=null||transportBinding==null||attachments==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,cookKey)||Arrays.equals(encoded,foodKey)||Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,paidStarterKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded())||!source.bindRecurringMailbox(key,transportBinding.boot(),transportBinding.root(),transportBinding.executor(),attachments.issue()))return false;
  recurringKey=encoded.clone();return true;
 }
 /** Separately signed actual native saved tick + authenticated roster.
  * Bound after all independent custody keys; neither clock nor roster grants
  * an owner operation. Private spool writer is off-native-thread only. */
 public boolean bindRuntimeClock(SecretKey key){
  if(retired||prepared!=null||runtimeClock!=null||paidStarterKey==null||commercialRankKey==null||recurringKey==null||transportBinding==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,cookKey)||Arrays.equals(encoded,foodKey)||Arrays.equals(encoded,paidStarterKey)||Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,recurringKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded()))return false;
  var c=source.runtimeClock(transportBinding.boot(),key,transportBinding.root(),transportBinding.rootKey(),transportBinding.executor());if(c==null)return false;runtimeClock=c;clockKey=encoded.clone();return true;
 }
 /** Worker-signed current FOOD marker/frontier cache, separately keyed. */
 public boolean bindFoodRuntime(SecretKey key){
  if(retired||prepared!=null||foodKey!=null||paidStarterKey==null||commercialRankKey==null||transportBinding==null||attachments==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,paidStarterKey)||Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,recurringKey)||Arrays.equals(encoded,clockKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded())||!source.bindFoodMailbox(key,transportBinding.boot(),transportBinding.root(),transportBinding.executor(),attachments.issue()))return false;
  foodKey=encoded.clone();return true;
 }
 private CorrectedFoodNativeObserver.Host foodHitSource(){return transportBinding!=null&&transportBinding.host() instanceof CorrectedStarterProvisionHost source&&source.foodHitSource()!=null?source.foodHitSource():admission.foodHitSource();}
 /** Independently paid per-grade Food credit and Cook progression cache. */
 public boolean bindCookRuntime(SecretKey key){
  if(retired||prepared!=null||cookKey!=null||foodKey==null||transportBinding==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,foodKey)||Arrays.equals(encoded,paidStarterKey)||Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,recurringKey)||Arrays.equals(encoded,clockKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded())||!source.bindCookMailbox(key,transportBinding.boot(),transportBinding.root(),transportBinding.executor()))return false;
  cookKey=encoded.clone();return true;
 }
 public boolean bindAlchemyRuntime(SecretKey key){
  if(retired||prepared!=null||alchemyKey!=null||cookKey==null||transportBinding==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,cookKey)||Arrays.equals(encoded,foodKey)||Arrays.equals(encoded,paidStarterKey)||Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,recurringKey)||Arrays.equals(encoded,clockKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded())||!source.bindAlchemyMailbox(key,transportBinding.boot(),transportBinding.root(),transportBinding.executor()))return false;
  alchemyKey=encoded.clone();return true;
 }
 public boolean bindBraceRuntime(SecretKey key){
  if(retired||prepared!=null||braceKey!=null||salveKey==null||transportBinding==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,salveKey)||Arrays.equals(encoded,alchemyKey)||Arrays.equals(encoded,cookKey)||Arrays.equals(encoded,foodKey)||Arrays.equals(encoded,paidStarterKey)||Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,recurringKey)||Arrays.equals(encoded,clockKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded())||!source.bindBraceMailbox(key,transportBinding.boot(),transportBinding.root(),transportBinding.executor()))return false;
  braceKey=encoded.clone();return true;
 }
 public boolean bindSalveRuntime(SecretKey key){
  if(retired||prepared!=null||salveKey!=null||alchemyKey==null||transportBinding==null||!(transportBinding.host() instanceof CorrectedStarterProvisionHost source)||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return false;
  var encoded=key.getEncoded();for(var k:keys.values())if(k!=null&&Arrays.equals(encoded,k.getEncoded()))return false;
  if(Arrays.equals(encoded,alchemyKey)||Arrays.equals(encoded,cookKey)||Arrays.equals(encoded,foodKey)||Arrays.equals(encoded,paidStarterKey)||Arrays.equals(encoded,commercialRankKey)||Arrays.equals(encoded,recurringKey)||Arrays.equals(encoded,clockKey)||Arrays.equals(encoded,transportBinding.request().getEncoded())||Arrays.equals(encoded,transportBinding.ack().getEncoded())||!source.bindSalveMailbox(key,transportBinding.boot(),transportBinding.root(),transportBinding.executor(),admission))return false;
  salveKey=encoded.clone();return true;
 }
 private boolean keySet(){if(!keys.keySet().equals(KEYS))return false;var seen=new HashSet<String>();for(var k:keys.values())if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||Arrays.equals(k.getEncoded(),new byte[32])||!seen.add(HexFormat.of().formatHex(k.getEncoded())))return false;return true;}
 private boolean pin(){return code!=null&&code.matchesActualClassOrigin(getClass())&&code.fields().get("adapterPins") instanceof Map<?,?> pins&&adapter!=null&&adapter.equals(pins.get("PROFESSION_ECONOMY"));}
 public boolean bindFishingAssembly(origins.fishing.CorrectedFishingFactory.Assembly a){if(retired||prepared!=null||fishing!=null||a==null||!a.stagedFor(permit))return false;fishing=a;return true;}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope x,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||transportBinding==null||transportBinding.host() instanceof CorrectedStarterProvisionHost source&&(!source.workshopBound()||source.frostiron()==null)||s==null||w==null||x==null||f==null||!f.accepts(s,x)||attachments==null||!attachments.valid()||admission==null||admission.commonFence()!=f||starterHitSource()==null||foodHitSource()==null||permit==null||files==null||!pin()||!code.matches(permit)||!keySet()||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null||CorrectedCaptureStockRegistryProof.observe(w,f)==null||CorrectedCaptureNurseryPlacement.SITES.size()!=15||CorrectedStarterHarvestSites.SITES.size()!=9||CorrectedFoodHarvestReceipt.SITES.size()!=9)return null;
  var p=permit.scope();if(!p.exact()||!x.world().equals(p.world())||!x.deployment().equals(p.deployment())||!x.stage().equals(p.reviewStage())||!x.geometry().equals(p.geometry())||!x.packset().equals(p.providerPackset())||!x.runtime().equals(permit.candidateRuntimeSha())||!admission.readOnlyReady(s,w,x,adapter)||!admission.exactCompleteNativeProtection(w,f,CorrectedCaptureStockReceipt.SOURCE))return null;
  if(fishing!=null&&!fishing.exactBeforeEconomyPrepare(s,w,f,permit))return null;
  server=s;world=w;scope=x;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.PROFESSION_ECONOMY,x,adapter,new Proof(adapter,CorrectedCaptureStockReceipt.SOURCE,15,18),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;token=inactive;seat=new Seat(this);return true;}
 boolean preparedOnce(){return prepared!=null||retired;}
 private boolean current(){return !retired&&token!=null&&token.current(server,scope);}
 private boolean actorReady(class_3222 p){if(!current()||p==null||p.method_37908()!=world||!p.method_5805()||p.method_45163()==null||p.method_45163().method_51466()||p.field_13987==null||p.field_13987.method_32311()!=p||server.method_3760().method_14602(p.method_5667())!=p)return false;var a=ready.get(p.method_5667());return a!=null&&a.player()==p&&a.session()==p.method_45163()&&a.handler()==p.field_13987&&admission.exactCurrentOwner(world,p,scope);}
 private void inspect(class_3222 p){
  if(!current()||p==null||actorReady(p)||p.method_37908()!=world||!p.method_5805()||p.method_45163()==null||p.field_13987==null)return;
  long t=world.method_8510();var id=p.method_5667();var old=attempted.get(id);if(old!=null&&t-old<20)return;attempted.put(id,t);ready.remove(id);
  if(fence.frozen(id)||!admission.exactCurrentOwner(world,p,scope)||!admission.independentlyReconciledProfessionHead(world,p,scope,t)||!admission.independentlyReconciledProfessionHead(world,p,scope,t)){if(old==null)admission.quarantineReconnect(world,p);return;}
  ready.put(id,new Ready(p,p.method_45163(),p.field_13987));admission.joined(server,p,this,token);
 }
 private CorrectedStarterHarvestObserver.Host starterObserverHost(CorrectedResourceMarkerHost marker){
  var src=starterHitSource();
  return new CorrectedStarterHarvestObserver.Host(){
   public CorrectedStarterHarvestObserver.Seat exactSeat(class_3218 w,class_3222 p,net.minecraft.class_8150 m){return actorReady(p)?src.exactSeat(w,p,m):null;}
   public boolean exactCorrectedDurableMarkerAndIssuedHead(class_3218 w,class_3222 p,net.minecraft.class_8150 m,CorrectedStarterHarvestObserver.Seat s){return actorReady(p)&&src.exactCorrectedDurableMarkerAndIssuedHead(w,p,m,s);}
   public CorrectedResourceMarkerHost markerHost(){return marker;}
   public CorrectedResourceMarkerHost.Seat markerSeat(CorrectedStarterHarvestObserver.Seat s){return current()?src.markerSeat(s):null;}
   public byte[] markerSeal(CorrectedStarterHarvestObserver.Seat s){return current()?src.markerSeal(s):null;}
  };
 }
 private CorrectedFoodNativeObserver.Host foodObserverHost(CorrectedResourceMarkerHost marker){
  var src=foodHitSource();
  return new CorrectedFoodNativeObserver.Host(){
   public CorrectedFoodNativeObserver.Seat exactSeat(class_3218 w,class_3222 p,net.minecraft.class_8150 m){return actorReady(p)?src.exactSeat(w,p,m):null;}
   public boolean exactProviderShapeAndSingleMarker(class_3218 w,class_3222 p,net.minecraft.class_8150 m,CorrectedFoodNativeObserver.Seat s){return actorReady(p)&&src.exactProviderShapeAndSingleMarker(w,p,m,s);}
   public boolean actualIssuedStillwingAxe(class_3218 w,class_3222 p,CorrectedFoodNativeObserver.Seat s){return actorReady(p)&&src.actualIssuedStillwingAxe(w,p,s);}
   public CorrectedResourceMarkerHost markerHost(){return marker;}
   public CorrectedResourceMarkerHost.Seat markerSeat(CorrectedFoodNativeObserver.Seat s){return current()?src.markerSeat(s):null;}
   public byte[] markerSeal(CorrectedFoodNativeObserver.Seat s){return current()?src.markerSeal(s):null;}
  };
 }
 private void activate(){
  if(runtime!=null)return;if(!current()||server.method_3788()!=0)throw new IllegalStateException("profession source requires exact zero-client composition");
  try{
   var a=attachments;var stockHost=CorrectedCaptureStockCommonHost.explicitReview(true,fence,admission);var returnHost=CorrectedCaptureReturnCommonHost.explicitReview(true,fence,admission);
   var marker=CorrectedResourceMarkerHost.composed(seat,admission,fence,keys.get("resource-marker").getEncoded());
   if(starterHitSource() instanceof CorrectedStarterHarvestSource source&&!source.bindMarkerHost(marker))throw new IllegalStateException("actual starter marker source binding");
   var frostiron=transportBinding.host() instanceof CorrectedStarterProvisionHost source?source.frostiron():null;if(frostiron!=null&&!frostiron.bindMarkerHost(marker))throw new IllegalStateException("actual commercial marker source binding");
   if(foodHitSource() instanceof CorrectedFoodRuntimeSource source&&!source.bindMarkerHost(marker))throw new IllegalStateException("actual FOOD marker source binding");
   var registry=CorrectedCaptureStockRegistryProof.observe(world,fence);
   var r=new Runtime(
    CorrectedStarterToolWriter.composed(seat,CorrectedStarterToolCommonHost.explicitReview(true,fence,transportBinding.host() instanceof CorrectedStarterToolCommonHost.Independent source?source:admission),a.issue),
    CorrectedStarterHarvestWriter.composed(seat,CorrectedStarterHarvestCommonHost.explicitReview(true,fence,starterHitSource() instanceof CorrectedStarterHarvestCommonHost.Independent source?source:admission),a.harvest),
    CorrectedStarterHarvestContinuationWriter.composed(seat,CorrectedStarterHarvestContinuationCommonHost.explicitReview(true,fence,admission),a.continuation,a.harvest),
    CorrectedStarterKitWriter.composed(seat,CorrectedStarterKitCommonHost.explicitReview(true,fence,transportBinding.host() instanceof CorrectedStarterKitCommonHost.Independent source?source:admission),a.kit),
    CorrectedWorkshopPaidWriter.composed(seat,CorrectedWorkshopCommonHost.explicitReview(true,fence,transportBinding.host() instanceof CorrectedWorkshopCommonHost.Independent source?source:admission),a.workshop,a.legacyWorkshop,a.historicalWorkshop),
    CorrectedCookPaidWriter.composed(seat,CorrectedCookCommonHost.explicitReview(true,fence,transportBinding.host() instanceof CorrectedCookCommonHost.Independent source?source:admission),a.cook),
    CorrectedAlchemyPaidWriter.composed(seat,CorrectedAlchemyCommonHost.explicitReview(true,fence,admission),a.alchemy),
    CorrectedFoodHarvestWriter.composed(seat,CorrectedFoodCommonHost.explicitReview(true,fence,transportBinding.host() instanceof CorrectedFoodCommonHost.Independent source?source:admission),a.food),
    CorrectedLockbankPaidWriter.composed(seat,CorrectedLockbankCommonHost.explicitReview(true,fence,admission),a.lockbank),
    CorrectedCaptureStockWriter.composed(seat,stockHost,a.stock,a.returned),CorrectedCaptureReturnWriter.composed(seat,returnHost,a.returned,a.stock),
    CorrectedStarterHarvestObserver.composed(seat,starterObserverHost(marker)),CorrectedFoodNativeObserver.composed(seat,foodObserverHost(marker)),CorrectedCaptureNurseryHarvestObserver.composed(seat,admission),marker,stockHost,returnHost,registry,CorrectedRecurringToolWriter.composed(seat,CorrectedRecurringToolCommonHost.explicitReview(true,fence,transportBinding.host() instanceof CorrectedRecurringToolCommonHost.Independent source?source:admission),a.routineKit,a.routineRepair),CorrectedRoutineHarvestWriter.composed(seat,CorrectedRoutineHarvestCommonHost.explicitReview(true,fence,admission),a.routineHarvest,a.continuation),CorrectedFrostironBraceWriter.composed(seat,CorrectedFrostironBraceCommonHost.explicitReview(true,fence,admission),a.brace),CorrectedFrostironCommercialWriter.composed(seat,CorrectedFrostironCommercialCommonHost.explicitReview(true,fence,frostiron==null?admission:frostiron),a.commercial),CorrectedFrostironNativeObserver.composed(seat,frostiron==null?admission:frostiron),CorrectedSalveUseWriter.composed(seat,CorrectedSalveCommonHost.explicitReview(true,fence,admission),a.salve));
   if(r.issue==null||r.harvest==null||r.continuation==null||r.kit==null||r.workshop==null||r.cook==null||r.alchemy==null||r.food==null||r.lockbank==null||r.stock==null||r.returned==null||r.starterObserver==null||r.foodObserver==null||r.nurseryObserver==null||r.marker==null||r.stockHost==null||r.returnHost==null||r.registry==null||r.recurring==null||r.routineHarvest==null||r.brace==null||r.commercial==null||r.commercialObserver==null||r.salve==null||!CorrectedCaptureNurseryProtection.composed(seat,world,fence,admission))throw new IllegalStateException("actual typed economy arm refused");
   runtime=r;
   var b=transportBinding;
   var transport=CorrectedProfessionNativeTransport.composed(this,token,fence,b.host(),b.request(),b.ack(),keys.get("issue"),keys.get("harvest"),keys.get("harvest-hit"),keys.get("kit"),keys.get("routine-kit"),keys.get("routine-repair"),keys.get("frostiron-brace"),keys.get("food"),keys.get("food-hit"),keys.get("cook"),keys.get("alchemy"),keys.get("salve-use"),keys.get("workshop"),keys.get("frostiron-qualification"),keys.get("frostiron-commercial-hit"),keys.get("frostiron-commercial-save"),b.root(),b.rootKey(),b.boot());
   pump=CorrectedProfessionRuntimePump.composed(server,world,this,token,fence,transport,b.executor());
   if(pump==null)throw new IllegalStateException("actual profession worker pump not bound");commandIngress=CorrectedProfessionCommandIngress.arm(server,world,this,token);if(commandIngress==null)throw new IllegalStateException("exact native profession command ingress unavailable");if(fishing!=null&&!fishing.activate(token,this))throw new IllegalStateException("optional exact Fishing native source refused");
  }catch(Exception|LinkageError refused){throw new IllegalStateException("corrected profession source arm failed",refused);}
 }
 boolean transportReady(CorrectedWoodlandRuntimeComposition.Token active){return active==token&&current()&&runtime!=null&&CorrectedCaptureNurseryProtection.protectedWorld(world);}
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token active){return transportReady(active)&&pump!=null&&(fishing==null||fishing.activeFor(active,this));}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||active!=token||!current())throw new IllegalStateException("wrong actual profession token");activate();if(fishing!=null)fishing.tick();if(runtimeClock!=null)runtimeClock.tick(active);if(transportBinding.host() instanceof CorrectedStarterProvisionHost source){source.refreshStarterMailbox();source.refreshFrostironMailbox();source.refreshRecurringMailbox();source.refreshFoodMailbox();source.refreshCookMailbox();source.refreshAlchemyMailbox();source.refreshSalveMailbox();source.refreshBraceMailbox();}for(var p:List.copyOf(s.method_3760().method_14571()))if(p.method_37908()==world)inspect(p);admission.pump(s,this,token);pump.tick();}
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!activated(active))throw new IllegalStateException("profession source not armed");attempted.remove(p.method_5667());inspect(p);}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||p==null)return;var a=ready.remove(p.method_5667());attempted.remove(p.method_5667());if(a!=null&&a.player()==p&&activated(active))admission.left(s,p,this,token);}
 public CorrectedFishingFileBridge.Live bindFishingFileSource(CorrectedWoodlandRuntimeComposition.Token active,CorrectedFishingFileBridge.Descriptor descriptor,origins.fishing.CorrectedFishingFactory.Runtime source){if(!transportReady(active)||pump==null||fishing==null||source==null||!source.exactUnit(this,active))return null;try{return CorrectedFishingFileBridge.compose(seat,fence,descriptor,source);}catch(Exception|LinkageError denied){return null;}}
 public boolean requestFrostiron(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,String action,int grade){return activated(active)&&pump.commercialBench(p,action,grade);}
 public boolean requestWorkshop(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,String recipe,int grade){return activated(active)&&pump.workshopCourt(p,recipe,grade);}
 public boolean requestFrostironBrace(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,int grade){return activated(active)&&braceKey!=null&&pump.braceCourt(p,grade);}
 public boolean requestSalve(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,int quality){return activated(active)&&salveKey!=null&&pump.salveUse(p,quality);}
 public boolean requestAlchemy(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,int realm,int quality){return activated(active)&&alchemyKey!=null&&pump.alchemyCourt(p,realm,quality);}
 public boolean requestCook(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,int realm,int quality){return activated(active)&&cookKey!=null&&pump.cookCourt(p,realm,quality);}
 public boolean requestRecurringRepair(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,boolean craft,int grade,boolean residual){return activated(active)&&recurringKey!=null&&pump.recurringRepair(p,craft,grade,residual);}
 public boolean requestStarterRepairKit(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p){return activated(active)&&pump.firstRepairKit(p);}
 public boolean requestStarterTool(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p){return activated(active)&&pump.issueCourt(p);}
 Runtime runtime(CorrectedWoodlandRuntimeComposition.Token active){return activated(active)?runtime:null;}
 Attachments captureAttachments(CorrectedWoodlandRuntimeComposition.Token active){return activated(active)?attachments:null;}
 Runtime captureWorkerRuntime(CorrectedWoodlandRuntimeComposition.Token active){return active==token&&!retired&&token.active()?runtime:null;}
 public boolean actorReady(class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){return activated(active)&&actorReady(p);}
 /** CAPTURE unit may invoke only with the exact same active composition token
  * and actual actor/selected native stack or returned entity; no second claim. */
 public CorrectedNativeOwnerFence.WriteToken claimPaidThrow(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,int selected,net.minecraft.class_1799 stack,String witness,long tick){return actorReady(p,active)?runtime.stockHost.claimNativeThrow(world,p,plan,selected,stack,witness,tick):null;}
 public boolean retainsPaidThrow(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claim){return actorReady(p,active)&&runtime.stockHost.retainsNativeThrow(plan,claim);}
 public CorrectedNativeOwnerFence.WriteToken claimPaidReturn(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,net.minecraft.class_1542 entity,String priorReceipt,long tick){return actorReady(p,active)?runtime.returnHost.claimNativeReturn(world,p,plan,entity,priorReceipt,tick):null;}
 public boolean retainsPaidReturn(CorrectedWoodlandRuntimeComposition.Token active,class_3222 p,origins.qa.lifecycle.CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken claim){return actorReady(p,active)&&runtime.returnHost.retainsNativeReturn(plan,claim);}
 public void retire(){if(retired)return;retired=true;if(fishing!=null)fishing.close();if(commandIngress!=null)commandIngress.close();if(pump!=null)pump.close();ready.clear();attempted.clear();runtime=null;/* protected terrain stays fail-closed after retire; no mutation token survives. */}
}
