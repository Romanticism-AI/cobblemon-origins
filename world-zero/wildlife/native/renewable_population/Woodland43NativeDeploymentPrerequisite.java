package origins.nativeproof;

import com.google.gson.*;
import java.io.IOException;
import java.nio.file.*;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.time.Instant;
import java.util.*;
/** Independent signed woodland43 deployment-review prerequisite, not a
 * production launch/activation permit. No historical ModeV2 scope or owner
 * lease can be converted into this independently selected Woodland review. */
public final class Woodland43NativeDeploymentPrerequisite {
 public static final String DOMAIN="ORIGINS-STAGE33-FULL43-WOODLAND-DEPLOYMENT-PREREQUISITE-V1";
 public static final String PURPOSE="READ_ONLY_WOODLAND43_NATIVE_PREREQUISITE_ONLY";
 private static final Set<String> FIELDS=Set.of("scope","sourcePins","boot","candidateRuntimeSha","adapterReviewSha","root","providerDir","regionDir","orderedEnabled","issued","expires","purpose");
 public static final class Permit{
  private final Woodland43NativeScope scope;private final UUID boot;private final Path root;private final ModeV2DeploymentPermit.Identity rootId,providerId,regionId;
  private final List<String> ordered;private final String runtime,adapters,payloadSha;private final long issued,expires;
  private Permit(Woodland43NativeScope sc,UUID b,Path root,ModeV2DeploymentPermit.Identity rootId,ModeV2DeploymentPermit.Identity p,ModeV2DeploymentPermit.Identity g,List<String> order,String runtime,String adapters,String payloadSha,long issued,long expires){
   this.scope=sc;boot=b;this.root=root;this.rootId=rootId;providerId=p;regionId=g;ordered=List.copyOf(order);this.runtime=runtime;this.adapters=adapters;this.payloadSha=payloadSha;this.issued=issued;this.expires=expires;
  }
  public Woodland43NativeScope scope(){return scope;}public UUID boot(){return boot;}public Path root(){return root;}
  ModeV2DeploymentPermit.Identity rootId(){return rootId;}ModeV2DeploymentPermit.Identity providerId(){return providerId;}ModeV2DeploymentPermit.Identity regionId(){return regionId;}
  public List<String> orderedEnabled(){return ordered;}public String candidateRuntimeSha(){return runtime;}public String adapterReviewSha(){return adapters;}public String payloadSha(){return payloadSha;}
  public boolean current(long now){return issued<=now&&now<=expires;}public boolean current(){return current(Instant.now().getEpochSecond());}
 }
 static boolean exactOrder(List<String> order){
  return order!=null&&order.size()>=45&&order.size()<=256&&order.contains("vanilla")&&order.stream().allMatch(x->x!=null&&x.matches("[A-Za-z0-9_.:/-]{1,180}"))&&new HashSet<>(order).size()==order.size()
      &&order.indexOf("vanilla")<order.indexOf("file/"+Full43NativeRoster.CORE_NAME)&&order.stream().filter(x->x.startsWith("file/")).toList().equals(Full43NativeRoster.FILES);
 }
 static Woodland43NativeScope scope(JsonObject x){
  ModeV2DeploymentPermit.exact(x,Set.of("schema","deployment","world","reviewStage","providerSourceReview","geometry","providerPackset"));
  if(!Woodland43NativeRoster.DOMAIN.equals(ModeV2DeploymentPermit.str(x,"schema")))throw new IllegalArgumentException("wrong woodland43 scope schema");
  var s=new Woodland43NativeScope(ModeV2DeploymentPermit.uid(x,"deployment"),ModeV2DeploymentPermit.uid(x,"world"),ModeV2DeploymentPermit.str(x,"reviewStage"),ModeV2DeploymentPermit.str(x,"providerSourceReview"),ModeV2DeploymentPermit.str(x,"geometry"),ModeV2DeploymentPermit.str(x,"providerPackset"));
  if(!s.exact())throw new IllegalArgumentException("wrong exact woodland43 scope");return s;
 }
 /** Verify actual independently provisioned Ed25519 public key and exact
  * signed raw candidate prerequisite. No key generation, installation,
  * old scope migration or listener registration. */
 public static Permit verify(Path root,byte[] raw,byte[] signature,byte[] publicDer,long now)throws Exception{
  if(root==null||raw==null||raw.length<1||raw.length>32768||signature==null||signature.length!=64||publicDer==null||publicDer.length<1||publicDer.length>256)throw new GeneralSecurityException("bounded independent woodland43 signature required");
  var key=KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(publicDer));var v=Signature.getInstance("Ed25519");v.initVerify(key);v.update(raw);if(!v.verify(signature))throw new GeneralSecurityException("invalid independently signed woodland43 prerequisite");
  var arr=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();
  if(arr.size()!=2||!DOMAIN.equals(arr.get(0).getAsString()))throw new IllegalArgumentException("wrong woodland43 domain");var m=arr.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(m,FIELDS);
  var s=scope(m.getAsJsonObject("scope"));var pins=m.getAsJsonObject("sourcePins");ModeV2DeploymentPermit.exact(pins,Woodland43NativeRoster.PINS.keySet());
  for(var e:Woodland43NativeRoster.PINS.entrySet())if(!e.getValue().equals(ModeV2DeploymentPermit.str(pins,e.getKey())))throw new GeneralSecurityException("wrong woodland43 source pin");
  var boot=ModeV2DeploymentPermit.uid(m,"boot");String runtime=ModeV2DeploymentPermit.str(m,"candidateRuntimeSha"),adapters=ModeV2DeploymentPermit.str(m,"adapterReviewSha");long issued=ModeV2DeploymentPermit.num(m,"issued"),expires=ModeV2DeploymentPermit.num(m,"expires");
  if(!FiftyRegionalAdmission.real(boot)||boot.equals(s.deployment())||boot.equals(s.world())||!FiftyRegionalAdmission.digest(runtime)||!FiftyRegionalAdmission.digest(adapters)||runtime.equals(adapters)||Woodland43NativeRoster.PINS.containsValue(runtime)||Woodland43NativeRoster.PINS.containsValue(adapters)||Woodland43NativeRoster.REVIEW_STAGE.equals(runtime)||Woodland43NativeRoster.REVIEW_STAGE.equals(adapters)||issued>now||now>expires||expires-issued>14400||!PURPOSE.equals(ModeV2DeploymentPermit.str(m,"purpose")))throw new GeneralSecurityException("wrong woodland43 independent runtime prerequisite/clock");
  var r=ModeV2DeploymentPermit.identity(m.getAsJsonObject("root"));var p=ModeV2DeploymentPermit.identity(m.getAsJsonObject("providerDir"));var g=ModeV2DeploymentPermit.identity(m.getAsJsonObject("regionDir"));
  if(!r.equals(ModeV2DeploymentPermit.directory(root,false))||!p.equals(ModeV2DeploymentPermit.directory(root.resolve("datapacks"),false))||!g.equals(ModeV2DeploymentPermit.directory(root.resolve("region"),false)))throw new IOException("wrong actual woodland43 root/provider/region identity");
  var order=new ArrayList<String>();for(var x:m.getAsJsonArray("orderedEnabled")){if(!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isString())throw new IllegalArgumentException("wrong order type");order.add(x.getAsString());}
  if(!exactOrder(order))throw new IllegalArgumentException("wrong exact woodland43 file load order");
  var canon=FiftyRegionalAdmission.canonical(List.of(DOMAIN,Map.ofEntries(Map.entry("scope",s.fields()),Map.entry("sourcePins",Woodland43NativeRoster.PINS),Map.entry("boot",FiftyRegionalAdmission.hex(boot)),Map.entry("candidateRuntimeSha",runtime),Map.entry("adapterReviewSha",adapters),Map.entry("root",r.fields()),Map.entry("providerDir",p.fields()),Map.entry("regionDir",g.fields()),Map.entry("orderedEnabled",order),Map.entry("issued",issued),Map.entry("expires",expires),Map.entry("purpose",PURPOSE))));
  if(!Arrays.equals(raw,canon))throw new GeneralSecurityException("noncanonical woodland43 prerequisite");
  return new Permit(s,boot,root,r,p,g,order,runtime,adapters,ModeV2DeploymentPermit.digest(raw),issued,expires);
 }
 public static Permit read(Path root,Path privatePermit,Path signature,Path operatorPublicKey,long now)throws Exception{
  if(operatorPublicKey.startsWith(root)||privatePermit.startsWith(root)||signature.startsWith(root)||operatorPublicKey.getParent().equals(privatePermit.getParent()))throw new IOException("independent operator key and prerequisite outside world required");
  var owner=Files.getOwner(privatePermit.getParent(),LinkOption.NOFOLLOW_LINKS);
  return verify(root,ModeV2DeploymentPermit.file(privatePermit,32768,true,owner),ModeV2DeploymentPermit.file(signature,64,true,owner),ModeV2DeploymentPermit.file(operatorPublicKey,256,false,null),now);
 }
 private Woodland43NativeDeploymentPrerequisite(){}
}
