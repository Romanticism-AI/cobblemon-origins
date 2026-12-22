package origins.nativeproof;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import javax.crypto.spec.SecretKeySpec;
public final class ModeCapturePaidPreviewTest{
 private static UUID u(int i){return new UUID(0,i);}
 private static SecretKeySpec key(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
   var sc=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
   var p=new ModeCapturePaidPreview.Permit(sc,"needlewind-tarns-sneasel/bed-01",1,u(20),u(21),u(22),2,4,"a".repeat(64),100,120,null);
   var signed=new ModeCapturePaidPreview.Permit(sc,p.slot(),1,p.actor(),p.session(),p.reservation(),2,4,p.stockFingerprint(),100,120,ModeCaptureSpawnProof.mac(key('k'),p.payload()));
   yes(signed.exact(sc,p.slot(),1,p.actor(),p.session(),p.reservation(),100,key('k'))&&!signed.exact(sc,p.slot(),1,p.actor(),p.session(),p.reservation(),121,key('k')));
   try{ModeCapturePaidPreview.Token.observed(signed,"b".repeat(64),100,key('x'),key('k'));throw new AssertionError("wrong native path");}catch(java.security.GeneralSecurityException expected){}
   // detached opaque constructor solely for actual source transport wire test.
   var ctor=ModeCapturePaidPreview.Token.class.getDeclaredConstructors()[0];ctor.setAccessible(true);var t=(ModeCapturePaidPreview.Token)ctor.newInstance(signed,"b".repeat(64),100L,key('x'),key('k'));
   try(var w=ModeV2ReceiptWorker.openCaptureRuntime(true,Path.of(args[0]),Path.of(args[1]),sc,key('n'),key('r'),key('o'),key('c'),key('a'),key('d'),key('q'),key('v'),key('f'),key('m'),key('j'),key('h'),key('P'))){
    yes(w!=null&&w.submitPaidPreview(t));long end=System.nanoTime()+5_000_000_000L;while(!w.evidencePublished(t)){if(w.failed()||System.nanoTime()>end)throw new AssertionError("preview source not published");Thread.sleep(20);}
   }
   yes(Files.exists(Path.of(args[1]).resolve(t.proofSha()+".receipt")));System.out.println(t.proofSha());
 }
}
