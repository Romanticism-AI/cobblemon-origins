package origins.equipment;
import java.util.*;
import java.nio.file.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.JsonParser;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Detached real worker-signed earned grade frame decoded by native control. */
final class CorrectedGearEconomyFrameTest{
 public static void main(String[] args)throws Exception{
  byte[] raw=Files.readAllBytes(Path.of(args[0])),seal=Files.readAllBytes(Path.of(args[1]));var o=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();var x=o.getAsJsonObject("scope");UUID owner=UUID.fromString(o.get("owner").getAsString()),session=UUID.fromString(o.get("session").getAsString());long now=o.get("issued").getAsLong();var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(x.get("world").getAsString()),UUID.fromString(x.get("deployment").getAsString()),x.get("stage").getAsString(),x.get("geometry").getAsString(),x.get("packset").getAsString(),x.get("runtime").getAsString());
  var c=new CorrectedGearReadControl(scope,UUID.fromString(o.get("boot").getAsString()),Thread.currentThread(),key('f'),key('p'),key('r'));boolean[] installed={false};Thread t=new Thread(()->installed[0]=c.install(raw,seal,now));t.start();t.join();var frame=c.current(owner,session,now);if(!installed[0]||frame==null||frame.economy()==null||!frame.economy().levels().equals(List.of(1,1,1))||!frame.economy().credits().get("frostpine_timber").equals(List.of(0,0,3)))throw new AssertionError("exact paid frame credit");
  System.out.println("PASS actual settled starter/repair MaterialBudget signed Q3=3 Q1/Q2=0 and Workshop rank native frame");
 }
 static SecretKeySpec key(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");}
}
