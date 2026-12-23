package origins.equipment;
import net.minecraft.*;
/** Read-only actual vanilla packet identities and saved tick priority boundary. */
public final class CorrectedHudPacketArbiterTest{
 static void need(boolean x){if(!x)throw new AssertionError("HUD priority");}
 public static void main(String[] args){
  var text=class_2561.method_43470("Warning");
  need(CorrectedHudPacketArbiter.overlay(new class_7439(text,true))==text);
  need(CorrectedHudPacketArbiter.overlay(new class_7439(text,false))==null);
  need(CorrectedHudPacketArbiter.overlay(new class_5894(text))==text&&CorrectedHudPacketArbiter.overlay(null)==null);
  long t=1L<<34;need(CorrectedHudPacketArbiter.quietSince(-1,t)&&!CorrectedHudPacketArbiter.quietSince(t,t-1)&&!CorrectedHudPacketArbiter.quietSince(t,t+39)&&CorrectedHudPacketArbiter.quietSince(t,t+40));
  need(CorrectedHudPacketArbiter.mount(null,null)==null);
  System.out.println("PASS actual vanilla overlay packet identities, 40 native tick priority, OFF mount; no client");
 }
}
