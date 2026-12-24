package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Actual selected 9-party / 6-solo candidate. No callback registration until the active composition token. */
public final class CorrectedPartyDungeonCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit, CorrectedWorldRoomSource.DungeonRooms {
 static final Set<String> NINE=Set.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass","whiteout","thunderhead","ashencrown");
 static final Set<String> SIX=Set.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass");
 public record Survey(byte[] raw,String tag,List<class_3222> actors){public Survey{raw=raw.clone();actors=List.copyOf(actors);}@Override public byte[] raw(){return raw.clone();}}
 /** Source accepts only independently signed same-scope journal and actual authenticated survey. Native callbacks may enqueue or read immutable ACK; never do receipt disk I/O. */
 public record DueWire(byte[] raw,String tag){public DueWire{raw=raw.clone();}@Override public byte[] raw(){return raw.clone();}}
 public interface Admission extends GuardianSelectedSpawnHost.Host,GuardianSelectedBattleSession.Host,GuardianSelectedCompletion.Host,CorrectedGuardianSurveyHost.Host {
  @Override boolean publish(byte[] raw,String mac);
  default boolean bindingReady(){return true;}
  boolean reviewReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope scope,String adapter);
  boolean deploymentCurrent(CorrectedOriginScope scope,class_3218 w,long tick);
  Survey nextSurvey(CorrectedOriginScope scope,class_3218 world,long tick);
  boolean insertionDue(GuardianSelectedSpawnHost.Prepared p,long tick);
  /** Off-thread worker must already have durably scheduled the exact future tick. */
  default boolean battleDue(GuardianSelectedSpawnHost.Bound b,long tick){return false;}
  default DueWire insertionWire(GuardianSelectedSpawnHost.Prepared p,long tick){return null;}
  default DueWire battleWire(GuardianSelectedSpawnHost.Bound b,long tick){return null;}
  void retired(String run);
  default void heldFailure(GuardianSelectedSpawnHost.Bound b,String reason){}
  default void completed(String run){}
  default void closeAdmission(){}
  default void unreturned(GuardianSelectedBattleSession.Terminal terminal,long now){}
  void joined(MinecraftServer s,class_3222 p);
  void left(MinecraftServer s,class_3222 p);
 }
 /** Stable opaque room identity, emitted exclusively from an active retained
  * native selected battle. Bounds are signed local arena-anchor envelope,
  * not the full return trail or a generic whole dungeon region. Only actual
  * signed air cells can contain original player bodies at readback. */
 public static final class RoomGeometry{
  private final Object identity=new Object();private final double minX,minY,minZ,maxX,maxY,maxZ;
  private final Map<GuardianMultiArena.Cell,String> cells;private final String geometrySha;
  private RoomGeometry(double x,double y,double z,double X,double Y,double Z,Map<GuardianMultiArena.Cell,String> cells,String sha){minX=x;minY=y;minZ=z;maxX=X;maxY=Y;maxZ=Z;this.cells=Map.copyOf(cells);geometrySha=sha;}
  public Object identity(){return identity;}public Object collider(){return this;}public boolean stockBattleOnly(){return true;}
  public double minX(){return minX;}public double minY(){return minY;}public double minZ(){return minZ;}public double maxX(){return maxX;}public double maxY(){return maxY;}public double maxZ(){return maxZ;}public String geometrySha(){return geometrySha;}
  public boolean contains(double x,double y,double z){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&x>=minX&&x<maxX&&y>=minY&&y<maxY&&z>=minZ&&z<maxZ;}
  boolean actorInside(class_3222 actor){try{
   if(actor==null||!contains(actor.method_23317(),actor.method_23318(),actor.method_23321()))return false;
   var b=actor.method_5829();if(b.field_1323<minX||b.field_1322<minY-.01||b.field_1321<minZ||b.field_1320>maxX||b.field_1325>maxY||b.field_1324>maxZ)return false;
   for(int x=(int)Math.floor(b.field_1323);x<=(int)Math.floor(Math.nextDown(b.field_1320));x++)for(int y=(int)Math.floor(b.field_1322);y<=(int)Math.floor(Math.nextDown(b.field_1325));y++)for(int z=(int)Math.floor(b.field_1321);z<=(int)Math.floor(Math.nextDown(b.field_1324));z++)if(!"minecraft:air".equals(cells.get(new GuardianMultiArena.Cell(x,y,z))))return false;
   return true;
  }catch(RuntimeException|LinkageError denied){return false;}}
  static RoomGeometry create(GuardianSelectedNativeScope.Selected s){try{
   if(s==null||!FiftyRegionalAdmission.digest(s.geometryManifest())||s.roomAnchors().size()!=(s.mode()==GuardianSelectedNativeScope.Mode.solo?3:5)||s.profiles().isEmpty())return null;
   var a=s.roomAnchors();int y=s.profiles().getFirst().seat().y();if(a.stream().anyMatch(p->p.y()!=y))return null;
   int x=a.stream().mapToInt(GuardianMultiArena.Cell::x).min().orElseThrow(),X=a.stream().mapToInt(GuardianMultiArena.Cell::x).max().orElseThrow()+1,z=a.stream().mapToInt(GuardianMultiArena.Cell::z).min().orElseThrow(),Z=a.stream().mapToInt(GuardianMultiArena.Cell::z).max().orElseThrow()+1;
   if(X-x<2||Z-z<1||X-x>32||Z-z>32)return null;
   var local=new HashMap<GuardianMultiArena.Cell,String>();for(var entry:s.witnesses().entrySet()){var p=entry.getKey();if(p.x()>=x&&p.x()<X&&p.y()>=y&&p.y()<y+3&&p.z()>=z&&p.z()<Z)local.put(p,entry.getValue());}
   for(var p:a)if(!"minecraft:air".equals(local.get(p))||!"minecraft:air".equals(local.get(new GuardianMultiArena.Cell(p.x(),p.y()+1,p.z()))))return null;
   return new RoomGeometry(x,y,z,X,y+3,Z,local,s.geometryManifest());
  }catch(RuntimeException|LinkageError denied){return null;}}
 }
 /** Exact current active selected dungeon geometry for character/combat room
  * adapters. Opaque identity is never derived from scoreboard, site labels,
  * nearest coordinates, or a stale prepared/returned guardian. */
 private RoomGeometry nativeRoom(class_3218 w,class_3222 actor,int tick){return w==world&&actor!=null&&active()&&server.method_3780()==tick&&bridge!=null&&bridge.attached()?bridge.originalRoom(actor,tick):null;}
 public RoomGeometry originalRoom(class_3218 w,class_3222 actor,int tick){try{
  if(w!=world||actor==null||server==null||!server.method_18854()||!activated(token)||!exactReviewed(server,w,owner)||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,w,actor)||actor.method_45163()==null)return null;
  var g=nativeRoom(w,actor,tick);if(g==null)return null;var durable=lifecyclePort.roomSeat(permit.boot(),actor.method_5667(),actor.method_45163().comp_1085(),w.method_8510());return durable.started()&&Objects.equals(durable.run(),bridge.originalRoomRun(g))?g:null;
 }catch(RuntimeException|LinkageError denied){return null;}}
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final Admission source;private final String adapter;private final CorrectedGuardianLifecyclePort lifecyclePort;
 private final byte[] permitKey,terminalKey,completionKey,pairSelection,soloSelection,returnGeometry,eggGeometry,surveyKey,anchorBytes,spawnKey,dueKey;private final String permitPin,terminalPin,completionPin,surveyPin,spawnPin,duePin;private final Stage33SurveyProgressWitness.PhysicalReview physical;
 private final Map<String,byte[]> pairGeometry,soloGeometry,lowerProfiles;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope owner;private CorrectedOriginScope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedWoodlandRuntimeComposition.Token token;
 private CorrectedPartyDungeonFactory.Assembly retirementAssembly;private CorrectedGuardianRetirementFactory.Prepared retirementPrepared;private CorrectedGuardianRetirementFactory.Active retirementActive;private CorrectedGuardianRetirementStageSpool retirementStage;private CorrectedGuardianTerminalRetirementFactory.Prepared terminalRetirementPrepared;private CorrectedGuardianTerminalRetirementFactory.Active terminalRetirementActive;
 private CorrectedGuardianFutureDue due;private CorrectedGuardianSurveyHost survey;private GuardianSelectedSpawnHost spawn;private GuardianSelectedRuntimeBridge bridge;private volatile boolean retired;private boolean attempted;private long last=Long.MIN_VALUE;
 public CorrectedPartyDungeonCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c,Admission source,String adapter,byte[] permitKey,String permitPin,byte[] terminalKey,String terminalPin,byte[] completionKey,String completionPin,byte[] pairSelection,byte[] soloSelection,Map<String,byte[]> pairGeometry,Map<String,byte[]> soloGeometry,Map<String,byte[]> lowerProfiles,byte[] returnGeometry,byte[] eggGeometry,byte[] surveyKey,String surveyPin,byte[] anchorBytes,Stage33SurveyProgressWitness.PhysicalReview physical,byte[] spawnKey,String spawnPin,byte[] dueKey,String duePin,CorrectedGuardianLifecyclePort lifecyclePort){
  permit=Objects.requireNonNull(p);files=Objects.requireNonNull(f);code=Objects.requireNonNull(c);this.source=Objects.requireNonNull(source);this.adapter=adapter;this.permitKey=permitKey.clone();this.permitPin=permitPin;this.terminalKey=terminalKey.clone();this.terminalPin=terminalPin;this.completionKey=completionKey.clone();this.completionPin=completionPin;this.pairSelection=pairSelection.clone();this.soloSelection=soloSelection.clone();this.pairGeometry=copy(pairGeometry);this.soloGeometry=copy(soloGeometry);this.lowerProfiles=copy(lowerProfiles);this.returnGeometry=returnGeometry.clone();this.eggGeometry=eggGeometry.clone();this.surveyKey=surveyKey.clone();this.surveyPin=surveyPin;this.anchorBytes=anchorBytes.clone();this.physical=physical;this.spawnKey=spawnKey.clone();this.spawnPin=spawnPin;this.dueKey=dueKey.clone();this.duePin=duePin;this.lifecyclePort=lifecyclePort;
 }
 boolean configureRetirement(CorrectedPartyDungeonFactory.Assembly a,CorrectedGuardianRetirementFactory.Prepared p,CorrectedGuardianRetirementStageSpool stage){
  if(retired||prepared!=null||retirementPrepared!=null||a==null||a.unit()!=this||p==null||stage==null||Thread.currentThread()!=p.game||!p.exact(Thread.currentThread(),a.failureScope(),a.failureBoot(),a.failureRuntime(),p.keys.reviewPin(),p.keys.flushPin())||!code.matchesActualClassOrigin(CorrectedGuardianRetirementFactory.class)||!code.matchesActualClassOrigin(GuardianFailedRetirementAuthority.class)||!code.matchesActualClassOrigin(GuardianSelectedIdleAbsence.class)||!code.matchesActualClassOrigin(CorrectedGuardianRetirementStageSpool.class)||!p.stagePathCompatible(stage.directory())||!stage.matches(Thread.currentThread(),a.failureScope(),a.failureBoot(),permit.root(),stage.keyPin()))return false;
  var occupied=Set.of(permitPin,terminalPin,completionPin,surveyPin,spawnPin,duePin);
  if(occupied.contains(p.keys.reviewPin())||occupied.contains(p.keys.flushPin())||occupied.contains(stage.keyPin())||stage.keyPin().equals(p.keys.reviewPin())||stage.keyPin().equals(p.keys.flushPin()))return false;retirementAssembly=a;retirementPrepared=p;retirementStage=stage;return true;
 }
 boolean configureTerminalRetirement(CorrectedPartyDungeonFactory.Assembly a,CorrectedGuardianTerminalRetirementFactory.Prepared p){
  if(retired||prepared!=null||terminalRetirementPrepared!=null||retirementAssembly!=a||retirementPrepared==null||retirementStage==null||p==null||Thread.currentThread()!=p.game||!p.exact(Thread.currentThread(),a.failureScope(),a.failureBoot(),a.failureRuntime(),p.keys.reviewPin(),p.keys.flushPin())||!code.matchesActualClassOrigin(CorrectedGuardianTerminalRetirementFactory.class)||!code.matchesActualClassOrigin(GuardianUnreturnedRetirementAuthority.class)||!code.matchesActualClassOrigin(GuardianUnreturnedReviewWire.class))return false;
  var occupied=Set.of(permitPin,terminalPin,completionPin,surveyPin,spawnPin,duePin,retirementPrepared.keys.reviewPin(),retirementPrepared.keys.flushPin(),retirementStage.keyPin());
  if(occupied.contains(p.keys.reviewPin())||!retirementPrepared.keys.flushPin().equals(p.keys.flushPin())||!Arrays.equals(retirementPrepared.keys.flush(),p.keys.flush())||!p.privatePathCompatible(retirementStage.directory())||!p.privatePathCompatible(retirementPrepared.reviewPath())||!p.privatePathCompatible(retirementPrepared.flushPath()))return false;
  terminalRetirementPrepared=p;return true;
 }
 private static Map<String,byte[]> copy(Map<String,byte[]> in){var out=new HashMap<String,byte[]>();in.forEach((k,v)->out.put(k,v.clone()));return Map.copyOf(out);}
 private static boolean key(byte[] k,String pin){return k.length==32&&!Arrays.equals(k,new byte[32])&&Stage33SoloGuardianEventExporter.sha(k).equals(pin);}
 private boolean review(){try{
  if(!key(permitKey,permitPin)||!key(terminalKey,terminalPin)||!key(completionKey,completionPin)||!key(surveyKey,surveyPin)||!key(spawnKey,spawnPin)||!key(dueKey,duePin)||new HashSet<>(List.of(permitPin,terminalPin,completionPin,surveyPin,spawnPin,duePin)).size()!=6||physical==null||Stage33SurveyProgressWitness.catalog(anchorBytes).size()!=9||!pairGeometry.keySet().equals(NINE)||!soloGeometry.keySet().equals(SIX)||!lowerProfiles.keySet().equals(Set.of("moraine","reedglass","cinderline"))||!GuardianStage33LaterSelectionReview.exact(pairSelection)||!GuardianStage33SoloSelectionReview.exact(soloSelection)||!Stage33ReturnEventExporter.geometryMatches(returnGeometry,Stage33ReturnPathWitness.GEOMETRY_PROOF)||!Stage33EggEventExporter.geometryMatches(eggGeometry)||!GuardianReedglassCurrentPairReview.exactProfile(lowerProfiles.get("reedglass"))||!GuardianStage33LowerRealmPairReview.exactProfile(GuardianStage33LowerRealmPairReview.MORAINE,lowerProfiles.get("moraine"))||!GuardianStage33LowerRealmPairReview.exactProfile(GuardianStage33LowerRealmPairReview.CINDERLINE,lowerProfiles.get("cinderline")))return false;
  for(var id:NINE){var rows=id.equals("reedglass")?GuardianMultiArena.stage33ReedglassRows(pairGeometry.get(id)):GuardianMultiArena.stage33Rows(pairGeometry.get(id));if(!rows.containsKey(id))return false;}
  for(var d:GuardianStage33SoloSelectionReview.DRAFTS)if(GuardianStage33SoloSelectionReview.cells(d,soloGeometry.get(d.site())).size()!=d.witnesses())return false;
  return true;}catch(Exception|LinkageError denied){return false;}}
 private MinecraftServer reviewedServer;private class_3218 reviewedWorld;private CorrectedNativeOwnerFence.Scope reviewedOwner;
 public CorrectedWorldRoomSource.DungeonRooms dungeonRooms(){return this;}
 public boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact){try{
  if(retired||s==null||w==null||exact==null||!s.method_18854()||!code.matches(permit)||!code.matchesActualClassOrigin(getClass())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||adapter==null||!adapter.equals(pins.get("PARTY_DUNGEON"))||!Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit)||lifecyclePort==null||!GuardianMultiHpBoundary.transformed()||!GuardianSelectedNativeGuard.transformed())return false;
  var sc=CorrectedOriginScope.from(permit.scope());if(sc==null||!exact.world().equals(sc.world())||!exact.deployment().equals(sc.deployment())||!exact.stage().equals(sc.stage())||!exact.geometry().equals(sc.archive())||!exact.packset().equals(sc.packset())||!lifecyclePort.matches(Thread.currentThread(),sc,permit.candidateRuntimeSha(),surveyPin,spawnPin,terminalPin,completionPin,permitPin,duePin)||!source.deploymentCurrent(sc,w,w.method_8510()))return false;
  if(reviewedServer==null){if(s.method_3788()!=0||!review()||!source.reviewReady(s,w,exact,sc,adapter))return false;reviewedServer=s;reviewedWorld=w;reviewedOwner=exact;}
  return reviewedServer==s&&reviewedWorld==w&&reviewedOwner.equals(exact);
 }catch(RuntimeException|LinkageError denied){return false;}}
 public CorrectedWorldRoomSource.Room current(class_3218 w,class_3222 p,int tick){
  var unavailable=new CorrectedWorldRoomSource.Room(CorrectedWorldRoomSource.Kind.UNAVAILABLE,null);try{
   if(w!=world||p==null||server==null||!server.method_18854()||server.method_3780()!=tick||!activated(token)||!exactReviewed(server,w,owner)||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,w,p)||p.method_45163()==null)return unavailable;
   UUID actor=p.method_5667(),session=p.method_45163().comp_1085();var durable=lifecyclePort.roomSeat(permit.boot(),actor,session,w.method_8510());if(!durable.known())return unavailable;
   var room=nativeRoom(w,p,tick);if(room!=null&&durable.started()&&Objects.equals(durable.run(),bridge.originalRoomRun(room)))return new CorrectedWorldRoomSource.Room(CorrectedWorldRoomSource.Kind.ACTIVE_DUNGEON,room.identity());
   if(!durable.absent()||room!=null||survey.holdsActor(actor)||bridge.holdsActor(actor))return unavailable;
   return new CorrectedWorldRoomSource.Room(CorrectedWorldRoomSource.Kind.EXPLORATION,null);
  }catch(RuntimeException|LinkageError denied){return unavailable;}
 }
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||!source.bindingReady()||s==null||w==null||exact==null||f==null||!f.accepts(s,exact)||!code.matches(permit)||!code.matchesActualClassOrigin(getClass())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||adapter==null||!adapter.equals(pins.get("PARTY_DUNGEON"))||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null||!review()||lifecyclePort==null||!lifecyclePort.matches(Thread.currentThread(),CorrectedOriginScope.from(permit.scope()),permit.candidateRuntimeSha(),surveyPin,spawnPin,terminalPin,completionPin,permitPin,duePin)||!GuardianMultiHpBoundary.transformed()||!GuardianSelectedNativeGuard.transformed())return null;
  var sc=CorrectedOriginScope.from(permit.scope());if(sc==null||!exact.world().equals(sc.world())||!exact.deployment().equals(sc.deployment())||!exact.stage().equals(sc.stage())||!exact.geometry().equals(sc.archive())||!exact.packset().equals(sc.packset())||!source.reviewReady(s,w,exact,sc,adapter)||!source.deploymentCurrent(sc,w,w.method_8510()))return null;
  if(retirementPrepared!=null&&(retirementStage==null||retirementStage.observeBootstrap(s,w,f,permit,files,code)==null))return null;
  server=s;world=w;owner=exact;scope=sc;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.PARTY_DUNGEON,owner,adapter,new Object(),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;token=inactive;return true;}
 private boolean active(){return !retired&&token!=null&&token.current(server,owner);}
 private boolean current(long t){return active()&&world.method_8510()==t&&source.deploymentCurrent(scope,world,t);}
 private boolean exact(GuardianSelectedNativeScope.Permit p,long t){return p!=null&&scope.fields().equals(p.scope())&&GuardianSelectedNativeScope.site(p.site(),p.mode(),p.seats().size())&&p.issued()<=t&&t<p.expires()&&current(t);}
 private boolean originals(GuardianSelectedNativeScope.Permit p,List<class_3222> actors,long t){return exact(p,t)&&actors.size()==p.seats().size()&&actors.stream().allMatch(a->a!=null&&!Stage33OwnerFreezeHooks.frozen(a))&&source.originalSeats(p,actors,t);}
 private void activate(){
  if(attempted)return;attempted=true;if(!current(world.method_8510())||server.method_3788()!=0)throw new IllegalStateException("party dungeon exact zero-client activation required");
  try{due=new CorrectedGuardianFutureDue(true,scope,Thread.currentThread(),spawnKey,spawnPin,new javax.crypto.spec.SecretKeySpec(dueKey,"HmacSHA256"),duePin);}catch(Exception denied){throw new IllegalStateException("exact guardian future due authority refused",denied);}
  survey=CorrectedGuardianSurveyHost.candidate(true,scope,world,new CorrectedGuardianSurveyHost.Host(){
   public CorrectedGuardianSurveyHost.Run next(CorrectedOriginScope sc,class_3218 w,long n,Set<UUID> excluded){return source.next(sc,w,n,excluded);}
   public boolean current(CorrectedOriginScope sc,class_3218 w,CorrectedGuardianSurveyHost.Run run,long n,java.nio.file.Path path){return CorrectedPartyDungeonCompositionUnit.this.current(n)&&source.current(sc,w,run,n,path);}
   public Stage33SurveyProgressWitness.PhysicalReview currentPhysicalReview(CorrectedOriginScope sc){return source.currentPhysicalReview(sc);}
   public CorrectedGuardianSurveyHost.Profile profile(CorrectedOriginScope sc,class_3222 p,UUID lead,long n){return source.profile(sc,p,lead,n);}
   public String nativeAuthProof(CorrectedOriginScope sc,CorrectedGuardianSurveyHost.Run run,long n){return source.nativeAuthProof(sc,run,n);}
   public boolean publish(byte[] raw,String mac){return !retired&&lifecyclePort.publish(raw,mac);}
   public void abandoned(UUID run){source.abandoned(run);}
  },surveyKey,surveyPin,anchorBytes,physical,this::active,()->!retired&&token.active());if(survey==null)throw new IllegalStateException("exact actual survey authority not armed");
  spawn=GuardianSelectedSpawnHost.candidate(true,world,new GuardianSelectedSpawnHost.Host(){
   public boolean exactCurrent(GuardianSelectedNativeScope.Permit p,class_3218 w,long t){return w==world&&exact(p,t)&&source.exactCurrent(p,w,t);}
   public boolean originalSeats(GuardianSelectedNativeScope.Permit p,List<class_3222> actors,long t){return originals(p,actors,t);}
   public boolean durablePrepared(GuardianSelectedSpawnHost.Prepared p,long t){return exact(p.permit(),t)&&lifecyclePort.insertion(p)!=null;}
   public boolean beginInsertion(GuardianSelectedSpawnHost.Prepared p,long t){return exact(p.permit(),t)&&insertion(p,t,true);}
   public boolean durableBound(GuardianSelectedSpawnHost.Bound b,long t){return exact(b.prepared().permit(),t)&&lifecyclePort.battle(b)!=null;}
   public void prepared(GuardianSelectedSpawnHost.Prepared p){if(active()&&lifecyclePort.prepared(p))source.prepared(p);else source.uncertain(p);}
   public void bound(GuardianSelectedSpawnHost.Bound b){if(active()&&lifecyclePort.bound(b))source.bound(b);}
   public void uncertain(GuardianSelectedSpawnHost.Prepared p){source.uncertain(p);}
  },permitKey,permitPin);
  if(spawn==null)throw new IllegalStateException("actual selected guardian native spawn refused");
  bridge=GuardianSelectedRuntimeBridge.arm(true,world,spawn,new GuardianSelectedRuntimeBridge.Host(){
   public boolean deploymentCurrent(class_3218 w,long t){return w==world&&current(t);}
   public boolean insertionDue(GuardianSelectedSpawnHost.Prepared p,long t){return exact(p.permit(),t)&&insertion(p,t,false);}
   public GuardianSelectedBattleSession battle(GuardianSelectedSpawnHost.Bound b,long t){return battleSession(b,t);}
   public GuardianSelectedCompletion completion(GuardianSelectedBattleSession.Terminal t,long now){return completionSession(t,now);}
   public void heldFailure(GuardianSelectedSpawnHost.Bound b,String reason){source.heldFailure(b,reason);}
   public boolean retirementConfirmed(GuardianSelectedSpawnHost.Bound b,long n){
    if(!current(n)||b==null)return false;var p=b.prepared().permit();
    for(var seat:p.seats()){var v=lifecyclePort.roomSeat(permit.boot(),seat.actor(),seat.session(),n);if(!v.known()||(!v.absent()&&(v.run()==null||v.run().equals(p.run()))))return false;}
    return true;
   }
   public void retired(String run){source.retired(run);lifecyclePort.forget(run);}
   public void unreturned(GuardianSelectedBattleSession.Terminal terminal,long now){source.unreturned(terminal,now);}
   public void completed(String run){source.completed(run);lifecyclePort.forget(run);}
  });if(bridge==null)throw new IllegalStateException("actual guardian native bridge refused");
  if(retirementPrepared!=null){retirementActive=CorrectedGuardianRetirementFactory.bind(true,retirementPrepared,retirementAssembly,server,world);if(retirementActive==null)throw new IllegalStateException("configured exact guardian retirement transport refused");}
  if(terminalRetirementPrepared!=null){terminalRetirementActive=CorrectedGuardianTerminalRetirementFactory.bind(true,terminalRetirementPrepared,retirementAssembly,server,world);if(terminalRetirementActive==null)throw new IllegalStateException("configured terminal-only guardian retirement transport refused");}
 }
 private boolean insertion(GuardianSelectedSpawnHost.Prepared p,long t,boolean begin){var wire=lifecyclePort.insertion(p);return due!=null&&wire!=null&&due.insertion(p,wire.raw(),wire.tag(),t,begin);}
 private boolean battle(GuardianSelectedSpawnHost.Bound b,long t,boolean begin){var wire=lifecyclePort.battle(b);return due!=null&&wire!=null&&due.battle(b,wire.raw(),wire.tag(),t,begin);}
 private GuardianSelectedBattleSession battleSession(GuardianSelectedSpawnHost.Bound b,long tick){
  var p=b.prepared().permit();if(!originals(p,b.actors(),tick)||!source.current(b,tick)||!battle(b,tick,false)||!spawn.groundedForDispatch(b))return null;
  var leads=new ArrayList<GuardianSelectedBattleSession.Lead>();for(int i=0;i<b.actors().size();i++){var a=b.actors().get(i);var store=Cobblemon.INSTANCE.getStorage().getParty(a);var m=store.get(p.seats().get(i).lead());if(m==null||!source.exactLead(b,i,a,m,tick))return null;leads.add(new GuardianSelectedBattleSession.Lead(a,store,m));}
  return GuardianSelectedBattleSession.candidate(true,spawn,b,new GuardianSelectedBattleSession.Host(){
   public boolean current(GuardianSelectedSpawnHost.Bound x,long t){return x==b&&originals(p,b.actors(),t)&&source.current(x,t);}
   public boolean exactLead(GuardianSelectedSpawnHost.Bound x,int seat,class_3222 a,Pokemon m,long t){return x==b&&current(x,t)&&source.exactLead(x,seat,a,m,t);}
   public boolean beginBattle(GuardianSelectedSpawnHost.Bound x,long t){return x==b&&current(x,t)&&battle(x,t,true);}
   public boolean publishTerminal(byte[] raw,String mac){return !retired&&token.active()&&lifecyclePort.publish(raw.clone(),mac);}
   public void uncertain(GuardianSelectedSpawnHost.Bound x){source.uncertain(x);}
  },world,leads,terminalKey,terminalPin,permitPin);
 }
 private GuardianSelectedCompletion completionSession(GuardianSelectedBattleSession.Terminal terminal,long now){
  if(!current(now)||!scope.fields().equals(terminal.bound().prepared().permit().scope())||!lifecyclePort.retained(CorrectedGuardianLifecyclePort.TERMINAL,terminal.digest()))return null;
  return GuardianSelectedCompletion.candidate(true,world,terminal,new GuardianSelectedCompletion.Host(){
   public boolean exactDurableTerminal(GuardianSelectedBattleSession.Terminal t,long n){return terminal==t&&current(n)&&lifecyclePort.retained(CorrectedGuardianLifecyclePort.TERMINAL,t.digest());}
   public boolean originalCurrent(GuardianSelectedBattleSession.Terminal t,int role,class_3222 a,long n){return exactDurableTerminal(t,n)&&a!=null&&!Stage33OwnerFreezeHooks.frozen(a)&&source.originalCurrent(t,role,a,n);}
   public boolean durableEgg(GuardianSelectedBattleSession.Terminal t,String sha,long n){return terminal==t&&active()&&lifecyclePort.retained(CorrectedGuardianLifecyclePort.EGG,sha);}
   public boolean publish(byte[] raw,String mac){return !retired&&token.active()&&lifecyclePort.publish(raw.clone(),mac);}
  },completionKey,completionPin,returnGeometry,eggGeometry);
 }
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token a){return a==token&&active()&&survey!=null&&survey.ready()&&spawn!=null&&spawn.attached()&&bridge!=null&&bridge.attached();}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token a){
  if(s!=server||a!=token||!active())throw new IllegalStateException("wrong PARTY_DUNGEON composition");activate();if(!activated(a))throw new IllegalStateException("selected guardian native bridge lost readiness");lifecyclePort.pump();lifecyclePort.pumpRoom(permit.boot());survey.tick();if(retirementActive!=null)retirementActive.publishStage(retirementStage,fence,token,permit,files,code);if(retirementActive!=null&&!retirementActive.tick(s)){retirementActive.close();retirementActive=null;}if(terminalRetirementActive!=null&&(retirementActive==null||!terminalRetirementActive.tick(s))){terminalRetirementActive.close();terminalRetirementActive=null;}long n=world.method_8510();if(last!=Long.MIN_VALUE&&n-last<5)return;last=n;
  var q=lifecyclePort.next(world,n);if(q==null)return;var p=GuardianSelectedNativeScope.verify(scope.fields(),q.raw(),q.tag(),permitKey,n);if(p==null||!originals(p,q.actors(),n))return;
  byte[] g=(p.mode()==GuardianSelectedNativeScope.Mode.solo?soloGeometry:pairGeometry).get(p.site());if(g==null)return;
  if(bridge.prepare(scope.fields(),q.raw(),q.tag(),pairSelection,soloSelection,lowerProfiles.get(p.site()),g,q.actors())!=null)lifecyclePort.consumePermit(p.run());
 }
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s!=server||!activated(a))throw new IllegalStateException("party dungeon not armed before client");source.joined(s,p);}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s==server&&activated(a)){bridge.interruptOriginal(p);source.left(s,p);}}
 public void retire(){if(retired)return;retired=true;var b=bridge;var sp=spawn;Runnable stop=()->{if(terminalRetirementActive!=null)terminalRetirementActive.close();else if(terminalRetirementPrepared!=null)terminalRetirementPrepared.close();if(retirementActive!=null)retirementActive.close();else if(retirementPrepared!=null)retirementPrepared.close();if(survey!=null)survey.close();if(due!=null)due.close();if(lifecyclePort!=null)lifecyclePort.close();Arrays.fill(spawnKey,(byte)0);Arrays.fill(dueKey,(byte)0);if(b!=null)b.close();else if(sp!=null)sp.close();source.closeAdmission();Arrays.fill(permitKey,(byte)0);Arrays.fill(terminalKey,(byte)0);Arrays.fill(completionKey,(byte)0);};if(server==null||server.method_18854())stop.run();else server.execute(stop);}
}
