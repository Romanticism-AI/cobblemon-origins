package origins.nativeproof;
import java.util.*;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.nio.charset.StandardCharsets;
import javax.crypto.spec.SecretKeySpec;
/** Detached file transport only: no actual survey, native battle, or permit host. */
final class CorrectedGuardianLifecyclePortTest {
 private static byte[] k(int i){byte[] b=new byte[32];Arrays.fill(b,(byte)i);return b;}
 private static void need(boolean x){if(!x)throw new AssertionError();}
 private static byte[] wire(Object x){return Stage33PairGuardianEventExporter.canonical(x);}
 private static String id(String prefix,byte[] raw)throws Exception{return ModeCaptureSpawnProof.serial((prefix+ModeCaptureSpawnProof.serial(raw)).getBytes(StandardCharsets.US_ASCII));}
 private static void ack(Path root,byte[] source,byte[] worker,Map<String,Object> body)throws Exception{
  var j=new com.google.gson.JsonObject();j.add("scope",new com.google.gson.Gson().toJsonTree(body.get("scope")));for(var e:body.entrySet())if(!e.getKey().equals("scope")){if(e.getValue()==null)j.add(e.getKey(),com.google.gson.JsonNull.INSTANCE);else j.addProperty(e.getKey(),e.getValue().toString());}var arr=new com.google.gson.JsonArray();arr.add(CorrectedGuardianLifecyclePort.ACK);arr.add(j);byte[] raw=CorrectedCaptureBallFingerprint.canonical(arr).getBytes(StandardCharsets.US_ASCII);var envelope=new TreeMap<String,Object>();envelope.put("raw",HexFormat.of().formatHex(raw));envelope.put("tag",GuardianMultiReviewReceipt.mac(worker,raw));RenewableNativeReceiptSpool.publishCorrectedGuardianExact(root,id("origins-guardian-lifecycle-ack/",source),wire(envelope));
 }
 private static void frame(Path root,CorrectedOriginScope sc,String runtime,UUID boot,long observed,List<List<String>> rows,byte[] k)throws Exception{
  var body=new TreeMap<String,Object>();body.put("scope",new TreeMap<>(sc.fields()));body.put("runtimeSha",runtime);body.put("boot",FiftyRegionalAdmission.hex(boot));body.put("observed",observed);body.put("expires",observed+12);body.put("rows",rows);
  var raw=wire(List.of("ORIGINS-CORRECTED-GUARDIAN-ROOM-CONTROL-V1",body));var wrap=new TreeMap<String,Object>();wrap.put("raw",HexFormat.of().formatHex(raw));wrap.put("tag",GuardianMultiReviewReceipt.mac(k,raw));Path file=root.resolve("guardian-room-control-"+FiftyRegionalAdmission.hex(boot)+"-"+String.format(Locale.ROOT,"%020d",observed)+".receipt");Files.write(file,wire(wrap));Files.setPosixFilePermissions(file,PosixFilePermissions.fromString("rw-------"));
 }
 private static void roomTest(Path root,CorrectedOriginScope sc,String runtime,byte[] survey,byte[] spawn,byte[] terminal,byte[] completion,byte[] permit,byte[] worker)throws Exception{
  Thread game=Thread.currentThread();var task=new java.util.concurrent.FutureTask<>(()->new CorrectedGuardianLifecyclePort(true,root,game,sc,runtime,survey,spawn,terminal,completion,permit,new SecretKeySpec(worker,"HmacSHA256")));new Thread(task).start();var port=task.get();UUID boot=new UUID(0,900),actor=new UUID(0,11),session=new UUID(0,12),other=new UUID(0,13),run=new UUID(0,14);long t=1L<<34;
  need(!port.roomSeat(boot,actor,session,t).known());
  frame(root,sc,runtime,boot,t,List.of(),worker);for(int i=0;i<60&&!port.roomSeat(boot,actor,session,t).known();i++){port.pumpRoom(boot);Thread.sleep(10);}
  need(port.roomSeat(boot,actor,session,t).absent());need(!port.roomSeat(boot,actor,session,t+12).known());need(!port.roomSeat(other,actor,session,t).known());
  frame(root,sc,runtime,boot,t+1,List.of(List.of(FiftyRegionalAdmission.hex(actor),FiftyRegionalAdmission.hex(session),FiftyRegionalAdmission.hex(run),"started")),worker);for(int i=0;i<60&&!port.roomSeat(boot,actor,session,t+1).started();i++){port.pumpRoom(boot);Thread.sleep(10);}
  var seat=port.roomSeat(boot,actor,session,t+1);need(seat.known()&&!seat.absent()&&seat.started()&&seat.run().equals(FiftyRegionalAdmission.hex(run)));need(!port.roomSeat(boot,actor,other,t+1).started());need(!port.roomSeat(boot,other,session,t+1).known());
  String exactRun=FiftyRegionalAdmission.hex(run);need(!port.terminalSeat(boot,actor,session,exactRun,t+1));
  frame(root,sc,runtime,boot,t+2,List.of(List.of(FiftyRegionalAdmission.hex(actor),FiftyRegionalAdmission.hex(session),exactRun,"terminal")),worker);for(int i=0;i<60&&!port.terminalSeat(boot,actor,session,exactRun,t+2);i++){port.pumpRoom(boot);Thread.sleep(10);}
  need(port.terminalSeat(boot,actor,session,exactRun,t+2));need(!port.roomSeat(boot,actor,session,t+2).started());need(!port.terminalSeat(boot,actor,other,exactRun,t+2));need(!port.terminalSeat(boot,other,session,exactRun,t+2));need(!port.terminalSeat(other,actor,session,exactRun,t+2));need(!port.terminalSeat(boot,actor,session,FiftyRegionalAdmission.hex(other),t+2));need(!port.terminalSeat(boot,actor,session,exactRun,t+14));
  frame(root,sc,runtime,boot,t+3,List.of(),k(7));for(int i=0;i<60&&port.roomSeat(boot,actor,session,t+3).known();i++){port.pumpRoom(boot);Thread.sleep(10);}
  need(!port.roomSeat(boot,actor,session,t+3).known());need(!port.terminalSeat(boot,actor,session,exactRun,t+3));port.close();
 }
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("origins-guardian-lifecycle-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))).toRealPath();
  var sc=new CorrectedOriginScope(new UUID(0,90),new UUID(0,91),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);need(sc.exact());
  byte[] survey=k(1),spawn=k(2),terminal=k(3),completion=k(4),permit=k(5),worker=k(6);String runtime="f".repeat(64),run=FiftyRegionalAdmission.hex(new UUID(0,100));
  var port=new CorrectedGuardianLifecyclePort(true,root,new Thread(),sc,runtime,survey,spawn,terminal,completion,permit,new SecretKeySpec(worker,"HmacSHA256"));
  var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(sc.fields()));v.put("run",run);v.put("detached","x".repeat(180000));byte[] raw=wire(List.of(CorrectedGuardianLifecyclePort.TERMINAL,v));String seal=GuardianMultiReviewReceipt.mac(terminal,raw);
  need(!port.publish(raw,"0".repeat(64)));need(!port.publish(raw,seal));Path source=root.resolve(id("origins-guardian-lifecycle/",raw)+".receipt");need(Files.exists(source)&&Files.size(source)>180000);
  var body=new TreeMap<String,Object>();body.put("scope",new TreeMap<>(sc.fields()));body.put("run",run);body.put("sourceSha",ModeCaptureSpawnProof.serial(raw));body.put("runtimeSha",runtime);body.put("domain",CorrectedGuardianLifecyclePort.TERMINAL);body.put("kind","accepted");body.put("payload",null);
  // Gson omits null map values in stock exporter, use explicit JsonNull to keep wire exact.
  var j=new com.google.gson.JsonObject();j.add("scope",new com.google.gson.Gson().toJsonTree(new TreeMap<>(sc.fields())));for(var e:body.entrySet())if(!e.getKey().equals("scope")){if(e.getValue()==null)j.add(e.getKey(),com.google.gson.JsonNull.INSTANCE);else j.addProperty(e.getKey(),e.getValue().toString());}
  var a=new com.google.gson.JsonArray();a.add(CorrectedGuardianLifecyclePort.ACK);a.add(j);byte[] ackRaw=CorrectedCaptureBallFingerprint.canonical(a).getBytes(StandardCharsets.US_ASCII);
  var env=new TreeMap<String,Object>();env.put("raw",HexFormat.of().formatHex(ackRaw));env.put("tag",GuardianMultiReviewReceipt.mac(worker,ackRaw));RenewableNativeReceiptSpool.publishCorrectedGuardianExact(root,id("origins-guardian-lifecycle-ack/",raw),wire(env));
  need(port.publish(raw,seal));need(port.publish(raw,seal));
  var v2=new TreeMap<>(v);v2.put("run",FiftyRegionalAdmission.hex(new UUID(0,101)));byte[] wrong=wire(List.of(CorrectedGuardianLifecyclePort.TERMINAL,v2));var bad=new TreeMap<>(body);bad.put("run",v2.get("run"));bad.put("sourceSha",ModeCaptureSpawnProof.serial(wrong));bad.put("runtimeSha","e".repeat(64));ack(root,wrong,worker,bad);need(!port.publish(wrong,GuardianMultiReviewReceipt.mac(terminal,wrong)));
  roomTest(root,sc,runtime,survey,spawn,terminal,completion,permit,worker);
  try(var files=Files.list(root)){for(Path p:files.toList())Files.delete(p);}Files.delete(root);System.out.println("PASS bounded 180k exact guardian source transport, no ACK before worker, authenticated ACK/replay/wrong runtime refusal; boot-bound complete room cache, absence/held/exact terminal-only/wrong session/stale/tamper refusal (detached only)");
 }
}
