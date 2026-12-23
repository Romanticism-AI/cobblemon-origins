package origins.nativeproof;
import java.util.*;
import java.nio.charset.StandardCharsets;
import com.google.gson.*;
import javax.crypto.SecretKey;
/** Worker-authenticated capture control, parsed off-thread and read-only on
 * the game thread. Exact scope, future insertion and seat proofs survive
 * immutable frame handoff; generic packets and booleans cannot mint them. */
public final class CorrectedCaptureControlFrame {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-CONTROL-V1";
 private static final Set<String> STATES=Set.of("prepared","inserting","bound","seated","debited","terminal","missed","removed","retired");
 private final CorrectedOriginScope scope;private final long issued,expires;private final Map<String,Long> available;private final Map<String,Row> rows;
 private record Row(String slot,long gen,String state,UUID entity,UUID pokemon,UUID actor,UUID session,String prepared,String bound,String retired,CorrectedCaptureInsertionPermit insertion,CorrectedCaptureNativeObserver.Seat seat,byte[] witness){}
 private CorrectedCaptureControlFrame(CorrectedOriginScope s,long issued,long expires,Map<String,Long> a,Map<String,Row> r){scope=s;this.issued=issued;this.expires=expires;available=Map.copyOf(a);rows=Map.copyOf(r);}
 public boolean current(CorrectedOriginScope expected,long now){return scope.equals(expected)&&issued<=now&&now<=expires;}
 public long nextGeneration(CorrectedOriginScope s,String slot,long now){return current(s,now)?available.getOrDefault(slot,0L):0L;}
 public boolean canPrepare(CorrectedOriginScope s,String slot,long gen,long now){return current(s,now)&&Objects.equals(available.get(slot),gen);}
 private boolean matches(Row r,CorrectedCaptureSpawnHost.Prepared p,long now){
  try{return p!=null&&r!=null&&current(p.paid().scope(),now)&&r.gen()==p.generation()&&r.entity().equals(p.entity())&&r.pokemon().equals(p.pokemon())&&r.actor().equals(p.actor())&&r.session().equals(p.session())&&r.prepared().equals(p.sha());}catch(Exception e){return false;}
 }
 public boolean prepared(CorrectedCaptureSpawnHost.Prepared p,long now){if(p==null)return false;var r=rows.get(p.slot());return matches(r,p,now)&&(r.state().equals("prepared")||r.state().equals("inserting"));}
 public CorrectedCaptureInsertionPermit insertion(CorrectedCaptureSpawnHost.Prepared p,long now){if(!prepared(p,now))return null;var r=rows.get(p.slot());return r.insertion()!=null&&r.insertion().insertTick()==now?r.insertion():null;}
 private boolean matches(Row r,CorrectedCaptureSpawnHost.Bound b,long now){try{return b!=null&&matches(r,b.prepared(),now)&&Objects.equals(r.bound(),b.sha());}catch(Exception e){return false;}}
 public boolean bound(CorrectedCaptureSpawnHost.Bound b,long now){if(b==null)return false;var r=rows.get(b.prepared().slot());return matches(r,b,now)&&!List.of("prepared","inserting","retired").contains(r.state());}
 public CorrectedCaptureNativeObserver.Seat seat(CorrectedCaptureSpawnHost.Bound b,long now){if(!bound(b,now))return null;var r=rows.get(b.prepared().slot());return r.seat()!=null&&Objects.equals(CorrectedCaptureSpawnHost.seatWitness(b),r.seat().witness())?r.seat():null;}
 public CorrectedCaptureNativeObserver.Seat seatAt(CorrectedOriginScope expected,String slot,long generation,long now){if(!current(expected,now))return null;var r=rows.get(slot);return r!=null&&r.gen()==generation?r.seat():null;}
 public byte[] witness(CorrectedCaptureNativeObserver.Seat seat,long now){if(seat==null||!current(seat.scope(),now))return null;var r=rows.get(seat.slot());return r!=null&&seat.equals(r.seat())&&r.witness()!=null?r.witness().clone():null;}
 public boolean retired(CorrectedCaptureSpawnHost.Bound b,long now){if(b==null)return false;var r=rows.get(b.prepared().slot());return matches(r,b,now)&&"retired".equals(r.state())&&FiftyRegionalAdmission.digest(r.retired());}
 private static String str(JsonObject v,String k){return ModeV2DeploymentPermit.str(v,k);}
 private static long n(JsonObject v,String k){return ModeV2DeploymentPermit.num(v,k);}
 private static UUID id(JsonObject v,String k){return ModeV2DeploymentPermit.uid(v,k);}
 private static String nullable(JsonObject v,String k){return v.get(k).isJsonNull()?null:str(v,k);}
 private static boolean sha(String v){return FiftyRegionalAdmission.digest(v);}
 private static JsonObject payload(CorrectedOriginScope scope,byte[] raw,byte[] tag,String domain,SecretKey key)throws Exception{
  if(raw==null||raw.length<1||raw.length>262144||!ModeCaptureSpawnProof.authentic(key,raw,tag))throw new IllegalArgumentException("wrong independent actual transport MAC");
  var d=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII));if(!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(d).getBytes(StandardCharsets.US_ASCII)))throw new IllegalArgumentException("noncanonical actual worker control");
  var a=d.getAsJsonArray();if(a.size()!=2||!domain.equals(a.get(0).getAsString()))throw new IllegalArgumentException("wrong actual worker domain");var v=a.get(1).getAsJsonObject();var s=v.getAsJsonObject("scope");var m=CorrectedCaptureNativeObserver.modeScope(scope);ModeV2DeploymentPermit.exact(s,m.keySet());for(var e:m.entrySet())if(!e.getValue().equals(str(s,e.getKey())))throw new IllegalArgumentException("wrong actual worker scope");return v;
 }
 private static byte[] raw(JsonObject v){ModeV2DeploymentPermit.exact(v,Set.of("raw","tag"));String s=str(v,"raw");if(s.length()>32768||!s.matches("[a-f0-9]+"))throw new IllegalArgumentException();return HexFormat.of().parseHex(s);}
 private static byte[] tag(JsonObject v){String x=str(v,"tag");if(x.length()!=64||!x.matches("[a-f0-9]+"))throw new IllegalArgumentException();return HexFormat.of().parseHex(x);}
 public static CorrectedCaptureControlFrame verify(CorrectedOriginScope scope,byte[] raw,byte[] tag,SecretKey key,long now){
  try{
   if(scope==null||!scope.exact())return null;var d=payload(scope,raw,tag,DOMAIN,key);ModeV2DeploymentPermit.exact(d,Set.of("scope","observed","expires","available","rows"));long t=n(d,"observed"),u=n(d,"expires");if(t>now||u<now||u-t>20)return null;var a=d.getAsJsonArray("available");var rr=d.getAsJsonArray("rows");if(a.size()>40||rr.size()>40)return null;
   var available=new HashMap<String,Long>();for(var x:a){var v=x.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("slot","generation"));String sl=str(v,"slot");long gen=n(v,"generation");if(!sl.matches("[a-z0-9-]+/bed-01")||gen<=0||available.put(sl,gen)!=null)return null;}
   var rows=new HashMap<String,Row>();var ids=new HashSet<UUID>();for(var x:rr){var v=x.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("slot","generation","state","entity","pokemon","actor","session","preparedSha","boundSha","retirementSha","insertion","seat"));String sl=str(v,"slot"),state=str(v,"state"),p=str(v,"preparedSha"),b=nullable(v,"boundSha"),r=nullable(v,"retirementSha");long gen=n(v,"generation");var e=id(v,"entity");var m=id(v,"pokemon");var actor=id(v,"actor");var session=id(v,"session");if(!sl.matches("[a-z0-9-]+/bed-01")||gen<=0||!STATES.contains(state)||!sha(p)||!ids.add(e)||!ids.add(m)||new HashSet<>(List.of(e,m,actor,session)).size()!=4||((state.equals("prepared")||state.equals("inserting"))?b!=null:!sha(b))||("retired".equals(state)?!sha(r):r!=null))return null;
    if(available.containsKey(sl)&&!"retired".equals(state))return null;CorrectedCaptureInsertionPermit ip=null;CorrectedCaptureNativeObserver.Seat seat=null;byte[] wt=null;
    if(!v.get("insertion").isJsonNull()){
     if(!"inserting".equals(state))return null;var w=v.getAsJsonObject("insertion");var ir=raw(w);var it=tag(w);var q=payload(scope,ir,it,CorrectedCaptureInsertionPermit.DOMAIN,key);ModeV2DeploymentPermit.exact(q,Set.of("scope","slot","generation","entity","pokemon","actor","session","ballReservation","preparedSha","issuedTick","insertTick"));
     ip=new CorrectedCaptureInsertionPermit(scope,str(q,"slot"),n(q,"generation"),id(q,"entity"),id(q,"pokemon"),id(q,"actor"),id(q,"session"),id(q,"ballReservation"),str(q,"preparedSha"),n(q,"issuedTick"),n(q,"insertTick"),it);
     if(!sl.equals(ip.slot())||gen!=ip.generation()||!e.equals(ip.entity())||!m.equals(ip.pokemon())||!actor.equals(ip.actor())||!session.equals(ip.session())||!p.equals(ip.preparedSha())||ip.issuedTick()>t||ip.insertTick()<t||ip.insertTick()<=ip.issuedTick()||ip.insertTick()-ip.issuedTick()>20||!Arrays.equals(ip.payload(),ir))return null;
    }
    if(!v.get("seat").isJsonNull()){
     if(List.of("prepared","inserting","bound","retired").contains(state))return null;var w=v.getAsJsonObject("seat");var sr=raw(w);wt=tag(w);var q=payload(scope,sr,wt,"ORIGINS-STAGE33-CORRECTED-CAPTURE-WITNESS-V1",key);ModeV2DeploymentPermit.exact(q,Set.of("scope","slot","generation","actor","session","entity","pokemon","ballReservation","paidBallProofSha","unitFingerprint","ballItem","witness"));
     seat=new CorrectedCaptureNativeObserver.Seat(scope,str(q,"slot"),n(q,"generation"),id(q,"actor"),id(q,"session"),id(q,"entity"),id(q,"pokemon"),id(q,"ballReservation"),str(q,"paidBallProofSha"),str(q,"unitFingerprint"),str(q,"ballItem"),str(q,"witness"));
     if(!seat.valid()||!sl.equals(seat.slot())||gen!=seat.generation()||!e.equals(seat.entity())||!m.equals(seat.pokemon())||!actor.equals(seat.actor())||!session.equals(seat.session())||!CorrectedCaptureNativeObserver.witness(seat,wt,key))return null;
    }
    if((!List.of("prepared","inserting","bound","retired").contains(state))!=(seat!=null)||rows.put(sl,new Row(sl,gen,state,e,m,actor,session,p,b,r,ip,seat,wt))!=null)return null;
   }
   return new CorrectedCaptureControlFrame(scope,t,u,available,rows);
  }catch(Exception|LinkageError denied){return null;}
 }
}
