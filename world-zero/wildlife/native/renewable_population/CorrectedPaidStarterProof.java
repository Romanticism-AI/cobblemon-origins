package origins.nativeproof;
import com.google.gson.*;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
/** Distinct corrected PAID economy receipt, never a historical FinalStarterServiceProof.
 * Independent economy signer must first verify actual native inventory/save + owner
 * settlement. No issuer is supplied yet, so candidate PAID remains held. */
public final class CorrectedPaidStarterProof {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-SERVICE-V1";
 private final CorrectedOriginScope scope;private final UUID actor,session,nonce;private final String prior,receipt,file,beforeInv,afterInv,realm;
 private final int role,beforePoints,afterPoints;private final long savedTick;private final List<Integer> talents;
 private CorrectedPaidStarterProof(CorrectedOriginScope scope,UUID actor,UUID session,UUID nonce,String prior,String receipt,String file,String b,String a,String realm,int role,int before,int after,long t,List<Integer> talents){this.scope=scope;this.actor=actor;this.session=session;this.nonce=nonce;this.prior=prior;this.receipt=receipt;this.file=file;beforeInv=b;afterInv=a;this.realm=realm;this.role=role;beforePoints=before;afterPoints=after;savedTick=t;this.talents=List.copyOf(talents);}
 public String receiptSha(){return receipt;}public String nativeFileSha(){return file;}public long savedTick(){return savedTick;}public int pointsAfter(){return afterPoints;}public List<Integer> talents(){return talents;}public String inventoryBeforeSha(){return beforeInv;}public String inventoryAfterSha(){return afterInv;}
 /** Exact immutable source identity; no supplied scalar/constructed receipt equivalence. */
 public boolean same(CorrectedPaidStarterProof other){return other!=null&&scope.equals(other.scope)&&actor.equals(other.actor)&&session.equals(other.session)&&nonce.equals(other.nonce)&&prior.equals(other.prior)&&receipt.equals(other.receipt)&&file.equals(other.file)&&beforeInv.equals(other.beforeInv)&&afterInv.equals(other.afterInv)&&realm.equals(other.realm)&&role==other.role&&beforePoints==other.beforePoints&&afterPoints==other.afterPoints&&savedTick==other.savedTick&&talents.equals(other.talents);}
 public boolean matches(CorrectedOriginScope s,CorrectedOriginMarker p,UUID a,UUID ss,long now){
  return s!=null&&s.exact()&&s.equals(scope)&&p!=null&&p.valid()&&p.scope().equals(s)&&p.phase().equals("FIELD")&&p.revision()==4&&p.digest().equals(prior)&&p.owner().equals(actor)&&actor.equals(a)&&session.equals(ss)&&realm.equals(p.realmName())&&p.role()==role&&p.points()==beforePoints&&afterPoints==beforePoints+1&&talents.equals(p.talents())&&p.savedTick()<=savedTick&&savedTick<=now;
 }
 public static CorrectedPaidStarterProof verify(CorrectedOriginScope expected,byte[] raw,byte[] tag,SecretKey independent,long now){
  try{
   if(expected==null||!expected.exact()||raw==null||raw.length>8192||!ModeCaptureSpawnProof.authentic(independent,raw,tag))return null;
   var arr=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();
   if(arr.size()!=2||!DOMAIN.equals(arr.get(0).getAsString()))return null;var v=arr.get(1).getAsJsonObject();
   ModeV2DeploymentPermit.exact(v,Set.of("scope","actor","session","nonce","priorRevision","priorDigest","receiptSha","nativeFileSha","inventoryBeforeSha","inventoryAfterSha","realm","role","xpBefore","xpAfter","levelBefore","levelAfter","routeBefore","routeAfter","pointsBefore","pointsAfter","talents","savedTick"));
   var sc=v.getAsJsonObject("scope");ModeV2DeploymentPermit.exact(sc,expected.fields().keySet());for(var e:expected.fields().entrySet())if(!e.getValue().equals(ModeV2DeploymentPermit.str(sc,e.getKey())))return null;
   UUID actor=ModeV2DeploymentPermit.uid(v,"actor"),session=ModeV2DeploymentPermit.uid(v,"session"),nonce=ModeV2DeploymentPermit.uid(v,"nonce");if(new HashSet<>(List.of(actor,session,nonce,expected.deployment(),expected.world())).size()!=5)return null;
   String prior=ModeV2DeploymentPermit.str(v,"priorDigest"),receipt=ModeV2DeploymentPermit.str(v,"receiptSha"),file=ModeV2DeploymentPermit.str(v,"nativeFileSha"),b=ModeV2DeploymentPermit.str(v,"inventoryBeforeSha"),a=ModeV2DeploymentPermit.str(v,"inventoryAfterSha"),realm=ModeV2DeploymentPermit.str(v,"realm");
   if(!List.of(prior,receipt,file,b,a).stream().allMatch(FiftyRegionalAdmission::digest)||b.equals(a)||!Set.of("articuno","zapdos","moltres").contains(realm))return null;
   int role=Math.toIntExact(ModeV2DeploymentPermit.num(v,"role")),points=Math.toIntExact(ModeV2DeploymentPermit.num(v,"pointsBefore")),after=Math.toIntExact(ModeV2DeploymentPermit.num(v,"pointsAfter"));long t=ModeV2DeploymentPermit.num(v,"savedTick");
   if(role<1||role>6||points<0||after!=points+1||t>now||ModeV2DeploymentPermit.num(v,"priorRevision")!=4||ModeV2DeploymentPermit.num(v,"xpBefore")!=2||ModeV2DeploymentPermit.num(v,"xpAfter")!=3||ModeV2DeploymentPermit.num(v,"levelBefore")!=2||ModeV2DeploymentPermit.num(v,"levelAfter")!=3||ModeV2DeploymentPermit.num(v,"routeBefore")!=3||ModeV2DeploymentPermit.num(v,"routeAfter")!=4)return null;
   var talents=new ArrayList<Integer>();for(var x:v.getAsJsonArray("talents")){if(!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.toString().matches("[0-2]"))return null;talents.add(x.getAsInt());}
   if(talents.size()!=4||points+talents.stream().filter(x->x!=0).count()!=1||talents.get(1)!=0||talents.get(2)!=0||talents.get(3)!=0)return null;
   var m=Map.ofEntries(Map.entry("scope",expected.fields()),Map.entry("actor",FiftyRegionalAdmission.hex(actor)),Map.entry("session",FiftyRegionalAdmission.hex(session)),Map.entry("nonce",FiftyRegionalAdmission.hex(nonce)),Map.entry("priorRevision",4),Map.entry("priorDigest",prior),Map.entry("receiptSha",receipt),Map.entry("nativeFileSha",file),Map.entry("inventoryBeforeSha",b),Map.entry("inventoryAfterSha",a),Map.entry("realm",realm),Map.entry("role",role),Map.entry("xpBefore",2),Map.entry("xpAfter",3),Map.entry("levelBefore",2),Map.entry("levelAfter",3),Map.entry("routeBefore",3),Map.entry("routeAfter",4),Map.entry("pointsBefore",points),Map.entry("pointsAfter",after),Map.entry("talents",talents),Map.entry("savedTick",t));
   return Arrays.equals(raw,FiftyRegionalAdmission.canonical(List.of(DOMAIN,m)))?new CorrectedPaidStarterProof(expected,actor,session,nonce,prior,receipt,file,b,a,realm,role,points,after,t,talents):null;
  }catch(Exception|LinkageError denied){return null;}
 }
}
