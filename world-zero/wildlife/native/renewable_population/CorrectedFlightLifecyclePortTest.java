package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
/** Detached actual Java port against Python signed files and the shared SQLite
 * journal. No native Minecraft world, entity, authenticated session or reward. */
public final class CorrectedFlightLifecyclePortTest{
 private static void need(boolean b,String m){if(!b)throw new AssertionError(m);}
 private static UUID id(String x){return UUID.fromString(x.substring(0,8)+"-"+x.substring(8,12)+"-"+x.substring(12,16)+"-"+x.substring(16,20)+"-"+x.substring(20));}
 private static Map<String,Object> base(CorrectedOriginScope scope,long gen){var m=new TreeMap<String,Object>();m.put("scope",scope.fields());m.put("mode",CorrectedFlightLifecycleHost.MODE);m.put("slot",CorrectedFlightLifecycleHost.SLOT);m.put("policy",CorrectedFlightLifecycleHost.POLICY);m.put("generation",gen);m.put("entity","00000000000000000000000000000001");m.put("pokemon","00000000000000000000000000000002");return m;}
 private static SecretKeySpec key(int n){byte[] a=new byte[32];Arrays.fill(a,(byte)n);return new SecretKeySpec(a,"HmacSHA256");}
 private static CorrectedFlightLifecycleHost.Signed sign(String d,Map<String,Object> m,int k)throws Exception{byte[] raw=CorrectedCaptureBallFingerprint.canonical(new GsonBuilder().serializeNulls().create().toJsonTree(List.of(d,m))).getBytes(StandardCharsets.US_ASCII);return new CorrectedFlightLifecycleHost.Signed(raw,ModeCaptureSpawnProof.mac(key(k),raw));}
 private static <T>T worker(Callable<T> c)throws Exception{var f=new FutureTask<T>(c);var t=new Thread(f,"flight-detached-worker");t.start();try{return f.get(5,TimeUnit.SECONDS);}finally{t.join();}}
 private static String val(JsonObject j,String k){return j.get(k).getAsString();}
 public static void main(String[] args)throws Exception{
  need(args.length==3,"scope, spool, phase");var j=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var q=j.getAsJsonObject("scope");
  var scope=new CorrectedOriginScope(id(val(q,"deployment")),id(val(q,"world")),val(q,"archive"),val(q,"stage"),val(q,"packset"),val(q,"policy"),val(q,"geometryBasis"),val(q,"pairSelection"),val(q,"soloSelection"));need(scope.exact(),"exact detached scope");
  String runtime=val(j,"runtime");long now=j.get("now").getAsLong();Path root=Path.of(args[1]);Thread game=Thread.currentThread();var frameKey=key(62);
  var p=worker(()->CorrectedFlightLifecyclePort.openOffThread(true,game,root,scope,runtime,new UUID(0,45),frameKey,CorrectedNativeFlightMotion.sha(frameKey.getEncoded())));need(p!=null,"port startup");
  need(!p.refreshOffThread()&&!p.drainOffThread(),"native thread may not perform I/O");need(worker(p::refreshOffThread),"actual Python signed frame");need(p.current(scope,CorrectedFlightLifecycleHost.POLICY,now),"fresh exact control");
  var d=base(scope,1);String phase=args[2],domain;int k;
  switch(phase){
   case "prepared"->{need(Objects.equals(p.nextGeneration(now),1L),"fresh generation permit");domain=CorrectedFlightLifecycleHost.PREPARED;k=80;d.put("species","cobblemon:spearow");d.put("level",2);d.put("positionMilli",List.of(933500,70000,569500));d.put("originalUnowned",true);d.put("markerPresent",false);d.put("observed",now);}
   case "bound"->{String prep=val(j,"preparedSha");var insert=p.insertion(1,prep,now);need(insert!=null&&p.insertion(1,"f".repeat(64),now)==null,"exact insert permit");domain=CorrectedFlightLifecycleHost.BOUND;k=81;d.put("preparedSha",prep);d.put("insertSha",CorrectedNativeFlightMotion.sha(insert.raw()));d.put("species","cobblemon:spearow");d.put("level",2);d.put("positionMilli",List.of(933500,70000,569500));d.put("stockAssociation",true);d.put("markerPresent",false);d.put("originalUnowned",true);d.put("observed",now);}
   case "arm"->{String bound=val(j,"boundSha");var due=p.due(1,bound,now);need(due!=null&&p.due(2,bound,now)==null,"exact scheduled due");domain=CorrectedFlightLifecycleHost.ARM;k=82;d.put("boundSha",bound);d.put("dueSha",CorrectedNativeFlightMotion.sha(due.raw()));d.put("due",now);d.put("observed",now);d.put("positionMilli",List.of(933500,70000,569500));d.put("stockAssociation",true);d.put("markerPresent",true);d.put("nativeGuardMounted",true);d.put("noGravity",true);d.put("flyPose",true);}
   case "terminal"->{var durable=p.durable(1,now);need(durable!=null&&durable.armSha()!=null,"exact durable arm control");domain=CorrectedFlightLifecycleHost.END;k=83;d.put("armSha",durable.armSha());d.put("dueSha",durable.dueSha());d.put("status","LANDED");d.put("moves",107);d.put("positionMilli",List.of(933500,70000,569500));d.put("markerPresent",true);d.put("nativeGuardMounted",true);d.put("landingPose",true);d.put("noGravity",false);d.put("observed",now);}
   case "flush"->{var durable=p.durable(1,now);var removal=p.removal(1,now);need(durable!=null&&durable.endSha()!=null&&removal!=null,"exact durable removal permit");domain=CorrectedFlightLifecycleHost.FLUSH;k=84;d.put("boundSha",durable.boundSha());d.put("dueSha",durable.dueSha());d.put("armSha",durable.armSha());d.put("endSha",durable.endSha());d.put("removeSha",CorrectedNativeFlightMotion.sha(removal.raw()));d.put("observed",now);d.put("flushTick",now);d.put("boot","0000000000000000000000000000002d");d.put("actualRemoval",true);d.put("explicitFlush",true);d.put("loadedAbsence",true);}
   default->throw new AssertionError("unknown test phase");
  }
  need(p.publish(domain,sign(domain,d,k)),"bounded actual Java queue");need(worker(p::drainOffThread),"actual Java native-source file write/fsync");need(!p.current(scope,CorrectedFlightLifecycleHost.POLICY,now+21),"expired control rejected");p.close();System.out.println("PASS native Java flight port "+phase+" immutable source");
 }
}
