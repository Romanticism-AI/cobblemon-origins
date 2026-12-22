package origins.nativeproof;
import java.io.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import net.minecraft.class_3218;
import net.minecraft.class_5218;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;

/** Exact read-only initial region bytes and continuously pinned 43 provider
 * file identity/actual native loaded registry. Never installs/enables packs,
 * reloads resources, writes world files, or arms any native host. */
public final class Full43NativeInventory {
 record FileIdentity(Object key,long size,java.nio.file.attribute.FileTime modified,java.nio.file.attribute.FileTime changed){}
 record Directory(ModeV2DeploymentPermit.Identity id,Object key,UserPrincipal owner){}
 public static final class Witness{
  private final Path root, providers, regions;private final Directory rootId,providerId,regionId;
  private final Map<String,FileIdentity> providerFiles,regionFiles;
  private volatile long checked;private volatile boolean invalid;private final AtomicBoolean monitoring=new AtomicBoolean();private Object nativeResources;
  private Witness(Path root,Directory rootId,Directory p,Directory r,Map<String,FileIdentity> pf,Map<String,FileIdentity> rf){
   this.root=root;providers=root.resolve("datapacks");regions=root.resolve("region");this.rootId=rootId;providerId=p;regionId=r;providerFiles=Map.copyOf(pf);regionFiles=Map.copyOf(rf);checked=System.nanoTime();
  }
  public String providerSet(){return Full43NativeRoster.PINS.get("providerPackset");}
  public String initialGeometry(){return Full43NativeRoster.PINS.get("geometry");}
  public int providers(){return providerFiles.size()-1;}public int sourcePacks(){return providerFiles.size();}public int initialRegions(){return regionFiles.size();}
  /** Exact initial geometry only. Not a claim region files remain byte-exact
   * after normal Minecraft save. Provider refresh is separately continuous. */
  public boolean initialDiskStillExact(){try{return !invalid&&rootId.equals(directory(root))&&providerId.equals(directory(providers))&&regionId.equals(directory(regions))&&providerFiles.equals(scan(providers,providerId,Full43NativeRoster.ALL_FILES))&&regionFiles.equals(scan(regions,regionId,Full43NativeRoster.REGIONS));}catch(Exception denied){return false;}}
  void refreshProviders()throws Exception{
   if(invalid)throw new IOException("invalidated full43 witness");
   try{
    if(!rootId.equals(directory(root))||!providerId.equals(directory(providers))||!providerFiles.equals(scan(providers,providerId,Full43NativeRoster.ALL_FILES)))throw new IOException("full43 provider identity changed");
    checked=System.nanoTime();
   }catch(Exception denied){invalid=true;throw denied;}
  }
  boolean matches(Full43NativeDeploymentPrerequisite.Permit p){return p!=null&&p.root().equals(root)&&p.rootId().equals(rootId.id())&&p.providerId().equals(providerId.id())&&p.regionId().equals(regionId.id());}
  synchronized boolean nativeCurrent(MinecraftServer s){
   if(invalid||!monitoring.get()||!FiftyStage33NativeInventory.fresh(checked,System.nanoTime())||s==null||!s.method_18854()||!root.equals(s.method_27050(class_5218.field_24188).toAbsolutePath().normalize())||!providers.equals(s.method_27050(class_5218.field_24186).toAbsolutePath().normalize()))return false;
   Object resources=s.method_34864();if(resources==null)return false;
   if(nativeResources==null)nativeResources=resources;else if(nativeResources!=resources){invalid=true;return false;}return true;
  }
 }
 private static Directory directory(Path p)throws Exception{
  var id=ModeV2DeploymentPermit.directory(p,false);var a=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(a.fileKey()==null)throw new IOException("missing path identity");return new Directory(id,a.fileKey(),Files.getOwner(p,LinkOption.NOFOLLOW_LINKS));
 }
 private static FileIdentity identity(Path file,UserPrincipal owner)throws Exception{
  if(!file.equals(file.toRealPath()))throw new IOException("noncanonical full43 file");var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.isRegularFile()||a.fileKey()==null||a.size()<=0||!owner.equals(Files.getOwner(file,LinkOption.NOFOLLOW_LINKS))||((Number)Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)throw new IOException("wrong exact full43 file");
  return new FileIdentity(a.fileKey(),a.size(),a.lastModifiedTime(),(java.nio.file.attribute.FileTime)Files.getAttribute(file,"unix:ctime",LinkOption.NOFOLLOW_LINKS));
 }
 private static Set<String> names(Path d)throws IOException{try(var list=Files.list(d)){return Set.copyOf(list.map(n->n.getFileName().toString()).toList());}}
 private static String hash(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var s=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS);var in=new DigestInputStream(s,md)){in.transferTo(OutputStream.nullOutputStream());}return HexFormat.of().formatHex(md.digest());}
 private static Map<String,FileIdentity> scan(Path d,Directory exact,Map<String,String> expected)throws Exception{
  if(!exact.equals(directory(d))||!names(d).equals(expected.keySet()))throw new IOException("wrong exact full43 file roster");
  var out=new TreeMap<String,FileIdentity>();var unique=new HashSet<Object>();
  for(var e:expected.entrySet()){
   Path p=d.resolve(e.getKey());var a=identity(p,exact.owner());
   if(!unique.add(a.key())||!e.getValue().equals(hash(p))||!a.equals(identity(p,exact.owner())))throw new IOException("wrong full43 file hash or identity: "+e.getKey());out.put(e.getKey(),a);
  }
  if(!names(d).equals(expected.keySet())||!exact.equals(directory(d)))throw new IOException("full43 directory changed");
  for(var e:out.entrySet())if(!e.getValue().equals(identity(d.resolve(e.getKey()),exact.owner())))throw new IOException("full43 file changed after read");
  return Map.copyOf(out);
 }
 public static Witness scanInitialOffThread(Path root)throws Exception{
  var r=directory(root);Path p=root.resolve("datapacks"),g=root.resolve("region");var pd=directory(p);var gd=directory(g);
  var ps=scan(p,pd,Full43NativeRoster.ALL_FILES);var gs=scan(g,gd,Full43NativeRoster.REGIONS);
  if(!r.equals(directory(root))||!pd.equals(directory(p))||!gd.equals(directory(g)))throw new IOException("full43 root replaced");
  for(var e:ps.entrySet())if(!e.getValue().equals(identity(p.resolve(e.getKey()),pd.owner())))throw new IOException("provider changed during region read");
  for(var e:gs.entrySet())if(!e.getValue().equals(identity(g.resolve(e.getKey()),gd.owner())))throw new IOException("initial region changed");
  return new Witness(root,r,pd,gd,ps,gs);
 }
 public static final class Monitor implements AutoCloseable{
  private final AtomicBoolean stop=new AtomicBoolean();private final Thread thread;private final Witness witness;
  private Monitor(Witness w){witness=w;thread=new Thread(()->{while(!stop.get())try{w.refreshProviders();Thread.sleep(1000);}catch(InterruptedException denied){return;}catch(Exception|LinkageError denied){return;}},"origins-full43-provider-review");thread.setDaemon(true);}
  @Override public void close(){stop.set(true);witness.invalid=true;thread.interrupt();}
 }
 public static Monitor monitorOffThread(boolean requested,Witness witness,Full43NativeDeploymentPrerequisite.Permit permit){
  if(!requested||witness==null||!witness.matches(permit)||!permit.current()||!witness.initialDiskStillExact()||!witness.monitoring.compareAndSet(false,true))return null;
  var m=new Monitor(witness);m.thread.start();return m;
 }
 public static boolean exactOrder(Collection<String> available,Collection<String> enabled,List<String> actual,List<String> reviewed){
  if(available==null||enabled==null||actual==null||!Full43NativeDeploymentPrerequisite.exactOrder(reviewed)||!actual.equals(reviewed)||enabled.size()!=actual.size()||!new HashSet<>(enabled).equals(new HashSet<>(actual))||!new HashSet<>(available).containsAll(actual))return false;
  return available.stream().filter(n->n.startsWith("file/")).collect(java.util.stream.Collectors.toSet()).equals(Set.copyOf(Full43NativeRoster.FILES))&&actual.stream().filter(n->n.startsWith("file/")).toList().equals(Full43NativeRoster.FILES);
 }
 /** Opaque read-only actual native registry observation. No registration or
  * activation token, no authenticated client or native gameplay inferred. */
 public static final class LoadedWitness{
  private final Full43NativeScope scope;private final UUID boot;private final long tick;private final List<String> ordered;
  private LoadedWitness(Full43NativeDeploymentPrerequisite.Permit p,long tick,List<String> order){scope=p.scope();boot=p.boot();this.tick=tick;ordered=List.copyOf(order);}
  public Map<String,Object> fields(){return Map.of("scope",scope.fields(),"boot",FiftyRegionalAdmission.hex(boot),"tick",tick,"orderedEnabled",ordered,"observation","ZERO_CLIENT_NATIVE_PROVIDER_REGISTRY_ONLY");}
 }
 /** Exact legacy importer load gate remains at zero. Reading never
  * creates an objective or score, and never runs the historical importer. */
 public static boolean dormantCore(MinecraftServer s){
  try{if(s==null||!s.method_18854())return false;var board=s.method_3845();var objective=board.method_1170("owz_state");if(objective==null)return false;var value=board.method_55430(class_9015.method_55422("#build"),objective);return value!=null&&value.method_55397()==0;}
  catch(RuntimeException|LinkageError denied){return false;}
 }
 public static LoadedWitness observeLoadedReadOnly(MinecraftServer s,class_3218 w,Witness witness,Full43NativeDeploymentPrerequisite.Permit permit){
  try{
   if(witness==null||!witness.matches(permit)||!permit.current()||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||s.method_3788()!=0||!s.method_3760().method_14571().isEmpty()||!witness.nativeCurrent(s)||!dormantCore(s))return null;
   var m=s.method_3836();if(m==null)return null;long tick=w.method_8510();var ordered=m.method_14444().stream().map(x->x.method_14463()).toList();
   if(!exactOrder(m.method_29206(),m.method_29210(),ordered,permit.orderedEnabled())||!witness.nativeCurrent(s)||w.method_8510()!=tick||!dormantCore(s))return null;
   return new LoadedWitness(permit,tick,ordered);
  }catch(Exception|LinkageError denied){return null;}
 }
 private Full43NativeInventory(){}
}
