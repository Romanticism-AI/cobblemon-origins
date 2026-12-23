package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.io.IOException;
import javax.crypto.spec.SecretKeySpec;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.workshop.CorrectedCaptureSnapshot;
import origins.workshop.CorrectedCaptureSnapshotSpool;
import origins.workshop.CorrectedCaptureEconomyDispatch;
/** Detached HMAC and actual filesystem transport only; no native gameplay. */
public final class CorrectedCaptureTransportSourceTest{
 private static int cases;private static void check(boolean x){if(!x)throw new AssertionError("capture source case "+cases);cases++;}
 private static SecretKeySpec key(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
 private static UUID id(int n){return new UUID(0,n);}
 private static String h(char c){return String.valueOf(c).repeat(64);}
 private static byte[] raw(String domain,Map<String,Object> b){return FiftyRegionalAdmission.canonical(List.of(domain,b));}
 private static Map<String,Object> gate(CorrectedOriginScope s){return new TreeMap<>(Map.ofEntries(Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(s)),Map.entry("actor",FiftyRegionalAdmission.hex(id(3))),Map.entry("session",FiftyRegionalAdmission.hex(id(4))),Map.entry("realm","Articuno"),Map.entry("characterLevel",3),Map.entry("regionalMilestoneLevel",0),Map.entry("profileProofSha",h('a')),Map.entry("authProofSha",h('b')),Map.entry("regionalProofSha",h('c')),Map.entry("observed",100L),Map.entry("expires",120L)));}
 private static CorrectedCaptureSnapshot.Wire snap(String phase,long tick)throws Exception{
  byte[] raw=raw(CorrectedCaptureSnapshot.DOMAIN,Map.of("owner",id(3).toString(),"tick",tick,"phase",phase));
  return new CorrectedCaptureSnapshot.Wire(raw,ModeCaptureSpawnProof.mac(key('d'),raw));
 }
 private static Map<String,Object> plan(CorrectedOwnerPermit.Plan p){return Map.of("owner",p.owner().toString(),"session",p.session().toString(),"nonce",p.nonce().toString(),"intent",p.intent(),"revision",p.revision());}
 private static CorrectedCaptureEconomyDispatch.Wire stock(CorrectedOwnerPermit.Plan p,boolean ret,char signature,char file)throws Exception{
  var raw=raw(ret?"ORIGINS-STAGE33-CORRECTED-MISS-RETURN-SAVE-V1":"ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-SAVE-V1",Map.of("plan",plan(p),"nativeFileSha",h(file)));return new CorrectedCaptureEconomyDispatch.Wire(ret,p,raw,ModeCaptureSpawnProof.mac(key(signature),raw));
 }
 public static void main(String[] a)throws Exception{
  var s=CorrectedCaptureNativeBridgeTest.scope();var fields=gate(s);byte[] g=raw(CorrectedCaptureActorGate.DOMAIN,fields);byte[] gt=ModeCaptureSpawnProof.mac(key('a'),g);
  var q=CorrectedCaptureActorGate.verify(s,g,gt,key('a'),110);check(q!=null&&q.actor().equals(id(3))&&q.session().equals(id(4))&&q.realm().equals("Articuno")&&q.wireSha().equals(ModeCaptureSpawnProof.serial(g)));
  check(CorrectedCaptureActorGate.verify(s,g,gt,key('a'),121)==null);check(CorrectedCaptureActorGate.verify(s,g,gt,key('b'),110)==null);
  fields.put("realm","articuno");byte[] bad=raw(CorrectedCaptureActorGate.DOMAIN,fields);check(CorrectedCaptureActorGate.verify(s,bad,ModeCaptureSpawnProof.mac(key('a'),bad),key('a'),110)==null);
  Path root=Files.createTempDirectory("origins-capture-source-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
  try{
   Path snaps=Files.createDirectory(root.resolve("snap"),PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));Thread game=new Thread();var spool=new CorrectedCaptureSnapshotSpool(true,snaps,game);
   check(spool.publish(id(3),100,snap("UNLOCKED",100)));check(spool.publish(id(3),100,snap("RESERVED",100)));check(!spool.publish(id(3),100,snap("UNLOCKED",100)));check(!spool.publish(id(3),99,snap("CLAIMED",99)));check(spool.publish(id(3),101,snap("STARTED",101)));
   check(Files.getPosixFilePermissions(snaps.resolve(id(3)+".snapshot")).equals(PosixFilePermissions.fromString("rw-------")));
   Path receipts=Files.createDirectory(root.resolve("stock"),PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));var stock=new CorrectedCaptureStockProofSpool(true,receipts,game,key('e'),key('f'),ModeCaptureSpawnProof.serial(key('e').getEncoded()),ModeCaptureSpawnProof.serial(key('f').getEncoded()));
   var p=new CorrectedOwnerPermit.Plan(s.stage(),s.archive(),s.packset(),s.world(),s.deployment(),id(3),id(4),id(5),"CAPTURE_STOCK",1,100,140,h('b'));
   check(!stock.publish(stock(p,false,'f','a')));check(stock.publish(stock(p,false,'e','a')));check(stock.publish(stock(p,false,'e','a')));
   Path fixed=receipts.resolve(ModeCaptureSpawnProof.serial(("origins-corrected-stock-proof/"+p.nonce()).getBytes(StandardCharsets.US_ASCII))+".receipt");byte[] before=Files.readAllBytes(fixed);
   try{check(!stock.publish(stock(p,false,'e','b')));}catch(IOException refused){cases++;}
   check(Arrays.equals(before,Files.readAllBytes(fixed)));
   var ret=new CorrectedOwnerPermit.Plan(s.stage(),s.archive(),s.packset(),s.world(),s.deployment(),id(3),id(4),id(6),"CAPTURE_STOCK",2,140,180,h('c'));
   check(!stock.publish(stock(ret,true,'e','c')));check(stock.publish(stock(ret,true,'f','c')));
  }finally{try(var paths=Files.walk(root)){for(Path p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  System.out.println("Corrected capture transport detached wire/no-clobber cases="+cases);
 }
}
