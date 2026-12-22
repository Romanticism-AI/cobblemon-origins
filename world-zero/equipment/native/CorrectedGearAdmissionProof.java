package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;

/** Independent corrected-stage rank, title and optional loaded visual profile proofs.
 * Historical Stage33 rank/appearance wires are not accepted. */
final class CorrectedGearAdmissionProof{
 static final String SCHEMA="origins/corrected-woodland-gear-admission/1";
 static final String RANK="EARNED_RANK",PREVIEW_RANK="PREVIEW_EARNED_RANK",TITLE="CURRENT_TITLE",VISUAL="LOADED_VISUAL_PROFILE";
 private static final List<Integer> LEVELS=List.of(0,16,40,80,132,196,272,360,460,576);
 record Signed(byte[] raw,byte[] tag){Signed{raw=raw==null?null:raw.clone();tag=tag==null?null:tag.clone();}public byte[] raw(){return raw==null?null:raw.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 private final byte[] raw;private CorrectedGearAdmissionProof(byte[] raw){this.raw=raw.clone();}
 boolean same(CorrectedGearAdmissionProof o){return o!=null&&Arrays.equals(raw,o.raw);}
 static boolean key(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 static byte[] canonical(JsonObject o){var map=new TreeMap<String,JsonElement>();o.entrySet().forEach(e->map.put(e.getKey(),e.getValue()));return new Gson().toJson(map).getBytes(StandardCharsets.US_ASCII);}
 static CorrectedGearAdmissionProof verify(Signed signed,CorrectedGearReceipt.Mark m,String kind,long now,SecretKey key,boolean legacyTitle,String reviewedLoadedProfile){
  try{
   if(signed==null||signed.raw==null||signed.raw.length<1||signed.raw.length>4096||signed.tag==null||signed.tag.length!=32||!CorrectedGearReceipt.valid(m)||!key(key))return null;
   var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((SCHEMA+"\0"+kind+"\0").getBytes(StandardCharsets.US_ASCII));if(!MessageDigest.isEqual(signed.tag,mac.doFinal(signed.raw)))return null;
   var o=JsonParser.parseString(new String(signed.raw,StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(signed.raw,canonical(o)))return null;
   var base=new HashSet<>(Set.of("schema","kind","owner","session","world","deployment","nonce","stage","geometry","packset","runtime","revision","intent","titleFingerprint","observed","expires","sourceSha"));
   switch(kind){case RANK,PREVIEW_RANK->base.addAll(Set.of("profession","professionXp","professionLevel","rank"));case TITLE->base.addAll(Set.of("instance","epoch","correctedTitleBound","legacyTitleAdmission"));case VISUAL->base.addAll(Set.of("loadedProfileSha","resourceSha","dataSha","registrySnapshotSha","loadedProfileReviewed"));default->{return null;}}
   if(!o.keySet().equals(base)||!SCHEMA.equals(st(o,"schema"))||!kind.equals(st(o,"kind")))return null;var s=m.scope();
   for(var e:s.fields().entrySet())if(!Set.of("observed","expires","revision").contains(e.getKey())&&!e.getValue().equals(st(o,e.getKey())))return null;
   if(number(o,"revision")!=s.revision()||!CorrectedGearReceipt.planSha(m).equals(st(o,"intent"))||!m.titleFingerprint().equals(st(o,"titleFingerprint"))||!CorrectedGearReceipt.hash(st(o,"sourceSha")))return null;
   long observed=number(o,"observed"),expires=number(o,"expires");if(observed<0||expires<observed||expires-observed>40||now<observed||now>expires||observed<s.observed()||expires>s.expires())return null;
   if(PREVIEW_RANK.equals(kind)&&(observed!=s.observed()||now!=observed||expires-observed>5))return null;
   if(RANK.equals(kind)||PREVIEW_RANK.equals(kind)){
    if(m.craft().isEmpty())return null;var d=m.craft().get();int xp=integer(o,"professionXp"),lv=integer(o,"professionLevel"),rank=integer(o,"rank");int actual=1;while(actual<10&&xp>=LEVELS.get(actual))actual++;
    if(!d.profession().equals(st(o,"profession"))||xp<0||xp>576||lv!=actual||rank!=(lv<4?1:lv<7?2:3)||rank!=d.rank())return null;
   }else if(TITLE.equals(kind)){
    if(m.move().isEmpty())return null;var d=m.move().get();if(!d.instance().toString().equals(st(o,"instance"))||number(o,"epoch")!=d.epoch()||!bool(o,"correctedTitleBound")||bool(o,"legacyTitleAdmission")!=legacyTitle)return null;
   }else{
    if(!CorrectedGearReceipt.hash(reviewedLoadedProfile)||CorrectedGearScope.PACKSET.equals(reviewedLoadedProfile)||!reviewedLoadedProfile.equals(m.loadedVisualProfile())||!reviewedLoadedProfile.equals(st(o,"loadedProfileSha"))||!Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(st(o,"resourceSha"))||!Stage33BasicVisualStackFactory.COMPLETE_DATA.equals(st(o,"dataSha"))||!CorrectedGearReceipt.hash(st(o,"registrySnapshotSha"))||!bool(o,"loadedProfileReviewed"))return null;
   }
   return new CorrectedGearAdmissionProof(signed.raw);
  }catch(Exception|LinkageError denied){return null;}
 }
 private static String st(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException("string");return v.getAsString();}
 private static long number(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("integer");return Long.parseLong(v.toString());}
 private static int integer(JsonObject o,String k){return Math.toIntExact(number(o,k));}
 private static boolean bool(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isBoolean())throw new IllegalArgumentException("boolean");return v.getAsBoolean();}
 private CorrectedGearAdmissionProof(){raw=null;}
}
