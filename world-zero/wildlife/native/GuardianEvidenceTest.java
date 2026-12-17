package origins.nativeproof;

import static origins.nativeproof.GuardianEvidence.*;
import java.time.Instant;
import java.util.Set;
import java.util.UUID;
import java.util.Optional;

public final class GuardianEvidenceTest {
  static UUID u(int i) { return new UUID(0, i); }
  static void expect(boolean same, String name) {
    if (!same) throw new AssertionError(name);
  }
  public static void main(String[] argv) {
    Instant now = Instant.parse("2026-12-17T00:00:00Z");
    var r = new Binding("stillwing-guardian", "minecraft:overworld",u(11),u(12),
                        Set.of(u(1),u(2)),now.plusSeconds(60));
    var pair = Set.of(u(1),u(2));
    var solo = Set.of(u(1));
    var event = u(42);
    var p = GuardianEvidence.receipt(r,event,now,pair,pair,solo,true,true).orElseThrow();
    expect(p.eventId().equals("cobblemon:"+event),"stable native event id");
    expect(p.participants().equals(solo) && p.actor().equals(u(1)),"spectator not credited");
    expect(p.guardianEntity().equals(u(11)) && p.source().equals("native-victory") && p.phase().equals("guardian"),"scheduler contract");
    expect(GuardianEvidence.receipt(r,event,now,pair,pair,pair,true,true).orElseThrow().participants().equals(pair),"two engaged players");
    expect(GuardianEvidence.receipt(r,event,now,pair,solo,solo,true,true).isEmpty(),"left at end");
    expect(GuardianEvidence.receipt(r,event,now,pair,pair,Set.of(u(3)),true,true).isEmpty(),"not enrolled");
    expect(GuardianEvidence.receipt(r,event,now,pair,pair,pair,false,true).isEmpty(),"forged victim");
    expect(GuardianEvidence.receipt(r,event,now,pair,pair,pair,true,false).isEmpty(),"non-faint");
    expect(GuardianEvidence.receipt(r,event,now.plusSeconds(60),pair,pair,pair,true,true).isEmpty(),"expired");
    expect(GuardianEvidence.receipt(r,event,now,pair,pair,Set.of(),true,true).isEmpty(),"no engagement");
    System.out.println("10 native receipt model assertions passed; no game event fired.");
  }
}
