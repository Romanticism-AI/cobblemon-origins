package origins.nativeproof;

import com.google.gson.JsonParser;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

// Exact native terminal-only review verifier; no registration, save,
// removal, retirement or reward. Future native adapter must supply the
// actual retained Terminal from the exact selected native assembly.
final class GuardianUnreturnedReviewWire {
 static final String DOMAIN="ORIGINS-CORRECTED-GUARDIAN-UNRETURNED-RETIREMENT-REVIEW-V1";
 record Review(long deadline,long issued,long expires){}
 private static boolean deadline(String site,long terminal,long deadline){
  if(terminal<0||deadline<terminal||!Stage33ReturnPathWitness.ROUTES.containsKey(site))return false;
  long delta=deadline-terminal;
  return Stage33EggContactWitness.SITES.containsKey(site)?delta==2400||delta>=13200&&delta<14400:delta==13200;
 }
 private static boolean key(byte[] k,String pin){return k!=null&&k.length==32&&!Arrays.equals(k,new byte[32])&&Stage33SoloGuardianEventExporter.sha(k).equals(pin);}
 static Review verify(GuardianSelectedBattleSession.Terminal t,UUID boot,long now,byte[] raw,String tag,byte[] independent,String pin){
  if(t==null||!FiftyRegionalAdmission.real(boot)||!key(independent,pin)||raw==null||raw.length>8192)return null;
  try{
   var b=t.bound();var p=b.prepared().permit();
   var parsed=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(parsed.size()!=2)return null;
   var v=parsed.get(1).getAsJsonObject();long deadline=ModeV2DeploymentPermit.num(v,"deadline"),issued=ModeV2DeploymentPermit.num(v,"issued"),expires=ModeV2DeploymentPermit.num(v,"expires");
   var expected=new TreeMap<String,Object>();expected.put("scope",new TreeMap<>(p.scope()));expected.put("boot",FiftyRegionalAdmission.hex(boot));expected.put("run",p.run());expected.put("nonce",FiftyRegionalAdmission.hex(p.nonce()));expected.put("permitSha",p.permitSha());expected.put("reason","return-window-expired");expected.put("terminalSha",t.digest());expected.put("terminalTick",t.tick());expected.put("deadline",deadline);expected.put("seats",p.seats().stream().map(x->List.of(FiftyRegionalAdmission.hex(x.actor()),FiftyRegionalAdmission.hex(x.session()),FiftyRegionalAdmission.hex(x.lead()))).toList());expected.put("specimens",b.prepared().identities().stream().map(x->List.of(FiftyRegionalAdmission.hex(x.entity()),FiftyRegionalAdmission.hex(x.pokemon()))).toList());expected.put("issued",issued);expected.put("expires",expires);
   return exactWire(raw,tag,independent,expected,p.site(),now,t.tick(),deadline,issued,expires)?new Review(deadline,issued,expires):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 // Pure exact byte seam shared by detached Python->Java fixture tests only.
 static boolean exactWire(byte[] raw,String tag,byte[] key,Map<String,Object> expected,String site,long now,long terminal,long deadline,long issued,long expires){
  try{return raw!=null&&raw.length<=8192&&tag!=null&&tag.matches("[a-f0-9]{64}")&&key!=null&&key.length==32&&!Arrays.equals(key,new byte[32])&&deadline(site,terminal,deadline)&&deadline<=issued&&issued<=now&&now<expires&&expires-issued<=120&&Arrays.equals(raw,Stage33PairGuardianEventExporter.canonical(List.of(DOMAIN,new TreeMap<>(expected))))&&MessageDigest.isEqual(tag.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII));}catch(RuntimeException|LinkageError refused){return false;}
 }
}
