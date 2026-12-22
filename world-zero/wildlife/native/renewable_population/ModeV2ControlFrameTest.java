package origins.nativeproof;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import javax.crypto.spec.SecretKeySpec;
public final class ModeV2ControlFrameTest{
 private static UUID u(int x){return new UUID(0,x);}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  Path good=Path.of(args[0]),bad=Path.of(args[1]);
  var sc=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
  var key=new SecretKeySpec("e".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");var cache=new ModeV2ControlCache(sc,u(3),key);
  yes(!ModeV2ControlFrameReader.load(bad.getParent(),bad,cache)&&ModeV2ControlFrameReader.load(good.getParent(),good,cache));
  var ordinary=cache.slot("needlewind-tarns-sneasel/bed-01","ORDINARY_PVW","BOUND",110);var capture=cache.slot("galespine-high-pasture-shinx/bed-01","CAPTURE_ONLY","BOUND",110);
  yes(ordinary!=null&&capture!=null&&ordinary.entity().equals(u(10))&&capture.entity().equals(u(30)));
  var i=new ModeCaptureSpawnProof.Identity(sc,capture.slot(),1,u(40),u(41),u(30),u(31),u(42));
  var witness=cache.captureSeat(i,110);yes(witness!=null&&witness.witness().equals(args[2]));
  yes(cache.slot(ordinary.slot(),"ORDINARY_PVW","BOUND",131)==null&&!ModeV2ControlFrameReader.load(good.getParent(),good,cache));
  yes(cache.bindNativeThread()&&!ModeV2ControlFrameReader.load(good.getParent(),good,cache));
  var async=new ModeV2ControlCache(sc,u(3),key);try(var pump=ModeV2ControlFramePump.open(true,good.getParent(),async)){
   yes(pump!=null);long end=System.nanoTime()+2_000_000_000L;while(async.latestRevision()==0){if(pump.failed()||System.nanoTime()>end)throw new AssertionError("actual off-thread control pump did not install");Thread.sleep(20);}yes(async.latestRevision()==1&&!pump.failed());
  }
  System.out.println("PASS actual Python retained DB signed complete frame -> Java exact typed atomic cache + actual off-thread frame pump; foreign/tamper/stale/native-thread I/O refusals");
 }
}
