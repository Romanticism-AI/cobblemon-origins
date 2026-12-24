package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.util.*;
import java.nio.charset.StandardCharsets;

/** Actual Python terminal-only review wire roundtrip against exact JVM verifier.
 * Detached synthetic identities; no actual native mount or retirement. */
final class GuardianUnreturnedReviewWireTest{
 static Object exact(JsonElement e){
  if(e.isJsonObject()){var out=new TreeMap<String,Object>();e.getAsJsonObject().entrySet().forEach(x->out.put(x.getKey(),exact(x.getValue())));return out;}
  if(e.isJsonArray()){var out=new ArrayList<Object>();e.getAsJsonArray().forEach(x->out.add(exact(x)));return out;}
  var p=e.getAsJsonPrimitive();if(p.isString())return p.getAsString();if(p.isNumber())return p.getAsLong();throw new AssertionError("unexpected fixture primitive");
 }
 @SuppressWarnings("unchecked")
 public static void main(String[] args)throws Exception{
  var j=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();byte[] k=HexFormat.of().parseHex(j.get("key").getAsString());if(!Stage33SoloGuardianEventExporter.sha(k).equals(j.get("pin").getAsString()))throw new AssertionError("fixture key");
  int count=0;
  for(var item:j.getAsJsonArray("reviews")){
   var v=item.getAsJsonObject();String site=v.get("site").getAsString(),tag=v.get("tag").getAsString();byte[] raw=HexFormat.of().parseHex(v.get("raw").getAsString());var fields=(Map<String,Object>)exact(v.get("fields"));long issued=(long)fields.get("issued"),expires=(long)fields.get("expires"),terminal=(long)fields.get("terminalTick"),deadline=(long)fields.get("deadline");
   if(!GuardianUnreturnedReviewWire.exactWire(raw,tag,k,fields,site,issued,terminal,deadline,issued,expires))throw new AssertionError("actual worker review wire "+site);
   if(GuardianUnreturnedReviewWire.exactWire(raw,tag,k,fields,site,deadline-1,terminal,deadline,issued,expires)||GuardianUnreturnedReviewWire.exactWire(raw,tag,k,fields,site,expires,terminal,deadline,issued,expires))throw new AssertionError("early/stale exact review "+site);
   if(GuardianUnreturnedReviewWire.exactWire(raw,"0".repeat(64),k,fields,site,issued,terminal,deadline,issued,expires))throw new AssertionError("review HMAC");
   var changed=new TreeMap<>(fields);changed.put("terminalSha","1".repeat(64));
   if(GuardianUnreturnedReviewWire.exactWire(raw,tag,k,changed,site,issued,terminal,deadline,issued,expires))throw new AssertionError("wrong exact retained terminal");
   changed=new TreeMap<>(fields);changed.put("deadline",deadline-1);byte[] forged=Stage33PairGuardianEventExporter.canonical(List.of(GuardianUnreturnedReviewWire.DOMAIN,changed));String ft=GuardianMultiReviewReceipt.mac(k,forged);
   // An independently keyed wire still cannot authorize an ordinary or eggless
   // capstone deadline outside the native allowed policy.
   if(deadline-terminal==13200&&site.equals("reedglass")||deadline-terminal==2400){
    if(GuardianUnreturnedReviewWire.exactWire(forged,ft,k,changed,site,issued,terminal,deadline-1,issued,expires))throw new AssertionError("wrong native minimum terminal deadline");
   }
   byte[] foreign=Stage33PairGuardianEventExporter.canonical(List.of(GuardianFailedRetirementAuthority.DOMAIN,fields));String fg=GuardianMultiReviewReceipt.mac(k,foreign);
   if(GuardianUnreturnedReviewWire.exactWire(foreign,fg,k,fields,site,issued,terminal,deadline,issued,expires))throw new AssertionError("failure domain cannot authorize terminal");
   count++;
  }
  if(count!=3)throw new AssertionError("exact three Python review routes");
  System.out.println("actual detached Python terminal-only review -> strict Java verifier PASS: ordinary, capstone no egg, capstone egg; early/stale/tamper/foreign domain denied");
 }
}
