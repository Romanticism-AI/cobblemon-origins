package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
import javax.crypto.SecretKey;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Same actual returned item/projected inventory and independent stock
 * returned credit source. RESERVED and STARTED-ready are distinct wires. */
public final class CorrectedCaptureReturnAuthorization {
 public static final String RESERVED="ORIGINS-STAGE33-CORRECTED-MISSED-RETURN-RESERVED-V1",READY="ORIGINS-STAGE33-CORRECTED-MISSED-RETURN-READY-V1";
 private final CorrectedCaptureNativeObserver.Seat seat;private final CorrectedOwnerPermit.Plan plan;private final String priorReceipt,item,dropSha,before,after;private final int selected,received;private final long observed,expires;private final byte[] raw,tag;private final boolean ready;
 private CorrectedCaptureReturnAuthorization(CorrectedCaptureNativeObserver.Seat s,CorrectedOwnerPermit.Plan p,String prior,String item,String drop,String before,String after,int selected,int received,long observed,long expires,byte[] raw,byte[] tag,boolean ready){seat=s;plan=p;priorReceipt=prior;this.item=item;dropSha=drop;this.before=before;this.after=after;this.selected=selected;this.received=received;this.observed=observed;this.expires=expires;this.raw=raw==null?null:raw.clone();this.tag=tag==null?null:tag.clone();this.ready=ready;}
 public CorrectedCaptureNativeObserver.Seat seat(){return seat;}public CorrectedOwnerPermit.Plan plan(){return plan;}public String priorReceipt(){return priorReceipt;}public UUID item(){return UUID.fromString(item.replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));}public boolean ready(){return ready;}public byte[] commonRaw(){return raw==null?null:raw.clone();}public byte[] commonTag(){return tag==null?null:tag.clone();}
 public boolean current(CorrectedCaptureNativeObserver.Seat expected,CorrectedCaptureNativeObserver.DropOffer actual,long now){
  if(actual==null||!seat.equals(expected)||observed>now||now>expires||!CorrectedCaptureEconomyBridge.joins(seat,plan,true,now))return false;
  var e=actual.evidence();return seat.fields().entrySet().stream().allMatch(x->Objects.equals(x.getValue(),e.get(x.getKey())))&&item.equals(e.get("returnedItemEntity"))&&before.equals(e.get("modeBefore"))&&after.equals(e.get("modeAfter"))&&Integer.valueOf(selected).equals(e.get("selected"))&&Integer.valueOf(received).equals(e.get("receivedSlot"));
 }
 private static String s(JsonObject o,String k){return ModeV2DeploymentPermit.str(o,k);}
 private static long n(JsonObject o,String k){return ModeV2DeploymentPermit.num(o,k);}
 private static UUID id(JsonObject o,String k){String x=s(o,k);var u=UUID.fromString(x);if(!u.toString().equals(x)||!FiftyRegionalAdmission.real(u))throw new IllegalArgumentException();return u;}
 private static String json(Object v){return CorrectedCaptureBallFingerprint.canonical(new GsonBuilder().disableHtmlEscaping().create().toJsonTree(v));}
 private static byte[] hex(JsonObject o,String k,int max){String x=s(o,k);if(x.length()<2||x.length()>max*2||!x.matches("[a-f0-9]+")||x.length()%2!=0)throw new IllegalArgumentException();return HexFormat.of().parseHex(x);}
 public static CorrectedCaptureReturnAuthorization verify(CorrectedCaptureNativeObserver.Seat seat,byte[] raw,byte[] tag,SecretKey witness,long now){
  try{
   if(seat==null||!seat.valid()||raw==null||raw.length>32768||!ModeCaptureSpawnProof.authentic(witness,raw,tag))return null;var doc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII));if(!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(doc).getBytes(java.nio.charset.StandardCharsets.US_ASCII)))return null;var arr=doc.getAsJsonArray();if(arr.size()!=2)return null;String domain=arr.get(0).getAsString();boolean ready=READY.equals(domain);if(!ready&&!RESERVED.equals(domain))return null;
   var o=arr.get(1).getAsJsonObject();var fields=new HashSet<>(Set.of("scope","seat","plan","priorReceipt","returnedItemEntity","dropOfferSha","modeBefore","modeAfter","receivedSlot","selected","observed","expires"));if(!ready)fields.add("commonPermit");ModeV2DeploymentPermit.exact(o,fields);
   if(!CorrectedCaptureBallFingerprint.canonical(o.get("scope")).equals(json(CorrectedCaptureNativeObserver.modeScope(seat.scope())))||!CorrectedCaptureBallFingerprint.canonical(o.get("seat")).equals(json(seat.fields())))return null;
   var p=o.getAsJsonObject("plan");ModeV2DeploymentPermit.exact(p,Set.of("schema","stage","geometry","packset","world","deployment","owner","session","nonce","lane","revision","observed","expires","intent"));if(!"origins/corrected-owner-fence/1".equals(s(p,"schema")))return null;
   var plan=new CorrectedOwnerPermit.Plan(s(p,"stage"),s(p,"geometry"),s(p,"packset"),id(p,"world"),id(p,"deployment"),id(p,"owner"),id(p,"session"),id(p,"nonce"),s(p,"lane"),n(p,"revision"),n(p,"observed"),n(p,"expires"),s(p,"intent"));
   String prior=s(o,"priorReceipt"),item=s(o,"returnedItemEntity"),drop=s(o,"dropOfferSha"),before=s(o,"modeBefore"),after=s(o,"modeAfter");int selected=Math.toIntExact(n(o,"selected")),received=Math.toIntExact(n(o,"receivedSlot"));long t=n(o,"observed"),u=n(o,"expires");
   if(!item.matches("[0-9a-f]{32}")||item.equals("0".repeat(32))||!FiftyRegionalAdmission.digest(prior)||!FiftyRegionalAdmission.digest(drop)||!FiftyRegionalAdmission.digest(before)||!FiftyRegionalAdmission.digest(after)||before.equals(after)||selected<0||selected>8||received<0||received>=36||plan.observed()>t||t>now||u<now||u>plan.expires()||ready&&u-t>20||!CorrectedCaptureEconomyBridge.joins(seat,plan,true,now))return null;
   byte[] cr=null,ct=null;if(!ready){var c=o.getAsJsonObject("commonPermit");ModeV2DeploymentPermit.exact(c,Set.of("raw","tag"));cr=hex(c,"raw",4096);ct=hex(c,"tag",32);if(ct.length!=32)return null;var cp=JsonParser.parseString(new String(cr,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();ModeV2DeploymentPermit.exact(cp,Set.of("plan","phase","tick"));if(!"RESERVED".equals(s(cp,"phase"))||!p.equals(cp.getAsJsonObject("plan"))||n(cp,"tick")<plan.observed()||n(cp,"tick")>t)return null;}
   return new CorrectedCaptureReturnAuthorization(seat,plan,prior,item,drop,before,after,selected,received,t,u,cr,ct,ready);
  }catch(Exception|LinkageError denied){return null;}
 }
}
