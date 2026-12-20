package origins.nativeproof;

import static origins.nativeproof.GuardianEvidence.*;
import java.time.Instant;
import java.util.Set;
import java.util.HashSet;
import java.util.HashMap;
import java.util.Map;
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
    var actor=new Object(); var player=new Object(); var listener=new Object();
    var connection=new Object(); var world=new Object();
    var unchanged=new PlayerSession(actor,player,listener,connection,world);
    expect(unchanged.same(new PlayerSession(actor,player,listener,connection,world)),"same native session");
    expect(!unchanged.same(new PlayerSession(actor,new Object(),listener,connection,world)),"same UUID/new native player");
    expect(!unchanged.same(new PlayerSession(actor,player,new Object(),connection,world)),"listener replaced");
    expect(!unchanged.same(new PlayerSession(actor,player,listener,new Object(),world)),"connection replaced");
    expect(!unchanged.same(new PlayerSession(actor,player,listener,connection,new Object())),"world changed");
    expect(!unchanged.same(new PlayerSession(new Object(),player,listener,connection,world)),"winning actor substituted");
    expect(!unchanged.same(null),"disconnected before receipt");
    var battle=new Object(); var wild=new Object(); var mon=new Object(); var original=new Object();
    var identity=new BattleIdentity(battle,wild,mon,original);
    expect(identity.same(new BattleIdentity(battle,wild,mon,original)),"exact native winner/loser identity");
    expect(!identity.same(new BattleIdentity(battle,wild,mon,new Object())),"original specimen replaced");
    expect(!identity.same(new BattleIdentity(battle,wild,new Object(),original)),"battle Pokémon replaced");
    expect(!identity.same(new BattleIdentity(battle,new Object(),mon,original)),"wild actor replaced");
    var matches=new HashMap<UUID,Active>();
    expect(!registeredStart(matches,event,battle,null),"missing registry entry cannot seal start");
    expect(!registeredStart(matches,event,battle,new Object()),"foreign battle cannot seal start");
    expect(registeredStart(matches,event,battle,battle),"exact registered battle eligible to start");
    matches.put(event,new Active(r,Map.of(u(1),unchanged),identity));
    expect(!registeredStart(matches,event,battle,battle),"duplicate start cannot replace original session");
    expect(takeTerminal(matches,event,new Object(),battle)==null && matches.containsKey(event),"foreign same UUID cannot consume");
    expect(takeTerminal(matches,event,battle,null)==null && matches.containsKey(event),"closed registry entry cannot consume");
    expect(takeTerminal(matches,event,battle,new Object())==null && matches.containsKey(event),"replaced registry entry cannot consume");
    expect(takeTerminal(matches,event,battle,battle)!=null && takeTerminal(matches,event,battle,battle)==null,"registered exact terminal consumed once");
    var mutable=new HashSet<>(solo);
    var copied=new Proof(p.eventId(),p.encounterId(),p.actor(),p.phase(),p.source(),p.observedAt(),p.guardianEntity(),mutable);
    mutable.add(u(2));
    expect(copied.participants().equals(solo),"immutable evidence participants");
    System.out.println("Guardian lifecycle and receipt model assertions passed; no game event fired.");
  }
}
