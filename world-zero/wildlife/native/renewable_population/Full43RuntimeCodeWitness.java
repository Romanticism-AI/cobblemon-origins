package origins.nativeproof;
import com.google.gson.*;
import java.io.IOException;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;

/** Independent real packaged corrected-profile code/adapter review bytes.
 * A proof does not grant activation or claim a native battle. Old ModeV2
 * module manifests are not accepted under either new source profile. */
public final class Full43RuntimeCodeWitness{
 public static final String MARKER="META-INF/origins-corrected-native-profile.json";
 public static final String MARKER_DOMAIN="ORIGINS-CORRECTED-NATIVE-CODE-PROFILE-V1",ADAPTER_DOMAIN="ORIGINS-CORRECTED-NATIVE-ADAPTER-REVIEW-V1";
 public static final Set<String> ADAPTERS=Set.of("ORIGIN","CHARACTER_PROFILE","PARTY_DUNGEON","POPULATION","COMBAT_BOND","EQUIPMENT","REWARDS","CAPTURE","PROFESSION_ECONOMY","PRESENTATION");
 private record Spec(String profile,String stage,Map<String,String> pins,String runtime,String review,String permitSha,Map<String,Object> scope,boolean current){}
 public static final class Witness{
  private final Spec exact;private final Path jar;private final String markerSha;private final Map<String,String> adapterPins;
  private Witness(Spec s,Path jar,String m,Map<String,String> pins){exact=s;this.jar=jar;markerSha=m;adapterPins=Map.copyOf(pins);}
  public Map<String,Object> fields(){return Map.of("scope",exact.scope(),"profile",exact.profile(),"permitSha",exact.permitSha(),"runtimeJarSha",exact.runtime(),"adapterReviewSha",exact.review(),"markerSha",markerSha,"adapterPins",adapterPins,"observation","ACTUAL_CODE_BYTES_REVIEW_ONLY");}
  public boolean matches(Full43NativeDeploymentPrerequisite.Permit p){return p!=null&&p.current()&&exact.profile().equals("PITH_43_CORE_OFF")&&exact.permitSha().equals(p.payloadSha())&&exact.scope().equals(p.scope().fields());}
  public boolean matches(Woodland43NativeDeploymentPrerequisite.Permit p){return p!=null&&p.current()&&exact.profile().equals("WOODLAND_43_CORE_OFF")&&exact.permitSha().equals(p.payloadSha())&&exact.scope().equals(p.scope().fields());}
  /** No file read or game call. A later actual successor must bind this
   * to its loaded native entrypoint, not accept a reviewed detached JAR. */
  public boolean matchesActualClassOrigin(Class<?> actual){
   try{var source=actual.getProtectionDomain().getCodeSource();return source!=null&&jar.equals(Path.of(source.getLocation().toURI()).toAbsolutePath().normalize());}
   catch(Exception|LinkageError denied){return false;}
  }
 }
 public static Witness verify(Full43NativeDeploymentPrerequisite.Permit p,Path jar,Path adapterReview)throws Exception{
  if(p==null)throw new GeneralSecurityException("signed Pith prerequisite required");
  return verify(new Spec("PITH_43_CORE_OFF",Full43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS,p.candidateRuntimeSha(),p.adapterReviewSha(),p.payloadSha(),p.scope().fields(),p.current()),jar,adapterReview);
 }
 public static Witness verify(Woodland43NativeDeploymentPrerequisite.Permit p,Path jar,Path adapterReview)throws Exception{
  if(p==null)throw new GeneralSecurityException("signed Woodland prerequisite required");
  return verify(new Spec("WOODLAND_43_CORE_OFF",Woodland43NativeRoster.REVIEW_STAGE,Woodland43NativeRoster.PINS,p.candidateRuntimeSha(),p.adapterReviewSha(),p.payloadSha(),p.scope().fields(),p.current()),jar,adapterReview);
 }
 private static Witness verify(Spec s,Path jar,Path review)throws Exception{
  if(!s.current()||!ModeV2DeploymentPermit.matchesJar(jar,s.runtime()))throw new GeneralSecurityException("actual independently pinned candidate runtime JAR required");
  byte[] raw=ModeV2DeploymentPermit.file(review,2_000_000,false,null);
  if(!ModeV2DeploymentPermit.digest(raw).equals(s.review()))throw new GeneralSecurityException("actual independently pinned adapter review bytes required");
  var arr=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();
  if(arr.size()!=2||!ADAPTER_DOMAIN.equals(arr.get(0).getAsString()))throw new IllegalArgumentException("wrong adapter review domain");
  var f=arr.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(f,Set.of("profile","reviewStage","sourcePins","adapters","state","nativeGameplay"));
  var pins=f.getAsJsonObject("sourcePins");var adapters=f.getAsJsonObject("adapters");ModeV2DeploymentPermit.exact(pins,s.pins().keySet());ModeV2DeploymentPermit.exact(adapters,ADAPTERS);
  for(var e:s.pins().entrySet())if(!e.getValue().equals(ModeV2DeploymentPermit.str(pins,e.getKey())))throw new GeneralSecurityException("adapter review belongs to different candidate sources");
  var out=new TreeMap<String,String>();var distinct=new HashSet<String>();
  for(String k:ADAPTERS){String h=ModeV2DeploymentPermit.str(adapters,k);if(!FiftyRegionalAdmission.digest(h)||!distinct.add(h)||s.pins().containsValue(h))throw new GeneralSecurityException("all distinct exact adapter code-review digests required");out.put(k,h);}
  byte[] want=FiftyRegionalAdmission.canonical(List.of(ADAPTER_DOMAIN,Map.of("profile",s.profile(),"reviewStage",s.stage(),"sourcePins",s.pins(),"adapters",out,"state","SOURCE_REVIEW_ONLY","nativeGameplay","UNPROVEN")));
  if(!Arrays.equals(raw,want))throw new GeneralSecurityException("wrong exact corrected adapter review source");
  byte[] marker;
  try(var z=new ZipFile(jar.toFile())){
   var names=new HashSet<String>();var entries=z.entries();int count=0;
   while(entries.hasMoreElements()){var e=entries.nextElement();if(++count>100_000||!names.add(e.getName())||e.getName().contains("\\")||e.getName().startsWith("/")||Arrays.asList(e.getName().split("/")).contains(".."))throw new IOException("unsafe candidate JAR member roster");}
   marker=entry(z,MARKER,32768);byte[] meta=entry(z,"fabric.mod.json",32768);
   var mod=JsonParser.parseString(new String(meta,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
   String expected=s.profile().equals("PITH_43_CORE_OFF")?"origins-pith43-private":"origins-woodland43-private";
   if(!expected.equals(ModeV2DeploymentPermit.str(mod,"id"))||!"server".equals(ModeV2DeploymentPermit.str(mod,"environment"))||!ModeV2DeploymentPermit.str(mod,"version").endsWith("-off"))throw new GeneralSecurityException("wrong distinct staged candidate module metadata");
  }
  byte[] expected=FiftyRegionalAdmission.canonical(List.of(MARKER_DOMAIN,Map.of("profile",s.profile(),"reviewStage",s.stage(),"sourcePins",s.pins(),"adapterReviewSha",s.review(),"state","OFF_CANDIDATE_ONLY")));
  if(!Arrays.equals(marker,expected)||!ModeV2DeploymentPermit.matchesJar(jar,s.runtime()))throw new GeneralSecurityException("wrong packaged candidate profile or changed actual JAR");
  return new Witness(s,jar,ModeV2DeploymentPermit.digest(marker),out);
 }
 private static byte[] entry(ZipFile z,String name,int max)throws IOException{
  var e=z.getEntry(name);if(e==null||e.isDirectory()||e.getSize()<1||e.getSize()>max)throw new IOException("missing bounded actual candidate marker");
  try(var in=z.getInputStream(e)){byte[] b=in.readNBytes(max+1);if(b.length!=e.getSize())throw new IOException("candidate marker changed");return b;}
 }
 private Full43RuntimeCodeWitness(){}
}
