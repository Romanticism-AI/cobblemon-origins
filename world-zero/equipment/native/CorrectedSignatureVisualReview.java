package origins.equipment;

import com.google.gson.*;
import java.net.URI;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Independently signed exact historical visual profile selection; deliberately
 * not the optional replacement art candidate nor a generic checkbox. */
final class CorrectedSignatureVisualReview{
 static final String DOMAIN="origins/corrected-signature-private-review/1";
 static final String RESOURCE_SHA1="8623c5ea37e6bb74daffa0fb37a4f55834d9af2b";
 record Verified(CorrectedNativeOwnerFence.Scope scope,String profile,UUID pack,String uri,long revision,long issued,long expires,Map<String,String> visualKeys){}
 static Verified verify(CorrectedNativeOwnerFence.Scope scope,byte[] raw,byte[] tag,SecretKey review,SecretKey request,SecretKey payment,SecretKey receipt,SecretKey offer,Stage33CompleteVisualAuthority.Keys keys,long now){
  if(scope==null||!scope.valid()||!CorrectedGearReadControl.distinct(review,request,payment,receipt,offer)||keys==null||!keys.valid()||raw==null||raw.length>32768||tag==null||tag.length!=32)return null;
  try{if(!MessageDigest.isEqual(tag,CorrectedGearReadControl.tag(review,DOMAIN,raw)))return null;var o=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(raw,CorrectedGearReadControl.canonical(o))||!o.keySet().equals(Set.of("scope","resourceSha","resourceSha1","dataSha","pilotSha","basicVisualIndex","signatureIndex","recipes","requestKeySha","paymentKeySha","materialKeySha","dropKeySha","receiptKeySha","offerKeySha","review","issued","expires","packUuid","resourceUri","registryRevision","visualKeys")))return null;
   if(!Arrays.equals(CorrectedGearReadControl.canonical(o.get("scope")),CorrectedGearReadControl.canonical(CorrectedGearReadControl.scope(scope)))||!Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(o.get("resourceSha").getAsString())||!RESOURCE_SHA1.equals(o.get("resourceSha1").getAsString())||!Stage33BasicVisualStackFactory.COMPLETE_DATA.equals(o.get("dataSha").getAsString())||!"2261fdd85142944a86c70bdad3aa649113f8ff0f557adfbcce20a3418c27de0a".equals(o.get("pilotSha").getAsString())||!Stage33BasicVisualStackFactory.INDEX.equals(o.get("basicVisualIndex").getAsString())||!Stage33SignatureNativeFactory.INDEX.equals(o.get("signatureIndex").getAsString())||!"explicit-historical-visual-paid-pilot-only".equals(o.get("review").getAsString()))return null;
   var list=o.getAsJsonArray("recipes");var routes=new ArrayList<String>();list.forEach(e->routes.add(e.getAsString()));if(!routes.equals(new ArrayList<>(new TreeSet<>(CorrectedSignaturePilotPolicy.recipes()))))return null;
   String requestSha=CorrectedGearCombatView.sha(request.getEncoded()),paymentSha=CorrectedGearCombatView.sha(payment.getEncoded()),receiptSha=CorrectedGearCombatView.sha(receipt.getEncoded()),offerSha=CorrectedGearCombatView.sha(offer.getEncoded());String material=o.get("materialKeySha").getAsString(),drop=o.get("dropKeySha").getAsString();if(!requestSha.equals(o.get("requestKeySha").getAsString())||!paymentSha.equals(o.get("paymentKeySha").getAsString())||!receiptSha.equals(o.get("receiptKeySha").getAsString())||!offerSha.equals(o.get("offerKeySha").getAsString())||!CorrectedGearReceipt.hash(material)||!CorrectedGearReceipt.hash(drop)||new HashSet<>(List.of(requestSha,paymentSha,receiptSha,offerSha,material,drop,CorrectedGearCombatView.sha(review.getEncoded()))).size()!=7)return null;
   UUID pack=UUID.fromString(o.get("packUuid").getAsString());String uri=o.get("resourceUri").getAsString();URI u=URI.create(uri);if(!CorrectedGearReadControl.uuid(pack)||!pack.toString().equals(o.get("packUuid").getAsString())||u.getHost()==null||u.getUserInfo()!=null||u.getFragment()!=null||!("https".equals(u.getScheme())||"http".equals(u.getScheme())&&Set.of("localhost","127.0.0.1","::1","[::1]").contains(u.getHost())))return null;
   long issued=o.get("issued").getAsLong(),expires=o.get("expires").getAsLong(),revision=o.get("registryRevision").getAsLong();if(issued<0||now<issued||now>expires||expires-issued>288000||revision<1)return null;
   var visual=Map.of("resource",CorrectedGearCombatView.sha(keys.resource().getEncoded()),"registry",CorrectedGearCombatView.sha(keys.registry().getEncoded()),"title",CorrectedGearCombatView.sha(keys.title().getEncoded()));if(!Arrays.equals(CorrectedGearReadControl.canonical(o.get("visualKeys")),CorrectedGearReadControl.canonical(visual)))return null;
   return new Verified(scope,CorrectedGearCombatView.sha(raw),pack,uri,revision,issued,expires,visual);
  }catch(Exception|LinkageError denied){return null;}
 }
 private CorrectedSignatureVisualReview(){}
}
