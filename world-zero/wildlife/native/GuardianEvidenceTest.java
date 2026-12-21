package origins.nativeproof;

import static origins.nativeproof.GuardianEvidence.*;
import java.time.Instant;
import java.util.Set;
import java.util.HashSet;
import java.util.HashMap;
import java.util.Map;
import java.util.List;
import java.util.UUID;
import java.util.Optional;

public final class GuardianEvidenceTest {
  static UUID u(int i) { return new UUID(0, i); }
  static void expect(boolean same, String name) {
    if (!same) throw new AssertionError(name);
  }
  public static void main(String[] argv) {
    // Actual pinned native observable takes a snapshot while emitting.
    // Self-unsubscribe must not skip another listener or repeat on later events.
    var signal=new com.cobblemon.mod.common.api.reactive.SimpleObservable<String>();
    var token=new java.util.concurrent.atomic.AtomicReference<com.cobblemon.mod.common.api.reactive.ObservableSubscription<String>>();
    var one=new java.util.concurrent.atomic.AtomicInteger();
    var two=new java.util.concurrent.atomic.AtomicInteger();
    token.set(signal.subscribe((java.util.function.Consumer<String>)x->{one.incrementAndGet();signal.unsubscribe(token.get());}));
    signal.subscribe((java.util.function.Consumer<String>)x->two.incrementAndGet());
    signal.emit("first");signal.emit("second");
    expect(one.get()==1&&two.get()==2,"native listener self-close preserves peer delivery");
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
    var connection=new Object(); var signed=new Object(); var world=new Object();
    expect(GuardianEvidence.onlineNonlocal(true,true,true,false),"dedicated authenticated nonlocal open channel");
    for(int mask=0;mask<16;mask++)
      if(mask!=7)expect(!GuardianEvidence.onlineNonlocal((mask&1)!=0,(mask&2)!=0,(mask&4)!=0,(mask&8)!=0),"refuse invalid channel mask "+mask);
    expect(!GuardianEvidence.onlineNonlocal(true,true,true,null),"unknown local channel state refused");
    var stock=new Object();
    expect(GuardianEvidence.soloFormat(stock,stock,1,1),"stock singles exact one actor and slot");
    expect(!GuardianEvidence.soloFormat(stock,new Object(),1,1),"wrong format");
    expect(!GuardianEvidence.soloFormat(stock,stock,2,1),"two actors");
    expect(!GuardianEvidence.soloFormat(stock,stock,1,2),"two slots");
    expect(!GuardianEvidence.soloFormat(stock,stock,null,1),"unknown actor count");
    var unchanged=new PlayerSession(actor,player,listener,connection,signed,world);
    expect(unchanged.same(new PlayerSession(actor,player,listener,connection,signed,world)),"same native session");
    expect(!unchanged.same(new PlayerSession(actor,new Object(),listener,connection,signed,world)),"same UUID/new native player");
    expect(!unchanged.same(new PlayerSession(actor,player,new Object(),connection,signed,world)),"listener replaced");
    expect(!unchanged.same(new PlayerSession(actor,player,listener,new Object(),signed,world)),"connection replaced");
    expect(!unchanged.same(new PlayerSession(actor,player,listener,connection,signed,new Object())),"world changed");
    expect(!unchanged.same(new PlayerSession(new Object(),player,listener,connection,signed,world)),"winning actor substituted");
    expect(!unchanged.same(new PlayerSession(actor,player,listener,connection,new Object(),world)),"session rotated on same channel");
    expect(!unchanged.same(null),"disconnected before receipt");
    var pub=new Publishers(String.class,Long.class,Float.class,Double.class,Boolean.class,Integer.class);
    var observable=new CallSite(String.class,"subscribe$lambda$0","(Ljava/util/function/Consumer;Ljava/lang/Object;)Lkotlin/Unit;",2);
    var subscription=new CallSite(Long.class,"handle","(Ljava/lang/Object;)V",5);
    var emitter=new CallSite(Float.class,"emit","([Ljava/lang/Object;)V",112);
    var opening=new CallSite(Double.class,"startBattle",
        "(Lcom/cobblemon/mod/common/battles/BattleFormat;Lcom/cobblemon/mod/common/battles/BattleSide;Lcom/cobblemon/mod/common/battles/BattleSide;Z)Lcom/cobblemon/mod/common/battles/BattleStartResult;",261);
    var terminal=new CallSite(Boolean.class,"end","()V",2611);
    var victory=new CallSite(Integer.class,"invoke$lambda$12",
        "(Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;Ljava/util/List;Ljava/util/List;Z)Lkotlin/Unit;",57);
    expect(pub.direct(Phase.VICTORY,List.of(observable,subscription,emitter,victory)),"exact native victory publisher");
    expect(!pub.direct(Phase.VICTORY,List.of(observable,subscription,emitter,terminal)),"battle end is not victory provenance");
    expect(!pub.direct(Phase.VICTORY,List.of(observable,subscription,emitter,
        new CallSite(Integer.class,victory.method(),victory.descriptor(),11))),"win instruction before end is not victory dispatch");
    var foreign=new CallSite(Object.class,"end","()V",2611);
    expect(pub.direct(Phase.START,List.of(observable,subscription,emitter,opening)),"exact opening publisher");
    expect(pub.direct(Phase.END,List.of(observable,subscription,emitter,terminal)),"exact terminal publisher");
    expect(!pub.direct(Phase.START,List.of(observable,subscription,emitter,terminal)),"terminal cannot open");
    expect(!pub.direct(Phase.END,List.of(observable,subscription,emitter,opening)),"opening cannot terminate");
    expect(!pub.direct(Phase.END,List.of(observable,subscription,emitter,foreign,emitter,terminal)),"nested emission cannot borrow native frame");
    expect(!pub.direct(Phase.END,List.of(observable,subscription,emitter,foreign,observable,subscription,emitter,terminal)),"foreign re-emission fails even within native callback");
    expect(!pub.direct(Phase.END,List.of(observable,subscription,emitter,new CallSite(Boolean.class,"end","()V",2610))),"publisher instruction drift");
    expect(!pub.direct(Phase.START,List.of(observable,subscription,emitter,new CallSite(Double.class,opening.method(),opening.descriptor(),140))),"PRE cannot substitute for POST");
    expect(!pub.direct(Phase.END,List.of(subscription,emitter,terminal)),"missing Consumer boundary");
    expect(!pub.direct(Phase.END,List.of(emitter,terminal)),"unregistered callback");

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
