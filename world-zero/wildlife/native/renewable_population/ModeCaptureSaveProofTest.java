package origins.nativeproof;

import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.function.BooleanSupplier;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;

/** Detached native-shape opaque proof constructors only. Actual worker
 * transport and independent Python retained DB/stop export are exercised. */
public final class ModeCaptureSaveProofTest {
 private static UUID u(int i){return new UUID(0,i);}
 private static String d(char c){return String.valueOf(c).repeat(64);}
 private static SecretKey key(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
 private static Object make(Class<?> c,Object... args)throws Exception{var m=c.getDeclaredConstructors()[0];m.setAccessible(true);return m.newInstance(args);}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 private static void waitFor(ModeV2ReceiptWorker w,BooleanSupplier test)throws Exception{long end=System.nanoTime()+15_000_000_000L;while(!test.getAsBoolean()){if(w.failed()||System.nanoTime()>end)throw new AssertionError("capture native proof transport missing");Thread.sleep(20);}}
 private static ModeV2ReceiptWorker worker(Path spool,Path ev,FiftyRegionalAdmission.Scope sc)throws Exception{
   return ModeV2ReceiptWorker.openCaptureStock(true,spool,ev,sc,key('n'),key('r'),key('o'),key('c'),key('a'),key('d'),key('q'),key('v'),key('f'),key('m'),key('j'),key('k'));
 }
 private static void out(String k,byte[] b){System.out.println(k+"="+HexFormat.of().formatHex(b));}
 public static void main(String[] args)throws Exception{
  Path source=Path.of(args[0]),evidence=Path.of(args[1]);String phase=args[2];
  var sc=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
  var site=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");
  var q=new ModeCaptureNativeObserver.Seat(sc,site.slot(),1,u(20),u(21),u(10),u(11),u(22),d('b'),d('c'),"cobblemon:poke_ball",site.witness());
  yes(q.valid());
  if(phase.equals("retirement")){
   var i=new ModeCaptureSpawnProof.Identity(sc,q.slot(),q.generation(),q.actor(),q.session(),q.entity(),q.pokemon(),q.ballReservation());
   var a=new ModeCaptureSpawnProof.Retirement(i,args[3],args[4],args[5],args[6],120,Long.parseLong(args[7]),121,130);
   var signed=new ModeCaptureSpawnProof.RetirementSeal(a,ModeCaptureSpawnProof.mac(key('d'),a.payload()));
   yes(signed.exact(i,args[3],args[4],args[6],121,key('d'))&&!signed.exact(i,args[3],args[4],args[6],131,key('d'))&&!signed.exact(i,args[3],args[4],args[6],121,key('m')));
   yes(!signed.exact(i,args[3],args[3],args[6],121,key('d'))&&!signed.exact(i,args[3],args[4],"NATIVE_PVW_DEFEAT",121,key('d')));
   out("permit",a.payload());out("permitTag",signed.tag());return;
  }
  if(phase.equals("restart")){
   var r=new ModeCaptureNativeRestartReadback.Review(sc,q.slot(),1,q.entity(),q.pokemon(),q.actor(),q.session(),args[3],u(3),u(4),args[4],site.species(),site.level(),q.ballItem(),"PARTY",121,130);
   var permit=new ModeCaptureNativeRestartReadback.Permit(r,ModeCaptureSpawnProof.mac(key('t'),r.payload()));
   yes(permit.exact(121,key('t'))&&!permit.exact(131,key('t'))&&!permit.exact(121,key('j')));
   var restart=(ModeCaptureNativeRestartReadback.Token)make(ModeCaptureNativeRestartReadback.Token.class,r,u(5),121L,key('x'),key('t'));
   try(var w=worker(source,evidence,sc)){yes(w!=null&&w.submitRestart(restart));waitFor(w,()->w.evidencePublished(restart));}
   out("permit",r.payload());out("permitTag",permit.tag());System.out.println("restart="+restart.proofSha());return;
  }
  boolean success=phase.equals("success");
  var debit=(ModeCaptureNativeObserver.PaidDebitToken)make(ModeCaptureNativeObserver.PaidDebitToken.class,q,u(50),111L,2,1,0,key('x'),key('w'));
  out("debit",debit.payload());out("debitTag",debit.seal(key('k')));yes(debit.proofSha().equals(ModeCaptureSpawnProof.serial(debit.payload())));
  try{debit.seal(key('x'));throw new AssertionError("stage key reused");}catch(java.security.GeneralSecurityException expected){}
  var token=(ModeCaptureNativeObserver.Token)make(ModeCaptureNativeObserver.Token.class,q,u(50),111L,112L,115L,success?"PARTY":"WILD_RELEASED",success,debit.proofSha(),key('x'),key('w'));
  var pending=new ModeCaptureNativeSaveBoundary.Pending(q.slot(),q.generation(),q.entity(),q.pokemon(),q.actor(),q.session(),q.ballReservation(),token.terminalSerial(),115L,success?"NATIVE_CAPTURE":"NATIVE_CAPTURE_FAILED");
  yes(pending.exact());var flush=(ModeCaptureNativeSaveBoundary.FlushToken)make(ModeCaptureNativeSaveBoundary.FlushToken.class,sc,u(3),pending,120L,MessageDigest.getInstance("SHA-256").digest(key('x').getEncoded()));
  try(var w=worker(source,evidence,sc)){
   yes(w!=null&&w.submitPaidDebit(debit));waitFor(w,()->w.evidencePublished(debit));
   yes(w.submitCapture(token));String serial=token.terminalSerial();
   // This historical saved-wire fixture has NO actual stock journal. The
   // production worker must NOT acknowledge its terminal. Independent
   // detached constructors below only exercise native save proof wire.
   waitFor(w,()->Files.exists(source.resolve(serial+".receipt")));
   yes(!w.durableCapture(token));
   if(!success){
    var unsigned=new ModeCaptureNativeObserver.RemovalPermit(q,token.terminalSerial(),token.proofSha(),token.releasedIdleProofSha(),116,130,null);
    var permit=new ModeCaptureNativeObserver.RemovalPermit(q,token.terminalSerial(),token.proofSha(),token.releasedIdleProofSha(),116,130,ModeCaptureSpawnProof.mac(key('d'),unsigned.payload()));
    yes(permit.exact(q,token,116,key('d'))&&!permit.exact(q,token,131,key('d'))&&!permit.exact(q,token,116,key('m')));
    var removal=(ModeCaptureNativeObserver.RemovalToken)make(ModeCaptureNativeObserver.RemovalToken.class,q,token.terminalSerial(),116L,key('x'),key('w'),key('d'));
    yes(w.submitRemoval(removal));waitFor(w,()->w.evidencePublished(removal));
    out("permit",permit.payload());out("permitTag",permit.tag());System.out.println("removal="+removal.proofSha());
   }
   yes(w.submitCaptureFlush(flush));waitFor(w,()->w.evidencePublished(flush));
   var signed=ModeCaptureNativeSaveBoundary.seal(flush,key('f'));System.out.println("flush="+new String(signed,StandardCharsets.US_ASCII).split("\\t")[1]);
   System.out.println("terminal="+token.terminalSerial());
  }
 }
}
