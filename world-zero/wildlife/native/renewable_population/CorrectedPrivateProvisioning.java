package origins.nativeproof;
import java.nio.file.Path;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_2960;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import origins.equipment.CorrectedEquipmentPrivateFactory;
import origins.wilddrops.CorrectedDropHostTransport;
import origins.huntxp.CorrectedProgressionMailbox;
import origins.huntxp.CorrectedDropNativeFactory;
import origins.partybond.root.CorrectedCombatRuntimeAssembly;
import origins.partybond.root.CorrectedSupportBondRuntimeAdapter;
import origins.partybond.root.CorrectedAbraTeleportRuntimeAdapter;
import origins.partybond.root.CorrectedAbraFieldMovementAuthority;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.workshop.CorrectedProfessionEconomyFactory;
import origins.workshop.CorrectedCaptureStockRegistrySpool;
import origins.workshop.CorrectedCaptureNurserySource;
import origins.workshop.CorrectedCaptureProcurementRuntime;
import origins.workshop.CorrectedFishingFileBridge;
import origins.fishing.CorrectedFishingFactory;

/** Concrete provisioner for the typed integrated bootstrap. Caller supplies
 * independently reviewed original asset bytes, private paths and named key
 * pins. This class never generates production credentials, signs its own
 * approval, adopts an old world or starts an unreviewed runtime. */
public final class CorrectedPrivateProvisioning implements CorrectedIntegratedUnitFactory.Provisioned{
 public record PreWorld(CorrectedCoreRuntimeAssembly.Descriptors core,CorrectedProfessionEconomyFactory.Descriptors profession,CorrectedEquipmentPrivateFactory.Descriptors equipment,AttachmentType<?> dropReceipt,CorrectedFishingFileBridge.Descriptor fishing){}
 private static PreWorld registered;
 /** Native registry setup only, before actual world/player NBT load. It
  * intentionally installs no commands, effects, mixin activation or permit.
  * Existing unknown IDs refuse rather than replacing player attachments. */
 public static synchronized PreWorld registerBeforeWorld(boolean explicit,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code){return registerBeforeWorld(explicit,permit,code,false);}
 public static synchronized PreWorld registerBeforeWorld(boolean explicit,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,boolean fishingRequested){
  if(!explicit||permit==null||code==null||FabricLoader.getInstance().getEnvironmentType()!=EnvType.SERVER||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedPrivateProvisioning.class)||!code.matchesActualClassOrigin(CorrectedDropHostTransport.class))return null;
  try{if(registered!=null)return (fishingRequested?registered.fishing()!=null&&registered.fishing().exact():registered.fishing()==null)&&registered.equipment().exact()&&CorrectedDropHostTransport.validDescriptor(registered.dropReceipt())&&AttachmentRegistryImpl.get(registered.dropReceipt().identifier())==registered.dropReceipt()?registered:null;
   var id=class_2960.method_60654("origins:corrected_woodland_drop_grant_v1");if(AttachmentRegistryImpl.get(id)!=null)return null;
   var core=CorrectedCoreRuntimeAssembly.registerBeforeWorld(true,permit,code);var profession=CorrectedProfessionEconomyFactory.registerDormant(true,permit,code);var gear=CorrectedEquipmentPrivateFactory.registerDormant(true,permit,code);
   if(core==null||profession==null||gear==null||!gear.exact())return null;var drop=CorrectedDropHostTransport.receiptDescriptor(true);
   var fishing=fishingRequested?CorrectedFishingFileBridge.registerDormant(true,permit,code):null;if(fishingRequested&&fishing==null)return null;
   return CorrectedDropHostTransport.validDescriptor(drop)&&AttachmentRegistryImpl.get(id)==drop?(registered=new PreWorld(core,profession,gear,drop,fishing)):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 public record UnreturnedReview(Path reviews,Path flushes,byte[] reviewKey,String reviewPin){public UnreturnedReview{reviewKey=reviewKey.clone();}@Override public byte[] reviewKey(){return reviewKey.clone();}}
 public record RetirementReview(Path reviews,Path flushes,CorrectedGuardianRetirementFactory.Keys keys,Path stage,SecretKey stageKey,String stagePin,UnreturnedReview unreturned){}
 public record Party(Path events,CorrectedPartyDungeonFactory.Geometry geometry,CorrectedPartyDungeonFactory.Keys keys,RetirementReview retirement){}
 public record AbraReview(Path movementReview,Path abilityReview,Path ledger,SecretKey key,String pin,boolean initialize){}
 public record SupportReview(CorrectedSupportFieldFactory.Config fields,Path index,Map<String,CorrectedSupportBondRuntimeAdapter.Cooldown> cooldowns){public SupportReview{cooldowns=Map.copyOf(cooldowns);}}
 public record Combat(Path roots,Path curve,Path tree,Path guardianTree,Path cooldown,Path resources,SecretKey capabilityKey,String capabilityPin,int floor,SecretKey resourceKey,String resourcePin,boolean initializeNew,Path fieldCooldown,Path design,CorrectedCombatRuntimeAssembly.Parties parties,CorrectedCombatRuntimeAssembly.FieldWrites fieldWrites,CorrectedCombatRuntimeAssembly.Defense defense,CorrectedClassFieldFactory.Config classField,CorrectedClassFieldFactory.DefenseConfig fieldRetaliation,CorrectedClassFieldV3Factory.Config classFieldV3,SupportReview support,AbraReview abra){}
 public record Drop(Path control,Path proof,byte[] book,SecretKey quote,SecretKey projection,SecretKey receipt,Map<String,String> pins,SecretKey ingress,SecretKey controlKey,String ingressPin,String controlPin){
  public Drop{book=book.clone();pins=Map.copyOf(pins);}
  @Override public byte[] book(){return book.clone();}
 }
 public record Progression(Path mailbox,byte[] ingress,byte[] control){
  public Progression{ingress=ingress.clone();control=control.clone();}
  @Override public byte[] ingress(){return ingress.clone();}@Override public byte[] control(){return control.clone();}
 }
 public record Capture(CorrectedCaptureFactory.Paths paths,Path stage,Path registry,byte[] policy,byte[] catalog,CorrectedCaptureFactory.Keys keys){
  public Capture{policy=policy.clone();catalog=catalog.clone();}
  @Override public byte[] policy(){return policy.clone();}@Override public byte[] catalog(){return catalog.clone();}
 }
 public record Population(CorrectedOrdinaryFactory.Paths paths,byte[] policy,byte[] catalog,Set<String> slots,CorrectedOrdinaryFactory.Keys keys){
  public Population{policy=policy.clone();catalog=catalog.clone();slots=Set.copyOf(slots);}
  @Override public byte[] policy(){return policy.clone();}@Override public byte[] catalog(){return catalog.clone();}
 }
 public record Procurement(Path nurseryControl,Path nurseryEvents,Path procurementControl,Path procurementEvents,Map<String,SecretKey> keys,Map<String,String> pins){
  public Procurement{keys=Map.copyOf(keys);pins=Map.copyOf(pins);}
 }
 public record FishingReview(Path root,CorrectedFishingFactory.Keys keys,CorrectedFishingFileBridge.Descriptor descriptor){}
 public record Profession(CorrectedProfessionEconomyFactory.Paths paths,CorrectedProfessionEconomyFactory.Descriptors descriptors,CorrectedProfessionEconomyFactory.Keys keys,Procurement procurement,FishingReview fishing){}
 public record Faction(Path effectRoot,byte[] frameKey,String framePin,byte[] effectKey,String effectPin,Path issuerRoot,byte[] nativeKey,String nativePin,byte[] replyKey,String replyPin){
  public Faction{frameKey=frameKey.clone();effectKey=effectKey.clone();nativeKey=nativeKey.clone();replyKey=replyKey.clone();}
  @Override public byte[] frameKey(){return frameKey.clone();}@Override public byte[] effectKey(){return effectKey.clone();}@Override public byte[] nativeKey(){return nativeKey.clone();}@Override public byte[] replyKey(){return replyKey.clone();}
 }
 public record Config(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,CorrectedCoreRuntimeAssembly.Descriptors descriptors,CorrectedCoreRuntimeAssembly.Config core,Party party,Combat combat,Drop drop,Progression progression,CorrectedIntegratedUnitFactory.GearConfig gear,CorrectedIntegratedUnitFactory.RewardConfig rewards,Capture capture,Population population,Profession profession,Faction faction){}
 private final Config c;private final CorrectedOriginScope scope;
 private CorrectedPrivateProvisioning(Config c){this.c=c;scope=CorrectedOriginScope.from(c.permit().scope());}
 public static CorrectedPrivateProvisioning candidate(boolean explicit,Config c){
  try{
   if(!explicit||c==null||c.permit()==null||c.code()==null||!c.code().matches(c.permit())||!c.code().matchesActualClassOrigin(CorrectedPrivateProvisioning.class)||CorrectedOriginScope.from(c.permit().scope())==null||c.descriptors()==null||c.core()==null||c.party()==null||c.combat()==null||c.drop()==null||c.progression()==null||c.gear()==null||c.rewards()==null||c.capture()==null||c.population()==null||c.profession()==null||c.faction()==null)return null;
   if(registered==null||c.descriptors()!=registered.core()||c.profession().descriptors()!=registered.profession()||c.gear().virtual()!=registered.equipment().virtual()||c.gear().receipt()!=registered.equipment().receipt()||c.gear().signature()!=registered.equipment().signature()||c.rewards().dropReceipt()!=registered.dropReceipt()||c.rewards().descriptors()!=c.descriptors().character()||!Arrays.equals(c.rewards().progressionIngress(),c.progression().ingress())||!Arrays.equals(c.rewards().factionKey(),c.faction().effectKey())||!Arrays.equals(c.core().originKeys().coordinator().getEncoded(),c.core().characterKeys().coordinator().getEncoded()))return null;
   var cap=c.capture().keys().values();var eco=c.profession().keys().values();
   for(var pair:Map.of("ball","stock-reservation","stock","stock","return","return-save","debit","stock-debit","miss","return-miss").entrySet()){
    var a=cap.get(pair.getKey());var b=eco.get(pair.getValue());if(a==null||b==null||!Arrays.equals(a.getEncoded(),b.getEncoded()))return null;
   }
   var pc=c.profession().procurement();if(pc==null||!pc.keys().keySet().equals(Set.of("nursery-frame","nursery-native","procurement-frame","procurement-bench"))||!pc.keys().keySet().equals(pc.pins().keySet()))return null;
   var digests=existingPins(c);
   if(c.profession().fishing()!=null){var q=c.profession().fishing();if(q.descriptor()!=registered.fishing()||q.descriptor()==null||!q.descriptor().exact()||q.keys()==null||q.root()==null||!q.root().isAbsolute()||!q.root().equals(q.root().toRealPath())||q.root().startsWith(c.permit().root())||c.permit().root().startsWith(q.root()))return null;for(var existing:privateRoots(c))if(q.root().startsWith(existing)||existing.startsWith(q.root()))return null;for(var pin:q.keys().pins().values())if(!digests.add(pin))return null;}else if(registered.fishing()!=null)return null;
   if(c.party().retirement()!=null){
    var q=c.party().retirement();if(!retirementExact(q,c.permit().root(),digests))return null;
    for(var p:retirementRoots(q)){for(var existing:privateRoots(c))if(p.startsWith(existing)||existing.startsWith(p))return null;if(c.profession().fishing()!=null&&(p.startsWith(c.profession().fishing().root())||c.profession().fishing().root().startsWith(p)))return null;}
   }
   for(var e:pc.keys().entrySet()){var b=e.getValue().getEncoded();if(b==null||b.length!=32||Arrays.equals(b,new byte[32])||!"HmacSHA256".equals(e.getValue().getAlgorithm()))return null;String hash=CorrectedWoodlandRuntimeComposition.sha(b);if(!hash.equals(pc.pins().get(e.getKey()))||!digests.add(hash))return null;}
   if(!signaturePins(c.gear().signatureReview(),digests))return null;
   if(c.combat().fieldRetaliation()!=null&&c.combat().classField()==null)return null;
   if(c.combat().classFieldV3()!=null&&(c.combat().classField()!=null||c.combat().fieldRetaliation()!=null||c.combat().fieldWrites()!=null||c.combat().defense()!=null||!CorrectedClassFieldV3Factory.keyPins(c.combat().classFieldV3(),digests)))return null;
   if(c.combat().abra()!=null){
    var a=c.combat().abra();if(c.combat().classField()==null&&c.combat().classFieldV3()==null||a.movementReview()==null||a.abilityReview()==null||a.ledger()==null||!a.ledger().isAbsolute()||a.ledger().startsWith(c.permit().root())||c.permit().root().startsWith(a.ledger())||a.ledger().getParent()==null||!a.ledger().getParent().equals(a.ledger().getParent().toRealPath()))return null;
    byte[] key=a.key().getEncoded();if(key==null||key.length!=32||Arrays.equals(key,new byte[32])||!"HmacSHA256".equals(a.key().getAlgorithm())||!CorrectedWoodlandRuntimeComposition.sha(key).equals(a.pin())||!digests.add(a.pin()))return null;
    if(c.combat().classField()!=null&&c.combat().classField().pins().containsValue(a.pin())||c.combat().classFieldV3()!=null&&c.combat().classFieldV3().sites().values().stream().anyMatch(q->q.pins().containsValue(a.pin()))||c.combat().fieldRetaliation()!=null&&c.combat().fieldRetaliation().approvalPin().equals(a.pin()))return null;
   }
   if(c.combat().support()!=null){
    var q=c.combat().support();if(c.combat().classFieldV3()==null||q.fields()==null||q.index()==null)return null;
    for(var site:c.combat().classFieldV3().sites().values())digests.addAll(site.pins().values());
    if(!CorrectedSupportFieldFactory.keyPins(q.fields(),digests))return null;
    for(var site:q.fields().sites().values())digests.addAll(site.pins().values());
    if(!q.cooldowns().keySet().equals(Set.of("F061","F074")))return null;
    for(var cd:q.cooldowns().values()){var k=cd.key();byte[] raw=k.getEncoded();if(raw==null||raw.length!=32||Arrays.equals(raw,new byte[32])||!"HmacSHA256".equals(k.getAlgorithm())||!CorrectedWoodlandRuntimeComposition.sha(raw).equals(cd.pin())||!digests.add(cd.pin())||cd.path()==null||!cd.path().isAbsolute()||cd.path().startsWith(c.permit().root())||c.permit().root().startsWith(cd.path())||cd.path().getParent()==null||!cd.path().getParent().equals(cd.path().getParent().toRealPath()))return null;}
   }


   if(c.combat().classField()!=null&&(c.combat().fieldWrites()!=null||c.combat().defense()!=null||!CorrectedClassFieldFactory.keyPins(c.combat().classField(),digests)))return null;
   return new CorrectedPrivateProvisioning(c);
  }catch(Exception|LinkageError denied){return null;}
 }
 private static Set<Path> privateRoots(Config c){
  var cap=c.capture();var pop=c.population();var eco=c.profession();var pc=eco.procurement();
  return new HashSet<>(List.of(pc.nurseryControl(),pc.nurseryEvents(),pc.procurementControl(),pc.procurementEvents(),eco.paths().spool(),cap.stage(),cap.registry(),cap.paths().control(),cap.paths().events(),cap.paths().snapshots(),cap.paths().profiles(),cap.paths().stockProofs(),cap.paths().clock(),cap.paths().returnExpiry(),pop.paths().frame(),pop.paths().lifecycle(),pop.paths().terminal(),pop.paths().profiles(),pop.paths().stage(),pop.paths().flush(),pop.paths().clock(),c.core().originReceipts(),c.core().originControl(),c.core().talentRoot(),c.party().events(),c.drop().control(),c.drop().proof(),c.progression().mailbox(),c.gear().profiles(),c.gear().controls(),c.gear().requests(),c.gear().responses(),c.faction().effectRoot(),c.faction().issuerRoot()));
 }
 private static List<Path> retirementRoots(RetirementReview q){var paths=new ArrayList<>(List.of(q.reviews(),q.flushes(),q.stage()));if(q.unreturned()!=null){paths.add(q.unreturned().reviews());paths.add(q.unreturned().flushes());}return List.copyOf(paths);}
 private static boolean retirementExact(RetirementReview r,Path world,Set<String> seen)throws Exception{
  if(r==null||r.keys()==null||!r.keys().exact()||r.reviews()==null||r.flushes()==null||r.stage()==null||r.stageKey()==null)return false;
  var paths=retirementRoots(r);for(int i=0;i<paths.size();i++){var p=paths.get(i);if(!p.isAbsolute()||!p.equals(p.toRealPath())||p.startsWith(world)||world.startsWith(p))return false;for(int j=i+1;j<paths.size();j++)if(p.startsWith(paths.get(j))||paths.get(j).startsWith(p))return false;}
  byte[] raw=r.stageKey().getEncoded();if(!(raw!=null&&raw.length==32&&!Arrays.equals(raw,new byte[32])&&"HmacSHA256".equals(r.stageKey().getAlgorithm())&&CorrectedWoodlandRuntimeComposition.sha(raw).equals(r.stagePin())&&seen.add(r.stagePin())&&seen.add(r.keys().reviewPin())&&seen.add(r.keys().flushPin())))return false;
  if(r.unreturned()!=null){var u=r.unreturned();byte[] key=u.reviewKey();if(key.length!=32||Arrays.equals(key,new byte[32])||!CorrectedWoodlandRuntimeComposition.sha(key).equals(u.reviewPin())||!seen.add(u.reviewPin()))return false;}return true;
 }
 private static boolean signaturePins(CorrectedIntegratedUnitFactory.SignatureReview r,Set<String> seen){
  if(r==null)return true;
  for(var k:List.of(r.reviewKey(),r.request(),r.offer(),r.moveReviewKey(),r.moveVisualKey())){var raw=k.getEncoded();if(raw==null||raw.length!=32||Arrays.equals(raw,new byte[32])||!"HmacSHA256".equals(k.getAlgorithm())||!seen.add(CorrectedWoodlandRuntimeComposition.sha(raw)))return false;}
  return r.publicKeys()!=null;
 }
 private static Set<String> existingPins(Config c){
   var digests=new HashSet<String>();
   for(var group:List.of(c.profession().keys().values(),c.capture().keys().values(),c.population().keys().values(),c.gear().keys().values()))for(var k:group.values())digests.add(CorrectedWoodlandRuntimeComposition.sha(k.getEncoded()));
   var o=c.core().originKeys();var ch=c.core().characterKeys();var d=c.drop();var x=c.combat();var f=c.faction();var r=c.rewards();
   for(var k:List.of(o.coordinator(),o.observation(),o.durable(),o.noEffect(),o.starterPreview(),o.starterCustody(),o.paid(),o.resume(),o.nativeAck(),o.workerFrame(),ch.currentProfile(),ch.nativeReceipt(),ch.ingress(),ch.workerFrame(),ch.currentTalent(),c.core().hudKey(),d.quote(),d.projection(),d.receipt(),d.ingress(),d.controlKey(),x.capabilityKey(),x.resourceKey()))digests.add(CorrectedWoodlandRuntimeComposition.sha(k.getEncoded()));
   for(var k:c.party().keys().values().values())digests.add(CorrectedWoodlandRuntimeComposition.sha(k));
   for(var k:List.of(f.frameKey(),f.effectKey(),f.nativeKey(),f.replyKey(),r.rewardProfile(),r.xpProfile(),r.freshOrigin(),r.rewardReceipt(),r.xpReceipt(),r.factionKey(),c.progression().ingress(),c.progression().control()))digests.add(CorrectedWoodlandRuntimeComposition.sha(k));
   return digests;
 }
 private boolean exact(CorrectedPrivateBootHosts.Preparation b){return b!=null&&Thread.currentThread()!=b.nativeThread()&&b.request().scope().world().equals(scope.world())&&b.request().scope().deployment().equals(scope.deployment())&&b.request().scope().stage().equals(scope.stage())&&b.request().scope().geometry().equals(scope.archive())&&b.request().scope().packset().equals(scope.packset())&&b.request().scope().runtime().equals(c.permit().candidateRuntimeSha())&&b.request().boot().equals(c.permit().boot())&&b.actualWorld().equals(c.permit().root())&&c.capture().paths().actualWorld().equals(b.actualWorld())&&c.population().paths().world().equals(b.actualWorld())&&c.profession().paths().world().equals(b.actualWorld());}
 @Override public CorrectedIntegratedUnitFactory.Initial initial(CorrectedPrivateBootHosts.Preparation b)throws Exception{
  if(!exact(b))return null;Thread game=b.nativeThread();var p=c.party();var d=c.drop();var x=c.combat();
  var party=CorrectedPartyDungeonFactory.prepareOffThread(true,game,scope,b.request().boot(),b.request().scope().runtime(),p.events(),b.actualWorld().resolve("datapacks"),p.geometry(),p.keys());
  if(party==null)return null;var core=CorrectedCoreRuntimeAssembly.prepareOffThread(true,b,c.descriptors(),c.core(),party);if(core==null)return null;
  CorrectedDropNativeFactory.Prepared drop=null;CorrectedProgressionMailbox progression=null;CorrectedClassFieldFactory.Prepared field=null;CorrectedClassFieldV3Factory.Prepared fieldV3=null;CorrectedSupportFieldFactory.Prepared supportField=null;CorrectedSupportBondRuntimeAdapter supportAdapter=null;CorrectedAbraTeleportRuntimeAdapter abra=null;CorrectedGuardianRetirementFactory.Prepared retirement=null;CorrectedGuardianRetirementStageSpool retirementStage=null;CorrectedGuardianTerminalRetirementFactory.Prepared terminalRetirement=null;
  try{
   if(c.party().retirement()!=null){var q=c.party().retirement();retirement=CorrectedGuardianRetirementFactory.prepare(true,q.reviews(),q.flushes(),game,scope,b.request().boot(),b.request().scope().runtime(),q.keys());if(retirement==null)throw new IllegalArgumentException("missing independent guardian retirement source");retirementStage=new CorrectedGuardianRetirementStageSpool(true,q.stage(),b.actualWorld(),game,scope,b.request().boot(),q.stageKey(),q.stagePin());if(q.unreturned()!=null){var u=q.unreturned();var keys=new CorrectedGuardianTerminalRetirementFactory.Keys(u.reviewKey(),u.reviewPin(),q.keys().flush(),q.keys().flushPin());terminalRetirement=CorrectedGuardianTerminalRetirementFactory.prepare(true,u.reviews(),u.flushes(),game,scope,b.request().boot(),b.request().scope().runtime(),keys);if(terminalRetirement==null)throw new IllegalArgumentException("missing independent terminal-only guardian source");}}
   if(x.abra()!=null){var a=x.abra();var authority=CorrectedAbraFieldMovementAuthority.prepareOffThread(true,game,b.request().scope(),a.movementReview());if(authority==null)throw new IllegalArgumentException("missing actual reviewed field movement authority");abra=CorrectedAbraTeleportRuntimeAdapter.prepareOffThread(true,game,scope.world(),scope.deployment(),a.abilityReview(),x.design(),a.ledger(),a.key(),a.pin(),a.initialize(),authority);if(abra==null)throw new IllegalArgumentException("missing exact F007 native cooldown source");}
   if(x.support()!=null){
    var pins=existingPins(c);if(c.party().retirement()!=null){pins.add(c.party().retirement().keys().reviewPin());pins.add(c.party().retirement().keys().flushPin());pins.add(c.party().retirement().stagePin());if(c.party().retirement().unreturned()!=null)pins.add(c.party().retirement().unreturned().reviewPin());}if(c.profession().fishing()!=null)pins.addAll(c.profession().fishing().keys().pins().values());if(x.abra()!=null)pins.add(x.abra().pin());for(var k:c.profession().procurement().keys().values())pins.add(CorrectedWoodlandRuntimeComposition.sha(k.getEncoded()));if(!signaturePins(c.gear().signatureReview(),pins))throw new IllegalArgumentException("foreign signature keys");
    for(var site:x.classFieldV3().sites().values())pins.addAll(site.pins().values());for(var site:x.support().fields().sites().values())pins.addAll(site.pins().values());
    supportAdapter=CorrectedSupportBondRuntimeAdapter.prepareOffThread(true,game,scope.world(),scope.deployment(),x.support().index(),x.design(),x.support().cooldowns(),pins);if(supportAdapter==null)throw new IllegalArgumentException("missing reviewed support cooldown source");
   }
   var combat=CorrectedCombatRuntimeAssembly.prepareOffThread(true,game,scope.world(),scope.deployment(),x.roots(),x.curve(),x.tree(),x.guardianTree(),x.cooldown(),x.resources(),x.capabilityKey(),x.capabilityPin(),x.floor(),x.resourceKey(),x.resourcePin(),x.initializeNew(),x.fieldCooldown(),x.design(),abra,supportAdapter);if(combat==null)throw new IllegalArgumentException("missing actual combat source");
   drop=CorrectedDropNativeFactory.prepareOffThread(true,game,b.request().scope(),b.request().boot(),b.actualWorld(),d.control(),d.proof(),d.book(),c.core().originKeys().coordinator(),d.quote(),d.projection(),d.receipt(),d.pins(),d.ingress(),d.controlKey(),d.ingressPin(),d.controlPin());
   if(drop==null)throw new IllegalArgumentException("missing actual drop source");
   progression=new CorrectedProgressionMailbox(true,c.progression().mailbox(),b.actualWorld(),game,scope,b.request().boot(),c.progression().ingress(),c.progression().control(),c.core().originKeys().coordinator());
   if(x.classField()!=null||x.classFieldV3()!=null){
    var ps=existingPins(c);if(c.party().retirement()!=null){ps.add(c.party().retirement().keys().reviewPin());ps.add(c.party().retirement().keys().flushPin());ps.add(c.party().retirement().stagePin());if(c.party().retirement().unreturned()!=null)ps.add(c.party().retirement().unreturned().reviewPin());}if(c.profession().fishing()!=null)ps.addAll(c.profession().fishing().keys().pins().values());if(x.abra()!=null)ps.add(x.abra().pin());for(var k:c.profession().procurement().keys().values())ps.add(CorrectedWoodlandRuntimeComposition.sha(k.getEncoded()));if(!signaturePins(c.gear().signatureReview(),ps))throw new IllegalArgumentException("foreign signature source key");
    var paths=privateRoots(c);
    if(c.party().retirement()!=null){paths.addAll(retirementRoots(c.party().retirement()));}if(c.profession().fishing()!=null)paths.add(c.profession().fishing().root());
    if(x.abra()!=null)paths.add(x.abra().ledger().getParent());
    if(x.classFieldV3()!=null){fieldV3=CorrectedClassFieldV3Factory.prepareOffThread(true,game,scope,b.request().boot(),b.request().scope().runtime(),b.actualWorld(),paths,ps,x.classFieldV3());if(fieldV3==null)throw new IllegalArgumentException("missing six independent class field sources");}
    if(x.support()!=null){
     for(var site:x.classFieldV3().sites().values()){paths.add(site.mailbox());ps.addAll(site.pins().values());}
     for(var cd:x.support().cooldowns().values()){ps.add(cd.pin());paths.add(cd.path().getParent());}
     supportField=CorrectedSupportFieldFactory.prepareOffThread(true,game,scope,b.request().boot(),b.request().scope().runtime(),b.actualWorld(),paths,ps,x.support().fields());if(supportField==null)throw new IllegalArgumentException("missing four independently reviewed support sites");
    }

    if(x.classFieldV3()==null) {field=x.fieldRetaliation()==null?CorrectedClassFieldFactory.prepareOffThread(true,game,scope,b.request().boot(),b.request().scope().runtime(),b.actualWorld(),paths,ps,x.classField()):CorrectedClassFieldFactory.prepareDefensiveOffThread(true,game,scope,b.request().boot(),b.request().scope().runtime(),b.actualWorld(),paths,ps,x.classField(),x.fieldRetaliation());if(field==null)throw new IllegalArgumentException("missing independent class field source");}
   }
   return new CorrectedIntegratedUnitFactory.Initial(core,combat,drop,progression,c.gear(),c.rewards(),fieldV3==null?field:fieldV3,supportField,supportAdapter,abra,retirement,retirementStage,terminalRetirement);
  }catch(Exception|LinkageError refused){core.close();if(drop!=null)drop.close();if(progression!=null)progression.close();if(field!=null)field.close();if(fieldV3!=null)fieldV3.close();if(supportField!=null)supportField.close();if(supportAdapter!=null)supportAdapter.close();if(abra!=null)abra.close();if(retirement!=null)retirement.close();if(terminalRetirement!=null)terminalRetirement.close();return null;}
 }
 @Override public CorrectedIntegratedUnitFactory.Fenced fenced(CorrectedPrivateBootHosts.Preparation b,CorrectedNativeOwnerFence fence,CorrectedIntegratedUnitFactory.Initial initial)throws Exception{
  if(!exact(b)||fence==null||initial==null||!fence.scope().equals(b.request().scope()))return null;var cap=c.capture();var pop=c.population();var eco=c.profession();
  var capture=CorrectedCaptureFactory.prepareOffThread(true,cap.paths(),b.nativeThread(),scope,b.request().boot(),fence,cap.policy(),cap.catalog(),cap.keys());if(capture==null)return null;
  CorrectedOrdinaryFactory.Prepared population=null;CorrectedProfessionEconomyFactory.Prepared profession=null;CorrectedCaptureStockRegistrySpool registry=null;CorrectedCaptureNurserySource.Prepared nursery=null;CorrectedCaptureProcurementRuntime.Prepared procurement=null;CorrectedFishingFactory.Prepared fishing=null;
  try{
   if(!capture.prepareStage(cap.stage())){capture.close();return null;}
   population=CorrectedOrdinaryFactory.prepareOffThread(true,pop.paths(),b.nativeThread(),scope,b.request().boot(),fence,b.request().scope().runtime(),pop.policy(),pop.catalog(),pop.slots(),pop.keys());if(population==null){capture.close();return null;}
   profession=CorrectedProfessionEconomyFactory.prepareOffThread(true,eco.paths(),b.nativeThread(),fence,b.request().boot(),eco.keys());
   var bootstrap=CorrectedProfessionEconomyFactory.bootstrap(profession,eco.descriptors());if(bootstrap==null){capture.close();population.close();if(profession!=null)profession.close();return null;}
   var registryPath=cap.registry();if(registryPath==null||!registryPath.isAbsolute()||registryPath.startsWith(b.actualWorld())||b.actualWorld().startsWith(registryPath)||registryPath.startsWith(cap.stage())||cap.stage().startsWith(registryPath)){bootstrap.close();capture.close();population.close();return null;}
   registry=CorrectedCaptureStockRegistrySpool.prepareOffThread(true,registryPath,b.nativeThread(),scope,b.request().boot(),b.request().scope().runtime(),eco.keys().values().get("stock-registry"),eco.keys().pins().get("stock-registry"));
   if(registry==null){bootstrap.close();capture.close();population.close();return null;}
   var pc=eco.procurement();var paths=List.of(pc.nurseryControl(),pc.nurseryEvents(),pc.procurementControl(),pc.procurementEvents(),eco.paths().spool(),cap.stage(),cap.registry(),b.actualWorld(),cap.paths().control(),cap.paths().events(),cap.paths().snapshots(),cap.paths().profiles(),cap.paths().stockProofs(),cap.paths().clock(),cap.paths().returnExpiry(),pop.paths().frame(),pop.paths().lifecycle(),pop.paths().terminal(),pop.paths().profiles(),pop.paths().stage(),pop.paths().flush(),pop.paths().clock(),c.core().originReceipts(),c.core().originControl(),c.core().talentRoot(),c.party().events(),c.drop().control(),c.drop().proof(),c.progression().mailbox(),c.gear().profiles(),c.gear().controls(),c.gear().requests(),c.gear().responses(),c.faction().effectRoot(),c.faction().issuerRoot());
   for(int i=0;i<4;i++){var x=paths.get(i);if(x==null||!x.isAbsolute()||!x.equals(x.toRealPath()))throw new IllegalArgumentException("non-private source root");for(int j=i+1;j<paths.size();j++)if(x.startsWith(paths.get(j))||paths.get(j).startsWith(x))throw new IllegalArgumentException("overlapping source root");}
   var nk=pc.keys();var np=pc.pins();
   nursery=CorrectedCaptureNurserySource.prepareOffThread(true,pc.nurseryControl(),pc.nurseryEvents(),b.nativeThread(),scope,b.request().boot(),b.request().scope().runtime(),nk.get("nursery-frame"),nk.get("nursery-native"),np.get("nursery-frame"),np.get("nursery-native"));
   var pins=Map.of("frame",np.get("procurement-frame"),"hit",eco.keys().pins().get("stock-hit"),"bench",np.get("procurement-bench"),"save",eco.keys().pins().get("stock"));
   procurement=CorrectedCaptureProcurementRuntime.prepareOffThread(true,pc.procurementControl(),pc.procurementEvents(),b.nativeThread(),scope,b.request().boot(),nk.get("procurement-frame"),eco.keys().values().get("stock-hit"),nk.get("procurement-bench"),eco.keys().values().get("stock"),pins);
   if(nursery==null||procurement==null)throw new IllegalArgumentException("independent capture procurement sources missing");
   if(eco.fishing()!=null){var q=eco.fishing();fishing=CorrectedFishingFactory.prepareOffThread(true,q.root(),b.nativeThread(),fence,b.request().boot(),q.keys(),q.descriptor());if(fishing==null)throw new IllegalArgumentException("missing independent native Fishing source");}
   return new CorrectedIntegratedUnitFactory.Fenced(capture,population,bootstrap,registry,nursery,procurement,fishing);
  }catch(Exception|LinkageError refused){capture.close();if(population!=null)population.close();if(profession!=null)profession.close();if(registry!=null)registry.close();if(nursery!=null)nursery.close();if(procurement!=null)procurement.close();if(fishing!=null)fishing.close();return null;}
 }
 @Override public CorrectedIntegratedUnitFactory.Faction factionOffThread(CorrectedPrivateBootHosts.Preparation b,CorrectedIntegratedUnitFactory.Initial initial)throws Exception{
  if(!exact(b)||initial==null)return null;var f=c.faction();
  var effect=CorrectedFactionNativeHost.prepareOffThread(true,b.nativeThread(),f.effectRoot(),scope,b.request().boot(),b.request().scope().runtime(),f.frameKey(),f.framePin(),f.effectKey(),f.effectPin());if(effect==null)return null;
  var membership=CorrectedFactionMembershipNative.prepareOffThread(true,b.nativeThread(),f.issuerRoot(),scope,b.request().boot(),b.request().scope().runtime(),f.nativeKey(),f.nativePin(),f.replyKey(),f.replyPin());if(membership==null){effect.close();return null;}
  return new CorrectedIntegratedUnitFactory.Faction(effect,membership,f.effectPin());
 }
 @Override public CorrectedCombatRuntimeAssembly.Parties parties(){return c.combat().parties();}
 @Override public CorrectedCombatRuntimeAssembly.FieldWrites fieldWrites(){return c.combat().fieldWrites();}
 @Override public CorrectedCombatRuntimeAssembly.Defense defense(){return c.combat().defense();}
}
