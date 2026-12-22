package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.util.*;
/** Detached actual Ed25519, POSIX path, exclusive boot claim, no game/entry
 * registration. Test-local synthetic keys are never production credentials. */
public final class ModeV2DeploymentPermitTest {
 private static UUID u(int n){return new UUID(0,n);}
 private static void yes(boolean v){if(!v)throw new AssertionError();}
 private static void fail(RunnableThrow r)throws Exception{try{r.run();throw new AssertionError("expected independent denial");}catch(java.io.IOException|GeneralSecurityException|IllegalArgumentException expected){}}
 @FunctionalInterface private interface RunnableThrow{void run()throws Exception;}
 private static void file(Path p,byte[] bytes)throws Exception{Files.write(p,bytes,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);Files.setPosixFilePermissions(p,ModeV2DeploymentPermit.FILE_MODE);}
 private static void replace(Path p,byte[] bytes)throws Exception{Files.write(p,bytes,StandardOpenOption.TRUNCATE_EXISTING);}
 private static byte[] sign(KeyPair p,byte[] raw)throws Exception{var s=Signature.getInstance("Ed25519");s.initSign(p.getPrivate());s.update(raw);return s.sign();}
 private static void emit(Path temp,Path jar)throws Exception{
  Path root=Files.createDirectory(temp.resolve("config"),PosixFilePermissions.asFileAttribute(ModeV2DeploymentPermit.DIR_MODE)),world=Files.createDirectory(temp.resolve("world"));
  var op=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();file(temp.resolve("operator.pub"),op.getPublic().getEncoded());
  var dirs=new TreeMap<String,Object>();for(String n:ModeV2DeploymentPermit.DIRS)dirs.put(n,ModeV2DeploymentPermit.directory(Files.createDirectory(root.resolve(n),PosixFilePermissions.asFileAttribute(ModeV2DeploymentPermit.DIR_MODE)),true).fields());
  int seed=1;var hashes=new TreeMap<String,Object>();for(String n:new TreeSet<>(ModeV2DeploymentPermit.KEYS)){var key=new byte[32];Arrays.fill(key,(byte)seed++);file(root.resolve("keys").resolve(n+".key"),key);hashes.put(n,ModeV2DeploymentPermit.digest(key));}
  long now=java.time.Instant.now().getEpochSecond();var sc=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);String jarSha=ModeV2DeploymentPermit.digest(Files.readAllBytes(jar));
  var fields=Map.ofEntries(Map.entry("scope",sc.fields()),Map.entry("boot",FiftyRegionalAdmission.hex(u(3))),Map.entry("activeRuntime","b".repeat(64)),Map.entry("runtimeJarSha",jarSha),Map.entry("worldRoot",ModeV2DeploymentPermit.directory(world,false).fields()),Map.entry("configRoot",ModeV2DeploymentPermit.directory(root,true).fields()),Map.entry("directories",dirs),Map.entry("keyHashes",hashes),Map.entry("issued",now-1),Map.entry("expires",now+120),Map.entry("purpose","PRIVATE_AUTHENTICATED_MODE_V2_ONLY"));
  byte[] raw=FiftyRegionalAdmission.canonical(List.of(ModeV2DeploymentPermit.DOMAIN,fields));file(root.resolve("deployment.json"),raw);file(root.resolve("deployment.sig"),sign(op,raw));
 }
 public static void main(String[] args)throws Exception{
  if(args.length==3&&args[0].equals("emit")){emit(Path.of(args[1]),Path.of(args[2]));return;}
  if(args.length==1&&args[0].equals("probe-on")){yes(new ModeV2DeploymentMixinPlugin().shouldApplyMixin("test","test"));System.out.println("PASS actual code-source JAR plus independent signed permit enables staged Mixin gate only");return;}
  if(args.length==1&&args[0].equals("probe-off")){yes(!new ModeV2DeploymentMixinPlugin().shouldApplyMixin("test","test"));System.out.println("PASS actual staged Mixin gate refuses tampered operator signature");return;}
  System.clearProperty(ModeV2DeploymentPermit.FLAG);
  yes(ModeV2DeploymentPermit.fromProperties()==null&&!new ModeV2DeploymentMixinPlugin().shouldApplyMixin("unrelated","unrelated"));new ModeV2FabricEntrypoint().onInitialize();
  Path temp=Files.createTempDirectory("origins-mode-v2-deployment-test-");
  try{
   Path root=Files.createDirectory(temp.resolve("config"),PosixFilePermissions.asFileAttribute(ModeV2DeploymentPermit.DIR_MODE)),world=Files.createDirectory(temp.resolve("world"));
   var op=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();Path pub=temp.resolve("operator.pub");file(pub,op.getPublic().getEncoded());
   var dirs=new TreeMap<String,Object>();for(String n:ModeV2DeploymentPermit.DIRS){var d=Files.createDirectory(root.resolve(n),PosixFilePermissions.asFileAttribute(ModeV2DeploymentPermit.DIR_MODE));dirs.put(n,ModeV2DeploymentPermit.directory(d,true).fields());}
   int seed=1;var hashes=new TreeMap<String,Object>();for(String n:new TreeSet<>(ModeV2DeploymentPermit.KEYS)){var raw=new byte[32];Arrays.fill(raw,(byte)seed++);file(root.resolve("keys").resolve(n+".key"),raw);hashes.put(n,ModeV2DeploymentPermit.digest(raw));}
   long now=1000;var sc=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);var jar=temp.resolve("fake.jar");file(jar,new byte[]{1,2,3});var jarSha=ModeV2DeploymentPermit.digest(Files.readAllBytes(jar));yes(ModeV2DeploymentPermit.matchesJar(jar,jarSha)&&!ModeV2DeploymentPermit.matchesJar(jar,"a".repeat(64)));
   var fields=new TreeMap<String,Object>();fields.put("scope",sc.fields());fields.put("boot",FiftyRegionalAdmission.hex(u(3)));fields.put("activeRuntime","b".repeat(64));fields.put("runtimeJarSha",jarSha);fields.put("worldRoot",ModeV2DeploymentPermit.directory(world,false).fields());fields.put("configRoot",ModeV2DeploymentPermit.directory(root,true).fields());fields.put("directories",dirs);fields.put("keyHashes",hashes);fields.put("issued",now-1);fields.put("expires",now+60);fields.put("purpose","PRIVATE_AUTHENTICATED_MODE_V2_ONLY");
   byte[] raw=FiftyRegionalAdmission.canonical(List.of(ModeV2DeploymentPermit.DOMAIN,fields)),tag=sign(op,raw);file(root.resolve("deployment.json"),raw);file(root.resolve("deployment.sig"),tag);
   var p=ModeV2DeploymentPermit.read(root,world,pub,now);var cache=new ModeV2ControlCache(sc,u(3),p.key("epoch"));yes(cache.bindDeployment(()->false)&&!cache.bindDeployment(()->true)&&cache.bindNativeThread());yes(p.scope().equals(sc)&&p.boot().equals(u(3))&&p.keys().size()==20&&p.current(now)&&!p.current(now+61));
   fail(()->ModeV2DeploymentPermit.read(root,world,pub,now+61));
   byte[] bad=tag.clone();bad[0]^=1;replace(root.resolve("deployment.sig"),bad);fail(()->ModeV2DeploymentPermit.read(root,world,pub,now));replace(root.resolve("deployment.sig"),tag);
   Path alt=Files.createDirectory(temp.resolve("other-world"));fail(()->ModeV2DeploymentPermit.read(root,alt,pub,now));
   var stageKey=root.resolve("keys/stage.key");byte[] actual=Files.readAllBytes(stageKey);replace(stageKey,new byte[32]);fail(()->ModeV2DeploymentPermit.read(root,world,pub,now));replace(stageKey,actual);
   // Real boot claim uses wall time and immutable atomic link. Resign test
   // fixture to current clock; no Fabric server and no ready token available.
   long real=java.time.Instant.now().getEpochSecond();fields.put("issued",real-1);fields.put("expires",real+60);raw=FiftyRegionalAdmission.canonical(List.of(ModeV2DeploymentPermit.DOMAIN,fields));replace(root.resolve("deployment.json"),raw);replace(root.resolve("deployment.sig"),sign(op,raw));
   var live=ModeV2DeploymentPermit.read(root,world,pub,real);yes(ModeV2DeploymentPermit.directoriesCurrent(live));var boot=ModeV2BootAudit.claim(live);yes(boot!=null);fail(()->ModeV2BootAudit.claim(live));fail(()->boot.ready(null));
   replace(stageKey,new byte[32]);yes(!ModeV2DeploymentPermit.directoriesCurrent(live));replace(stageKey,actual);
   try(var ls=Files.list(root.resolve("ready"))){yes(ls.count()==1);}
  }finally{try(var walk=Files.walk(temp)){for(var p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  System.out.println("PASS detached Ed25519 exact deployment, scope/expiry/key/path refusals, immutable exclusive boot claim, OFF entry/Mixin gate; no native server or registration");
 }
}
