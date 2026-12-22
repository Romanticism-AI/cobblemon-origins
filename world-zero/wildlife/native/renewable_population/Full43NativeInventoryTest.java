package origins.nativeproof;
import java.nio.file.*;
import java.security.*;
import java.util.*;
/** Detached actual composed bytes only. No world boot or native registration. */
public final class Full43NativeInventoryTest {
 private static UUID u(int n){return new UUID(0,n);}
 private static void yes(boolean v){if(!v)throw new AssertionError();}
 private static void refuse(Throws t)throws Exception{try{t.run();throw new AssertionError("expected exact review refusal");}catch(java.io.IOException|GeneralSecurityException|IllegalArgumentException denied){}}
 @FunctionalInterface interface Throws{void run()throws Exception;}
 private static byte[] sign(KeyPair p,byte[] raw)throws Exception{var s=Signature.getInstance("Ed25519");s.initSign(p.getPrivate());s.update(raw);return s.sign();}
 private static Map<String,Object> payload(Path root,Full43NativeScope scope,List<String> order,long now)throws Exception{
  return new TreeMap<>(Map.ofEntries(Map.entry("scope",scope.fields()),Map.entry("sourcePins",Full43NativeRoster.PINS),Map.entry("boot",FiftyRegionalAdmission.hex(u(3))),Map.entry("candidateRuntimeSha","a".repeat(64)),Map.entry("adapterReviewSha","b".repeat(64)),Map.entry("root",ModeV2DeploymentPermit.directory(root,false).fields()),Map.entry("providerDir",ModeV2DeploymentPermit.directory(root.resolve("datapacks"),false).fields()),Map.entry("regionDir",ModeV2DeploymentPermit.directory(root.resolve("region"),false).fields()),Map.entry("orderedEnabled",order),Map.entry("issued",now-1),Map.entry("expires",now+100),Map.entry("purpose",Full43NativeDeploymentPrerequisite.PURPOSE)));
 }
 private static Full43NativeDeploymentPrerequisite.Permit verify(Path root,Map<String,Object> f,KeyPair k,long now)throws Exception{
  byte[] raw=FiftyRegionalAdmission.canonical(List.of(Full43NativeDeploymentPrerequisite.DOMAIN,f));return Full43NativeDeploymentPrerequisite.verify(root,raw,sign(k,raw),k.getPublic().getEncoded(),now);
 }
 public static void main(String[] args)throws Exception{
  yes(Full43NativeRoster.PROVIDERS.size()==43&&Full43NativeRoster.REGIONS.size()==84);
  yes(Full43NativeRoster.REVIEW_STAGE.equals(ModeV2DeploymentPermit.digest(FiftyRegionalAdmission.canonical(List.of(Full43NativeRoster.DOMAIN,Full43NativeRoster.PINS)))));
  yes(Full43NativeRoster.PINS.get("providerPackset").equals(ModeV2DeploymentPermit.digest(FiftyRegionalAdmission.canonical(Full43NativeRoster.PROVIDERS))));
  var regions=new TreeMap<String,Object>();Full43NativeRoster.REGIONS.forEach((n,h)->regions.put("region/"+n,h));yes(Full43NativeRoster.PINS.get("geometryRegions").equals(ModeV2DeploymentPermit.digest(FiftyRegionalAdmission.canonical(regions))));
  var scope=Full43NativeScope.exact(u(1),u(2));yes(scope.exact());
  yes(!new FiftyRegionalAdmission.Scope(u(1),u(2),scope.geometry(),FiftyStage33Roster.POLICY,scope.reviewStage(),scope.providerPackset()).exact());
  yes(!new Full43NativeScope(u(1),u(2),FiftyStage33Roster.STAGE,scope.composed(),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.PACKSET).exact());
  var order=new ArrayList<String>();order.add("vanilla");order.add("cobblemon");order.addAll(Full43NativeRoster.FILES);
  yes(Full43NativeDeploymentPrerequisite.exactOrder(order)&&Full43NativeInventory.exactOrder(order,order,order,order));
  var alternate=new ArrayList<>(order);Collections.swap(alternate,2,3);yes(!Full43NativeDeploymentPrerequisite.exactOrder(alternate)&&!Full43NativeInventory.exactOrder(order,order,alternate,order));
  var extra=new ArrayList<>(order);extra.add("file/foreign.zip");yes(!Full43NativeInventory.exactOrder(extra,order,order,order));
  var missing=new ArrayList<>(order);missing.removeLast();yes(!Full43NativeInventory.exactOrder(order,missing,missing,order));
  if(args.length==0){System.out.println("PASS exact corrected43 source pins, canonical order and historical scope refusal (no artifact supplied; native disk review separate)");return;}
  if(args.length!=1)throw new IllegalArgumentException("detached fixture root required");Path root=Path.of(args[0]).toRealPath();
  var witness=Full43NativeInventory.scanInitialOffThread(root);yes(witness.providers()==43&&witness.sourcePacks()==44&&witness.initialRegions()==84&&witness.initialDiskStillExact());
  var op=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();long now=java.time.Instant.now().getEpochSecond();var f=payload(root,scope,order,now);
  var permit=verify(root,f,op,now);yes(permit.scope().equals(scope)&&permit.current()&&witness.matches(permit)&&!permit.current(now+101));
  refuse(()->verify(root,f,op,now+101));var badOrder=new TreeMap<>(f);badOrder.put("orderedEnabled",alternate);refuse(()->verify(root,badOrder,op,now));
  var bad=new TreeMap<>(f);var wrongPins=new TreeMap<>(Full43NativeRoster.PINS);wrongPins.put("geometry",FiftyStage33Roster.ARCHIVE);bad.put("sourcePins",wrongPins);var different=bad;refuse(()->verify(root,different,op,now));
  byte[] raw=FiftyRegionalAdmission.canonical(List.of(Full43NativeDeploymentPrerequisite.DOMAIN,f)),tag=sign(op,raw);tag[0]^=1;refuse(()->Full43NativeDeploymentPrerequisite.verify(root,raw,tag,op.getPublic().getEncoded(),now));
  yes(Full43NativeInventory.observeLoadedReadOnly(null,null,witness,permit)==null&&!Full43NativeInventory.dormantCore(null));
  Path provider=root.resolve("datapacks/ORIGINS-Canonical-Room-Authority-OFF.zip");byte[] original=Files.readAllBytes(provider);byte[] corrupt=original.clone();corrupt[0]^=1;
  Files.write(provider,corrupt,StandardOpenOption.TRUNCATE_EXISTING);refuse(()->Full43NativeInventory.scanInitialOffThread(root));Files.write(provider,original,StandardOpenOption.TRUNCATE_EXISTING);
  Path foreign=root.resolve("datapacks/foreign.zip");Files.write(foreign,new byte[]{1},StandardOpenOption.CREATE_NEW);refuse(()->Full43NativeInventory.scanInitialOffThread(root));Files.delete(foreign);
  Path alias=root.resolve("provider-hardlink");Files.createLink(alias,provider);refuse(()->Full43NativeInventory.scanInitialOffThread(root));Files.delete(alias);
  Path region=root.resolve("region").resolve(Full43NativeRoster.REGIONS.keySet().stream().sorted().findFirst().orElseThrow());Path held=root.resolve("held-region");Files.move(region,held);refuse(()->Full43NativeInventory.scanInitialOffThread(root));Files.move(held,region);
  var restored=Full43NativeInventory.scanInitialOffThread(root);yes(restored.initialDiskStillExact());try(var monitor=Full43NativeInventory.monitorOffThread(true,restored,permit)){yes(monitor!=null);yes(Full43NativeInventory.observeLoadedReadOnly(null,null,restored,permit)==null);}
  yes(!restored.initialDiskStillExact());
  System.out.println("PASS actual separate core, 43 provider files and 84 Pith regions; exact signed distinct prerequisite, old-scope/order/tamper/alias/missing/foreign refusals; no native server or host");
 }
}
