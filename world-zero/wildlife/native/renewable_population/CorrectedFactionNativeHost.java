package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** OFF actual selected health lease host: only independently signed membership
 * worker frame and effect lease, matched to actual native profile/realm/session.
 * No scoreboard/team/party membership, generated keys, or mutation here. */
public final class CorrectedFactionNativeHost implements CorrectedFactionRewardLane.Host,AutoCloseable{
 private static final String FRAME="ORIGINS-CORRECTED-FACTION-NATIVE-CONTROL-V1";
 private record Entry(CorrectedFactionRewardLane.Signed claim,String membershipSha){}
 private record Frame(long sequence,long observed,long expires,Map<UUID,Entry> rows){}
 public static final class Prepared implements AutoCloseable{
  private final Thread game;private final Path root,path;private final Object identity;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final byte[] frameKey,effectKey;private final String effectPin;
  private volatile Frame frame;private volatile boolean closed;private boolean consumed;private long frontier=-1,latestTick=-1;private byte[] frontierRaw;
  private volatile ScheduledExecutorService io;
  private Prepared(Thread game,Path root,CorrectedOriginScope scope,UUID boot,String runtime,byte[] frameKey,byte[] effectKey,String effectPin)throws Exception{
   this.game=game;this.root=root;this.path=root.resolve("faction-control.receipt");this.scope=scope;this.boot=boot;this.runtime=runtime;this.frameKey=frameKey.clone();this.effectKey=effectKey.clone();this.effectPin=effectPin;identity=attrs(root).fileKey();if(!rootCurrent())throw new IllegalArgumentException("exact private faction root");
  }
  private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
  private boolean rootCurrent()throws Exception{var r=attrs(root);return identity!=null&&identity.equals(r.fileKey())&&r.isDirectory()&&r.permissions().equals(PosixFilePermissions.fromString("rwx------"))&&root.equals(root.toRealPath());}
  private static byte[] canonical(JsonElement x){return CorrectedCaptureBallFingerprint.canonical(x).getBytes(StandardCharsets.US_ASCII);}
  private static String str(JsonObject o,String k){var j=o.get(k);if(j==null||!j.isJsonPrimitive()||!j.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);return j.getAsString();}
  private static long num(JsonObject o,String k){var j=o.get(k);if(j==null||!j.isJsonPrimitive()||!j.getAsJsonPrimitive().isNumber()||!j.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException(k);return j.getAsLong();}
  private static UUID uid(JsonObject o,String k){String s=str(o,k);if(!s.matches("[0-9a-f]{32}")||s.equals("0".repeat(32)))throw new IllegalArgumentException(k);return UUID.fromString(s.replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));}
  private static JsonObject signed(byte[] raw,byte[] tag,byte[] key,String domain)throws Exception{
   if(raw.length<1||raw.length>131072||tag.length!=32||!ModeCaptureSpawnProof.authentic(new SecretKeySpec(key,"HmacSHA256"),raw,tag))throw new IllegalArgumentException("exact faction signature");
   var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!domain.equals(j.get(0).getAsString())||!Arrays.equals(raw,canonical(j)))throw new IllegalArgumentException("faction domain");return j.get(1).getAsJsonObject();
  }
  /** Off native thread: exact immutable complete signed frame. A malformed
   * or changed newest file invalidates cached authority; no older fallback. */
  public synchronized boolean refreshOffThread(){
   if(Thread.currentThread()==game||closed)return false;
   // Atomic producer replace can race a read; retry only that exact
   // observation. A malformed/signature-invalid latest frame never falls back.
   for(int attempt=0;attempt<2;attempt++)try{return readFrame();}catch(ConcurrentModificationException replaced){continue;}catch(Exception|LinkageError refused){break;}
   frame=null;return false;
  }
  private boolean readFrame()throws Exception{
    if(!rootCurrent())throw new IllegalStateException("changed faction root");var a=attrs(path);if(!a.isRegularFile()||!a.owner().equals(attrs(root).owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>262144||!Integer.valueOf(1).equals(Files.getAttribute(path,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))throw new IllegalStateException("unsafe faction frame");
    byte[] bytes;try(var c=Files.newByteChannel(path,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var b=java.nio.ByteBuffer.allocate((int)a.size()+1);while(b.hasRemaining()&&c.read(b)!=-1){}if(b.position()!=a.size())throw new IllegalStateException("changed faction frame");bytes=Arrays.copyOf(b.array(),b.position());}
    var end=attrs(path);if(!rootCurrent())throw new IllegalStateException("changed faction root");if(!Objects.equals(a.fileKey(),end.fileKey())||a.size()!=end.size()||!a.lastModifiedTime().equals(end.lastModifiedTime()))throw new ConcurrentModificationException("atomic faction frame replace");
    var env=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();if(!env.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(bytes,canonical(env)))throw new IllegalStateException("invalid faction envelope");
    byte[] raw=HexFormat.of().parseHex(str(env,"raw"));var v=signed(raw,HexFormat.of().parseHex(str(env,"tag")),frameKey,FRAME);
    if(!v.keySet().equals(Set.of("scope","runtimeSha","boot","sequence","observed","expires","rows"))||!v.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields()))||!runtime.equals(str(v,"runtimeSha"))||!boot.equals(uid(v,"boot")))throw new IllegalStateException("invalid faction frame scope");
    long seq=num(v,"sequence"),seen=num(v,"observed"),expires=num(v,"expires");if(seq<1||seen<0||expires<=seen||expires-seen>12||seq<frontier||seen<latestTick||seq==frontier&&!Arrays.equals(raw,frontierRaw))throw new IllegalStateException("faction frame frontier");
    var rows=v.getAsJsonArray("rows");if(rows.size()>50)throw new IllegalStateException("faction roster bound");var map=new HashMap<UUID,Entry>();var sessions=new HashSet<UUID>();var membership=new HashSet<String>();
    for(var row:rows){var item=row.getAsJsonObject();if(!item.keySet().equals(Set.of("raw","tag","membershipSha")))throw new IllegalStateException("exact faction row");
     String proof=str(item,"membershipSha"),tag=str(item,"tag");if(!FiftyRegionalAdmission.digest(proof)||!membership.add(proof))throw new IllegalStateException("membership alias");
     var q=signed(HexFormat.of().parseHex(str(item,"raw")),HexFormat.of().parseHex(tag),effectKey,FactionHealthNativeLease.DOMAIN);
     if(!q.keySet().equals(Set.of("scope","realm","faction","actor","session","maxHealthBasisPoints","observed","expires","credentialProofSha"))||!q.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields())))throw new IllegalStateException("exact native effect scope");
     var claim=new SelectedFactionHealthLease.Claim(scope.fields(),str(q,"realm"),uid(q,"faction"),uid(q,"actor"),uid(q,"session"),Math.toIntExact(num(q,"maxHealthBasisPoints")),num(q,"observed"),num(q,"expires"),str(q,"credentialProofSha"));
     if(claim.observed()!=seen||claim.expires()>expires||!SelectedFactionHealthLease.verify(claim,tag,seen,effectKey)||!sessions.add(claim.session())||map.put(claim.actor(),new Entry(new CorrectedFactionRewardLane.Signed(claim.scope(),claim.realm(),claim.faction(),claim.actor(),claim.session(),claim.basis(),claim.observed(),claim.expires(),claim.proof(),tag),proof))!=null)throw new IllegalStateException("invalid native lease or roster");
    }
    if(seq==frontier&&frame!=null)return true;frontier=seq;latestTick=seen;frontierRaw=raw.clone();frame=new Frame(seq,seen,expires,Map.copyOf(map));return true;
  }
  private Frame current(long now){var f=frame;return !closed&&Thread.currentThread()==game&&f!=null&&f.observed()<=now&&now<f.expires()?f:null;}
  public boolean bootstrapReady(long now){return current(now)!=null;}
  boolean readerMounted(){var r=io;return !closed&&r!=null&&!r.isShutdown();}
  CorrectedFactionRewardLane.Signed cached(UUID actor,long now){var f=current(now);if(f==null)return null;var e=f.rows().get(actor);return e!=null&&now<e.claim().expires()?e.claim():null;}
  private synchronized void start(){if(io!=null||closed)throw new IllegalStateException("one native faction reader");io=Executors.newSingleThreadScheduledExecutor(r->{var t=new Thread(r,"origins-private-faction-control");t.setDaemon(true);return t;});io.scheduleWithFixedDelay(this::refreshOffThread,0,100,TimeUnit.MILLISECONDS);}
  public void close(){closed=true;frame=null;if(io!=null)io.shutdownNow();Arrays.fill(frameKey,(byte)0);Arrays.fill(effectKey,(byte)0);}
 }
 public static Prepared prepareOffThread(boolean requested,Thread game,Path root,CorrectedOriginScope scope,UUID boot,String runtime,byte[] frameKey,String framePin,byte[] effectKey,String effectPin)throws Exception{
  if(!requested||game==null||game==Thread.currentThread()||root==null||!root.isAbsolute()||!root.equals(root.toRealPath())||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||!FiftyRegionalAdmission.digest(runtime)||frameKey==null||effectKey==null||frameKey.length!=32||effectKey.length!=32||Arrays.equals(frameKey,new byte[32])||Arrays.equals(effectKey,new byte[32])||Arrays.equals(frameKey,effectKey)||!SelectedFactionHealthLease.sha(frameKey).equals(framePin)||!SelectedFactionHealthLease.sha(effectKey).equals(effectPin))return null;
  var p=new Prepared(game,root,scope,boot,runtime,frameKey,effectKey,effectPin);if(!p.refreshOffThread()){p.close();return null;}return p;
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final CorrectedCharacterTalentUnit character;private final CorrectedOriginPrivateAdmission origin;private final Prepared p;private CorrectedFactionMembershipNative membership;
 private CorrectedFactionNativeHost(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,CorrectedCharacterTalentUnit character,CorrectedOriginPrivateAdmission origin,Prepared p){server=s;world=w;fence=f;code=c;this.permit=permit;this.files=files;this.character=character;this.origin=origin;this.p=p;}
 public static CorrectedFactionNativeHost candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedCharacterTalentUnit character,CorrectedOriginPrivateAdmission origin,Prepared p,String effectPin){
  if(!requested||s==null||w==null||fence==null||permit==null||files==null||code==null||character==null||origin==null||p==null||p.consumed||!s.method_18854()||s.method_3788()!=0||!character.boundTo(s,w,fence)||!p.scope.equals(CorrectedOriginScope.from(permit.scope()))||!p.boot.equals(permit.boot())||!p.runtime.equals(permit.candidateRuntimeSha())||!p.effectPin.equals(effectPin)||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedFactionNativeHost.class)||!code.matchesActualClassOrigin(CorrectedCharacterTalentUnit.class)||!code.matchesActualClassOrigin(CorrectedOriginPrivateAdmission.class)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  var h=new CorrectedFactionNativeHost(s,w,fence,code,permit,files,character,origin,p);if(!h.reviewReady(p.scope,s,w))return null;p.consumed=true;return h;
 }
 public boolean bindMembership(CorrectedFactionMembershipNative issuer){if(membership!=null||issuer==null||!server.method_18854()||server.method_3788()!=0||!issuer.boundTo(server,world,fence,p.scope,p.boot)||!issuer.distinctFrom(p.frameKey,p.effectKey))return false;try{if(!issuer.startReader(p::bootstrapReady))return false;p.start();membership=issuer;return true;}catch(RuntimeException|LinkageError denied){issuer.close();p.close();return false;}}
 @Override public boolean arm(CorrectedWoodlandRuntimeComposition.Token token){return membership!=null&&reviewReady(p.scope,server,world)&&membership.arm(token);}
 @Override public boolean tickMembership(){return membership!=null&&p.readerMounted()&&membership.tick();}
 @Override public boolean reviewReady(CorrectedOriginScope sc,MinecraftServer s,class_3218 w){try{return s==server&&w==world&&sc.equals(p.scope)&&character.boundTo(s,w,fence)&&fence.accepts(s,fence.scope())&&code.matches(permit)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit)&&p.current(w.method_8510())!=null;}catch(RuntimeException|LinkageError denied){return false;}}
 private boolean profile(CorrectedFactionRewardLane.Signed q,class_3222 a,long now){try{
  if(a==null||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,a)||fence.frozen(a.method_5667())||a.method_45163()==null||!q.actor().equals(a.method_5667())||!q.session().equals(a.method_45163().comp_1085()))return false;
  var earned=character.currentEarnedProof(world,a);var early=origin.currentProfile(a);if((earned==null)==(early==null))return false;var f=earned!=null?earned.fields():early.proof().fields();if(early!=null&&!Set.of("CLASS","FIELD","PAID").contains(f.get("phase")))return false;
  return p.scope.fields().equals(f.get("scope"))&&FiftyRegionalAdmission.hex(q.actor()).equals(f.get("actor"))&&FiftyRegionalAdmission.hex(q.session()).equals(f.get("session"))&&q.realm().equals(String.valueOf(f.get("realm")).toLowerCase(Locale.ROOT))&&((Number)f.get("observed")).longValue()==now&&FiftyRegionalAdmission.digest((String)f.get("nativeProfileSha"));
 }catch(RuntimeException|LinkageError denied){return false;}}
 @Override public CorrectedFactionRewardLane.Signed claim(CorrectedOriginScope sc,class_3222 a,long now){try{
  if(a==null||world.method_8510()!=now||membership==null||!membership.fresh(now)||!reviewReady(sc,server,world))return null;var f=p.current(now);if(f==null)return null;var entry=f.rows().get(a.method_5667());if(entry==null||now>=entry.claim().expires()||!profile(entry.claim(),a,now))return null;return p.current(now)==f&&membership.fresh(now)?entry.claim():null;
 }catch(RuntimeException|LinkageError denied){return null;}}
 @Override public boolean exactCurrent(CorrectedOriginScope sc,class_3218 w,class_3222 a,CorrectedFactionRewardLane.Signed q,long now){if(w!=world||q==null)return false;var c=claim(sc,a,now);return c!=null&&c.scope().equals(q.scope())&&c.realm().equals(q.realm())&&c.faction().equals(q.faction())&&c.actor().equals(q.actor())&&c.session().equals(q.session())&&c.basis()==q.basis()&&c.observed()>=q.observed()&&now<q.expires()&&c.proof().equals(q.proof());}
 @Override public void close(){if(membership!=null)membership.close();p.close();}
}
