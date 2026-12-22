package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
import javax.crypto.SecretKey;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Exact worker RESERVED response to an actual authenticated native capture
 * request. Producer signed scope and nested paid reservation; native common
 * owner fence independently verifies coordinator permit before actual P. */
public final class CorrectedCaptureRequestAck {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-PLAYER-REQUEST-ACK-V1";
 private final CorrectedOriginScope scope;private final String requestSha,slot;private final UUID request,actor,session;private final long generation,observed,expires;private final CorrectedOwnerPermit.Plan plan;private final byte[] commonRaw,commonTag;private final CorrectedCaptureSpawnHost.PaidReservation paid;
 private CorrectedCaptureRequestAck(CorrectedOriginScope s,String requestSha,UUID request,UUID actor,UUID session,String slot,long generation,CorrectedOwnerPermit.Plan plan,byte[] commonRaw,byte[] commonTag,CorrectedCaptureSpawnHost.PaidReservation paid,long observed,long expires){scope=s;this.requestSha=requestSha;this.request=request;this.actor=actor;this.session=session;this.slot=slot;this.generation=generation;this.plan=plan;this.commonRaw=commonRaw.clone();this.commonTag=commonTag.clone();this.paid=paid;this.observed=observed;this.expires=expires;}
 public CorrectedOriginScope scope(){return scope;}public UUID actor(){return actor;}public UUID session(){return session;}public UUID request(){return request;}public String slot(){return slot;}public long generation(){return generation;}public CorrectedOwnerPermit.Plan plan(){return plan;}public byte[] commonRaw(){return commonRaw.clone();}public byte[] commonTag(){return commonTag.clone();}public CorrectedCaptureSpawnHost.PaidReservation paid(){return paid;}
 public boolean current(CorrectedOriginScope s,long now){return scope.equals(s)&&observed<=now&&now<=expires;}
 public boolean matches(CorrectedCaptureRequestObserver.Request r,long now){try{return r!=null&&current(scope,now)&&requestSha.equals(ModeCaptureSpawnProof.serial(r.payload()))&&request.equals(UUID.fromString(((String)r.fields().get("request")).replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5")))&&slot.equals(r.fields().get("slot"))&&Long.valueOf(generation).equals(r.fields().get("generation"));}catch(Exception denied){return false;}}
 private static String s(JsonObject o,String k){return ModeV2DeploymentPermit.str(o,k);}
 private static long n(JsonObject o,String k){return ModeV2DeploymentPermit.num(o,k);}
 private static UUID id(JsonObject o,String k){return ModeV2DeploymentPermit.uid(o,k);}
 private static UUID uuid(JsonObject o,String k){String x=s(o,k);UUID u=UUID.fromString(x);if(!u.toString().equals(x)||!FiftyRegionalAdmission.real(u))throw new IllegalArgumentException();return u;}
 private static String json(Object v){return CorrectedCaptureBallFingerprint.canonical(new GsonBuilder().disableHtmlEscaping().create().toJsonTree(v));}
 private static boolean scope(CorrectedOriginScope expected,JsonObject o){return CorrectedCaptureBallFingerprint.canonical(o).equals(json(CorrectedCaptureNativeObserver.modeScope(expected)));}
 private static byte[] hex(JsonObject o,String k,int max){String x=s(o,k);if(x.length()<2||x.length()>max*2||!x.matches("[a-f0-9]+")||x.length()%2!=0)throw new IllegalArgumentException();return HexFormat.of().parseHex(x);}
 public static CorrectedCaptureRequestAck verify(CorrectedOriginScope scope,byte[] raw,byte[] tag,SecretKey witness,SecretKey ball,long now){
  try{
   if(scope==null||!scope.exact()||raw==null||raw.length>32768||!ModeCaptureSpawnProof.distinct(witness,ball)||!ModeCaptureSpawnProof.authentic(witness,raw,tag))return null;var doc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII));if(!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(doc).getBytes(java.nio.charset.StandardCharsets.US_ASCII)))return null;var a=doc.getAsJsonArray();if(a.size()!=2||!DOMAIN.equals(a.get(0).getAsString()))return null;
   var o=a.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(o,Set.of("scope","requestSha","request","actor","session","slot","generation","plan","commonPermit","ballReservation","observed","expires"));if(!scope(scope,o.getAsJsonObject("scope")))return null;
   String requestSha=s(o,"requestSha"),slot=s(o,"slot");UUID request=id(o,"request"),actor=id(o,"actor"),session=id(o,"session");long gen=n(o,"generation"),t=n(o,"observed"),u=n(o,"expires");if(!FiftyRegionalAdmission.digest(requestSha)||!slot.matches("[a-z0-9-]+/bed-01")||gen<=0||t>now||u<now||!FiftyRegionalAdmission.real(request)||!FiftyRegionalAdmission.real(actor)||!FiftyRegionalAdmission.real(session))return null;
   var p=o.getAsJsonObject("plan");ModeV2DeploymentPermit.exact(p,Set.of("schema","stage","geometry","packset","world","deployment","owner","session","nonce","lane","revision","observed","expires","intent"));if(!"origins/corrected-owner-fence/1".equals(s(p,"schema")))return null;
   var plan=new CorrectedOwnerPermit.Plan(s(p,"stage"),s(p,"geometry"),s(p,"packset"),uuid(p,"world"),uuid(p,"deployment"),uuid(p,"owner"),uuid(p,"session"),uuid(p,"nonce"),s(p,"lane"),n(p,"revision"),n(p,"observed"),n(p,"expires"),s(p,"intent"));
   if(!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!actor.equals(plan.owner())||!session.equals(plan.session())||!request.equals(plan.nonce())||!"CAPTURE_STOCK".equals(plan.lane())||plan.revision()<=0||plan.observed()>t||plan.expires()!=u||u-plan.observed()>80||!FiftyRegionalAdmission.digest(plan.intent()))return null;
   var common=o.getAsJsonObject("commonPermit");ModeV2DeploymentPermit.exact(common,Set.of("raw","tag"));byte[] cr=hex(common,"raw",4096),ct=hex(common,"tag",32);if(ct.length!=32)return null;var cp=JsonParser.parseString(new String(cr,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();ModeV2DeploymentPermit.exact(cp,Set.of("plan","phase","tick"));if(!"RESERVED".equals(s(cp,"phase"))||!p.equals(cp.getAsJsonObject("plan"))||n(cp,"tick")<plan.observed()||n(cp,"tick")>t)return null;
   var br=o.getAsJsonObject("ballReservation");ModeV2DeploymentPermit.exact(br,Set.of("raw","tag"));byte[] pr=hex(br,"raw",4096),pt=hex(br,"tag",32);var env=JsonParser.parseString(new String(pr,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();if(env.size()!=2||!"ORIGINS-STAGE33-CORRECTED-CAPTURE-PAID-RESERVATION-V1".equals(env.get(0).getAsString()))return null;
   var q=env.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(q,Set.of("scope","slot","generation","actor","session","ballReservation","paidBallProofSha","unitFingerprint","ballItem","observed","expires"));if(!scope(scope,q.getAsJsonObject("scope")))return null;
   var paid=new CorrectedCaptureSpawnHost.PaidReservation(scope,s(q,"slot"),n(q,"generation"),id(q,"actor"),id(q,"session"),id(q,"ballReservation"),s(q,"paidBallProofSha"),s(q,"unitFingerprint"),s(q,"ballItem"),n(q,"observed"),n(q,"expires"),pt);
   if(!paid.exact(scope,slot,gen,actor,session,now,ball)||!request.equals(paid.reservation())||!plan.intent().equals(paid.paidBallProofSha())||!CorrectedCaptureRequestObserver.MODE_UNIT.equals(paid.unitFingerprint())||paid.observed()!=plan.observed()||paid.expires()!=u||!Arrays.equals(pr,paid.payload()))return null;
   return new CorrectedCaptureRequestAck(scope,requestSha,request,actor,session,slot,gen,plan,cr,ct,paid,t,u);
  }catch(Exception|LinkageError denied){return null;}
 }
}
