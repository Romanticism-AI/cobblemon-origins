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
  try(var files=Files.list(root)){for(Path p:files.toList())Files.delete(p);}Files.delete(root);System.out.println("PASS bounded 180k exact guardian source transport, no ACK before worker, authenticated ACK/replay/wrong runtime refusal (detached only)");
 }
}
