package origins.nativeproof;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;
/** Actual detached fixture JAR bytes and adapter report, signed via real
 * test-local Ed25519 operator. No production successor artifact or boot. */
public final class Full43RuntimeCodeWitnessTest{
 private static UUID u(int n){return new UUID(0,n);}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 private static void refuse(Throw t)throws Exception{try{t.run();throw new AssertionError("expected code witness denial");}catch(java.io.IOException|GeneralSecurityException|IllegalArgumentException expected){}}
 @FunctionalInterface interface Throw{void run()throws Exception;}
 private static byte[] sign(KeyPair p,byte[] raw)throws Exception{var s=Signature.getInstance("Ed25519");s.initSign(p.getPrivate());s.update(raw);return s.sign();}
 private static void put(ZipOutputStream out,String n,byte[] bytes)throws Exception{out.putNextEntry(new ZipEntry(n));out.write(bytes);out.closeEntry();}
 public static void main(String[] args)throws Exception{
  Path t=Files.createTempDirectory("origins-corrected-code-witness-");
  try{
   Path root=Files.createDirectory(t.resolve("world"));Files.createDirectory(root.resolve("region"));Files.createDirectory(root.resolve("datapacks"));
   for(boolean woodland:new boolean[]{false,true}){
    String profile=woodland?"WOODLAND_43_CORE_OFF":"PITH_43_CORE_OFF";String stage=woodland?Woodland43NativeRoster.REVIEW_STAGE:Full43NativeRoster.REVIEW_STAGE;
    Map<String,String> pins=woodland?Woodland43NativeRoster.PINS:Full43NativeRoster.PINS;
    Map<String,Object> scope=woodland?Woodland43NativeScope.exact(u(1),u(2)).fields():Full43NativeScope.exact(u(1),u(2)).fields();
    var adapters=new TreeMap<String,String>();int i=1;for(String k:new TreeSet<>(Full43RuntimeCodeWitness.ADAPTERS))adapters.put(k,String.format("%064x",i++));
    byte[] report=FiftyRegionalAdmission.canonical(List.of(Full43RuntimeCodeWitness.ADAPTER_DOMAIN,Map.of("profile",profile,"reviewStage",stage,"sourcePins",pins,"adapters",adapters,"state","SOURCE_REVIEW_ONLY","nativeGameplay","UNPROVEN")));Path a=t.resolve(profile+".json");Files.write(a,report);
    String ar=ModeV2DeploymentPermit.digest(report);byte[] marker=FiftyRegionalAdmission.canonical(List.of(Full43RuntimeCodeWitness.MARKER_DOMAIN,Map.of("profile",profile,"reviewStage",stage,"sourcePins",pins,"adapterReviewSha",ar,"state","OFF_CANDIDATE_ONLY")));
    Path jar=t.resolve(profile+".jar");try(var out=new ZipOutputStream(Files.newOutputStream(jar))){put(out,Full43RuntimeCodeWitness.MARKER,marker);put(out,"fabric.mod.json",("{\"id\":\""+(woodland?"origins-woodland43-private":"origins-pith43-private")+"\",\"environment\":\"server\",\"version\":\"0.0.0-off\"}").getBytes(java.nio.charset.StandardCharsets.UTF_8));}
    String j=ModeV2DeploymentPermit.digest(Files.readAllBytes(jar));var order=new ArrayList<String>();order.add("vanilla");order.addAll(Full43NativeRoster.FILES);long now=java.time.Instant.now().getEpochSecond();
    var f=Map.ofEntries(Map.entry("scope",scope),Map.entry("sourcePins",pins),Map.entry("boot",FiftyRegionalAdmission.hex(u(3))),Map.entry("candidateRuntimeSha",j),Map.entry("adapterReviewSha",ar),Map.entry("root",ModeV2DeploymentPermit.directory(root,false).fields()),Map.entry("providerDir",ModeV2DeploymentPermit.directory(root.resolve("datapacks"),false).fields()),Map.entry("regionDir",ModeV2DeploymentPermit.directory(root.resolve("region"),false).fields()),Map.entry("orderedEnabled",order),Map.entry("issued",now-1),Map.entry("expires",now+100),Map.entry("purpose",woodland?Woodland43NativeDeploymentPrerequisite.PURPOSE:Full43NativeDeploymentPrerequisite.PURPOSE));
    byte[] raw=FiftyRegionalAdmission.canonical(List.of(woodland?Woodland43NativeDeploymentPrerequisite.DOMAIN:Full43NativeDeploymentPrerequisite.DOMAIN,f));var op=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();var sig=sign(op,raw);
    if(woodland){
     var permit=Woodland43NativeDeploymentPrerequisite.verify(root,raw,sig,op.getPublic().getEncoded(),now);var witness=Full43RuntimeCodeWitness.verify(permit,jar,a);yes(witness.matches(permit)&&!witness.matchesActualClassOrigin(Full43RuntimeCodeWitnessTest.class));
     Files.write(a,new byte[]{1},StandardOpenOption.TRUNCATE_EXISTING);refuse(()->Full43RuntimeCodeWitness.verify(permit,jar,a));
    }else{
     var permit=Full43NativeDeploymentPrerequisite.verify(root,raw,sig,op.getPublic().getEncoded(),now);var witness=Full43RuntimeCodeWitness.verify(permit,jar,a);yes(witness.matches(permit)&&!witness.matchesActualClassOrigin(Full43RuntimeCodeWitnessTest.class));
     Files.write(jar,new byte[]{1},StandardOpenOption.TRUNCATE_EXISTING);refuse(()->Full43RuntimeCodeWitness.verify(permit,jar,a));
    }
   }
  }finally{try(var walk=Files.walk(t)){for(var p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  System.out.println("PASS actual detached signed Pith/Woodland runtime JAR+adapter bytes and distinct profile markers, changed JAR/report or wrong loaded class origin refused; no native activation");
 }
}
