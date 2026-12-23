package origins.nativeproof;
import java.util.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFileAttributes;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import javax.crypto.SecretKey;
import com.google.gson.*;
import origins.workshop.CorrectedCaptureEconomyDispatch;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Private worker file read and exact independent signed native control
 * bundle. All disk access occurs off the game thread; game thread reads
 * immutable verified objects and independently executes native gates. */
public final class CorrectedCaptureWorkerBundle {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-BUNDLE-V1",FILE="ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-BUNDLE-FILE-V1";
 public record Action(String kind,UUID actor,String slot,long generation,Object proof,byte[] raw,byte[] tag){public Action{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 private final CorrectedOriginScope scope;private final UUID boot;private final long sequence,observed,expires;private final CorrectedCaptureControlFrame frame;private final CorrectedCaptureOwnedRoster roster;private final Map<UUID,CorrectedCaptureActorGate> gates;private final List<CorrectedCaptureNativeSaveBoundary.Pending> pending;private final List<Action> actions;
 private CorrectedCaptureWorkerBundle(CorrectedOriginScope s,UUID boot,long seq,long t,long u,CorrectedCaptureControlFrame frame,CorrectedCaptureOwnedRoster roster,Map<UUID,CorrectedCaptureActorGate> gates,List<CorrectedCaptureNativeSaveBoundary.Pending> pending,List<Action> actions){scope=s;this.boot=boot;sequence=seq;observed=t;expires=u;this.frame=frame;this.roster=roster;this.gates=Map.copyOf(gates);this.pending=List.copyOf(pending);this.actions=List.copyOf(actions);}
 public boolean current(CorrectedOriginScope s,UUID boot,long now){return scope.equals(s)&&this.boot.equals(boot)&&observed<=now&&now<=expires&&frame.current(s,now)&&roster.current(s,now);}
 public long sequence(){return sequence;}public long observed(){return observed;}public CorrectedCaptureControlFrame frame(){return frame;}public CorrectedCaptureOwnedRoster roster(){return roster;}public CorrectedCaptureActorGate actorGate(UUID actor){return gates.get(actor);}public List<CorrectedCaptureNativeSaveBoundary.Pending> pending(){return pending;}public List<Action> actions(){return actions;}
 private record Wire(byte[] raw,byte[] tag){}
 private static Wire wire(JsonObject v,int max){ModeV2DeploymentPermit.exact(v,Set.of("raw","tag"));String raw=str(v,"raw"),tag=str(v,"tag");if(raw.length()<2||raw.length()>max*2||raw.length()%2!=0||!raw.matches("[a-f0-9]+")||!tag.matches("[a-f0-9]{64}"))throw new IllegalArgumentException();return new Wire(HexFormat.of().parseHex(raw),HexFormat.of().parseHex(tag));}
 private static String str(JsonObject o,String k){return ModeV2DeploymentPermit.str(o,k);}private static long n(JsonObject o,String k){return ModeV2DeploymentPermit.num(o,k);}private static UUID id(JsonObject o,String k){return ModeV2DeploymentPermit.uid(o,k);}
 private static boolean scope(JsonObject v,CorrectedOriginScope s){var m=CorrectedCaptureNativeObserver.modeScope(s);ModeV2DeploymentPermit.exact(v,m.keySet());return m.entrySet().stream().allMatch(e->e.getValue().equals(str(v,e.getKey())));}
 private static JsonObject signed(Wire w,String domain,SecretKey key)throws Exception{if(!ModeCaptureSpawnProof.authentic(key,w.raw(),w.tag()))throw new IllegalArgumentException("wrong independent corrected worker key");var d=JsonParser.parseString(new String(w.raw(),StandardCharsets.US_ASCII));if(!Arrays.equals(w.raw(),CorrectedCaptureBallFingerprint.canonical(d).getBytes(StandardCharsets.US_ASCII)))throw new IllegalArgumentException("wrong worker canonical JSON");var a=d.getAsJsonArray();if(a.size()!=2||!domain.equals(a.get(0).getAsString()))throw new IllegalArgumentException();return a.get(1).getAsJsonObject();}
 private static Object removal(Wire w,CorrectedCaptureNativeObserver.Seat seat,SecretKey key,long now,boolean missed)throws Exception{
  String domain=missed?"ORIGINS-STAGE33-CORRECTED-CAPTURE-MISSED-REMOVAL-PERMIT-V1":"ORIGINS-STAGE33-CORRECTED-CAPTURE-FAILED-REMOVAL-PERMIT-V1";var d=signed(w,domain,key);if(!scope(d.getAsJsonObject("scope"),seat.scope())||!str(d,"slot").equals(seat.slot())||n(d,"generation")!=seat.generation()||!id(d,"entity").equals(seat.entity())||!id(d,"pokemon").equals(seat.pokemon())||!id(d,"actor").equals(seat.actor())||!id(d,"session").equals(seat.session()))return null;
  long t=n(d,"observed"),u=n(d,"expires");if(t>now||u<now||u-t>20)return null;
  if(missed){var p=new CorrectedCaptureNativeObserver.MissRemovalPermit(seat,str(d,"terminalSerial"),str(d,"missProofSha"),str(d,"returnStockReceiptSha"),str(d,"returnNativeFileSha"),str(d,"returnReservation"),str(d,"returnedItemEntity"),t,u,w.tag());return Arrays.equals(p.payload(),w.raw())?p:null;}
  var p=new CorrectedCaptureNativeObserver.RemovalPermit(seat,str(d,"terminalSerial"),str(d,"actualFailureProofSha"),str(d,"releasedOriginalIdleProof"),t,u,w.tag());return Arrays.equals(p.payload(),w.raw())?p:null;
 }
 public static CorrectedCaptureWorkerBundle verify(CorrectedOriginScope scope,UUID boot,byte[] file,SecretKey witness,SecretKey ball,SecretKey removalKey,SecretKey custodyKey,SecretKey custodyAckKey,SecretKey actorGateKey,CorrectedCaptureEconomyDispatch dispatch,long now){return dispatch==null?null:verifyPrepared(scope,boot,file,witness,ball,removalKey,custodyKey,custodyAckKey,actorGateKey,dispatch.projectionVerifier(),now);}
 /** Independently keyed immutable worker decode before any native economy
  * unit exists. No native writer or dispatch can be manufactured by this. */
 static CorrectedCaptureWorkerBundle verifyPrepared(CorrectedOriginScope scope,UUID boot,byte[] file,SecretKey witness,SecretKey ball,SecretKey removalKey,SecretKey custodyKey,SecretKey custodyAckKey,SecretKey actorGateKey,CorrectedCaptureEconomyDispatch.Verifier verifier,long now){return verifier==null?null:decode(scope,boot,file,witness,ball,removalKey,custodyKey,custodyAckKey,actorGateKey,verifier,now,false);}
 /** Detached read-only bootstrap/actor roster fixture. Deliberately refuses
  * every action and can never be installed into the actual Reader. */
 static CorrectedCaptureWorkerBundle verifyDetachedControl(CorrectedOriginScope scope,UUID boot,byte[] file,SecretKey witness,SecretKey ball,SecretKey removalKey,SecretKey actorGateKey,long now){return decode(scope,boot,file,witness,ball,removalKey,null,null,actorGateKey,null,now,true);}
 private static CorrectedCaptureWorkerBundle decode(CorrectedOriginScope scope,UUID boot,byte[] file,SecretKey witness,SecretKey ball,SecretKey removalKey,SecretKey custodyKey,SecretKey custodyAckKey,SecretKey actorGateKey,CorrectedCaptureEconomyDispatch.Verifier verifier,long now,boolean detached){
  try{
   if(scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||file==null||file.length<1||file.length>2_100_000||!ModeCaptureSpawnProof.distinct(witness,ball,removalKey,actorGateKey)||!detached&&(verifier==null||!verifier.distinctFrom(witness,ball,removalKey,actorGateKey,custodyKey,custodyAckKey))||((custodyKey==null)!=(custodyAckKey==null))||custodyKey!=null&&!ModeCaptureSpawnProof.distinct(witness,ball,removalKey,actorGateKey,custodyKey,custodyAckKey))return null;
   var doc=JsonParser.parseString(new String(file,StandardCharsets.US_ASCII));if(!Arrays.equals(file,CorrectedCaptureBallFingerprint.canonical(doc).getBytes(StandardCharsets.US_ASCII)))return null;var a=doc.getAsJsonArray();if(a.size()!=2||!FILE.equals(a.get(0).getAsString()))return null;var d=signed(wire(a.get(1).getAsJsonObject(),1_000_000),DOMAIN,witness);
   ModeV2DeploymentPermit.exact(d,Set.of("scope","boot","sequence","observed","expires","frame","roster","actorGates","pending","actions"));if(!scope(d.getAsJsonObject("scope"),scope)||!id(d,"boot").equals(boot))return null;long seq=n(d,"sequence"),t=n(d,"observed"),u=n(d,"expires");if(seq<=0||t>now||u<now||u-t>20)return null;
   var fw=wire(d.getAsJsonObject("frame"),262144);var rw=wire(d.getAsJsonObject("roster"),32768);var frame=CorrectedCaptureControlFrame.verify(scope,fw.raw(),fw.tag(),witness,now);var roster=CorrectedCaptureOwnedRoster.verify(scope,rw.raw(),rw.tag(),witness,now);if(frame==null||roster==null)return null;
   var gates=new HashMap<UUID,CorrectedCaptureActorGate>();var gg=d.getAsJsonArray("actorGates");if(gg.size()>100)return null;for(var x:gg){var g=wire(x.getAsJsonObject(),32768);var gate=CorrectedCaptureActorGate.verify(scope,g.raw(),g.tag(),actorGateKey,now);if(gate==null||gates.put(gate.actor(),gate)!=null)return null;}
   var pending=new ArrayList<CorrectedCaptureNativeSaveBoundary.Pending>();var ids=new HashSet<UUID>();var slots=new HashSet<String>();var pp=d.getAsJsonArray("pending");if(pp.size()>40)return null;
   for(var x:pp){var v=x.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("slot","generation","entity","pokemon","actor","session","reservation","terminalSerial","terminalTick","reason"));var p=new CorrectedCaptureNativeSaveBoundary.Pending(str(v,"slot"),n(v,"generation"),id(v,"entity"),id(v,"pokemon"),id(v,"actor"),id(v,"session"),id(v,"reservation"),str(v,"terminalSerial"),n(v,"terminalTick"),str(v,"reason"));if(!p.exact()||!slots.add(p.slot())||!ids.add(p.entity())||!ids.add(p.pokemon()))return null;pending.add(p);}
   var actions=new ArrayList<Action>();var aa=d.getAsJsonArray("actions");if(aa.size()>128||detached&&aa.size()!=0)return null;
   for(var x:aa){var v=x.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("kind","actor","slot","generation","wire"));String kind=str(v,"kind"),slot=str(v,"slot");long gen=n(v,"generation");var actor=id(v,"actor");var w=wire(v.getAsJsonObject("wire"),32768);var seat=frame.seatAt(scope,slot,gen,now);Object proof;
    switch(kind){
     case "REQUEST_RESERVED"-> {var ack=CorrectedCaptureRequestAck.verify(scope,w.raw(),w.tag(),witness,ball,now);if(ack==null||!actor.equals(ack.actor())||!slot.equals(ack.slot())||gen!=ack.generation())return null;proof=ack;}
     case "THROW_READY"-> {if(seat==null||!actor.equals(seat.actor()))return null;proof=CorrectedCaptureThrowReady.verify(seat,w.raw(),w.tag(),witness,now);}
     case "RETURN_RESERVED","RETURN_READY"-> {if(seat==null||!actor.equals(seat.actor()))return null;var ack=CorrectedCaptureReturnAuthorization.verify(seat,w.raw(),w.tag(),witness,now);if(ack==null||ack.ready()!=kind.equals("RETURN_READY"))return null;proof=ack;}
     case "WRITE_PROJECTION"-> {if(seat==null||!actor.equals(seat.actor()))return null;proof=verifier.verify(seat,w.raw(),w.tag(),now);}
     case "FAILED_REMOVAL","MISSED_REMOVAL"-> {if(seat==null||!actor.equals(seat.actor()))return null;proof=removal(w,seat,removalKey,now,kind.equals("MISSED_REMOVAL"));}
     case "CUSTODY_CLEAR"-> {var q=CorrectedCaptureCustodyClear.verifyPermit(scope,w.raw(),w.tag(),custodyKey,now);if(q==null||!q.seat().actor().equals(actor)||!q.seat().slot().equals(slot)||q.seat().generation()!=gen)return null;proof=q;}
     case "CUSTODY_ACK"-> {var q=CorrectedCaptureCustodyClear.verifyAck(scope,w.raw(),w.tag(),custodyAckKey,now);if(q==null||!q.actor().equals(actor)||!q.slot().equals(slot)||q.generation()!=gen)return null;proof=q;}
     case "THROW_STARTED","THROW_SETTLED","RETURN_STARTED","RETURN_SETTLED","RETURN_EXPIRED"->proof=kind; // native actual coordinator verifies raw plan/token before any write
     default->{return null;}
    }
    if(proof==null||!slot.matches("[a-z0-9-]+/bed-01")||gen<=0)return null;actions.add(new Action(kind,actor,slot,gen,proof,w.raw(),w.tag()));
   }
   return new CorrectedCaptureWorkerBundle(scope,boot,seq,t,u,frame,roster,gates,pending,actions);
  }catch(Exception|LinkageError denied){return null;}
 }
 /** Worker-only atomic current file reader, strict root identity and file
  * permissions; no file I/O by game-thread callback. */
 public static final class Reader{
  private final Path root;private final Thread nativeThread;private final PosixFileAttributes identity;private final CorrectedOriginScope scope;private final UUID boot;private final SecretKey witness,ball,removal,custody,custodyAck,actorGate;private final CorrectedCaptureEconomyDispatch.Verifier verifier;private volatile CorrectedCaptureWorkerBundle current;private byte[] last;
  public Reader(boolean explicit,Path root,Thread nativeThread,CorrectedOriginScope scope,UUID boot,SecretKey witness,SecretKey ball,SecretKey removal,SecretKey custody,SecretKey custodyAck,SecretKey actorGate,CorrectedCaptureEconomyDispatch dispatch)throws Exception{
   this(explicit,root,nativeThread,scope,boot,witness,ball,removal,custody,custodyAck,actorGate,dispatch==null?null:dispatch.projectionVerifier());
  }
  static Reader prepared(boolean explicit,Path root,Thread nativeThread,CorrectedOriginScope scope,UUID boot,SecretKey witness,SecretKey ball,SecretKey removal,SecretKey custody,SecretKey custodyAck,SecretKey actorGate,CorrectedCaptureEconomyDispatch.Verifier verifier)throws Exception{
   return new Reader(explicit,root,nativeThread,scope,boot,witness,ball,removal,custody,custodyAck,actorGate,verifier);
  }
  private Reader(boolean explicit,Path root,Thread nativeThread,CorrectedOriginScope scope,UUID boot,SecretKey witness,SecretKey ball,SecretKey removal,SecretKey custody,SecretKey custodyAck,SecretKey actorGate,CorrectedCaptureEconomyDispatch.Verifier verifier)throws Exception{
   if(!explicit||root==null||nativeThread==null||Thread.currentThread()==nativeThread||!root.isAbsolute()||!root.equals(root.toRealPath())||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||verifier==null||!verifier.distinctFrom(witness,ball,removal,custody,custodyAck,actorGate)||!ModeCaptureSpawnProof.distinct(witness,ball,removal,custody,custodyAck,actorGate))throw new IllegalArgumentException("actual private capture control reader");
   var i=attrs(root);if(!i.isDirectory()||i.fileKey()==null||!i.permissions().equals(PosixFilePermissions.fromString("rwx------")))throw new IllegalArgumentException("private native control root");
   this.root=root;this.nativeThread=nativeThread;identity=i;this.scope=scope;this.boot=boot;this.witness=witness;this.ball=ball;this.removal=removal;this.custody=custody;this.custodyAck=custodyAck;this.actorGate=actorGate;this.verifier=verifier;
  }
  private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
  private boolean sameRoot()throws Exception{var x=attrs(root);return root.equals(root.toRealPath())&&x.isDirectory()&&identity.fileKey().equals(x.fileKey())&&identity.owner().equals(x.owner())&&identity.permissions().equals(x.permissions());}
  public synchronized boolean refresh(long now){
   try{
    if(Thread.currentThread()==nativeThread||!sameRoot())return false;var p=root.resolve("current.bundle");var a=attrs(p);if(!a.isRegularFile()||a.fileKey()==null||!identity.owner().equals(a.owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>2_100_000||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;
    byte[] file;try(var ch=FileChannel.open(p,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var b=ByteBuffer.allocate(Math.toIntExact(a.size()));while(b.hasRemaining())if(ch.read(b)<0)return false;if(ch.size()!=a.size())return false;file=b.array();}
    var b=attrs(p);if(!sameRoot()||!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime()))return false;
    var f=verifyPrepared(scope,boot,file,witness,ball,removal,custody,custodyAck,actorGate,verifier,now);if(f==null)return false;var old=current;if(old!=null&&(f.sequence()<old.sequence()||f.observed()<old.observed()||f.sequence()==old.sequence()&&!Arrays.equals(last,file)))return false;last=file;current=f;return true;
   }catch(Exception|LinkageError denied){return false;}
  }
  public CorrectedCaptureWorkerBundle current(long tick){var f=current;return f!=null&&f.current(scope,boot,tick)?f:null;}
 }
}
