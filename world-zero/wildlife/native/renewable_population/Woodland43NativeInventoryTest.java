package origins.nativeproof;
import java.nio.file.*;
import java.security.*;
import java.util.*;
/** Actual detached Woodland + unchanged 44 data source files; no native game. */
public final class Woodland43NativeInventoryTest {
 private static UUID u(int n){return new UUID(0,n);}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 private static void refuse(Throws t)throws Exception{try{t.run();throw new AssertionError("expected exact review refusal");}catch(java.io.IOException|GeneralSecurityException|IllegalArgumentException denied){}}
 @FunctionalInterface interface Throws{void run()throws Exception;}
 private static byte[] sign(KeyPair p,byte[] raw)throws Exception{var s=Signature.getInstance("Ed25519");s.initSign(p.getPrivate());s.update(raw);return s.sign();}
 private static Map<String,Object> fields(Path root,Map<String,Object> scope,Map<String,String> pins,List<String> order,long now,String purpose)throws Exception{
  return new TreeMap<>(Map.ofEntries(Map.entry("scope",scope),Map.entry("sourcePins",pins),Map.entry("boot",FiftyRegionalAdmission.hex(u(3))),Map.entry("candidateRuntimeSha","a".repeat(64)),Map.entry("adapterReviewSha","b".repeat(64)),Map.entry("root",ModeV2DeploymentPermit.directory(root,false).fields()),Map.entry("providerDir",ModeV2DeploymentPermit.directory(root.resolve("datapacks"),false).fields()),Map.entry("regionDir",ModeV2DeploymentPermit.directory(root.resolve("region"),false).fields()),Map.entry("orderedEnabled",order),Map.entry("issued",now-1),Map.entry("expires",now+100),Map.entry("purpose",purpose)));
 }
 private static Woodland43NativeDeploymentPrerequisite.Permit verify(Path root,Map<String,Object> f,KeyPair op,long now)throws Exception{
  byte[] raw=FiftyRegionalAdmission.canonical(List.of(Woodland43NativeDeploymentPrerequisite.DOMAIN,f));return Woodland43NativeDeploymentPrerequisite.verify(root,raw,sign(op,raw),op.getPublic().getEncoded(),now);
 }
 public static void main(String[] args)throws Exception{
  var w=Woodland43NativeScope.exact(u(1),u(2));var p=Full43NativeScope.exact(u(1),u(2));
  yes(w.exact()&&p.exact()&&!w.reviewStage().equals(p.reviewStage())&&!w.geometry().equals(p.geometry())&&w.providerPackset().equals(p.providerPackset()));
  yes(!new Woodland43NativeScope(u(1),u(2),p.reviewStage(),p.composed(),p.geometry(),p.providerPackset()).exact());
  yes(!new Full43NativeScope(u(1),u(2),w.reviewStage(),w.providerSourceReview(),w.geometry(),w.providerPackset()).exact());
  yes(!new FiftyRegionalAdmission.Scope(u(1),u(2),w.geometry(),FiftyStage33Roster.POLICY,w.reviewStage(),w.providerPackset()).exact());
  yes(Woodland43NativeRoster.REVIEW_STAGE.equals(ModeV2DeploymentPermit.digest(FiftyRegionalAdmission.canonical(List.of(Woodland43NativeRoster.DOMAIN,Woodland43NativeRoster.PINS)))));
  var regions=new TreeMap<String,Object>();Woodland43NativeRoster.REGIONS.forEach((n,h)->regions.put("region/"+n,h));yes(regions.size()==84&&Woodland43NativeRoster.PINS.get("geometryRegions").equals(ModeV2DeploymentPermit.digest(FiftyRegionalAdmission.canonical(regions))));
  if(args.length==0){System.out.println("PASS distinct Woodland/Pith/historical native review scope and exact 84 region pins (no artifact supplied)");return;}
  if(args.length!=1)throw new IllegalArgumentException("one detached root");Path root=Path.of(args[0]).toRealPath();
  var actual=Full43NativeInventory.scanWoodlandInitialOffThread(root);yes(actual.initialDiskStillExact()&&actual.providers()==43&&actual.sourcePacks()==44&&actual.initialRegions()==84&&actual.reviewStage().equals(w.reviewStage())&&actual.initialGeometry().equals(w.geometry()));
  refuse(()->Full43NativeInventory.scanInitialOffThread(root));
  var order=new ArrayList<String>();order.add("vanilla");order.add("cobblemon");order.addAll(Full43NativeRoster.FILES);
  var op=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();long now=java.time.Instant.now().getEpochSecond();
  var f=fields(root,w.fields(),Woodland43NativeRoster.PINS,order,now,Woodland43NativeDeploymentPrerequisite.PURPOSE);var permit=verify(root,f,op,now);yes(actual.matchesWoodland(permit)&&permit.scope().equals(w));
  var wrong=new TreeMap<>(f);wrong.put("scope",p.fields());refuse(()->verify(root,wrong,op,now));
  var pf=fields(root,p.fields(),Full43NativeRoster.PINS,order,now,Full43NativeDeploymentPrerequisite.PURPOSE);byte[] pr=FiftyRegionalAdmission.canonical(List.of(Full43NativeDeploymentPrerequisite.DOMAIN,pf));var pith=Full43NativeDeploymentPrerequisite.verify(root,pr,sign(op,pr),op.getPublic().getEncoded(),now);yes(!actual.matches(pith)&&Full43NativeInventory.monitorOffThread(true,actual,pith)==null);
  Path art=root.resolve("datapacks/ORIGINS-New-Art-Overlay.zip");Files.write(art,new byte[]{1},StandardOpenOption.CREATE_NEW);refuse(()->Full43NativeInventory.scanWoodlandInitialOffThread(root));Files.delete(art);
  yes(Full43NativeInventory.observeWoodlandLoadedReadOnly(null,null,actual,permit)==null);
  try(var monitor=Full43NativeInventory.monitorWoodlandOffThread(true,actual,permit)){yes(monitor!=null);}
  yes(!actual.initialDiskStillExact());
  System.out.println("PASS actual Woodland 84 regions with separate core + 43 exact providers; signed distinct scope, Pith/historical and unreviewed art overlay refusal; no native server or host");
 }
}
