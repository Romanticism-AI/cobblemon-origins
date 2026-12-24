package origins.fishing;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.security.MessageDigest;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import com.google.gson.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
import origins.workshop.CorrectedFishingFileBridge;

/** Optional concrete prepared source for lower-meltwater Fishing. Independent
 * worker root and keys, actual loaded scope and descriptor. Bootstrap is
 * zero-user read-only; no handler registration until complete native writers.
 */
public final class CorrectedFishingFactory {
 static final String REQUEST="origins/corrected-fishing-live-worker/1",ACK="origins/corrected-fishing-live-worker-ack/1",LEASE="origins/corrected-fishing-live-bobber-lease/1";
 public static final class Keys{
  private final Map<String,byte[]> keys;
  public Keys(Map<String,byte[]> supplied){var wanted=Set.of("request","ack","cue","ready","actor","prepared","spawn","entity","empty","xp","terminal","physical");if(supplied==null||!supplied.keySet().equals(wanted))throw new IllegalArgumentException("exact independent fishing worker keys");var unique=new HashSet<String>();var copy=new HashMap<String,byte[]>();for(var e:supplied.entrySet()){var k=e.getValue();if(k==null||k.length!=32||Arrays.equals(k,new byte[32])||!unique.add(HexFormat.of().formatHex(k)))throw new IllegalArgumentException("distinct fishing proof keys");copy.put(e.getKey(),k.clone());}keys=Map.copyOf(copy);}
  byte[] get(String k){return keys.get(k).clone();}
  /** Public immutable digest-only review; no disclosure of actual signing material. */
  public Map<String,String> pins(){var out=new TreeMap<String,String>();keys.forEach((name,key)->out.put(name,CorrectedFishingNativeProof.sha(key)));return Map.copyOf(out);}

 }
 private static final java.util.concurrent.atomic.AtomicReference<Runtime> ACTIVE=new java.util.concurrent.atomic.AtomicReference<>();private static final AtomicBoolean HOOK=new AtomicBoolean();
 record Packet(byte[] raw,byte[] tag){Packet{raw=raw.clone();tag=tag.clone();}}
 private record Cue(Packet packet,CorrectedFishingSpotCue.Frame value){}
 private record Pending(Packet packet,String phase,UUID owner,UUID session,UUID nonce,UUID bobber){}
 private static JsonElement sorted(JsonElement e){if(e.isJsonObject()){var t=new TreeMap<String,JsonElement>(e.getAsJsonObject().asMap());var r=new JsonObject();for(var v:t.entrySet())r.add(v.getKey(),sorted(v.getValue()));return r;}if(e.isJsonArray()){var a=new JsonArray();for(var v:e.getAsJsonArray())a.add(sorted(v));return a;}return e;}
 static byte[] canonical(JsonObject o){return new GsonBuilder().disableHtmlEscaping().serializeNulls().create().toJson(sorted(o)).getBytes(StandardCharsets.US_ASCII);}
 static JsonObject decode(String domain,Packet p,byte[] key)throws Exception{if(p.raw.length<1||p.raw.length>65536||p.tag.length!=32||!MessageDigest.isEqual(p.tag,CorrectedFishingNativeProof.sign(domain,p.raw,key)))return null;var q=JsonParser.parseString(new String(p.raw,StandardCharsets.US_ASCII)).getAsJsonObject();return domain.equals(q.get("schema").getAsString())&&Arrays.equals(canonical(q),p.raw)?q:null;}
 static JsonObject envelope(Packet p){var q=new JsonObject();q.addProperty("raw",HexFormat.of().formatHex(p.raw));q.addProperty("tag",HexFormat.of().formatHex(p.tag));return q;}
 static Packet packet(JsonObject q){if(q==null||!q.keySet().equals(Set.of("raw","tag")))return null;return new Packet(HexFormat.of().parseHex(q.get("raw").getAsString()),HexFormat.of().parseHex(q.get("tag").getAsString()));}
 static Object privateDirectory(Path p)throws Exception{if(p==null||!p.isAbsolute()||!p.normalize().equals(p)||!p.toRealPath().equals(p))return null;var a=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);return a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))?a.fileKey():null;}
 public static final class Prepared implements AutoCloseable{
  private final Path root;private final Object rootKey;private final Thread game;private final CorrectedNativeOwnerFence fence;private final UUID boot;private final Keys keys;private final CorrectedFishingFileBridge.Descriptor descriptor;
  private final ExecutorService executor=new ThreadPoolExecutor(1,1,0,TimeUnit.SECONDS,new ArrayBlockingQueue<>(32),r->{var t=new Thread(r,"origins-fishing-private-worker");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
  private final AtomicBoolean checking=new AtomicBoolean();private volatile Cue cue;private volatile boolean closed;
  private Prepared(Path root,Object rootKey,Thread game,CorrectedNativeOwnerFence f,UUID boot,Keys k,CorrectedFishingFileBridge.Descriptor d){this.root=root;this.rootKey=rootKey;this.game=game;fence=f;this.boot=boot;keys=k;descriptor=d;}
  private boolean exactRoot()throws Exception{return !closed&&Thread.currentThread()!=game&&rootKey.equals(privateDirectory(root));}
  private Packet read(String name)throws Exception{if(!name.matches("(?:[0-9a-f]{64}\\.ack|fishing-cue\\.cache)")||!exactRoot())return null;Path f=root.resolve(name);if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)||!f.toRealPath().equals(f)||!Integer.valueOf(1).equals(Files.getAttribute(f,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;var a=Files.readAttributes(f,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>200000||!a.owner().equals(Files.getOwner(root)))return null;byte[] raw=Files.readAllBytes(f);var b=Files.readAttributes(f,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!Objects.equals(a.fileKey(),b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!exactRoot())return null;var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();return Arrays.equals(raw,canonical(j))?packet(j):null;}
  private boolean publish(Pending p)throws Exception{if(!exactRoot())return false;var key=CorrectedFishingNativeProof.sha(p.packet.raw);Path target=root.resolve(key+".receipt");byte[] body=canonical(envelope(p.packet));if(Files.exists(target,LinkOption.NOFOLLOW_LINKS))return Files.isRegularFile(target,LinkOption.NOFOLLOW_LINKS)&&Files.getPosixFilePermissions(target,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rw-------"))&&Arrays.equals(body,Files.readAllBytes(target));var tmp=Files.createTempFile(root,".fishing-", ".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));try{try(var c=FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=java.nio.ByteBuffer.wrap(body);while(b.hasRemaining())c.write(b);c.force(true);}Files.createLink(target,tmp);try(var d=FileChannel.open(root,StandardOpenOption.READ)){d.force(true);}return exactRoot();}finally{Files.deleteIfExists(tmp);}}
  private void refresh(){try{var p=read("fishing-cue.cache");var f=p==null?null:CorrectedFishingSpotCue.decode(fence.scope(),boot,keys.get("cue"),p.raw,p.tag);if(f!=null&&(cue==null||f.observed()>cue.value.observed()||f.observed()==cue.value.observed()&&(f.generation()>cue.value.generation()||cue.value.available()&&!f.available())))cue=new Cue(p,f);}catch(Exception|LinkageError denied){/* prior signed frame expires */}}
  public boolean bootstrapPulse(MinecraftServer s,class_3218 w){if(closed||Thread.currentThread()!=game||s==null||w==null||s.method_3788()!=0||!fence.accepts(s,fence.scope())||s.method_30002()!=w)return false;if(checking.compareAndSet(false,true))try{executor.execute(()->{try{refresh();}finally{checking.set(false);}});}catch(RejectedExecutionException e){checking.set(false);}var c=cue;long now=w.method_8510();return c!=null&&c.value.observed()<=now&&now<=c.value.expires();}
  public void close(){closed=true;executor.shutdownNow();cue=null;}
 }
 public static Prepared prepareOffThread(boolean requested,Path root,Thread game,CorrectedNativeOwnerFence fence,UUID boot,Keys keys,CorrectedFishingFileBridge.Descriptor descriptor)throws Exception{
  if(!requested||game==null||Thread.currentThread()==game||fence==null||!CorrectedFishingNativeProof.uuid(boot)||keys==null||descriptor==null||!descriptor.exact()||!CorrectedFishingNativeProof.STAGE.equals(fence.scope().stage())||!CorrectedFishingNativeProof.GEOMETRY.equals(fence.scope().geometry())||!CorrectedFishingNativeProof.PACKSET.equals(fence.scope().packset()))return null;var key=privateDirectory(root);return key==null?null:new Prepared(root,key,game,fence,boot,keys,descriptor);
 }
 public static final class Assembly implements AutoCloseable {
  private Runtime runtime;
  private final Prepared p;private final MinecraftServer server;private final class_3218 world;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedCoreRuntimeAssembly core;private final CorrectedOwnerCoordinatorCache coordinator;
  private Assembly(Prepared p,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedCoreRuntimeAssembly core,CorrectedOwnerCoordinatorCache coordinator){this.p=p;server=s;world=w;this.permit=permit;this.files=files;this.code=code;this.core=core;this.coordinator=coordinator;}
  public boolean exactReview(){return !p.closed&&server.method_18854()&&p.fence.accepts(server,p.fence.scope())&&permit.current()&&code.matches(permit)&&files.reviewStage().equals(CorrectedFishingNativeProof.STAGE)&&files.initialGeometry().equals(CorrectedFishingNativeProof.GEOMETRY)&&files.providerSet().equals(CorrectedFishingNativeProof.PACKSET)&&CorrectedMeltwaterPhysicalReview.REGION.equals(Woodland43NativeRoster.REGIONS.get("r.-3.-1.mca"));}
  /** A prepared worker is not proof of mounting a gameplay writer. */
  public boolean exactBeforeEconomyPrepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Woodland43NativeDeploymentPrerequisite.Permit permit){return runtime==null&&s==server&&w==world&&f==p.fence&&this.permit==permit&&s.method_3788()==0&&transportReady();}
  public boolean stagedFor(Woodland43NativeDeploymentPrerequisite.Permit p){return runtime==null&&p==permit&&transportReady();}
  public boolean activeFor(CorrectedWoodlandRuntimeComposition.Token t,origins.workshop.CorrectedProfessionEconomyUnit unit){return runtime!=null&&runtime.exactUnit(unit,t);}
  public boolean transportReady(){return exactReview()&&p.descriptor.exact()&&coordinator.ready();}
  public boolean activate(CorrectedWoodlandRuntimeComposition.Token token,origins.workshop.CorrectedProfessionEconomyUnit unit){
   if(runtime!=null)return runtime.exactUnit(unit,token);if(!transportReady()||token==null||!token.current(server,p.fence.scope())||unit==null)return false;
   var candidate=new Runtime(this,token,unit);candidate.file=unit.bindFishingFileSource(token,p.descriptor,candidate);if(candidate.file==null||!ACTIVE.compareAndSet(null,candidate))return false;
   try{if(HOOK.compareAndSet(false,true))net.fabricmc.fabric.api.event.player.UseItemCallback.EVENT.register((actor,world,hand)->{var r=ACTIVE.get();return r!=null&&r.live()?r.ingress.interact(actor,world,hand):class_1271.method_22430(actor.method_5998(hand));});}catch(RuntimeException|LinkageError denied){ACTIVE.compareAndSet(candidate,null);return false;}
   runtime=candidate;return true;
  }
  public void tick(){if(runtime!=null)runtime.tick();}
  @Override public void close(){if(runtime!=null){runtime.closed=true;ACTIVE.compareAndSet(runtime,null);runtime=null;}p.close();}

 }
 public static Assembly candidate(boolean requested,Prepared p,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedCoreRuntimeAssembly core,CorrectedOwnerCoordinatorCache coordinator){
  if(!requested||p==null||p.closed||s==null||w==null||permit==null||files==null||code==null||core==null||coordinator==null||Thread.currentThread()!=p.game||s.method_3788()!=0||!p.fence.accepts(s,p.fence.scope())||!p.boot.equals(permit.boot())||!permit.current()||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedFishingFactory.class)||!code.matchesActualClassOrigin(CorrectedFishingSpotCue.class)||!code.matchesActualClassOrigin(CorrectedFishingReelIngress.class)||!coordinator.exact(p.fence.scope(),p.boot,p.game)||!core.character().boundTo(s,w,p.fence)||!p.bootstrapPulse(s,w))return null;var a=new Assembly(p,s,w,permit,files,code,core,coordinator);return a.transportReady()?a:null;
 }
 /** Exact native original cast and READY transport. Retained object references
  * are game-thread only; signed bytes cross private worker thread only.
  */
 public static final class Runtime implements CorrectedFishingReelIngress.Host,CorrectedFishingSpotCue.Host,CorrectedFishingSpawnController.Host,CorrectedFishingNativeProof.SaveHost,CorrectedFishingTerminalProof.Host {
  private final Assembly a;private final CorrectedWoodlandRuntimeComposition.Token active;private final origins.workshop.CorrectedProfessionEconomyUnit economy;private final CorrectedFishingReelIngress ingress;private final CorrectedFishingSpawnController spawn;private final CorrectedFishingSpotCue cue;
  private static final class Cast {
   final class_3222 player;final class_1536 bobber;final UUID owner,session,nonce,bobberId;final int selected;final String rod;final long called;Packet lease;long expires;String cueSha;
   CorrectedFishingNativeProof.ReadyToken ready;CorrectedOwnerPermit.Plan plan;long generation,due;CorrectedFishingSpawnController.Prepared prepared;String preparedSha,entity,pokemon;CorrectedNativeOwnerFence.WriteToken write;boolean settled;String originalSha;volatile CorrectedFishingNativeProof.SpawnToken specimen;volatile CorrectedFishingNativeProof.SavedToken saved;volatile CorrectedFishingNativeProof.SaveTicket saveTicket;volatile CorrectedFishingNativeProof.EmptyToken empty;volatile boolean terminalPending;JsonObject marker;JsonArray cells;long xpDue;CorrectedFishingFileBridge.Live.Pending playerSave;volatile byte[] savedPlayer;volatile CorrectedFishingTerminalProof.Receipt terminal;
   Cast(class_3222 p,class_1536 b,int selected,String rod,long tick){player=p;bobber=b;owner=p.method_5667();session=p.method_45163().comp_1085();nonce=UUID.randomUUID();bobberId=b.method_5667();this.selected=selected;this.rod=rod;called=tick;}
  }
  private record Auth(String profile,String original){}
  private volatile Cast cast;private volatile Pending pending;private volatile Packet ack;private final AtomicBoolean io=new AtomicBoolean();private boolean closed;private CorrectedFishingFileBridge.Live file;
  private Runtime(Assembly a,CorrectedWoodlandRuntimeComposition.Token token,origins.workshop.CorrectedProfessionEconomyUnit unit){this.a=a;active=token;economy=unit;ingress=CorrectedFishingReelIngress.candidateOnly(true,a.p.fence,this);spawn=CorrectedFishingSpawnController.candidateOnly(true,a.p.fence,this,ingress);cue=CorrectedFishingSpotCue.candidate(true,a.p.fence,this,a.p.boot,a.p.keys.get("cue"));}
  private boolean live(){return !closed&&a.exactReview()&&active.current(a.server,a.p.fence.scope());}
  @Override public boolean verifiedCorrectedReview(class_3218 w,String stage,String geometry,String packset,String source,String region,String packet){return live()&&w==a.world&&CorrectedFishingNativeProof.STAGE.equals(stage)&&CorrectedFishingNativeProof.GEOMETRY.equals(geometry)&&CorrectedFishingNativeProof.PACKSET.equals(packset)&&CorrectedFishingNativeProof.PHYSICAL.equals(source)&&CorrectedMeltwaterPhysicalReview.REGION.equals(region)&&CorrectedMeltwaterPhysicalReview.WATER_PACKET.equals(packet);}
  @Override public boolean exactLegacyFishingOff(class_3218 w){return live()&&w==a.world&&CorrectedFishingFileBridge.oldOff(w);}
  private Auth auth(Map<String,Object> f,String original,class_3222 p,boolean earned,boolean articuno){if(f==null||!p.method_5667().toString().replace("-","").equals(f.get("actor"))||p.method_45163()==null||!p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))||!(f.get("observed") instanceof Number tick)||tick.longValue()!=a.world.method_8510()||!(articuno?Set.of("articuno"):Set.of("articuno","zapdos","moltres")).contains(String.valueOf(f.get("realm")).toLowerCase(Locale.ROOT))||!(f.get("nativeProfileSha") instanceof String sha)||!CorrectedFishingNativeProof.sh(sha)||!CorrectedFishingNativeProof.sh(original)||!earned&&!"PAID".equals(f.get("phase")))return null;return new Auth(sha,original);}
  private Auth profile(class_3222 p){return profile(p,true);}
  private Auth profile(class_3222 p,boolean articuno){
   if(!live()||p==null||p.method_37908()!=a.world||!economy.actorReady(p,active))return null;
   try{if(!FabricFrostpineReel.onAuthenticatedAdventure(FabricFrostpineReel.exactConnectionField(),p,a.world))return null;var o=a.core.originAdmission();var c=a.core.character();var current=cast!=null&&cast.player==p?cast:null;
    var original=current!=null&&current.plan!=null?(current.write==null?o.retainedProfile(p,current.originalSha,current.plan):o.retainedProfile(p,current.originalSha,current.write)):o.currentProfile(p);if(original!=null){var out=auth(original.proof().fields(),original.receiptSha(),p,false,articuno);if(out!=null)return out;}
    var earned=current!=null&&current.plan!=null?c.retainedEarnedProof(a.world,p,current.plan,current.write):c.currentEarnedProof(a.world,p);if(earned==null)return null;var paid=o.historicalPaidLineage(p,earned);return paid==null?null:auth(earned.fields(),CorrectedFishingNativeProof.sha(paid.payload()),p,true,articuno);
   }catch(Exception|LinkageError denied){return null;}
  }
  @Override public boolean currentAuthenticatedArticuno(class_3218 w,class_3222 p){return w==a.world&&profile(p)!=null;}
  private JsonObject scope(){var s=a.p.fence.scope();var j=new JsonObject();for(var e:Map.of("stage",s.stage(),"geometry",s.geometry(),"packset",s.packset(),"source",CorrectedFishingNativeProof.PHYSICAL,"site",CorrectedFishingNativeProof.SITE,"world",s.world().toString(),"deployment",s.deployment().toString(),"runtime",s.runtime()).entrySet())j.addProperty(e.getKey(),e.getValue());return j;}
  private boolean queue(String phase,Cast c,JsonObject data){
   if(!live()||pending!=null||c==null)return false;try{var q=new JsonObject();q.addProperty("schema",REQUEST);q.add("scope",scope());q.addProperty("boot",a.p.boot.toString());q.addProperty("phase",phase);q.addProperty("owner",c.owner.toString());q.addProperty("session",c.session.toString());q.addProperty("nonce",c.nonce.toString());q.addProperty("bobber",c.bobberId.toString());q.addProperty("observed",a.world.method_8510());q.add("payload",data);var raw=canonical(q);pending=new Pending(new Packet(raw,CorrectedFishingNativeProof.sign(REQUEST,raw,a.p.keys.get("request"))),phase,c.owner,c.session,c.nonce,c.bobberId);return true;}catch(Exception|LinkageError denied){return false;}
  }
  private void poll(){
   if(!io.compareAndSet(false,true))return;var p=pending;
   try{a.p.executor.execute(()->{try{a.p.refresh();if(p!=null&&ack==null&&a.p.publish(p)){var response=a.p.read(CorrectedFishingNativeProof.sha(p.packet.raw)+".ack");if(response!=null&&pending==p)ack=response;}}catch(Exception|LinkageError denied){}finally{io.set(false);}});}catch(RejectedExecutionException e){io.set(false);}
  }
  private boolean original(Cast c){
   if(c==null||cast!=c||!live()||c.player.method_37908()!=a.world||c.player.method_45163()==null||!c.session.equals(c.player.method_45163().comp_1085())||c.player.field_7513!=c.bobber||c.bobber.method_6947()!=c.player||c.bobber.method_37908()!=a.world||c.bobber.method_31481()||c.bobber.method_26957()!=null||!FrostpineNativeBite.actualWaterCell(c.player,c.bobber)||!c.player.method_24828()||!c.player.method_5805()||c.player.method_31548().field_7545!=c.selected||!c.rod.equals(CorrectedFishingNativeProof.rod(c.player.method_31548().method_5438(c.selected),a.world.method_30349())))return false;
   var b=c.bobber;return FrostpineReelGate.POOL.contains(new FrostpineReelGate.Cell((int)Math.floor(b.method_23317()),(int)Math.floor(b.method_23318()),(int)Math.floor(b.method_23321())))&&CorrectedFishingNativeProof.bank(c.player)!=null&&CorrectedMeltwaterPhysicalReview.inspect(a.world,this);
  }
  private void findCast(){
   if(cast!=null||pending!=null||!exactLegacyFishingOff(a.world))return;var f=a.p.cue;long now=a.world.method_8510();if(f==null||!f.value.available()||now<f.value.observed()||now>f.value.expires())return;
   for(var actor:a.world.method_18456()){
    if(a.p.fence.frozen(actor.method_5667())||actor.field_7513==null)continue;var profile=profile(actor);int selected=actor.method_31548().field_7545;if(profile==null||selected<0||selected>8)continue;
    String rod=CorrectedFishingNativeProof.rod(actor.method_31548().method_5438(selected),a.world.method_30349());if(rod==null)continue;
    var c=new Cast(actor,actor.field_7513,selected,rod,now);c.originalSha=profile.original;c.cueSha=CorrectedFishingNativeProof.sha(f.packet.raw);cast=c;
    if(!original(c)||FrostpineNativeBite.readyFromNative(actor,c.bobber)<0){cast=null;continue;}
    var d=new JsonObject();d.addProperty("rod",rod);d.addProperty("selected",selected);d.add("bank",new Gson().toJsonTree(CorrectedFishingNativeProof.bank(actor)));d.addProperty("callback",a.server.method_3780());d.addProperty("profileSha",profile.profile);d.addProperty("originSha",profile.original);d.addProperty("cueRaw",HexFormat.of().formatHex(f.packet.raw));d.addProperty("cueTag",HexFormat.of().formatHex(f.packet.tag));if(queue("LEASE",c,d))return;cast=null;
   }
  }
  @Override public CorrectedFishingNativeProof.Seat exactCurrentReady(class_3218 w,class_3222 p,class_1536 h){var c=cast;if(w!=a.world||c==null||c.player!=p||c.bobber!=h||c.lease==null||!original(c)||a.world.method_8510()>c.expires)return null;var s=a.p.fence.scope();return new CorrectedFishingNativeProof.Seat(c.owner,s.world(),s.deployment(),c.session,c.nonce,c.bobberId,CorrectedFishingNativeProof.sha(c.lease.raw),c.cueSha,s.runtime());}
  @Override public boolean exactDurableReadyLease(class_3218 w,CorrectedFishingNativeProof.Seat seat){var c=cast;return c!=null&&seat!=null&&seat.equals(exactCurrentReady(w,c.player,c.bobber));}
  @Override public boolean exactActorSeat(class_3218 w,class_3222 p,CorrectedFishingNativeProof.Seat seat){var c=cast;return w==a.world&&c!=null&&c.player==p&&seat!=null&&seat.owner().equals(c.owner)&&seat.session().equals(c.session)&&seat.nonce().equals(c.nonce)&&profile(p)!=null;}
  @Override public boolean exactUnleasedAbort(class_3218 w,class_3222 p,class_1536 h){return w==a.world&&profile(p,false)!=null&&(cast==null||cast.bobber!=h)&&(pending==null||!pending.owner.equals(p.method_5667()));}
  private boolean cancelLease(Cast c){if(c==null||c.lease==null||c.plan!=null||c.ready!=null||pending!=null||a.p.fence.frozen(c.owner))return false;var data=new JsonObject();data.addProperty("leaseSha",CorrectedFishingNativeProof.sha(c.lease.raw));return queue("ABANDON",c,data);}
  @Override public boolean enqueueUnusedLeaseCancellation(class_3218 w,class_3222 p,class_1536 h){var c=cast;return w==a.world&&c!=null&&c.player==p&&c.bobber==h&&profile(p,false)!=null&&p.field_7513==h&&h.method_6947()==p&&cancelLease(c);}
  @Override public boolean enqueueOriginalReady(CorrectedFishingNativeProof.ReadyToken r){var c=cast;try{if(c==null||c.ready!=null||r==null||!exactDurableReadyLease(r.world(),r.seat()))return false;var snap=CorrectedFishingFileBridge.snapshot(a.p.descriptor,a.p.fence,r.world(),r.player());if(snap==null)return false;var d=new JsonObject();d.add("snapshot",snap);d.add("ready",envelope(new Packet(r.canonical(),r.seal(a.p.keys.get("ready")))));d.add("actor",envelope(new Packet(r.actorSite(),r.sealActor(a.p.keys.get("actor")))));if(!queue("READY",c,d))return false;c.ready=r;return true;}catch(Exception|LinkageError denied){return false;}}
  @Override public boolean durableRetired(CorrectedFishingNativeProof.ReadyToken r){return cast!=null&&cast.ready==r&&cast.settled;}
  @Override public boolean exactIndependentPacedLease(CorrectedFishingNativeProof.ReadyToken r,CorrectedOwnerPermit.Plan p){return cast!=null&&cast.ready==r&&p.equals(cast.plan)&&exactActorSeat(r.world(),r.player(),r.seat())&&a.world.method_8510()<=cast.expires;}
  @Override public boolean enqueuePrepared(CorrectedFishingSpawnController.Prepared p){try{var c=cast;if(c==null||p==null||c.prepared!=null||c.plan==null||!p.plan().equals(c.plan))return false;var d=retained(c);d.add("proof",envelope(new Packet(p.canonical(),p.seal(a.p.keys.get("prepared")))));if(!queue("PREPARED",c,d))return false;c.prepared=p;return true;}catch(Exception|LinkageError denied){return false;}}
  @Override public boolean durablyBurnedPrepared(CorrectedFishingSpawnController.Prepared p){var c=cast;return c!=null&&c.prepared==p&&c.preparedSha!=null&&c.preparedSha.equals(CorrectedFishingNativeProof.sha(p.canonical()))&&p.entity().toString().replace("-","").equals(c.entity)&&p.pokemon().toString().replace("-","").equals(c.pokemon);}
  @Override public boolean durablyOneAttemptDue(CorrectedFishingSpawnController.Prepared p,long due){return durablyBurnedPrepared(p)&&cast.due==due&&a.world.method_8510()==due;}
  @Override public boolean exactGlobalPreparedIdentity(class_3218 w,CorrectedFishingNativeProof.Seat s,com.cobblemon.mod.common.entity.pokemon.PokemonEntity e){var c=cast;return w==a.world&&c!=null&&s.nonce().equals(c.nonce)&&c.prepared!=null&&durablyBurnedPrepared(c.prepared)&&c.prepared.entity().equals(e.method_5667())&&c.prepared.pokemon().equals(e.getPokemon().getUuid());}
  @Override public void spawned(CorrectedFishingSpawnController.Prepared p,CorrectedNativeOwnerFence.WriteToken t,CorrectedFishingNativeProof.SpawnToken s){
   var c=cast;if(c==null||c.prepared!=p||s==null||!a.p.fence.stillFrozen(t)){a.p.fence.quarantine(t);return;}c.write=t;c.specimen=s;var st=CorrectedFishingNativeProof.flushExact(s,this);if(st==null){a.p.fence.quarantine(t);return;}c.saveTicket=st;try{a.p.executor.execute(()->{try{var v=CorrectedFishingNativeProof.readback(st,this);if(v!=null&&cast==c)c.saved=v;else a.p.fence.quarantine(t);}catch(Exception|LinkageError denied){a.p.fence.quarantine(t);}});}catch(RejectedExecutionException denied){a.p.fence.quarantine(t);}
  }
  @Override public boolean exactNativeEntityStillFrozen(class_3218 w,CorrectedFishingNativeProof.SpawnToken s){var c=cast;return w==a.world&&c!=null&&c.specimen==s&&c.write!=null&&a.p.fence.stillFrozen(c.write)&&exactGlobalPreparedIdentity(w,s.ready().seat(),s.entity());}
  @Override public boolean stillFrozen(CorrectedFishingNativeProof.SaveTicket t){var c=cast;return c!=null&&c.saveTicket==t&&c.write!=null&&a.p.fence.stillFrozen(c.write);}
  @Override public Path exactEntityDirectory(class_3218 w){return w==a.world&&a.server.method_18854()?a.permit.root().resolve("entities"):null;}
  @Override public boolean exactPaidOccupiedGeneration(class_3218 w,CorrectedFishingNativeProof.SpawnToken s,CorrectedFishingNativeProof.SavedToken saved,long g){var c=cast;return w==a.world&&c!=null&&c.specimen==s&&c.saved==saved&&c.generation==g&&c.settled&&!a.p.fence.frozen(c.owner);}
  @Override public boolean exactActualNativeTerminal(class_3218 w,com.cobblemon.mod.common.entity.pokemon.PokemonEntity e,long g,String reason){var c=cast;return w==a.world&&c!=null&&c.specimen!=null&&c.specimen.entity()==e&&c.generation==g&&c.settled&&Set.of("KILLED","DISCARDED").contains(reason);}
  @Override public boolean stillFrozen(CorrectedFishingTerminalProof.Ticket t){var c=cast;return c!=null&&c.terminalPending&&c.settled&&!a.p.fence.frozen(c.owner);}
  public boolean exactUnit(origins.workshop.CorrectedProfessionEconomyUnit u,CorrectedWoodlandRuntimeComposition.Token t){return u==economy&&t==active&&live();}
  public String exactNativePaidRuntime(class_3218 w,class_3222 p){return w==a.world&&cast!=null&&cast.player==p&&live()&&profile(p)!=null&&cast.write!=null&&a.p.fence.stillFrozen(cast.write)?a.p.fence.scope().runtime():null;}
  public CorrectedNativeOwnerFence.WriteToken originalNativeWrite(class_3218 w,class_3222 p){return exactNativePaidRuntime(w,p)!=null?cast.write:null;}
  public boolean exactNativePaidMarker(class_3218 w,class_3222 p,JsonObject mark){var c=cast;if(c==null||c.marker==null||mark==null||!c.marker.equals(mark)||originalNativeWrite(w,p)==null)return false;try{return c.ready.proofSha().equals(mark.get("readySha").getAsString())&&(c.saved!=null&&c.specimen.proofSha().equals(mark.get("spawnSha").getAsString())&&c.saved.proofSha().equals(mark.get("entityProofSha").getAsString())||c.empty!=null&&CorrectedFishingNativeProof.sha(c.empty.canonical()).equals(mark.get("emptySha").getAsString()));}catch(RuntimeException denied){return false;}}

  @Override public void knownEmptyCandidate(CorrectedFishingSpawnController.Prepared p,CorrectedNativeOwnerFence.WriteToken t,CorrectedFishingNativeProof.EmptyObservation e){
   var c=cast;if(c==null||c.prepared!=p||e==null||!a.p.fence.stillFrozen(t)||a.world.method_14190(p.entity())!=null){a.p.fence.quarantine(t);return;}c.write=t;
   try{a.world.method_14176(null,true,false);if(!a.p.fence.stillFrozen(t)||a.world.method_14190(p.entity())!=null){a.p.fence.quarantine(t);return;}
    a.p.executor.execute(()->{try{var path=a.permit.root().resolve("entities/r.-3.-1.mca");if(!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||!path.toRealPath().equals(path)||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))throw new IllegalStateException();var before=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.size()<8192||before.size()>64L*1024*1024)throw new IllegalStateException();byte[] bytes;try(var ch=FileChannel.open(path,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);bytes=Files.readAllBytes(path);}try(var dir=FileChannel.open(path.getParent(),StandardOpenOption.READ)){dir.force(true);}var after=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!Objects.equals(before.fileKey(),after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(path))||!CorrectedFishingTerminalProof.readImmutableAbsent(bytes,path.getFileName(),p.entity(),p.pokemon())||!a.p.fence.stillFrozen(t)||cast!=c)throw new IllegalStateException();String terminal=CorrectedFishingNativeProof.sha(bytes);c.empty=CorrectedFishingNativeProof.settleEmpty(e,o->o==e?terminal:null);if(c.empty==null)throw new IllegalStateException();}catch(Exception|LinkageError denied){a.p.fence.quarantine(t);}});
   }catch(RuntimeException|LinkageError denied){a.p.fence.quarantine(t);}
  }
  @Override public void quarantine(CorrectedFishingSpawnController.Prepared p,CorrectedNativeOwnerFence.WriteToken t){a.p.fence.quarantine(t);}
  @Override public boolean durableRetired(CorrectedFishingSpawnController.Prepared p){return cast!=null&&cast.prepared==p&&cast.settled;}
  private JsonObject retained(Cast c){var d=new JsonObject();var q=new JsonObject();var p=c.plan;q.addProperty("schema","origins/corrected-owner-fence/1");q.addProperty("stage",p.stage());q.addProperty("geometry",p.geometry());q.addProperty("packset",p.packset());q.addProperty("world",p.world().toString());q.addProperty("deployment",p.deployment().toString());q.addProperty("owner",p.owner().toString());q.addProperty("session",p.session().toString());q.addProperty("nonce",p.nonce().toString());q.addProperty("lane",p.lane());q.addProperty("revision",p.revision());q.addProperty("observed",p.observed());q.addProperty("expires",p.expires());q.addProperty("intent",p.intent());d.add("plan",q);d.addProperty("generation",c.generation);return d;}
  private static String str(JsonObject o,String k){return o.get(k).getAsString();}
  private static long number(JsonObject o,String k){var x=o.get(k);if(!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("native fishing integer");return x.getAsLong();}
  private static UUID uid(JsonObject o,String k){var s=str(o,k);var u=UUID.fromString(s);if(!s.equals(u.toString())||!CorrectedFishingNativeProof.uuid(u))throw new IllegalArgumentException("native fishing UUID");return u;}
  private void consumed(){pending=null;ack=null;}
  private boolean exactAck(Pending p,JsonObject q){return q!=null&&q.keySet().equals(Set.of("schema","scope","boot","owner","session","nonce","bobber","serial","phase","observed","payload"))&&q.getAsJsonObject("scope").equals(scope())&&uid(q,"boot").equals(a.p.boot)&&uid(q,"owner").equals(p.owner)&&uid(q,"session").equals(p.session)&&uid(q,"nonce").equals(p.nonce)&&uid(q,"bobber").equals(p.bobber)&&str(q,"serial").equals(CorrectedFishingNativeProof.sha(p.packet.raw))&&number(q,"observed")<=a.world.method_8510();}
  private boolean permit(CorrectedOwnerPermit.Plan p,JsonObject q,String phase){var wire=packet(q);var cache=Set.of("SETTLED","EXPIRED").contains(phase)?a.coordinator.retainedRelease(p,phase):a.coordinator.retainedActive(p,phase);return wire!=null&&cache!=null&&Arrays.equals(wire.raw,cache.raw())&&Arrays.equals(wire.tag,cache.tag());}
  private CorrectedOwnerPermit.Plan plan(JsonObject q){return new CorrectedOwnerPermit.Plan(str(q,"stage"),str(q,"geometry"),str(q,"packset"),uid(q,"world"),uid(q,"deployment"),uid(q,"owner"),uid(q,"session"),uid(q,"nonce"),str(q,"lane"),number(q,"revision"),number(q,"observed"),number(q,"expires"),str(q,"intent"));}
  private boolean dispatchExact(Cast c,JsonObject d)throws Exception{
   byte[] raw=HexFormat.of().parseHex(str(d,"dispatch")),tag=HexFormat.of().parseHex(str(d,"dispatchTag"));var mac=javax.crypto.Mac.getInstance("HmacSHA256");mac.init(new javax.crypto.spec.SecretKeySpec(a.p.keys.get("physical"),"HmacSHA256"));if(!MessageDigest.isEqual(mac.doFinal(raw),tag))return false;
   var arr=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(arr.size()!=2||!"ORIGINS-CORRECTED-FISHING-PHYSICAL-DISPATCH-V1".equals(arr.get(0).getAsString()))return false;var q=arr.get(1).getAsJsonObject();
   return str(q,"site").equals(CorrectedFishingNativeProof.SITE)&&str(q,"source").equals(CorrectedFishingNativeProof.PHYSICAL)&&str(q,"mode").equals("fishing-wild-review-v1")&&number(q,"generation")==c.generation&&str(q,"planSha").equals(CorrectedFishingNativeProof.planSha(c.plan))&&str(q,"readySha").equals(c.ready.proofSha())&&str(q,"actorSha").equals(c.ready.actorSha())&&str(q,"preparedSha").equals(c.preparedSha)&&str(q,"entity").equals(c.entity)&&str(q,"pokemon").equals(c.pokemon)&&number(q,"due")==number(d,"due")&&number(q,"due")>=a.world.method_8510()&&number(q,"due")<=c.ready.deadline();
  }
  private void driveAck(){
   var c=cast;var p=pending;var response=ack;if(c==null||p==null||response==null)return;
   try{var q=decode(ACK,response,a.p.keys.get("ack"));if(!exactAck(p,q))return;var d=q.getAsJsonObject("payload");String ph=str(q,"phase");
    if(p.phase.equals("LEASE")&&ph.equals("LEASED")){
     var lease=new Packet(HexFormat.of().parseHex(str(d,"lease")),HexFormat.of().parseHex(str(d,"leaseTag")));var l=decode(LEASE,lease,a.p.keys.get("ack"));if(l==null||!l.getAsJsonObject("scope").equals(scope())||!uid(l,"boot").equals(a.p.boot)||!uid(l,"owner").equals(c.owner)||!uid(l,"session").equals(c.session)||!uid(l,"nonce").equals(c.nonce)||!uid(l,"bobber").equals(c.bobberId)||!str(l,"rod").equals(c.rod)||number(l,"selected")!=c.selected||!str(l,"cueSha").equals(c.cueSha)||number(l,"issued")!=c.called||number(l,"expires")<a.world.method_8510()||number(l,"expires")>c.called+800)return;c.lease=lease;c.expires=number(l,"expires");consumed();return;
    }
    if(p.phase.equals("ABANDON")&&ph.equals("ABANDONED")){
     if(c.ready!=null||c.plan!=null||c.lease==null||!d.keySet().equals(Set.of("leaseSha"))||!str(d,"leaseSha").equals(CorrectedFishingNativeProof.sha(c.lease.raw))||a.p.fence.frozen(c.owner))return;
     if(c.player.field_7513==c.bobber&&c.bobber.method_6947()==c.player&&c.bobber.method_37908()==a.world&&!c.bobber.method_31481())c.bobber.method_31472();
     consumed();cast=null;return;
    }
    if(p.phase.equals("READY")&&ph.equals("RESERVED")){
     var plan=plan(d.getAsJsonObject("plan"));if(c.ready==null||!CorrectedFishingNativeProof.exactPlan(c.ready,plan)||number(d,"generation")<1||!permit(plan,d.getAsJsonObject("permit"),"RESERVED"))return;
     var permit=packet(d.getAsJsonObject("permit"));if(!a.p.fence.installReserved(permit.raw,permit.tag,c.player))return;c.plan=plan;c.generation=number(d,"generation");if(!retained(c).getAsJsonObject("plan").equals(d.getAsJsonObject("plan")))return;consumed();queue("RESERVED_FROZEN",c,retained(c));return;
    }
    if(c.plan==null||number(d,"generation")!=c.generation||!retained(c).getAsJsonObject("plan").equals(d.getAsJsonObject("plan")))return;
    if(p.phase.equals("RESERVED_FROZEN")&&ph.equals("FROZEN")){
     if(!a.p.fence.reservedExact(c.player,c.plan)||!permit(c.plan,d.getAsJsonObject("permit"),"RESERVED"))return;consumed();spawn.prepare(c.ready,c.plan);return;
    }
    if(p.phase.equals("PREPARED")&&ph.equals("PREPARED")){
     if(c.prepared==null||!CorrectedFishingNativeProof.sha(c.prepared.canonical()).equals(str(d,"preparedSha"))||!c.prepared.entity().toString().replace("-","").equals(str(d,"entity"))||!c.prepared.pokemon().toString().replace("-","").equals(str(d,"pokemon")))return;c.preparedSha=str(d,"preparedSha");c.entity=str(d,"entity");c.pokemon=str(d,"pokemon");consumed();queue("PREPARED_FROZEN",c,retained(c));return;
    }
    if(p.phase.equals("PREPARED_FROZEN")&&ph.equals("DISPATCH")){
     if(!dispatchExact(c,d)||!permit(c.plan,d.getAsJsonObject("permit"),"STARTED"))return;var v=packet(d.getAsJsonObject("permit"));if(!a.p.fence.advanceExact(c.player,c.plan,v.raw,v.tag))return;c.due=number(d,"due");consumed();return;
    }
    if(p.phase.equals("OUTCOME")&&ph.equals("XP_DISPATCH")){
     c.marker=d.getAsJsonObject("marker");c.cells=d.getAsJsonArray("cells");c.xpDue=number(d,"due");if(c.xpDue!=number(c.marker,"tick")||c.xpDue<a.world.method_8510()||!exactNativePaidMarker(a.world,c.player,c.marker)){a.p.fence.quarantine(c.write);return;}consumed();return;
    }
    if(p.phase.equals("SAVED")&&ph.equals("SETTLED")){
     if(!permit(c.plan,d.getAsJsonObject("permit"),"SETTLED"))return;var v=packet(d.getAsJsonObject("permit"));if(!a.p.fence.releaseExact(c.write,v.raw,v.tag))return;c.settled=true;file.retire(c.playerSave);consumed();if("RETIRED".equals(str(d,"phase"))){spawn.retire(c.prepared);cast=null;}return;
    }
    if(p.phase.equals("TERMINAL")&&ph.equals("RETIRED")){consumed();if(spawn.retire(c.prepared))cast=null;return;}
    if(p.phase.equals("EXPIRE")&&ph.equals("EXPIRED")){
     if(!permit(c.plan,d.getAsJsonObject("permit"),"EXPIRED"))return;var v=packet(d.getAsJsonObject("permit"));if(!a.p.fence.releasePlanExact(c.plan,"EXPIRED",v.raw,v.tag))return;c.settled=true;consumed();if(c.prepared==null?ingress.retire(c.ready.world(),c.ready):spawn.retire(c.prepared))cast=null;
    }
   }catch(Exception|LinkageError denied){if(c.write!=null)a.p.fence.quarantine(c.write);}
  }
  private void driveNative(){
   var c=cast;if(c==null)return;long now=a.world.method_8510();
   // A cast that never reached READY may expire; paid or possible READY
   // reservations always stay held until independent settlement.
   if(pending!=null){
    if(c.ready==null&&c.plan==null&&(pending.phase.equals("LEASE")&&now>c.called+800||pending.phase.equals("ABANDON")&&now>c.expires)){consumed();cast=null;return;}
    // Lost ACK cannot imply no dispatch. The independent worker will
    // refuse EXPIRE if STARTED was ever committed; only actual native
    // unclaimed RESERVED and an expired original receipt can request it.
    if(c.plan!=null&&Set.of("RESERVED_FROZEN","PREPARED","PREPARED_FROZEN").contains(pending.phase)&&now>c.plan.expires()+12&&a.p.fence.expiredUnstartedExact(c.player,c.plan)){consumed();queue("EXPIRE",c,retained(c));}
    return;
   }
   try{
    if(c.ready==null&&c.lease!=null){if(now>c.expires){cast=null;return;}if(!original(c)){cancelLease(c);return;}}
    if(c.plan!=null&&a.p.fence.expiredUnstartedExact(c.player,c.plan)){queue("EXPIRE",c,retained(c));return;}
    if(c.due>0&&c.write==null){if(now==c.due)spawn.dispatch(c.prepared,now);else if(now>c.due)a.p.fence.externalMutation(c.owner);return;}
    if(c.write!=null&&!c.settled&&c.marker==null&&(c.saved!=null||c.empty!=null)){
     var d=retained(c);if(c.saved!=null){d.add("spawn",envelope(new Packet(c.specimen.canonical(),c.specimen.seal(a.p.keys.get("spawn")))));d.add("entity",envelope(new Packet(c.saved.canonical(),c.saved.seal(a.p.keys.get("entity")))));}else d.add("empty",envelope(new Packet(c.empty.canonical(),c.empty.seal(a.p.keys.get("empty")))));queue("OUTCOME",c,d);return;
    }
    if(c.marker!=null&&!c.settled&&c.playerSave==null){if(now==c.xpDue){var save=file.commit(a.world,c.player,c.marker,c.cells);if(save==null){a.p.fence.quarantine(c.write);return;}c.playerSave=save;try{a.p.executor.execute(()->{var raw=file.readback(save);if(raw!=null&&cast==c)c.savedPlayer=raw;else a.p.fence.quarantine(c.write);});}catch(RejectedExecutionException denied){a.p.fence.quarantine(c.write);}}else if(now>c.xpDue)a.p.fence.quarantine(c.write);return;}
    if(c.savedPlayer!=null&&!c.settled){var d=retained(c);d.add("proof",envelope(new Packet(c.savedPlayer,CorrectedFishingNativeProof.sign("origins/corrected-woodland-native-fishing-xp/1",c.savedPlayer,a.p.keys.get("xp")))));queue("SAVED",c,d);return;}
    if(c.settled&&c.specimen!=null&&c.saved!=null&&!c.terminalPending){var o=CorrectedFishingTerminalProof.observe(this,c.specimen,c.saved,c.generation);if(o==null)return;c.terminalPending=true;var t=CorrectedFishingTerminalProof.flushExact(this,o);if(t==null){c.terminalPending=false;return;}try{a.p.executor.execute(()->{try{var r=CorrectedFishingTerminalProof.readback(t,this);if(r!=null&&cast==c)c.terminal=r;}catch(Exception|LinkageError denied){/* retain occupied site */}});}catch(RejectedExecutionException ignored){}return;}
    if(c.terminal!=null){var d=retained(c);d.add("proof",envelope(new Packet(c.terminal.canonical(),c.terminal.seal(a.p.keys.get("terminal")))));queue("TERMINAL",c,d);}
   }catch(Exception|LinkageError denied){if(c.write!=null)a.p.fence.quarantine(c.write);}
  }
  public void tick(){if(!live()||file==null)return;poll();var f=a.p.cue;if(f!=null)cue.accept(f.packet.raw,f.packet.tag);cue.tick(a.world);driveAck();driveNative();findCast();}

 }

}
