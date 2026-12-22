package origins.nativeproof;

import com.google.gson.*;
import java.io.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.time.Instant;
import java.util.*;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;

/** Independent operator Ed25519 deployment gate; no default keys/scope,
 * native game API, writes, config creation, or implicit approval. */
final class ModeV2DeploymentPermit {
 static final String DOMAIN="ORIGINS-STAGE33-MODE-V2-PRIVATE-DEPLOYMENT-V1";
 static final String FLAG="origins.modev2.private";
 static final Set<String> KEYS=Set.of("native","regional","ordinaryOutcome","captureOutcome","lifecycleAck","ledgerAck","miss","ordinaryFlush","captureFlush","removal","restart","debit","preview","onlineStore","stage","scheduler","ball","witness","epoch","ready");
 static final Set<String> DIRS=Set.of("control","source","evidence","ready","keys");
 static final Set<String> PRIVATE_FIELDS=Set.of("scope","boot","activeRuntime","runtimeJarSha","worldRoot","configRoot","directories","keyHashes","issued","expires","purpose");
 static final Set<PosixFilePermission> DIR_MODE=PosixFilePermissions.fromString("rwx------"),FILE_MODE=PosixFilePermissions.fromString("rw-------");
 record Identity(String pathSha,String device,String inode){
  Map<String,Object> fields(){return Map.of("pathSha",pathSha,"device",device,"inode",inode);}
  boolean valid(){return FiftyRegionalAdmission.digest(pathSha)&&device.matches("[0-9]{1,24}")&&inode.matches("[0-9]{1,24}");}
 }
 record Approved(FiftyRegionalAdmission.Scope scope,UUID boot,String activeRuntime,String runtimeJarSha,Path root,Path world,Identity worldIdentity,Identity configIdentity,Map<String,Identity> identities,Map<String,SecretKey> keys,long issued,long expires,String permitSha,Path operatorKey,String operatorSha,String signatureSha){
  Approved{identities=Map.copyOf(identities);keys=Map.copyOf(keys);}
  SecretKey key(String n){return keys.get(n);}
  Path dir(String n){return root.resolve(n);}
  boolean current(long now){return issued<=now&&now<=expires;}
  boolean current(){return current(Instant.now().getEpochSecond());}
 }
 static boolean enabled(){return "true".equals(System.getProperty(FLAG));}
 static Approved fromProperties()throws Exception{
  if(!enabled())return null;
  String base=System.getProperty("origins.modev2.config"),world=System.getProperty("origins.modev2.world"),pub=System.getProperty("origins.modev2.operatorKey");
  if(base==null||world==null||pub==null)return null;
  return read(Path.of(base),Path.of(world),Path.of(pub),Instant.now().getEpochSecond());
 }
 static Identity directory(Path p,boolean privateMode)throws Exception{
  if(p==null||!p.isAbsolute()||!p.equals(p.toRealPath())||!Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS))throw new IOException("canonical actual deployment directory required");
  var a=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(a.fileKey()==null||privateMode&&!a.permissions().equals(DIR_MODE))throw new IOException("private deployment directory required");
  return new Identity(FiftyStage33NativeInventory.sha(p.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8)),String.valueOf(Files.getAttribute(p,"unix:dev",LinkOption.NOFOLLOW_LINKS)),String.valueOf(Files.getAttribute(p,"unix:ino",LinkOption.NOFOLLOW_LINKS)));
 }
 static byte[] file(Path p,int limit,boolean privateMode,UserPrincipal owner)throws IOException{
  if(p==null||!p.isAbsolute()||!p.equals(p.toRealPath()))throw new IOException("canonical deployment file required");
  var a=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.isRegularFile()||a.fileKey()==null||a.size()<1||a.size()>limit||((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1||privateMode&&!a.permissions().equals(FILE_MODE)||owner!=null&&!a.owner().equals(owner))throw new IOException("wrong private deployment file");
  byte[] raw;try(var in=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)){raw=in.readNBytes(limit+1);}
  var b=Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(raw.length!=a.size()||!a.fileKey().equals(b.fileKey())||!a.lastModifiedTime().equals(b.lastModifiedTime())||!a.permissions().equals(b.permissions())||a.size()!=b.size())throw new IOException("deployment file changed");
  return raw;
 }
 static String digest(byte[] raw)throws GeneralSecurityException{return FiftyStage33NativeInventory.sha(raw);}
 static Identity identity(JsonObject v){
  exact(v,Set.of("pathSha","device","inode"));var i=new Identity(str(v,"pathSha"),str(v,"device"),str(v,"inode"));if(!i.valid())throw new IllegalArgumentException("wrong deployment identity");return i;
 }
 static void exact(JsonObject x,Set<String> keys){if(x==null||!x.keySet().equals(keys))throw new IllegalArgumentException("wrong exact deployment fields");}
 static String str(JsonObject x,String k){var v=x.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException("wrong field type");return v.getAsString();}
 static long num(JsonObject x,String k){var v=x.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.toString().matches("[0-9]{1,18}"))throw new IllegalArgumentException("wrong clock");return v.getAsLong();}
 static UUID uid(JsonObject x,String k){String r=str(x,k);if(!r.matches("[0-9a-f]{32}"))throw new IllegalArgumentException("wrong UUID");return UUID.fromString(r.replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));}
 static FiftyRegionalAdmission.Scope scope(JsonObject s){
  exact(s,Set.of("deployment","world","archive","policy","stage","packset"));var out=new FiftyRegionalAdmission.Scope(uid(s,"deployment"),uid(s,"world"),str(s,"archive"),str(s,"policy"),str(s,"stage"),str(s,"packset"));
  if(!out.exact())throw new IllegalArgumentException("wrong pinned deployment scope");return out;
 }
 static Approved read(Path base,Path world,Path operatorKey,long now)throws Exception{
  var config=directory(base,true);var worldId=directory(world,false);
  if(world.startsWith(base)||base.startsWith(world)||operatorKey.startsWith(base)||operatorKey.startsWith(world))throw new IOException("separate operator key and independent private source roots required");
  var owner=Files.getOwner(base,LinkOption.NOFOLLOW_LINKS);
  byte[] pub=file(operatorKey,256,false,null);var key=KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(pub));
  byte[] raw=file(base.resolve("deployment.json"),32768,true,owner),signature=file(base.resolve("deployment.sig"),64,true,owner);
  var verifier=Signature.getInstance("Ed25519");verifier.initVerify(key);verifier.update(raw);if(signature.length!=64||!verifier.verify(signature))throw new GeneralSecurityException("independent deployment signature refused");
  var doc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII));if(!doc.isJsonArray())throw new IllegalArgumentException("wrong deployment document");var arr=doc.getAsJsonArray();
  if(arr.size()!=2||!arr.get(0).isJsonPrimitive()||!DOMAIN.equals(arr.get(0).getAsString())||!arr.get(1).isJsonObject())throw new IllegalArgumentException("wrong deployment domain");
  var m=arr.get(1).getAsJsonObject();exact(m,PRIVATE_FIELDS);var sc=scope(m.getAsJsonObject("scope"));var boot=uid(m,"boot");long issued=num(m,"issued"),expires=num(m,"expires");
  String runtime=str(m,"activeRuntime"),jar=str(m,"runtimeJarSha");
  if(!FiftyRegionalAdmission.real(boot)||boot.equals(sc.world())||boot.equals(sc.deployment())||!FiftyRegionalAdmission.digest(runtime)||!FiftyRegionalAdmission.digest(jar)||Set.of(sc.archive(),sc.policy(),sc.stage(),sc.packset(),"0".repeat(64)).contains(runtime)||!str(m,"purpose").equals("PRIVATE_AUTHENTICATED_MODE_V2_ONLY")||issued>now||now>expires||expires-issued>14400)throw new GeneralSecurityException("wrong exact independently signed deployment");
  if(!config.equals(identity(m.getAsJsonObject("configRoot")))||!worldId.equals(identity(m.getAsJsonObject("worldRoot"))))throw new IOException("signed deployment path identity mismatch");
  var dirs=m.getAsJsonObject("directories");exact(dirs,DIRS);var actual=new HashMap<String,Identity>();
  for(String n:DIRS){
   Path p=base.resolve(n);var id=directory(p,true);
   if(!Files.getOwner(p,LinkOption.NOFOLLOW_LINKS).equals(owner)||!id.equals(identity(dirs.getAsJsonObject(n))))throw new IOException("wrong independent deployment directory");
   actual.put(n,id);
  }
  if(new HashSet<>(actual.values()).size()!=DIRS.size())throw new IOException("aliased runtime directory");
  var keyHashes=m.getAsJsonObject("keyHashes");exact(keyHashes,KEYS);var keys=new HashMap<String,SecretKey>();var seen=new HashSet<String>();
  try(var ls=Files.list(base.resolve("keys"))){if(!ls.map(x->x.getFileName().toString()).collect(java.util.stream.Collectors.toSet()).equals(KEYS.stream().map(n->n+".key").collect(java.util.stream.Collectors.toSet())))throw new IOException("wrong exact key roster");}
  for(String n:KEYS){byte[] b=file(base.resolve("keys").resolve(n+".key"),32,true,owner);var h=digest(b);if(b.length!=32||Arrays.equals(b,new byte[32])||!h.equals(str(keyHashes,n))||!seen.add(h))throw new GeneralSecurityException("distinct pinned runtime key required");keys.put(n,new SecretKeySpec(b,"HmacSHA256"));Arrays.fill(b,(byte)0);}
  var canonDirs=new TreeMap<String,Object>();actual.forEach((n,id)->canonDirs.put(n,id.fields()));var canonKeys=new TreeMap<String,Object>();for(String n:KEYS)canonKeys.put(n,str(keyHashes,n));
  byte[] canonical=FiftyRegionalAdmission.canonical(List.of(DOMAIN,Map.ofEntries(Map.entry("scope",sc.fields()),Map.entry("boot",FiftyRegionalAdmission.hex(boot)),Map.entry("activeRuntime",runtime),Map.entry("runtimeJarSha",jar),Map.entry("worldRoot",worldId.fields()),Map.entry("configRoot",config.fields()),Map.entry("directories",canonDirs),Map.entry("keyHashes",canonKeys),Map.entry("issued",issued),Map.entry("expires",expires),Map.entry("purpose","PRIVATE_AUTHENTICATED_MODE_V2_ONLY"))));
  if(!Arrays.equals(raw,canonical))throw new GeneralSecurityException("noncanonical deployment payload");
  if(!worldId.equals(directory(world,false))||!config.equals(directory(base,true)))throw new IOException("root replaced during deployment review");
  for(String n:DIRS)if(!actual.get(n).equals(directory(base.resolve(n),true)))throw new IOException("deployment directory replaced");
  return new Approved(sc,boot,runtime,jar,base,world,worldId,config,actual,keys,issued,expires,digest(raw),operatorKey,digest(pub),digest(signature));
 }
 static boolean directoriesCurrent(Approved p){
  try{if(!p.current()||!p.configIdentity().equals(directory(p.root(),true))||!p.worldIdentity().equals(directory(p.world(),false)))return false;
   for(String n:DIRS)if(!p.identities().get(n).equals(directory(p.dir(n),true)))return false;
   var owner=Files.getOwner(p.root(),LinkOption.NOFOLLOW_LINKS);
   if(!p.permitSha().equals(digest(file(p.root().resolve("deployment.json"),32768,true,owner)))||!p.signatureSha().equals(digest(file(p.root().resolve("deployment.sig"),64,true,owner)))||!p.operatorSha().equals(digest(file(p.operatorKey(),256,false,null))))return false;
   for(String n:KEYS)if(!MessageDigest.isEqual(p.key(n).getEncoded(),file(p.dir("keys").resolve(n+".key"),32,true,owner)))return false;
   return true;
  }catch(Exception denied){return false;}
 }
 static boolean matchesJar(Path jar,String sha){
  try{
   if(jar==null||!jar.isAbsolute()||!jar.equals(jar.toRealPath())||!Files.isRegularFile(jar,LinkOption.NOFOLLOW_LINKS)||!FiftyRegionalAdmission.digest(sha))return false;
   var a=Files.readAttributes(jar,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);var md=MessageDigest.getInstance("SHA-256");
   try(var in=Files.newInputStream(jar,LinkOption.NOFOLLOW_LINKS);var stream=new DigestInputStream(in,md)){stream.transferTo(OutputStream.nullOutputStream());}
   var b=Files.readAttributes(jar,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   return a.fileKey()!=null&&a.fileKey().equals(b.fileKey())&&a.size()==b.size()&&a.lastModifiedTime().equals(b.lastModifiedTime())&&sha.equals(HexFormat.of().formatHex(md.digest()));
  }catch(Exception denied){return false;}
 }
 private ModeV2DeploymentPermit(){}
}
