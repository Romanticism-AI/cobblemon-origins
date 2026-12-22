package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
/** Exact independently signed combined profession rank, no score/packet-derived grade. */
final class Stage33BasicCraftRankProof{
 static final String SCHEMA="origins/stage33-basic-craft-earn-rank/1";
 static final List<Integer> LEVELS=List.of(0,16,40,80,132,196,272,360,460,576);
 record Signed(byte[] raw,byte[] tag){Signed{raw=raw.clone();tag=tag.clone();}public byte[] raw(){return raw.clone();}public byte[] tag(){return tag.clone();}}
 private final Stage33BasicCraftReceipt.Mark mark;private final int xp,level,rank;private final long observed,expires;private final String source;
 private Stage33BasicCraftRankProof(Stage33BasicCraftReceipt.Mark m,int x,int l,int r,long o,long e,String s){mark=m;xp=x;level=l;rank=r;observed=o;expires=e;source=s;}
 static Stage33BasicCraftRankProof verify(Signed signed,Stage33BasicCraftReceipt.Mark m,long now,SecretKey key){
  try{
   if(signed==null||!Stage33BasicCraftReceipt.valid(m)||signed.raw.length<1||signed.raw.length>4096||signed.tag.length!=32||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))return null;
   var signer=Mac.getInstance("HmacSHA256");signer.init(key);signer.update((SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));if(!MessageDigest.isEqual(signed.tag,signer.doFinal(signed.raw)))return null;
   var body=JsonParser.parseString(new String(signed.raw,StandardCharsets.US_ASCII)).getAsJsonObject();var sorted=new TreeMap<String,JsonElement>();body.entrySet().forEach(e->sorted.put(e.getKey(),e.getValue()));
   if(!Arrays.equals(signed.raw,new Gson().toJson(sorted).getBytes(StandardCharsets.US_ASCII))||!body.keySet().equals(Set.of("schema","owner","world","deployment","session","nonce","intent","item","profession","professionXp","professionLevel","rank","observed","expires","sourceSha")))return null;
   var s=m.scope();var d=m.detail();String source=st(body,"sourceSha");int xp=integer(body,"professionXp"),lv=integer(body,"professionLevel"),rank=integer(body,"rank");long observed=longValue(body,"observed"),expires=longValue(body,"expires");
   int actual=1;while(actual<10&&xp>=LEVELS.get(actual))actual++;
   if(!SCHEMA.equals(st(body,"schema"))||!s.owner().toString().equals(st(body,"owner"))||!s.world().toString().equals(st(body,"world"))||!s.deployment().toString().equals(st(body,"deployment"))||!s.session().toString().equals(st(body,"session"))||!s.nonce().toString().equals(st(body,"nonce"))||
    !Stage33BasicCraftReceipt.planSha(m).equals(st(body,"intent"))||!d.item().equals(st(body,"item"))||!d.profession().equals(st(body,"profession"))||!Stage33GearOperationReceipt.hash(source)||xp<0||xp>576||lv!=actual||rank!=(lv<4?1:lv<7?2:3)||d.rank()!=rank||observed<0||expires<observed||expires-observed>40||now<observed||now>expires)return null;
   return new Stage33BasicCraftRankProof(m,xp,lv,rank,observed,expires,source);
  }catch(Exception|LinkageError denied){return null;}
 }
 boolean same(Stage33BasicCraftRankProof p){return p!=null&&mark.equals(p.mark)&&xp==p.xp&&level==p.level&&rank==p.rank&&observed==p.observed&&expires==p.expires&&source.equals(p.source);}
 private static String st(JsonObject v,String k){var x=v.get(k);if(!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isString())throw new IllegalArgumentException("string");return x.getAsString();}
 private static long longValue(JsonObject v,String k){var x=v.get(k);if(!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("integer");return Long.parseLong(x.toString());}
 private static int integer(JsonObject v,String k){return Math.toIntExact(longValue(v,k));}
}
