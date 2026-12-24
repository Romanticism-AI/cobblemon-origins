package origins.workshop;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.SecretKey;
import com.mojang.serialization.Codec;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.qa.lifecycle.*;
/** Public explicit boot factory for the concrete corrected profession runtime.
 * No key generation, auto source seat, datapack mount or native activation. */
public final class CorrectedProfessionEconomyFactory{
 private static final Set<String> EXTRA=Set.of("request","ack","starter-custody","frostiron-runtime","recurring-runtime","food-runtime","cook-runtime","alchemy-runtime","salve-runtime","brace-runtime","profession-clock","profession-admission","marker-event");
 private static final Set<String> LANES=Set.of("TOOL_ISSUE","HARVEST","STARTER_REPAIR_CRAFT","WORKSHOP","COOK","ALCHEMY","ALCHEMY_USE","FOOD_HARVEST","TOOL_REPAIR_CRAFT","TOOL_REPAIR_USE","FROSTIRON_TOOL","FROSTIRON_HARVEST","FROSTIRON_FORGE","FROSTIRON_BRACE");
 public static Set<String> requiredKeyNames(){var n=new HashSet<>(CorrectedProfessionEconomyUnit.KEYS);n.addAll(EXTRA);return Set.copyOf(n);}
 public record Keys(Map<String,SecretKey> values,Map<String,String> pins){
  public Keys{values=Map.copyOf(values);pins=Map.copyOf(pins);}
  boolean exact(){try{if(!values.keySet().equals(requiredKeyNames())||!pins.keySet().equals(values.keySet()))return false;var seen=new HashSet<String>();for(var e:values.entrySet()){var k=e.getValue();if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||Arrays.equals(k.getEncoded(),new byte[32]))return false;var h=FinalPhysicalStageScope.digest(k.getEncoded());if(!h.equals(pins.get(e.getKey()))||!seen.add(h))return false;}return true;}catch(RuntimeException denied){return false;}}
  SecretKey k(String n){return values.get(n);}Map<String,SecretKey> lanes(){var m=new HashMap<String,SecretKey>();for(String n:CorrectedProfessionEconomyUnit.KEYS)m.put(n,k(n));return Map.copyOf(m);}
 }
 public record Paths(Path world,Path spool){
  boolean exact(){try{return world!=null&&spool!=null&&world.isAbsolute()&&spool.isAbsolute()&&world.equals(world.toRealPath())&&spool.equals(spool.toRealPath())&&!spool.startsWith(world)&&!world.startsWith(spool)&&Files.isDirectory(world,LinkOption.NOFOLLOW_LINKS)&&Files.isDirectory(spool,LinkOption.NOFOLLOW_LINKS)&&Files.getPosixFilePermissions(spool,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));}catch(Exception denied){return false;}}
 }
 /** Capture procurement is independently composed and remains unavailable unless
  * a reviewed actual implementation is explicitly bound before installation. */
 public interface Procurement{
  boolean exactStageStockProcurementTicket(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t,String runtime);
  void tick(CorrectedProfessionEconomyUnit economy,CorrectedWoodlandRuntimeComposition.Token active);
 }
 public static final class Descriptors{
  private final CorrectedProfessionEconomyUnit.Attachments types;private final List<AttachmentType<?>> all;
  private Descriptors(CorrectedProfessionEconomyUnit.Attachments t,List<AttachmentType<?>> all){types=t;this.all=List.copyOf(all);}
  boolean exact(){return types.valid()&&all.size()==23&&all.stream().allMatch(t->t!=null&&AttachmentRegistryImpl.get(t.identifier())==t);}
 }
 private static Descriptors registered;private static boolean attempted;
 private static <T> AttachmentType<T> type(String id,Codec<T> codec){var nativeId=class_2960.method_60654(id);if(AttachmentRegistryImpl.get(nativeId)!=null)throw new IllegalStateException("existing unverified profession attachment "+id);return AttachmentRegistry.<T>create(nativeId,b->b.persistent(codec).copyOnDeath());}
 public static synchronized Descriptors registerDormant(boolean explicit,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code){
  if(!explicit||permit==null||code==null||FabricLoader.getInstance().getEnvironmentType()!=EnvType.SERVER||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedProfessionEconomyFactory.class)||!code.matchesActualClassOrigin(CorrectedProfessionEconomyUnit.class)||!code.matchesActualClassOrigin(CorrectedStarterToolReceipt.class)||!code.matchesActualClassOrigin(CorrectedCaptureStockReceipt.class))return null;
  if(registered!=null)return registered.exact()?registered:null;if(attempted)return null;attempted=true;
  try{
   var issue=type(CorrectedStarterToolReceipt.ID,CorrectedStarterToolReceipt.CODEC);var harvest=type(CorrectedStarterHarvestReceipt.ID,CorrectedStarterHarvestReceipt.CODEC);var continuation=type(CorrectedStarterHarvestContinuationReceipt.ID,CorrectedStarterHarvestContinuationReceipt.CODEC);var kit=type(CorrectedStarterKitReceipt.ID,CorrectedStarterKitReceipt.CODEC);var workshop=type(CorrectedWorkshopPaidReceipt.ID,CorrectedWorkshopPaidReceipt.CODEC);var oldWorkshop=type(WorkshopFabricReceipt.ID,WorkshopFabricReceipt.CODEC);var historical=type(Stage33WorkshopPaidReceipt.ID,Stage33WorkshopPaidReceipt.CODEC);
   var cook=type(CorrectedCookPaidReceipt.ID,CorrectedCookPaidReceipt.CODEC);var alchemy=type(CorrectedAlchemyPaidReceipt.ID,CorrectedAlchemyPaidReceipt.CODEC);var food=type(CorrectedFoodHarvestReceipt.ID,CorrectedFoodHarvestReceipt.CODEC);var lockbank=type(CorrectedLockbankPaidReceipt.ID,CorrectedLockbankPaidReceipt.CODEC);var stock=type(CorrectedCaptureStockReceipt.ID,CorrectedCaptureStockReceipt.CODEC);var returned=type(CorrectedCaptureReturnReceipt.ID,CorrectedCaptureReturnReceipt.CODEC);var routineKit=type(CorrectedRecurringToolReceipt.CRAFT_ID,CorrectedRecurringToolReceipt.CODEC);var routineRepair=type(CorrectedRecurringToolReceipt.REPAIR_ID,CorrectedRecurringToolReceipt.CODEC);var routineHarvest=type(CorrectedRoutineHarvestReceipt.ID,CorrectedRoutineHarvestReceipt.CODEC);var brace=type(CorrectedFrostironBraceReceipt.ID,CorrectedFrostironBraceReceipt.CODEC);var commercial=type(CorrectedFrostironCommercialReceipt.ID,CorrectedFrostironCommercialReceipt.CODEC);var salve=type(CorrectedSalveUseReceipt.ID,CorrectedSalveUseReceipt.CODEC);
   var oldStock=type(NativeCaptureStockReceipt.ID,NativeCaptureStockReceipt.CODEC);var oldV2=type(NativeCaptureStockV2Receipt.ID,NativeCaptureStockV2Receipt.CODEC);var barter=type(NativeCaptureBarterReceipt.ID,NativeCaptureBarterReceipt.CODEC);var oldReturn=type(NativeCaptureStockReturnReceipt.ID,NativeCaptureStockReturnReceipt.CODEC);
   var a=new CorrectedProfessionEconomyUnit.Attachments(issue,harvest,continuation,kit,workshop,oldWorkshop,historical,cook,alchemy,food,lockbank,stock,returned,routineKit,routineRepair,routineHarvest,brace,commercial,salve);var d=new Descriptors(a,List.of(issue,harvest,continuation,kit,workshop,oldWorkshop,historical,cook,alchemy,food,lockbank,stock,returned,routineKit,routineRepair,routineHarvest,brace,commercial,salve,oldStock,oldV2,barter,oldReturn));return d.exact()?(registered=d):null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 public static final class Prepared implements AutoCloseable{
  private final Paths paths;private final Thread game;private final CorrectedNativeOwnerFence fence;private CorrectedOwnerCoordinatorCache coordinator;private final UUID boot;private final Keys keys;private final Object rootKey;private final CorrectedProfessionAdmissionCache admission;
  private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(128),r->{var t=new Thread(r,"origins-corrected-profession-private-worker");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
  private boolean consumed;private CorrectedProfessionRuntimeClock bootstrapClock;
  private Prepared(Paths p,Thread game,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache coordinator,UUID boot,Keys keys,Object rootKey,CorrectedProfessionAdmissionCache admission){paths=p;this.game=game;this.fence=fence;this.coordinator=coordinator;this.boot=boot;this.keys=keys;this.rootKey=rootKey;this.admission=admission;}
  public boolean bootstrapPulse(MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
   if(Thread.currentThread()!=game||consumed||s==null||w==null||!paths.world().equals(s.method_27050(class_5218.field_24182).toAbsolutePath().normalize().getParent())||!fence.accepts(s,fence.scope()))return false;
   try{if(bootstrapClock==null)bootstrapClock=new CorrectedProfessionRuntimeClock(s,w,fence,boot,keys.k("profession-clock"),paths.spool(),rootKey,io);return bootstrapClock.bootstrap(permit,files,code);}catch(RuntimeException|LinkageError denied){return false;}
  }
  public boolean refreshOffThread(){return Thread.currentThread()!=game&&admission.refresh(paths.spool().resolve("profession-admission.cache"),paths.world());}
  public void close(){io.shutdownNow();}
 }
 /** Fenced off-thread preparation when the boot coordinator is only exposed
  * later at native begin; exact coordinator binds once in Bootstrap. */
 public static Prepared prepareOffThread(boolean explicit,Paths paths,Thread nativeThread,CorrectedNativeOwnerFence fence,UUID boot,Keys keys)throws Exception{return prepareOffThread(explicit,paths,nativeThread,fence,null,boot,keys);}
 public static Prepared prepareOffThread(boolean explicit,Paths paths,Thread nativeThread,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache coordinator,UUID boot,Keys keys)throws Exception{
  if(!explicit||paths==null||!paths.exact()||nativeThread==null||Thread.currentThread()==nativeThread||fence==null||boot==null||keys==null||!keys.exact()||coordinator!=null&&!coordinator.exact(fence.scope(),boot,nativeThread))return null;Object root=CorrectedProfessionNativeTransport.readPrivateRoot(paths.spool());if(root==null)return null;
  var c=new CorrectedProfessionAdmissionCache(fence.scope(),boot,nativeThread,keys.k("profession-admission"),keys.k("resource-marker"));return new Prepared(paths,nativeThread,fence,coordinator,boot,keys,root,c);
 }
 /** Actual typed integrated bootstrap, no native module is constructed on
  * the off-thread provisioning path. One zero-user pulse and immutable
  * independent frame refresh precede concrete native candidate creation. */
 public static Bootstrap bootstrap(Prepared prepared,Descriptors descriptors){return prepared==null||descriptors==null||prepared.consumed?null:new Bootstrap(prepared,descriptors);}
 public static final class Bootstrap implements CorrectedIntegratedUnitFactory.EconomyBootstrap{
  private final Prepared p;private final Descriptors descriptors;private final java.util.concurrent.atomic.AtomicBoolean reading=new java.util.concurrent.atomic.AtomicBoolean();
  private MinecraftServer server;private class_3218 world;private Woodland43NativeDeploymentPrerequisite.Permit permit;private Full43NativeInventory.Witness files;private Full43RuntimeCodeWitness.Witness code;private CorrectedCoreRuntimeAssembly core;private Assembly assembly;private boolean denied,closed;private long last=-1;
  private Bootstrap(Prepared p,Descriptors d){this.p=p;descriptors=d;}
  @Override public boolean beginNative(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache coordinator,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedCoreRuntimeAssembly core){
   if(closed||denied||server!=null||Thread.currentThread()!=p.game||s==null||w==null||f!=p.fence||coordinator==null||!coordinator.exact(f.scope(),p.boot,p.game)||p.coordinator!=null&&p.coordinator!=coordinator||permit==null||files==null||code==null||core==null||!permit.boot().equals(p.boot)||!s.method_18854()||s.method_3788()!=0||!code.matches(permit)||!descriptors.exact()||!f.accepts(s,f.scope())){denied=true;return false;}
   p.coordinator=coordinator;server=s;world=w;this.permit=permit;this.files=files;this.code=code;this.core=core;return true;
  }
  @Override public boolean pulse(MinecraftServer s,class_3218 w){
   if(closed||denied||s!=server||w!=world||server==null||!s.method_18854()||s.method_3788()!=0||!p.fence.accepts(s,p.fence.scope())||!permit.current()||!code.matches(permit)){denied=true;return false;}
   if(assembly!=null)return true;long now=w.method_8510();
   if(last<0||now>=last&&now-last>=3){last=now;p.bootstrapPulse(s,w,permit,files,code);if(reading.compareAndSet(false,true))try{p.io.execute(()->{try{p.refreshOffThread();}finally{reading.set(false);}});}catch(RejectedExecutionException rejected){reading.set(false);denied=true;return false;}}
   if(p.admission.current(now)==null||!p.coordinator.ready())return false;
   var a=candidate(true,s,w,permit,files,code,descriptors,core.originAdmission(),core.character(),p);if(a==null)return false;assembly=a;return true;
  }
  @Override public boolean failed(){return denied||closed;}
  @Override public CorrectedProfessionEconomyUnit unit(){return assembly==null?null:assembly.unit();}
  public boolean bindCapture(CorrectedCaptureFactory.Assembly c){return assembly!=null&&assembly.bindCapture(c);}
  public boolean bindCaptureProcurement(Procurement c){return assembly!=null&&assembly.bindCaptureProcurement(c);}
  public boolean bindNursery(CorrectedCaptureNurserySource c){return assembly!=null&&assembly.bindNursery(c);}
  public boolean bindFishing(origins.fishing.CorrectedFishingFactory.Assembly f){return assembly!=null&&assembly.bindFishing(f);}
  @Override public void close(){closed=true;if(assembly!=null)assembly.close();else p.close();}
 }
 public static final class Assembly implements AutoCloseable{
  private final CorrectedProfessionEconomyUnit unit;private final CorrectedProfessionAdmission admission;private final Prepared prepared;
  private Assembly(CorrectedProfessionEconomyUnit unit,CorrectedProfessionAdmission admission,Prepared p){this.unit=unit;this.admission=admission;prepared=p;}
  public CorrectedProfessionEconomyUnit unit(){return unit;}
  public boolean bindCapture(CorrectedCaptureFactory.Assembly c){return !unit.preparedOnce()&&admission.capture(c);}
  public boolean bindCaptureProcurement(Procurement p){return !unit.preparedOnce()&&admission.procurement(p);}
  public boolean bindNursery(CorrectedCaptureNurserySource c){return !unit.preparedOnce()&&admission.nursery(c);}
  public boolean bindFishing(origins.fishing.CorrectedFishingFactory.Assembly f){return !unit.preparedOnce()&&unit.bindFishingAssembly(f);}
  public Set<String> availableProfessionLanes(){return LANES;}
  public void close(){admission.closeProcurement();prepared.close();}
 }
 public static Assembly candidate(boolean explicit,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,Descriptors types,CorrectedOriginPrivateAdmission origin,CorrectedCharacterTalentUnit character,Prepared p){
  if(!explicit||s==null||w==null||permit==null||files==null||code==null||types==null||origin==null||character==null||p==null||p.consumed||Thread.currentThread()!=p.game||!s.method_18854()||s.method_3788()!=0||!permit.boot().equals(p.boot)||!types.exact()||!p.paths.world().equals(s.method_27050(class_5218.field_24182).toAbsolutePath().normalize().getParent())||!p.fence.accepts(s,p.fence.scope())||p.coordinator==null||!p.coordinator.ready()||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedProfessionEconomyFactory.class)||!code.matchesActualClassOrigin(CorrectedProfessionAdmission.class)||!code.matchesActualClassOrigin(CorrectedProfessionMarkerRuntime.class)||!code.matchesActualClassOrigin(CorrectedProfessionEconomyUnit.class)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null||p.admission.current(w.method_8510())==null)return null;
  try{if(!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("PROFESSION_ECONOMY") instanceof String adapter))return null;
   var keys=p.keys;var source=new CorrectedStarterProvisionHost(s,w,p.fence,origin,p.coordinator);var marker=new CorrectedProfessionMarkerRuntime(s,w,p.fence,p.boot,p.admission,keys.k("marker-event"),keys.k("resource-save"),p.game,p.io,p.paths.spool(),p.rootKey);var admission=new CorrectedProfessionAdmission(s,w,p.fence,p.coordinator,permit,files,code,adapter,origin,character,source,types.types,p.admission,marker);var unit=new CorrectedProfessionEconomyUnit(permit,files,code,adapter,types.types,admission,keys.lanes());
   if(!unit.bindNativeTransport(new CorrectedProfessionEconomyUnit.TransportBinding(source,keys.k("request"),keys.k("ack"),p.paths.spool(),p.rootKey,p.boot,p.io))||!unit.bindStarterWorkshopRuntime(keys.k("starter-custody"))||!unit.bindFrostironRuntime(character,keys.k("frostiron-runtime"))||!unit.bindRecurringRepairRuntime(keys.k("recurring-runtime"))||!unit.bindFoodRuntime(keys.k("food-runtime"))||!unit.bindCookRuntime(keys.k("cook-runtime"))||!unit.bindAlchemyRuntime(keys.k("alchemy-runtime"))||!unit.bindSalveRuntime(keys.k("salve-runtime"))||!unit.bindBraceRuntime(keys.k("brace-runtime"))||!unit.bindRuntimeClock(keys.k("profession-clock")))return null;
   p.consumed=true;return new Assembly(unit,admission,p);
  }catch(RuntimeException|LinkageError denied){return null;}
 }
}
