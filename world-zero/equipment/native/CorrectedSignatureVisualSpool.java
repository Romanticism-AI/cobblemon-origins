package origins.equipment;
import com.google.gson.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
/** Detached wire for an independently reviewed actual native title request.
 * Never signs statements, sends a pack, or treats a response as approval until
 * visual control verifies all three independent Ed25519 signatures. */
final class CorrectedSignatureVisualSpool{
 static final String SCHEMA="origins/native-signature-title-review/1";
 static byte[] request(CorrectedSignatureVisualControl.TitleReviewRequest q){if(q==null||!CorrectedGearReadControl.uuid(q.owner())||!CorrectedGearReadControl.uuid(q.session())||!CorrectedGearReadControl.uuid(q.serial())||q.observed()<0||q.revision()<1||q.epoch()<1||q.grade()<1||q.grade()>3||!CorrectedGearReceipt.hash(q.profile())||CorrectedSignaturePilotPolicy.item(q.item(),q.grade())==null)throw new IllegalArgumentException("exact title review request");var map=new TreeMap<String,Object>();map.put("schema",SCHEMA);map.put("owner",q.owner().toString());map.put("session",q.session().toString());map.put("serial",q.serial().toString());map.put("item",q.item());map.put("grade",q.grade());map.put("epoch",q.epoch());map.put("registryRevision",q.revision());map.put("observed",q.observed());map.put("profile",q.profile());map.put("resourceStatement",HexFormat.of().formatHex(q.resourceStatement()));map.put("registryStatement",HexFormat.of().formatHex(q.registryStatement()));map.put("titleStatement",HexFormat.of().formatHex(q.titleStatement()));return CorrectedGearReadControl.canonical(map);}
 static CorrectedSignatureVisualControl.ProofWire proof(CorrectedSignatureVisualControl.TitleReviewRequest q,byte[] response){try{if(response==null||response.length<1||response.length>4096)return null;var j=JsonParser.parseString(new String(response,StandardCharsets.US_ASCII)).getAsJsonObject();if(!j.keySet().equals(Set.of("schema","requestSha","resourceSignature","registrySignature","titleSignature"))||!Arrays.equals(response,CorrectedGearReadControl.canonical(j))||!SCHEMA.equals(j.get("schema").getAsString())||!CorrectedGearCombatView.sha(request(q)).equals(j.get("requestSha").getAsString()))return null;var a=hex(j,"resourceSignature");var b=hex(j,"registrySignature");var c=hex(j,"titleSignature");return new CorrectedSignatureVisualControl.ProofWire(q.owner(),q.session(),q.serial(),q.item(),q.grade(),q.epoch(),q.revision(),a,b,c);}catch(Exception|LinkageError denied){return null;}}
 private static byte[] hex(JsonObject j,String k){String s=j.get(k).getAsString();if(!s.matches("[a-f0-9]{128}"))throw new IllegalArgumentException("exact Ed25519 signature bytes");return HexFormat.of().parseHex(s);}
 private CorrectedSignatureVisualSpool(){}
}
