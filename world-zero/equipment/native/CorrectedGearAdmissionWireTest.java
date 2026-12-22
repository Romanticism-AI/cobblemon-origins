package origins.equipment;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;

/** Strict native verifier against fixture proofs emitted by durable Python SQLite source tests. */
final class CorrectedGearAdmissionWireTest{
 static int n;static void need(boolean b){n++;if(!b)throw new AssertionError("corrected admission wire "+n);}
 static String s(JsonObject j,String k){return j.get(k).getAsString();}
 static UUID u(JsonObject j,String k){return UUID.fromString(s(j,k));}
 static long l(JsonObject j,String k){return j.get(k).getAsLong();}
 static int i(JsonObject j,String k){return j.get(k).getAsInt();}
 static CorrectedGearReceipt.Mark mark(byte[] bytes){
  var j=JsonParser.parseString(new String(bytes,StandardCharsets.US_ASCII)).getAsJsonObject();var x=j.getAsJsonObject("scope");
  var scope=new CorrectedGearScope(u(x,"owner"),u(x,"session"),u(x,"world"),u(x,"deployment"),u(x,"nonce"),s(x,"stage"),s(x,"geometry"),s(x,"packset"),s(x,"runtime"),l(x,"revision"),l(x,"observed"),l(x,"expires"));
  String lane=s(j,"lane");Optional<Stage33BasicCraftReceipt.Detail> craft=Optional.empty();Optional<Stage33GearOperationReceipt.Move> move=Optional.empty();
  if(CorrectedGearReceipt.CRAFT.equals(lane)){var d=j.getAsJsonObject("craft");craft=Optional.of(new Stage33BasicCraftReceipt.Detail(s(d,"item"),s(d,"realm"),s(d,"profession"),i(d,"rank"),i(d,"requestedGrade"),i(d,"actualGrade"),i(d,"outputSlot"),u(d,"serial"),l(d,"tick"),l(d,"revision"),s(d,"before"),s(d,"after"),s(d,"recipeIndex"),s(d,"outputFingerprint")));}
  else{var d=j.getAsJsonObject("move");move=Optional.of(new Stage33GearOperationReceipt.Move(s(d,"slot"),i(d,"bag"),i(d,"selected"),d.get("equip").getAsBoolean(),u(d,"instance"),l(d,"epoch"),l(d,"revision"),l(d,"tick"),s(d,"before"),s(d,"after")));}
  var m=new CorrectedGearReceipt.Mark(scope,lane,s(j,"appearance"),s(j,"loadedVisualProfile"),s(j,"titleFingerprint"),craft,move);
  need(CorrectedGearReceipt.valid(m)&&Arrays.equals(bytes,CorrectedGearReceipt.canonical(m,null,-1)));return m;
 }
 public static void main(String[] args)throws Exception{
  Path dir=Path.of(args[0]);for(String k:List.of("rank","title")){
   var m=mark(Files.readAllBytes(dir.resolve(k+"-plan.json")));String kind="rank".equals(k)?CorrectedGearAdmissionProof.RANK:CorrectedGearAdmissionProof.TITLE;var key=new SecretKeySpec(("rank".equals(k)?"r":"T").repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
   byte[] raw=Files.readAllBytes(dir.resolve(k+"-admission.json"));byte[] tag=HexFormat.of().parseHex(Files.readString(dir.resolve(k+"-admission.tag.hex")).strip());var signed=new CorrectedGearAdmissionProof.Signed(raw,tag);long now=m.scope().observed();
   var accepted=CorrectedGearAdmissionProof.verify(signed,m,kind,now,key,false,null);need(accepted!=null&&accepted.same(CorrectedGearAdmissionProof.verify(signed,m,kind,now+1,key,false,null)));
   need(CorrectedGearAdmissionProof.verify(signed,m,kind,m.scope().expires()+1,key,false,null)==null);
   var wrong=tag.clone();wrong[0]^=1;need(CorrectedGearAdmissionProof.verify(new CorrectedGearAdmissionProof.Signed(raw,wrong),m,kind,now,key,false,null)==null);
   need(CorrectedGearAdmissionProof.verify(signed,m,"rank".equals(k)?CorrectedGearAdmissionProof.TITLE:CorrectedGearAdmissionProof.RANK,now,key,false,null)==null);
  }
  System.out.println("PASS "+n+" corrected Python durable rank/title signer -> actual native proof verifier, exact plan, stable repeat, expiry and tamper refusal; synthetic fixture only");
 }
}
