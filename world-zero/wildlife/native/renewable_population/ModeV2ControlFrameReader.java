package origins.nativeproof;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.util.*;

/** Immutable independently signed control-frame transport. One read on
 * off-native worker; exact typed record reconstruction before atomic install.
 * No network, database, game call, default key or automatic scheduling. */
public final class ModeV2ControlFrameReader {
 private static final String SCHEMA="ORIGINS-STAGE33-MODE-V2-CONTROL-FRAME-V1";
 private static final int MAX=1_048_576;
 private ModeV2ControlFrameReader(){}
 private record Wire(byte[] payload,byte[] tag,JsonElement doc){}
 private static String str(JsonObject o,String k){var x=o.get(k);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);return x.getAsString();}
 private static long num(JsonObject o,String k){var x=o.get(k);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException(k);return x.getAsLong();}
 private static int integer(JsonObject o,String k){return Math.toIntExact(num(o,k));}
 private static UUID uuid(JsonObject o,String k){String s=str(o,k);if(!s.matches("[0-9a-f]{32}"))throw new IllegalArgumentException(k);return UUID.fromString(s.substring(0,8)+"-"+s.substring(8,12)+"-"+s.substring(12,16)+"-"+s.substring(16,20)+"-"+s.substring(20));}
 private static UUID optionalUuid(JsonObject o,String k){return o.get(k).isJsonNull()?null:uuid(o,k);}
 private static String optionalString(JsonObject o,String k){return o.get(k).isJsonNull()?null:str(o,k);}
 private static JsonObject obj(JsonElement x){if(!x.isJsonObject())throw new IllegalArgumentException("object");return x.getAsJsonObject();}
 private static JsonArray arr(JsonElement x){if(!x.isJsonArray())throw new IllegalArgumentException("array");return x.getAsJsonArray();}
 private static byte[] hex(String s){if(s.length()%2!=0||s.length()>MAX*2||!s.matches("[a-f0-9]+"))throw new IllegalArgumentException("hex");return HexFormat.of().parseHex(s);}
 private static byte[] raw(JsonElement e){return canonical(e).getBytes(StandardCharsets.US_ASCII);}
 private static String canonical(JsonElement e){
  if(e.isJsonNull())return "null";
  if(e.isJsonObject()){var o=e.getAsJsonObject();var j=new StringJoiner(",","{","}");for(var k:new TreeSet<>(o.keySet())){if(!k.matches("[A-Za-z0-9_.:/-]{1,200}"))throw new IllegalArgumentException("key");j.add("\""+k+"\":"+canonical(o.get(k)));}return j.toString();}
  if(e.isJsonArray()){var j=new StringJoiner(",","[","]");for(var v:e.getAsJsonArray())j.add(canonical(v));return j.toString();}
  var p=e.getAsJsonPrimitive();if(p.isString()&&p.getAsString().matches("[A-Za-z0-9_.:/-]{1,1048576}"))return "\""+p.getAsString()+"\"";
  if(p.isNumber()&&p.toString().matches("0|[1-9][0-9]{0,18}"))return p.toString();
  throw new IllegalArgumentException("control value");
 }
 private static Wire wire(JsonElement v){var o=obj(v);if(!o.keySet().equals(Set.of("payload","tag")))throw new IllegalArgumentException("wire");
  byte[] p=hex(str(o,"payload")),t=hex(str(o,"tag"));if(t.length!=32||p.length>16_384)throw new IllegalArgumentException("wire bounds");
  var doc=JsonParser.parseString(new String(p,StandardCharsets.US_ASCII));if(!MessageDigest.isEqual(p,raw(doc)))throw new IllegalArgumentException("noncanonical wire payload");return new Wire(p,t,doc);
 }
 private static JsonObject domain(Wire w,String domain){var a=arr(w.doc());if(a.size()!=2||!domain.equals(a.get(0).getAsString()))throw new IllegalArgumentException(domain);return obj(a.get(1));}
 private static void equal(Wire w,byte[] p){if(!MessageDigest.isEqual(w.payload(),p))throw new IllegalArgumentException("typed wire differs");}
 private static void scope(FiftyRegionalAdmission.Scope s,JsonObject o,boolean mode){
  byte[] want=FiftyRegionalAdmission.canonical(mode?ModeCaptureNativeObserver.modeScope(s):s.fields());if(!MessageDigest.isEqual(want,raw(o.get("scope"))))throw new IllegalArgumentException("scope");
 }
 private static <K,V> void put(Map<K,V> m,K k,V v){if(m.putIfAbsent(k,v)!=null)throw new IllegalArgumentException("duplicate control key");}
 private static ModeCaptureSpawnProof.Paid paid(FiftyRegionalAdmission.Scope s,JsonObject o){
  scope(s,o,true);return new ModeCaptureSpawnProof.Paid(s,str(o,"slot"),num(o,"generation"),uuid(o,"actor"),uuid(o,"session"),uuid(o,"reservation"),str(o,"ballItem"),str(o,"paidBallProofSha"),str(o,"unitFingerprint"),num(o,"observed"),num(o,"expires"));
 }
 private static ModeCaptureNativeObserver.Seat seat(FiftyRegionalAdmission.Scope s,JsonObject o){scope(s,o,true);return new ModeCaptureNativeObserver.Seat(s,str(o,"slot"),num(o,"generation"),uuid(o,"actor"),uuid(o,"session"),uuid(o,"entity"),uuid(o,"pokemon"),uuid(o,"ballReservation"),str(o,"paidBallProofSha"),str(o,"unitFingerprint"),str(o,"ballItem"),str(o,"witness"));}
 private static ModeOrdinarySpawnAck.Identity ordinaryId(FiftyRegionalAdmission.Scope s,JsonObject o){scope(s,o,true);return new ModeOrdinarySpawnAck.Identity(s,str(o,"slot"),num(o,"generation"),uuid(o,"entity"),uuid(o,"pokemon"),uuid(o,"actor"),uuid(o,"session"));}
 private static ModeCaptureSpawnProof.Identity captureId(FiftyRegionalAdmission.Scope s,JsonObject o){scope(s,o,true);return new ModeCaptureSpawnProof.Identity(s,str(o,"slot"),num(o,"generation"),uuid(o,"actor"),uuid(o,"session"),uuid(o,"entity"),uuid(o,"pokemon"),uuid(o,"reservation"));}
 private static ModeV2ControlCache.SiteGeneration site(JsonObject o){return new ModeV2ControlCache.SiteGeneration(str(o,"slot"),num(o,"generation"));}
 public static boolean load(Path root,Path file,ModeV2ControlCache cache){
  try{
   if(root==null||file==null||cache==null||!cache.offNativeThread()||!root.isAbsolute()||!root.equals(root.toRealPath())||!file.getParent().equals(root)||!file.equals(file.toRealPath())||!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS))return false;
   var parent=Files.readAttributes(root,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);var before=Files.readAttributes(file,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!parent.permissions().equals(PosixFilePermissions.fromString("rwx------"))||!before.permissions().equals(PosixFilePermissions.fromString("rw-------"))||!before.owner().equals(parent.owner())||!before.isRegularFile()||before.fileKey()==null||before.size()<1||before.size()>MAX||((Number)Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)return false;
   byte[] raw;try(var in=Files.newInputStream(file,LinkOption.NOFOLLOW_LINKS)){raw=in.readNBytes(MAX+1);}
   var after=Files.readAttributes(file,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(!before.fileKey().equals(after.fileKey())||before.size()!=raw.length||after.size()!=raw.length||!before.lastModifiedTime().equals(after.lastModifiedTime())||!parent.fileKey().equals(Files.readAttributes(root,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS).fileKey()))return false;
   var outer=obj(JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)));if(!outer.keySet().equals(Set.of("body","tag"))||!MessageDigest.isEqual(raw,raw(outer)))return false;
   var body=hex(str(outer,"body"));var tag=hex(str(outer,"tag"));var prefix=(SCHEMA+"\u0000").getBytes(StandardCharsets.US_ASCII);var signed=new byte[prefix.length+body.length];System.arraycopy(prefix,0,signed,0,prefix.length);System.arraycopy(body,0,signed,prefix.length,body.length);
   if(!ModeCaptureSpawnProof.authentic(cache.epochKey(),signed,tag))return false;
   var doc=obj(JsonParser.parseString(new String(body,StandardCharsets.US_ASCII)));if(!MessageDigest.isEqual(body,raw(doc))||!doc.keySet().equals(Set.of("schema","epoch","stage","projections","slots","paid","stock","stockPreviews","captureWitnesses","ordinaryRetired","captureRetired","failedRemoval","missedRemoval","ordinaryTerminals","captureTerminals"))||!SCHEMA.equals(str(doc,"schema")))return false;
   var f=parse(doc,cache.scope(),cache.boot());if(!file.getFileName().toString().equals("control-"+f.epoch().revision()+".frame"))return false;
   return cache.install(f);
  }catch(Exception|LinkageError denied){return false;}
 }
 private static ModeV2ControlCache.Frame parse(JsonObject doc,FiftyRegionalAdmission.Scope s,UUID boot){
  var ew=wire(doc.get("epoch"));var ea=arr(ew.doc());if(ea.size()!=7||!"ORIGINS-STAGE33-MODE-V2-CONTROL-EPOCH-V1".equals(ea.get(0).getAsString())||!MessageDigest.isEqual(raw(ea.get(1)),FiftyRegionalAdmission.canonical(ModeCaptureNativeObserver.modeScope(s)))||!FiftyRegionalAdmission.hex(boot).equals(ea.get(2).getAsString())||!"NO_HISTORICAL_OR_PILOT".equals(ea.get(6).getAsString()))throw new IllegalArgumentException("epoch");
  var epoch=new ModeV2ControlCache.Epoch(s,boot,ea.get(3).getAsLong(),ea.get(4).getAsLong(),ea.get(5).getAsLong(),ew.tag());equal(ew,epoch.payload());
  var sw=wire(doc.get("stage"));var st=domain(sw,"ORIGINS-STAGE33-EXACT-NATIVE-REGISTRY-REVIEW-V1");scope(s,st,false);var enabled=new ArrayList<String>();for(var el:arr(st.get("orderedEnabled")))enabled.add(el.getAsString());
  var stage=new FiftyRegionalAdmission.StageReview(s,str(st,"rootPathSha"),str(st,"rootDevice"),str(st,"rootInode"),enabled,num(st,"issuedTick"),num(st,"expiresTick"));equal(sw,FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-EXACT-NATIVE-REGISTRY-REVIEW-V1",stage.fields())));
  Map<UUID,ModeV2ControlCache.Projection> projections=new HashMap<>();Map<ModeV2ControlCache.SlotKey,ModeV2NativeRuntime.SlotView> slots=new HashMap<>();Map<ModeV2ControlCache.OwnerSite,ModeCaptureSpawnProof.PaidSeal> paid=new HashMap<>();Map<UUID,ModeV2NativeRuntime.StockSelection> stock=new HashMap<>();Map<UUID,ModeCapturePaidPreview.Permit> previews=new HashMap<>();
  Map<ModeV2ControlCache.SiteGeneration,ModeV2ControlCache.CaptureWitness> witnesses=new HashMap<>();Map<ModeV2ControlCache.SiteGeneration,ModeOrdinarySpawnAck.RetirementSeal> or=new HashMap<>();Map<ModeV2ControlCache.SiteGeneration,ModeCaptureSpawnProof.RetirementSeal> cr=new HashMap<>();Map<ModeV2ControlCache.SiteGeneration,ModeCaptureNativeObserver.RemovalPermit> fr=new HashMap<>();Map<ModeV2ControlCache.SiteGeneration,ModeCaptureNativeObserver.MissRemovalPermit> mr=new HashMap<>();
  for(var x:arr(doc.get("projections"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-DURABLE-REGIONAL-PROJECTION-V1");scope(s,o,false);var p=new FiftyRegionalAdmission.Projection(s,uuid(o,"actor"),uuid(o,"session"),str(o,"realm"),integer(o,"characterLevel"),integer(o,"regionalMilestoneLevel"),num(o,"observed"),str(o,"nativeRegionalProofSha"));equal(w,FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-DURABLE-REGIONAL-PROJECTION-V1",p.fields())));put(projections,p.actor(),new ModeV2ControlCache.Projection(p,w.tag()));}
  for(var x:arr(doc.get("slots"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-MODE-V2-NATIVE-SLOT-VIEW-V1");scope(s,o,true);var p=new ModeV2NativeRuntime.SlotView(s,str(o,"slot"),num(o,"generation"),str(o,"mode"),str(o,"phase"),optionalUuid(o,"entity"),optionalUuid(o,"pokemon"),optionalString(o,"boundSerial"),num(o,"observed"),num(o,"expires"),w.tag());equal(w,p.payload());put(slots,new ModeV2ControlCache.SlotKey(p.slot(),p.mode(),p.phase()),p);}
  for(var x:arr(doc.get("paid"))){var w=wire(x);var p=paid(s,obj(w.doc()));equal(w,p.payload());put(paid,new ModeV2ControlCache.OwnerSite(p.actor(),p.session(),p.slot(),p.generation()),new ModeCaptureSpawnProof.PaidSeal(p,w.tag()));}
  for(var x:arr(doc.get("stock"))){var w=wire(x);var a=arr(w.doc());if(a.size()!=6||!"ORIGINS-STAGE33-MODE-V2-NATIVE-STOCK-SELECTION-V1".equals(a.get(0).getAsString()))throw new IllegalArgumentException("selection");var p=paid(s,obj(a.get(1)));var q=new ModeV2NativeRuntime.StockSelection(p,a.get(2).getAsInt(),a.get(3).getAsString(),a.get(4).getAsLong(),a.get(5).getAsLong(),w.tag());equal(w,q.payload());put(stock,p.reservation(),q);}
  for(var x:arr(doc.get("stockPreviews"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-MODE-CAPTURE-STOCK-PREVIEW-PERMIT-V1");scope(s,o,true);var q=new ModeCapturePaidPreview.Permit(s,str(o,"slot"),num(o,"generation"),uuid(o,"actor"),uuid(o,"session"),uuid(o,"reservation"),integer(o,"selected"),integer(o,"count"),str(o,"stockFingerprint"),num(o,"observed"),num(o,"expires"),w.tag());equal(w,q.payload());put(previews,q.reservation(),q);}
  for(var x:arr(doc.get("captureWitnesses"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-MODE-CAPTURE-WITNESS-V2");var p=seat(s,o);equal(w,FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-CAPTURE-WITNESS-V2",p.fields())));put(witnesses,site(o),new ModeV2ControlCache.CaptureWitness(p,w.tag()));}
  for(var x:arr(doc.get("ordinaryRetired"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-ORDINARY-SPAWN-RETIREMENT-ACK-V2");var q=new ModeOrdinarySpawnAck.Retirement(ordinaryId(s,o),str(o,"boundSerial"),str(o,"terminalSerial"),str(o,"retireSerial"),num(o,"savedTick"),num(o,"retiredTick"),num(o,"observed"),num(o,"expires"));equal(w,q.payload());put(or,site(o),new ModeOrdinarySpawnAck.RetirementSeal(q,w.tag()));}
  for(var x:arr(doc.get("captureRetired"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-CAPTURE-SPAWN-RETIREMENT-ACK-V2");var q=new ModeCaptureSpawnProof.Retirement(captureId(s,o),str(o,"boundSerial"),str(o,"terminalSerial"),str(o,"retireSerial"),str(o,"reason"),num(o,"savedTick"),num(o,"retiredTick"),num(o,"observed"),num(o,"expires"));equal(w,q.payload());put(cr,site(o),new ModeCaptureSpawnProof.RetirementSeal(q,w.tag()));}
  for(var x:arr(doc.get("failedRemoval"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-CAPTURE-FAILED-REMOVAL-PERMIT-V2");var q=new ModeCaptureNativeObserver.RemovalPermit(witnesses.get(site(o)).value(),str(o,"terminalSerial"),str(o,"actualFailureProofSha"),str(o,"releasedOriginalIdleProof"),num(o,"observed"),num(o,"expires"),w.tag());equal(w,q.payload());put(fr,site(o),q);}
  for(var x:arr(doc.get("missedRemoval"))){var w=wire(x);var o=domain(w,"ORIGINS-STAGE33-MODE-CAPTURE-MISSED-REMOVAL-PERMIT-V2");var q=new ModeCaptureNativeObserver.MissRemovalPermit(witnesses.get(site(o)).value(),str(o,"terminalSerial"),str(o,"missProofSha"),str(o,"returnStockReceiptSha"),str(o,"returnNativeFileSha"),str(o,"returnReservation"),str(o,"returnedItemEntity"),num(o,"observed"),num(o,"expires"),w.tag());equal(w,q.payload());put(mr,site(o),q);}
  var ot=new ArrayList<ModeOrdinaryNativeSaveBoundary.Pending>();for(var x:arr(doc.get("ordinaryTerminals"))){var o=obj(x);if(!o.keySet().equals(Set.of("slot","generation","entity","pokemon","terminalSerial","terminalTick","reason")))throw new IllegalArgumentException("ordinary pending");var p=new ModeOrdinaryNativeSaveBoundary.Pending(str(o,"slot"),num(o,"generation"),uuid(o,"entity"),uuid(o,"pokemon"),str(o,"terminalSerial"),num(o,"terminalTick"),str(o,"reason"));if(!p.exact())throw new IllegalArgumentException("ordinary terminal");ot.add(p);}
  var ct=new ArrayList<ModeCaptureNativeSaveBoundary.Pending>();for(var x:arr(doc.get("captureTerminals"))){var o=obj(x);if(!o.keySet().equals(Set.of("slot","generation","entity","pokemon","actor","session","reservation","terminalSerial","terminalTick","reason")))throw new IllegalArgumentException("capture pending");var p=new ModeCaptureNativeSaveBoundary.Pending(str(o,"slot"),num(o,"generation"),uuid(o,"entity"),uuid(o,"pokemon"),uuid(o,"actor"),uuid(o,"session"),uuid(o,"reservation"),str(o,"terminalSerial"),num(o,"terminalTick"),str(o,"reason"));if(!p.exact())throw new IllegalArgumentException("capture terminal");ct.add(p);}
  return new ModeV2ControlCache.Frame(epoch,new ModeV2ControlCache.Stage(stage,sw.tag()),projections,slots,paid,stock,previews,witnesses,or,cr,fr,mr,ot,ct);
 }
}
