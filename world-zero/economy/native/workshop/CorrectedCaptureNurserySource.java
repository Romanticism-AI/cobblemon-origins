package origins.workshop;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.channels.FileChannel;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.lang.reflect.Method;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.block.ApricornBlock;
import origins.nativeproof.*;
import origins.huntxp.CorrectedUnifiedProfileSource;
import origins.qa.lifecycle.*;

/** Actual nursery placement/InteractionEntity seat, independently reviewed
 * complete 15-site current control. One attempted install per native source,
 * only exact guard-covered cells and one marker; queued readback is not a
 * durable grant. Current signed installed row AND real physical/marker proof
 * precede every actual hit. No default key, registration or activation. */
public final class CorrectedCaptureNurserySource implements CorrectedCaptureNurseryProtection.Host,CorrectedCaptureNurseryHarvestObserver.Host,AutoCloseable {
 public static final String FRAME="ORIGINS-CORRECTED-NURSERY-INSTALL-CONTROL-V1",OBSERVED="ORIGINS-CORRECTED-NURSERY-ACTUAL-INSTALLED-V1",REBOUND="ORIGINS-CORRECTED-NURSERY-ACTUAL-REBOUND-V1",FAILED="ORIGINS-CORRECTED-NURSERY-ACTUAL-HELD-V1",FILE="ORIGINS-CORRECTED-NURSERY-NATIVE-FILE-V1";
 private record Row(String site,UUID marker,String intent,String state,String readback,int ticketRadius,String ticketProof){}
 private record Frame(long observed,long expires,Map<String,Row> rows){}
 private static boolean key(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 private static byte[] mac(SecretKey k,byte[] raw)throws Exception{var h=Mac.getInstance("HmacSHA256");h.init(k);return h.doFinal(raw);}
 private static byte[] canon(Object x){var gson=new GsonBuilder().serializeNulls().disableHtmlEscaping().create();return gson.toJson(FinalGatherXpWire.sorted(gson.toJsonTree(x))).getBytes(StandardCharsets.UTF_8);}
 private static String str(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException();return v.getAsString();}
 private static long n(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException();return v.getAsLong();}
 private static UUID id(String s){if(!s.matches("[a-f0-9]{32}"))throw new IllegalArgumentException();var u=UUID.fromString(s.substring(0,8)+"-"+s.substring(8,12)+"-"+s.substring(12,16)+"-"+s.substring(16,20)+"-"+s.substring(20));if(u.equals(new UUID(0,0)))throw new IllegalArgumentException();return u;}
 private static String hex(UUID u){return u.toString().replace("-","");}
 private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
 private static final class Root{
  final Path path;final PosixFileAttributes identity;
  Root(Path p)throws Exception{if(p==null||!p.isAbsolute()||!p.equals(p.toRealPath()))throw new IllegalArgumentException();path=p;identity=attrs(p);if(!current())throw new IllegalArgumentException("exact private nursery root");}
  boolean current()throws Exception{var a=attrs(path);return path.equals(path.toRealPath())&&identity.fileKey()!=null&&identity.fileKey().equals(a.fileKey())&&identity.owner().equals(a.owner())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"));}
  byte[] read(String name,int cap)throws Exception{if(!current())return null;var p=path.resolve(name);var a=attrs(p);if(!a.isRegularFile()||!identity.owner().equals(a.owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.fileKey()==null||a.size()<1||a.size()>cap||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
   byte[] data;try(var c=FileChannel.open(p,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var b=ByteBuffer.allocate(Math.toIntExact(a.size()));while(b.hasRemaining())if(c.read(b)<0)return null;if(c.size()!=a.size())return null;data=b.array();}var b=attrs(p);return current()&&a.fileKey().equals(b.fileKey())&&a.size()==b.size()&&a.lastModifiedTime().equals(b.lastModifiedTime())?data:null;}
  boolean publish(String name,byte[] data)throws Exception{if(!current())return false;Path dst=path.resolve(name),temp=Files.createTempFile(path,".nursery-native-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));try{try(var c=FileChannel.open(temp,StandardOpenOption.WRITE)){var b=ByteBuffer.wrap(data);while(b.hasRemaining())c.write(b);c.force(true);}if(!current())return false;try{Files.createLink(dst,temp);}catch(FileAlreadyExistsException ignore){}Files.deleteIfExists(temp);if(!Arrays.equals(data,read(name,8192)))return false;try(var dir=FileChannel.open(path,StandardOpenOption.READ)){dir.force(true);}return current();}finally{Files.deleteIfExists(temp);}}
 }
 public static final class Prepared implements AutoCloseable{
  private final Root control,events;private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final SecretKey frame,nativeKey;
  private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(96),r->{var t=new Thread(r,"origins-corrected-nursery-install-worker");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());private volatile Frame cached;private byte[] last;private boolean consumed;private CorrectedCaptureNurserySource live;private final ConcurrentHashMap<String,byte[]> pending=new ConcurrentHashMap<>();
  private Prepared(Root c,Root e,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,SecretKey frame,SecretKey nativeKey){control=c;events=e;this.game=game;this.scope=scope;this.boot=boot;this.runtime=runtime;this.frame=frame;this.nativeKey=nativeKey;}
  boolean queue(Runnable r){try{io.execute(r);return true;}catch(RejectedExecutionException denied){return false;}}
  boolean retain(String name,byte[] data){if(pending.size()>=30)return false;var old=pending.putIfAbsent(name,data);return old==null||Arrays.equals(old,data);}
  void drain(){if(Thread.currentThread()==game)return;for(var e:pending.entrySet())try{if(events.publish(e.getKey(),e.getValue()))pending.remove(e.getKey(),e.getValue());}catch(Exception|LinkageError denied){}}
  public synchronized boolean refresh(long now){
   try{if(Thread.currentThread()==game)return false;byte[] data=control.read("current.nursery",65536);if(data==null)return false;var env=JsonParser.parseString(new String(data,StandardCharsets.US_ASCII)).getAsJsonObject();if(!env.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(data,canon(env)))return false;byte[] raw=HexFormat.of().parseHex(str(env,"raw")),tag=HexFormat.of().parseHex(str(env,"tag"));if(!MessageDigest.isEqual(mac(frame,raw),tag))return false;var doc=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(doc.size()!=2||!FRAME.equals(doc.get(0).getAsString())||!Arrays.equals(raw,canon(doc)))return false;var b=doc.get(1).getAsJsonObject();if(!b.keySet().equals(Set.of("scope","boot","runtime","source","layout","observed","expires","rows"))||!b.get("scope").equals(new Gson().toJsonTree(CorrectedCaptureNativeObserver.modeScope(scope)))||!boot.equals(id(str(b,"boot")))||!runtime.equals(str(b,"runtime"))||!CorrectedCaptureStockReceipt.SOURCE.equals(str(b,"source"))||!CorrectedCaptureNurseryPlacement.LAYOUT.equals(str(b,"layout")))return false;
    long t=n(b,"observed"),u=n(b,"expires");if(t>now||now>u||u-t>20||cached!=null&&(t<cached.observed||t==cached.observed&&!Arrays.equals(last,data)))return false;var rr=b.getAsJsonArray("rows");if(rr.size()!=15)return false;var rows=new TreeMap<String,Row>();var ids=new HashSet<UUID>();var intents=new HashSet<String>();
    for(var x:rr){var r=x.getAsJsonObject();boolean ticket=r.has("ticketProofSha");if(!r.keySet().equals(ticket?Set.of("site","marker","intent","state","nativeReadbackSha","ticketRadius","ticketChunk","ticketProofSha"):Set.of("site","marker","intent","state","nativeReadbackSha")))return false;
     String site=str(r,"site"),intent=str(r,"intent"),state=str(r,"state"),proof=r.get("nativeReadbackSha").isJsonNull()?null:str(r,"nativeReadbackSha");UUID marker=id(str(r,"marker"));var candidate=CorrectedCaptureNurseryPlacement.site(site);if(candidate==null||!ids.add(marker)||List.of(boot,scope.world(),scope.deployment()).contains(marker)||!NativeCaptureStockReceipt.hash(intent)||!intents.add(intent)||!Set.of("READY","INSTALLED","HELD","REBIND").contains(state)||("READY".equals(state)?proof!=null:!NativeCaptureStockReceipt.hash(proof)))return false;
     int radius=0;String ticketProof=null;if(ticket){var g=CorrectedCaptureNurseryHarvestObserver.marker(candidate);var chunk=r.getAsJsonArray("ticketChunk");if(!"REBIND".equals(state)||g==null||chunk.size()!=2||n(r,"ticketRadius")!=CorrectedCaptureNurseryRebindTickets.REVIEWED_RADIUS)return false;
      for(var q:chunk)if(!q.isJsonPrimitive()||!q.getAsJsonPrimitive().isNumber()||!q.getAsString().matches("-?(0|[1-9][0-9]{0,8})"))return false;
      if(chunk.get(0).getAsInt()!=((int)Math.floor(g.x())>>4)||chunk.get(1).getAsInt()!=((int)Math.floor(g.z())>>4))return false;
      radius=Math.toIntExact(n(r,"ticketRadius"));ticketProof=str(r,"ticketProofSha");if(!NativeCaptureStockReceipt.hash(ticketProof))return false;
     }
     if(rows.put(site,new Row(site,marker,intent,state,proof,radius,ticketProof))!=null)return false;
    }
    last=data;cached=new Frame(t,u,Map.copyOf(rows));return true;
   }catch(Exception|LinkageError denied){return false;}
  }
  Frame current(long t){var f=cached;return f!=null&&f.observed<=t&&t<=f.expires?f:null;}
  private long bootstrapRefresh=Long.MIN_VALUE;
  public void pumpBootstrap(long now){if(Thread.currentThread()!=game||consumed||now<0||bootstrapRefresh!=Long.MIN_VALUE&&now-bootstrapRefresh<3)return;if(queue(()->refresh(now)))bootstrapRefresh=now;}
  public boolean bootstrapReady(long now){var f=current(now);return Thread.currentThread()==game&&!consumed&&f!=null&&f.rows.values().stream().noneMatch(r->"HELD".equals(r.state));}
  public void close(){var x=live;if(x!=null)x.closeTickets();io.shutdownNow();}
 }
 public static Prepared prepareOffThread(boolean requested,Path control,Path events,Thread nativeThread,CorrectedOriginScope scope,UUID boot,String runtime,SecretKey frame,SecretKey nativeKey,String framePin,String nativePin)throws Exception{
  if(!requested||nativeThread==null||Thread.currentThread()==nativeThread||scope==null||!scope.exact()||boot==null||boot.equals(new UUID(0,0))||!NativeCaptureStockReceipt.hash(runtime)||!key(frame)||!key(nativeKey)||MessageDigest.isEqual(frame.getEncoded(),nativeKey.getEncoded())||!FinalPhysicalStageScope.digest(frame.getEncoded()).equals(framePin)||!FinalPhysicalStageScope.digest(nativeKey.getEncoded()).equals(nativePin)||control==null||events==null||control.startsWith(events)||events.startsWith(control))return null;
  return new Prepared(new Root(control),new Root(events),nativeThread,scope,boot,runtime,frame,nativeKey);
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedUnifiedProfileSource profiles;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final Prepared prepared;private final Method width,height,response,responseRead;
 private final Map<String,Row> attempted=new HashMap<>();private final Map<String,Long> reboundObserved=new HashMap<>();private final Set<UUID> ticketAttempted=new HashSet<>();private final CorrectedCaptureNurseryRebindTickets tickets;private CorrectedWoodlandRuntimeComposition.Token active;private long refresh=Long.MIN_VALUE,scan=Long.MIN_VALUE;
 private CorrectedCaptureNurserySource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedUnifiedProfileSource profiles,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness c,Prepared prepared,Method wi,Method he,Method r,Method rr){server=s;world=w;fence=f;this.profiles=profiles;permit=p;this.files=files;code=c;this.prepared=prepared;width=wi;height=he;response=r;responseRead=rr;tickets=new CorrectedCaptureNurseryRebindTickets(w);}
 public static CorrectedCaptureNurserySource candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedUnifiedProfileSource profiles,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,Prepared p){
  try{if(!requested||s==null||w==null||f==null||profiles==null||permit==null||files==null||code==null||p==null||p.consumed||Thread.currentThread()!=p.game||!s.method_18854()||s.method_3788()!=0||w.method_8503()!=s||!p.scope.equals(CorrectedOriginScope.from(permit.scope()))||!p.boot.equals(permit.boot())||!p.runtime.equals(f.scope().runtime())||!f.accepts(s,f.scope())||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedCaptureNurserySource.class))return null;
   var wi=class_8150.class.getDeclaredMethod("method_49109",float.class);var he=class_8150.class.getDeclaredMethod("method_49113",float.class);var r=class_8150.class.getDeclaredMethod("method_49112",boolean.class);var rr=class_8150.class.getDeclaredMethod("method_49118");if(!wi.trySetAccessible()||!he.trySetAccessible()||!r.trySetAccessible()||!rr.trySetAccessible()||wi.getReturnType()!=void.class||he.getReturnType()!=void.class||r.getReturnType()!=void.class||rr.getReturnType()!=boolean.class)return null;
   var out=new CorrectedCaptureNurserySource(s,w,f,profiles,permit,files,code,p,wi,he,r,rr);if(!out.exactCompleteNativeProtection(w,f,CorrectedCaptureStockReceipt.SOURCE))return null;p.consumed=true;p.live=out;return out;
  }catch(Exception|LinkageError denied){return null;}
 }
 public boolean exactCompleteNativeProtection(class_3218 w,CorrectedNativeOwnerFence f,String source){
  return w==world&&f==fence&&server.method_18854()&&f.accepts(server,f.scope())&&CorrectedCaptureStockReceipt.SOURCE.equals(source)&&code.matches(permit)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,w,files,permit)&&CorrectedCaptureStockWriter.oldOff(w)&&NativeCaptureNurseryProtection.ApricornMounted.class.isAssignableFrom(ApricornBlock.class)&&NativeCaptureNurseryProtection.BreakMounted.class.isAssignableFrom(class_3225.class)&&NativeCaptureNurseryProtection.WorldMounted.class.isAssignableFrom(class_1937.class)&&NativeCaptureNurseryProtection.PistonMounted.class.isAssignableFrom(class_2665.class)&&NativeCaptureNurseryProtection.ExplosionMounted.class.isAssignableFrom(class_1927.class)&&NativeCaptureStockProductionGuard.CraftMounted.class.isAssignableFrom(class_1714.class)&&NativeCaptureStockProductionGuard.FurnaceMounted.class.isAssignableFrom(class_2609.class)&&NativeCaptureStockProductionGuard.CrafterMounted.class.isAssignableFrom(class_8886.class);
 }
 public CorrectedNativeOwnerFence commonFence(){return fence;}
 private boolean current(){return active!=null&&active.current(server,fence.scope())&&exactCompleteNativeProtection(world,fence,CorrectedCaptureStockReceipt.SOURCE)&&CorrectedCaptureNurseryProtection.protectedWorld(world);}
 private Row row(String site){var f=prepared.current(world.method_8510());return f==null?null:f.rows.get(site);}
 public boolean consumeOneDurableInstall(class_3218 w,String site,String source){var r=row(site);return w==world&&current()&&CorrectedCaptureStockReceipt.SOURCE.equals(source)&&r!=null&&"READY".equals(r.state)&&attempted.putIfAbsent(site,r)==null;}
 private List<class_8150> at(String site){var c=CorrectedCaptureNurseryPlacement.site(site);var g=c==null?null:CorrectedCaptureNurseryHarvestObserver.marker(c);return g==null?List.of():world.method_8390(class_8150.class,new class_238(g.x()-.20,g.y()-.20,g.z()-.20,g.x()+.20,g.y()+.20,g.z()+.20),m->true);}
 private boolean marker(Row r,class_8150 m){try{var c=CorrectedCaptureNurseryPlacement.site(r.site);var g=CorrectedCaptureNurseryHarvestObserver.marker(c);return g!=null&&m!=null&&m.method_37908()==world&&world.method_14190(r.marker)==m&&m.method_5667().equals(r.marker)&&m.method_5805()&&!m.method_31481()&&m.method_5752().equals(Set.of("owcapture."+r.site))&&NativeGatherCallback.close(m.method_23317()-g.x(),m.method_23318()-g.y(),m.method_23321()-g.z(),.035)&&Math.abs(m.method_17681()-g.width())<.01f&&Math.abs(m.method_17682()-g.height())<.01f&&Boolean.TRUE.equals(responseRead.invoke(m))&&at(r.site).equals(List.of(m));}catch(Exception|LinkageError denied){return false;}}
 private class_8150 insert(Row r){try{var g=CorrectedCaptureNurseryHarvestObserver.marker(CorrectedCaptureNurseryPlacement.site(r.site));if(g==null||world.method_14190(r.marker)!=null||!at(r.site).isEmpty())return null;for(var w:server.method_3738())if(w.method_14190(r.marker)!=null)return null;var m=class_1299.field_42623.method_5883(world);if(m==null)return null;m.method_5826(r.marker);m.method_5814(g.x(),g.y(),g.z());width.invoke(m,g.width());height.invoke(m,g.height());response.invoke(m,true);return m.method_5780("owcapture."+r.site)&&world.method_8649(m)&&marker(r,m)?m:null;}catch(Exception|LinkageError denied){return null;}}
 private boolean send(Row r,NativeCaptureNurserySite.Witness proof){try{var f=new TreeMap<String,Object>();f.put("scope",CorrectedCaptureNativeObserver.modeScope(prepared.scope));f.put("boot",hex(prepared.boot));f.put("runtime",prepared.runtime);f.put("source",CorrectedCaptureStockReceipt.SOURCE);f.put("layout",CorrectedCaptureNurseryPlacement.LAYOUT);f.put("site",r.site);f.put("marker",hex(r.marker));f.put("intent",r.intent);f.put("observed",world.method_8510());if(proof!=null){f.put("target",pos(proof.target()));f.put("stance",pos(proof.stance()));f.put("realm",proof.realm());f.put("resource",proof.item());}boolean rebind="REBIND".equals(r.state);if(rebind){if(proof==null||!NativeCaptureStockReceipt.hash(r.readback))return false;f.put("savedProofSha",r.readback);}
  byte[] raw=canon(List.of(proof==null?FAILED:rebind?REBOUND:OBSERVED,f)),tag=mac(prepared.nativeKey,raw);String name=FinalPhysicalStageScope.digest(raw)+".receipt";byte[] body=canon(List.of(FILE,Map.of("raw",HexFormat.of().formatHex(raw),"tag",HexFormat.of().formatHex(tag))));return prepared.retain(name,body);
 }catch(Exception|LinkageError denied){return false;}}
 private static List<Integer> pos(class_2338 p){return List.of(p.method_10263(),p.method_10264(),p.method_10260());}
 public boolean retainDurableInstallReadback(class_3218 w,String site,NativeCaptureNurserySite.Witness proof){var r=row(site);return w==world&&r!=null&&"INSTALLED".equals(r.state)&&proof!=null&&proof.equals(CorrectedCaptureNurseryPlacement.physical(w,site))&&world.method_14190(r.marker) instanceof class_8150 m&&marker(r,m);}
 public boolean observeInstalledNativeNursery(class_3218 w,String site,NativeCaptureNurserySite.Witness proof){var r=attempted.get(site);return w==world&&current()&&r!=null&&r.equals(row(site))&&proof!=null&&proof.equals(CorrectedCaptureNurseryPlacement.physical(w,site))&&insert(r)!=null&&send(r,proof);}
 public void quarantineInstall(class_3218 w,String site){var r=attempted.get(site);if(w==world&&r!=null)send(r,null);}
 public CorrectedCaptureNurseryHarvestObserver.Seat independentSeat(class_3218 w,class_3222 actor,class_8150 m){
  if(w!=world||actor==null||m==null||!current()||fence.frozen(actor.method_5667())||!CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,actor))return null;var p=profiles.current(w,actor,server.method_3780());if(p==null||p.nativeProfile().level()<3||p.nativeProfile().level()>10)return null;
  for(var c:CorrectedCaptureNurseryPlacement.SITES){var r=row(c.id());if(r==null||!"INSTALLED".equals(r.state)||!r.marker.equals(m.method_5667())||!marker(r,m))continue;var proof=CorrectedCaptureNurseryPlacement.physical(w,c.id());if(proof==null)continue;String realm=proof.realm();Object raw=p.nativeProfile().fields().get("realm");if(!(p.nativeProfile().originOnly()?realm.toLowerCase(Locale.ROOT):realm).equals(raw))return null;
   return new CorrectedCaptureNurseryHarvestObserver.Seat(actor.method_5667(),fence.scope().world(),fence.scope().deployment(),actor.method_45163().comp_1085(),r.marker,fence.scope().stage(),fence.scope().runtime(),p.nativeProfile().level(),realm,c);
  }return null;
 }
 public boolean exactMarkerCount(class_3218 w,class_8150 m,CorrectedCaptureNurseryHarvestObserver.Seat s){var r=s==null?null:row(s.site().id());return w==world&&r!=null&&r.marker.equals(s.marker())&&marker(r,m);}
 public boolean durableInstalledNativeNursery(class_3218 w,CorrectedCaptureNurseryHarvestObserver.Seat s,NativeCaptureNurserySite.Witness proof){return s!=null&&proof!=null&&s.site().id().equals(proof.id())&&retainDurableInstallReadback(w,proof.id(),proof);}
 private boolean rebind(Row r,long now){
  if(r==null||!"REBIND".equals(r.state)||!NativeCaptureStockReceipt.hash(r.readback)||!current()||!r.equals(row(r.site)))return false;
  Long old=reboundObserved.get(r.site);if(old!=null&&now-old<20)return false;
  var p=CorrectedCaptureNurseryPlacement.physical(world,r.site);var entity=world.method_14190(r.marker);
  if(p==null||!(entity instanceof class_8150 m)||!marker(r,m))return false;
  for(var w:server.method_3738())if(w!=world&&w.method_14190(r.marker)!=null)return false;
  // Read-only: no marker factory, spawn, world write, or install command.
  if(!p.equals(CorrectedCaptureNurseryPlacement.physical(world,r.site))||!marker(r,m)||!r.equals(row(r.site))||!send(r,p))return false;
  reboundObserved.put(r.site,now);tickets.finish(r.marker);return true;
 }
 public void tick(MinecraftServer s,CorrectedProfessionEconomyUnit unit,CorrectedWoodlandRuntimeComposition.Token token){if(s!=server||unit==null||token==null||!token.current(s,fence.scope())||active!=null&&active!=token)return;active=token;long now=world.method_8510();if(refresh==Long.MIN_VALUE||now-refresh>=5){prepared.queue(()->{prepared.drain();prepared.refresh(now);});refresh=now;}tickets.timeout(now);if(!current()){tickets.close();return;}if(scan!=Long.MIN_VALUE&&now-scan<5)return;scan=now;
  for(var c:CorrectedCaptureNurseryPlacement.SITES){var r=row(c.id());if(r==null)continue;var survey=NativeCaptureNurserySite.survey(c.id());if(survey==null)continue;var geometry=CorrectedCaptureNurseryHarvestObserver.marker(c);if(geometry==null)continue;int cx=(int)Math.floor(geometry.x())>>4,cz=(int)Math.floor(geometry.z())>>4;boolean loaded=world.method_8398().method_12123(cx,cz);if("REBIND".equals(r.state)){if(loaded&&rebind(r,now))return;if(!loaded&&!tickets.any()&&r.ticketRadius==CorrectedCaptureNurseryRebindTickets.requiredRadius()&&NativeCaptureStockReceipt.hash(r.ticketProof)&&ticketAttempted.add(r.marker))tickets.start(r.marker,cx,cz,r.ticketRadius,now);continue;}if(!loaded)continue;tickets.finish(r.marker);if("READY".equals(r.state)&&!attempted.containsKey(c.id())&&CorrectedCaptureNurseryPlacement.preflight(world,c.id())!=null){CorrectedCaptureNurseryProtection.install(world,c.id());return;}}
 }
 private void closeTickets(){tickets.close();}
 @Override public void close(){closeTickets();prepared.close();}
 public boolean exactRetainedMarker(String site,class_8150 marker){var r=row(site);return current()&&r!=null&&"INSTALLED".equals(r.state)&&CorrectedCaptureNurseryPlacement.physical(world,site)!=null&&marker(r,marker);}
 public List<class_8150> loadedMarkers(){if(!current())return List.of();var out=new ArrayList<class_8150>();for(var c:CorrectedCaptureNurseryPlacement.SITES){var r=row(c.id());if(r!=null&&"INSTALLED".equals(r.state)&&world.method_14190(r.marker) instanceof class_8150 m&&marker(r,m))out.add(m);}return List.copyOf(out);}
}
