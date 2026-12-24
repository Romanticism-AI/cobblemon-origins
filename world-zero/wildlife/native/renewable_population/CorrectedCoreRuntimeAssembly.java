package origins.nativeproof;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.equipment.CorrectedPresentationNativeAdmission;
import origins.equipment.CorrectedPresentationCompositionUnit;
import origins.huntxp.*;
import origins.partybond.root.CorrectedCombatRuntimeAssembly;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerCoordinatorCache;

/** Concrete dependency-aware core boot. Origin → party room → character
 * → unified profile → native presentation, without pretending that private
 * worker frames exist before the actual native stage/clock is observed. */
public final class CorrectedCoreRuntimeAssembly implements AutoCloseable{
 public record Descriptors(CorrectedOriginFactory.Descriptors origin,CorrectedCharacterProfileFactory.Descriptors character){}
 public static Descriptors registerBeforeWorld(boolean explicit,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness c){
  if(!explicit||p==null||c==null||!c.matches(p)||!c.matchesActualClassOrigin(CorrectedCoreRuntimeAssembly.class))return null;
  var earned=CorrectedCharacterProfileFactory.registerDormant(true);var origin=CorrectedOriginFactory.registerDormant(true,p,c);return earned==null||origin==null?null:new Descriptors(origin,earned);
 }
 public record Config(Path originReceipts,Path originControl,Path talentRoot,byte[] talentTree,SecretKey hudKey,CorrectedOriginFactory.Keys originKeys,CorrectedCharacterProfileFactory.Keys characterKeys){
  public Config{talentTree=talentTree.clone();Objects.requireNonNull(originReceipts);Objects.requireNonNull(originControl);Objects.requireNonNull(talentRoot);Objects.requireNonNull(originKeys);Objects.requireNonNull(characterKeys);Objects.requireNonNull(hudKey);}
  @Override public byte[] talentTree(){return talentTree.clone();}
 }
 public static final class Prepared implements AutoCloseable{
  private final CorrectedPrivateBootHosts.Preparation boot;private final Descriptors types;private final Config config;private final CorrectedPartyDungeonFactory.Prepared party;private final CorrectedCharacterProfileFactory.Mailbox talents;
  private Prepared(CorrectedPrivateBootHosts.Preparation b,Descriptors t,Config c,CorrectedPartyDungeonFactory.Prepared p,CorrectedCharacterProfileFactory.Mailbox m){boot=b;types=t;config=c;party=p;talents=m;}
  public void close(){talents.close();}
 }
 public static Prepared prepareOffThread(boolean explicit,CorrectedPrivateBootHosts.Preparation b,Descriptors d,Config c,CorrectedPartyDungeonFactory.Prepared party)throws Exception{
  if(!explicit||b==null||d==null||d.origin()==null||d.character()==null||c==null||party==null||Thread.currentThread()==b.nativeThread()||!b.request().scope().valid()||!Arrays.equals(c.originKeys().coordinator().getEncoded(),c.characterKeys().coordinator().getEncoded()))return null;
  var dirs=List.of(c.originReceipts(),c.talentRoot());for(var x:dirs){if(!x.isAbsolute()||!x.equals(x.toRealPath())||x.startsWith(b.actualWorld())||b.actualWorld().startsWith(x)||!java.nio.file.Files.getPosixFilePermissions(x).equals(java.nio.file.attribute.PosixFilePermissions.fromString("rwx------")))return null;}
  if(!c.originControl().isAbsolute()||c.originControl().startsWith(b.actualWorld())||c.originControl().startsWith(c.talentRoot())||c.originControl().startsWith(c.originReceipts())||c.originReceipts().startsWith(c.talentRoot())||c.talentRoot().startsWith(c.originReceipts()))return null;
  var m=CorrectedCharacterProfileFactory.openMailbox(true,c.talentRoot(),b.actualWorld(),b.request().scope(),b.request().boot(),b.nativeThread(),c.characterKeys());
  return m==null?null:new Prepared(b,d,c,party,m);
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final Prepared p;
 private final CorrectedOriginFactory.Assembly origin;private final CorrectedPartyDungeonFactory.Assembly party;private final CorrectedWorldRoomSource room;
 private final ScheduledThreadPoolExecutor worker=new ScheduledThreadPoolExecutor(1,r->{var t=new Thread(r,"origins-core-origin-worker-custody");t.setDaemon(true);return t;});
 private volatile boolean closed,failed;private CorrectedCharacterTalentUnit character;private CorrectedUnifiedProfileSource unified;private CorrectedPresentationCompositionUnit presentation;
 private CorrectedCoreRuntimeAssembly(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,Prepared p,CorrectedOriginFactory.Assembly o,CorrectedPartyDungeonFactory.Assembly d,CorrectedWorldRoomSource r){server=s;world=w;fence=f;this.permit=permit;this.files=files;this.code=code;this.p=p;origin=o;party=d;room=r;}
 public static CorrectedCoreRuntimeAssembly beginNative(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOwnerCoordinatorCache owner,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,Prepared p){
  if(!explicit||s==null||w==null||f==null||owner==null||permit==null||files==null||code==null||p==null||Thread.currentThread()!=p.boot.nativeThread()||!s.method_18854()||s.method_3788()!=0||!f.accepts(s,p.boot.request().scope())||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedCoreRuntimeAssembly.class))return null;
  CorrectedOriginFactory.Assembly a=null;CorrectedPartyDungeonFactory.Assembly b=null;try{
   a=CorrectedOriginFactory.candidate(true,s,w,f,owner,permit,files,code,p.types.origin(),p.types.character().earned(),p.config.originKeys());if(a==null)return null;
   b=CorrectedPartyDungeonFactory.candidate(true,s,w,f,permit,files,code,a.admission(),p.party);if(b==null){a.unit().retire();return null;}
   var r=CorrectedWorldRoomSource.candidate(true,s,w,f,permit,files,code,b.dungeonRooms());if(r==null||!a.guardianRoom(new CorrectedOriginPrivateAdmission.GuardianRoomSource(){public boolean exactReviewed(MinecraftServer x,class_3218 y,CorrectedNativeOwnerFence.Scope z){return r.exactReviewed(x,y,z);}public Object originalRoom(class_3218 y,class_3222 actor,int tick){return r.originalRoom(y,actor,tick);}})){b.close();a.unit().retire();return null;}
   var out=new CorrectedCoreRuntimeAssembly(s,w,f,permit,files,code,p,a,b,r);if(!a.bootstrapClock()){out.close();return null;}out.worker.scheduleWithFixedDelay(out::workerPass,0,50,TimeUnit.MILLISECONDS);return out;
  }catch(Exception|LinkageError denied){if(b!=null)b.close();if(a!=null)a.unit().retire();return null;}
 }
 private void workerPass(){if(closed)return;try{origin.workerPass(p.config.originReceipts(),p.config.originControl(),p.boot.actualWorld());}catch(Exception|LinkageError ignored){/* no signed frame; bounded native bootstrap waits */}}
 /** Called in distinct zero-client native tick phase. No filesystem wait. */
 public boolean bootstrapReady(){
  if(closed||failed||!server.method_18854()||server.method_3788()!=0||!fence.accepts(server,p.boot.request().scope()))return false;
  if(character!=null)return unified!=null&&presentation!=null;
  if(!origin.bootstrapClock()||!origin.bootstrapReady(world.method_8510())||!p.talents.ready())return false;
  try{
   var c=CorrectedCharacterProfileFactory.candidate(true,server,world,fence,code,p.talents,p.types.character(),p.types.origin().origin(),origin.admission(),room,p.config.talentTree());if(c==null||!party.bindCharacter(c)){if(c!=null)c.retire();failed=true;return false;}
   var early=CorrectedEarlyOriginCombatFacade.candidate(true,server,world,fence,code,origin.admission(),room,p.types.origin().origin(),p.types.character());var u=CorrectedUnifiedProfileSource.candidate(true,server,world,fence,code,c,early);if(u==null){c.retire();failed=true;return false;}
   var admission=CorrectedPresentationNativeAdmission.candidate(true,server,world,fence,code,u);if(admission==null||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("PRESENTATION") instanceof String adapter)){c.retire();failed=true;return false;}
   var nativePresentation=new CorrectedPresentationCompositionUnit(permit,files,code,adapter,admission,null,null,p.config.hudKey());character=c;unified=u;presentation=nativePresentation;return true;
  }catch(RuntimeException|LinkageError denied){failed=true;return false;}
 }
 public boolean bootstrapFailed(){return failed||closed;}
 public CorrectedOriginPrivateAdmission originAdmission(){return origin.admission();}
 public CorrectedOriginCompositionUnit originUnit(){return origin.unit();}
 public CorrectedPartyDungeonCompositionUnit partyUnit(){return party.unit();}
 CorrectedPartyDungeonFactory.Assembly partyAssembly(){return party;}
 public CorrectedCharacterTalentUnit character(){return character;}
 public CorrectedUnifiedProfileSource unified(){return unified;}
 public CorrectedPresentationCompositionUnit presentation(){return presentation;}
 /** Real room profile source for class skills. No general world bounding box
  * or room from a scoreboard; exploration remains unavailable for effects
  * until its own field authority provides an actual reviewed collider. */
 public CorrectedCombatRuntimeAssembly.Rooms combatRooms(){return new CorrectedCombatRuntimeAssembly.Rooms(){
  public boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope sc){return room.exactReviewed(s,w,sc);}
  public CorrectedCombatRuntimeAssembly.RoomGeometry geometry(class_3218 w,class_3222 a,int tick){
   Object identity=room.originalRoom(w,a,tick);if(identity==null||identity==world)return null;
   var field=CorrectedFieldCombatHost.profileGeometry(server,a,tick);if(field!=null&&field.collider()==identity)return new CorrectedCombatRuntimeAssembly.RoomGeometry(identity,field.collider(),field.minX(),field.minY(),field.minZ(),field.maxX(),field.maxY(),field.maxZ());
   var d=party.unit().originalRoom(w,a,tick);return d!=null&&d.identity()==identity?new CorrectedCombatRuntimeAssembly.RoomGeometry(identity,d.collider(),d.minX(),d.minY(),d.minZ(),d.maxX(),d.maxY(),d.maxZ()):null;
  }
 };}
 @Override public void close(){if(closed)return;closed=true;worker.shutdownNow();p.close();if(server.method_18854()){origin.unit().retire();party.close();if(character!=null)character.retire();if(presentation!=null)presentation.retire();}}
}
