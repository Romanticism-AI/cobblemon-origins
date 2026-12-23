package origins.equipment;
import java.security.MessageDigest;import java.util.*;import com.google.gson.*;import javax.crypto.SecretKey;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedSignatureMoveReview{
 static final String DOMAIN="origins/corrected-signature-move-review/1";
 static boolean exact(CorrectedNativeOwnerFence.Scope scope,String profile,byte[] raw,byte[] tag,SecretKey review,SecretKey request,SecretKey visual,SecretKey binding,long now){
  if(scope==null||!scope.valid()||!CorrectedGearReceipt.hash(profile)||raw==null||raw.length>4096||tag==null||tag.length!=32||!CorrectedGearReadControl.distinct(review,request,visual,binding))return false;
  try{if(!MessageDigest.isEqual(tag,CorrectedGearReadControl.tag(review,DOMAIN,raw)))return false;var o=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();return Arrays.equals(raw,CorrectedGearReadControl.canonical(o))&&o.keySet().equals(Set.of("scope","visualProfile","visualKeySha","bindingKeySha","nativeRequestKeySha","issued","expires","review"))&&Arrays.equals(CorrectedGearReadControl.canonical(o.get("scope")),CorrectedGearReadControl.canonical(CorrectedGearReadControl.scope(scope)))&&profile.equals(o.get("visualProfile").getAsString())&&CorrectedGearCombatView.sha(request.getEncoded()).equals(o.get("nativeRequestKeySha").getAsString())&&CorrectedGearCombatView.sha(visual.getEncoded()).equals(o.get("visualKeySha").getAsString())&&CorrectedGearCombatView.sha(binding.getEncoded()).equals(o.get("bindingKeySha").getAsString())&&"explicit-exact-signature-move-only".equals(o.get("review").getAsString())&&o.get("issued").getAsLong()>=0&&o.get("issued").getAsLong()<=now&&now<=o.get("expires").getAsLong()&&o.get("expires").getAsLong()-o.get("issued").getAsLong()<=288000;}catch(Exception|LinkageError denied){return false;}
 }
}
