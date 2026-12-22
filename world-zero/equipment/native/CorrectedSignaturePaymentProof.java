package origins.equipment;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import com.google.gson.*;

/** Exact signature paid source admission, distinct from basic gear rank and old escrow. */
final class CorrectedSignaturePaymentProof{
 static final String DOMAIN="origins/corrected-woodland-signature-payment/1";
 record Signed(byte[] raw,byte[] tag){Signed{raw=raw==null?null:raw.clone();tag=tag==null?null:tag.clone();}public byte[] raw(){return raw==null?null:raw.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 private final byte[] raw;private CorrectedSignaturePaymentProof(byte[] r){raw=r.clone();}
 boolean same(CorrectedSignaturePaymentProof x){return x!=null&&Arrays.equals(raw,x.raw);}
 private static String str(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException("string");return v.getAsString();}
 private static long num(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("integer");return Long.parseLong(v.toString());}
 static CorrectedSignaturePaymentProof verify(Signed signed,CorrectedSignatureCraftReceipt.Mark mark,SecretKey key,long now){
  try{
   if(signed==null||signed.raw()==null||signed.raw().length<1||signed.raw().length>4096||signed.tag()==null||signed.tag().length!=32||!CorrectedGearAdmissionProof.key(key)||!CorrectedSignatureCraftReceipt.valid(mark))return null;
   var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));if(!MessageDigest.isEqual(signed.tag(),mac.doFinal(signed.raw())))return null;
   var o=JsonParser.parseString(new String(signed.raw(),StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(CorrectedGearAdmissionProof.canonical(o),signed.raw())||!o.keySet().equals(Set.of("schema","intent","owner","session","nonce","revision","observed","expires","profileSha","profileRevision","specimen","professionXp","professionLevel","rank","paidPractice","creditEvidenceSha","practiceEvidenceSha"))||!DOMAIN.equals(str(o,"schema")))return null;
   var s=mark.scope();var d=mark.craft();var r=CorrectedSignaturePilotPolicy.rule(d.recipe());if(!CorrectedSignatureCraftReceipt.planSha(mark).equals(str(o,"intent"))||!s.owner().toString().equals(str(o,"owner"))||!s.session().toString().equals(str(o,"session"))||!s.nonce().toString().equals(str(o,"nonce"))||num(o,"revision")!=s.revision()||!d.profileSha().equals(str(o,"profileSha"))||num(o,"profileRevision")!=d.profileRevision()||!d.specimen().toString().equals(str(o,"specimen"))||!CorrectedGearReceipt.hash(str(o,"creditEvidenceSha"))||!CorrectedGearReceipt.hash(str(o,"practiceEvidenceSha")))return null;
   long observed=num(o,"observed"),expires=num(o,"expires");if(observed!=s.observed()||expires>s.expires()||expires-observed>40||now<observed||now>expires)return null;
   long xp=num(o,"professionXp"),lv=num(o,"professionLevel"),rank=num(o,"rank"),practice=num(o,"paidPractice");var levels=List.of(0,16,40,80,132,196,272,360,460,576);int actual=1;while(actual<10&&xp>=levels.get(actual))actual++;
   if(xp>576||lv!=actual||rank!=(lv<4?1:lv<7?2:3)||rank!=d.rank()||rank<r.rank()||practice!=d.paidPractice()||practice<r.paidPractice())return null;
   return new CorrectedSignaturePaymentProof(signed.raw());
  }catch(Exception|LinkageError denied){return null;}
 }
}
