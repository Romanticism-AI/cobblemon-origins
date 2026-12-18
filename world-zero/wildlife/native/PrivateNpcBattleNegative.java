package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.BattleEndResult;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.model.actor.ActorType;
import com.cobblemon.mod.common.api.battles.model.actor.BattleActor;
import com.cobblemon.mod.common.api.events.CobblemonEvents;
import com.cobblemon.mod.common.api.events.battles.BattleEndedEvent;
import com.cobblemon.mod.common.api.events.battles.BattleVictoryEvent;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.battles.BattleFormat;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleSide;
import com.cobblemon.mod.common.battles.SuccessfulBattleStart;
import com.cobblemon.mod.common.entity.npc.NPCBattleActor;
import com.cobblemon.mod.common.entity.npc.NPCEntity;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.DigestInputStream;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;

/**
 * Unregistered private negative control. A future host has to provision actual
 * isolated disposable NPC entities and one pre-existing legal party member per
 * side, tick the ordinary engine without injecting events, and enforce its
 * own bounded deadline. No activation, fake player, payout or command here.
 */
public final class PrivateNpcBattleNegative {
    public interface FixtureHost {
        boolean isolatedFixture();
        boolean serverThread();
        boolean playerRosterEmpty();
        boolean exactDisposableNpc(NPCEntity entity);
    }

    public record Observation(UUID battle, int turns, int showdownMessages, int nativeVictoryEvents,
                              int nativeEndEvents, int playerActors, boolean nativePvW,
                              int dropObserverHostLookups, int dropObserverAccepted) {}

    private static final String JAR_SHA = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
    private PrivateNpcBattleNegative() {}

    private static void check(boolean condition, String why) {
        if (!condition) throw new IllegalStateException(why);
    }

    private static void pinned() throws Exception {
        var source=BattleRegistry.class.getProtectionDomain().getCodeSource();
        check(source!=null && source.equals(NPCBattleActor.class.getProtectionDomain().getCodeSource())
                           && source.equals(CobblemonEvents.class.getProtectionDomain().getCodeSource()),
              "inconsistent Cobblemon class provenance");
        var path=Path.of(source.getLocation().toURI()).toRealPath();
        check(Files.isRegularFile(path),"exact retained Cobblemon jar required");
        var digest=MessageDigest.getInstance("SHA-256");
        try(var input=new DigestInputStream(Files.newInputStream(path),digest)) {
            input.transferTo(java.io.OutputStream.nullOutputStream());
        }
        check(JAR_SHA.equals(HexFormat.of().formatHex(digest.digest())),"unreviewed Cobblemon");
    }

    public static Run start(FixtureHost host, NPCEntity first, NPCEntity second) throws Exception {
        return start(host,first,second,false);
    }

    public static Run start(FixtureHost host, NPCEntity first, NPCEntity second,boolean nativeChoiceBarrier) throws Exception {
        Objects.requireNonNull(host);
        requireHost(host);
        pinned();
        check(first!=null && second!=null && first!=second && host.exactDisposableNpc(first)
              && host.exactDisposableNpc(second) && !first.isInBattle() && !second.isInBattle(),
              "two different idle, disposable real NPCs required");
        check(first.getParty()!=second.getParty() && first.getParty().occupied()==1
              && second.getParty().occupied()==1,"two separate one-member native parties required");
        var a=nativeChoiceBarrier?new DeferredNativeNpcChoice(first):new NPCBattleActor(first,first.getParty(),1);
        var b=nativeChoiceBarrier?new DeferredNativeNpcChoice(second):new NPCBattleActor(second,second.getParty(),1);
        check(a.getType()==ActorType.NPC && b.getType()==ActorType.NPC &&
              a.getPokemonList().size()==1 && b.getPokemonList().size()==1 &&
              a.getPokemonList().getFirst().getHealth()>0 && b.getPokemonList().getFirst().getHealth()>0 &&
              !a.getPokemonList().getFirst().getOriginalPokemon().getUuid().equals(
                  b.getPokemonList().getFirst().getOriginalPokemon().getUuid()),
              "fainted, aliased, or non-NPC roster");
        var run=new Run(host,a,b);
        try {
            run.subscribe();
            var start=BattleRegistry.startBattle(BattleFormat.Companion.getGEN_9_SINGLES(),
                new BattleSide(a),new BattleSide(b),true);
            check(start instanceof SuccessfulBattleStart,"native BattleRegistry refused start");
            run.battle=((SuccessfulBattleStart)start).getBattle();
            check(run.battle.getPlayers().isEmpty() && !run.battle.isPvW(),"unexpected player eligibility");
            return run;
        } catch(Exception exception) {
            run.close();
            throw exception;
        }
    }

    private static void requireHost(FixtureHost host) {
        check(host.isolatedFixture() && host.serverThread() && host.playerRosterEmpty(),
              "isolated empty server-thread fixture required");
    }

    public static final class Run implements AutoCloseable {
        private final FixtureHost host;
        private final Set<BattleActor> expected;
        private final NPCBattleActor first,second;
        private PokemonBattle battle;
        private AutoCloseable existingObserver;
        private ObservableSubscription<BattleEndedEvent> ends;
        private ObservableSubscription<BattleVictoryEvent> victories;
        private int victoryCount, endCount, lookups, accepted;
        private boolean qualified, closed;
        private Run(FixtureHost host, NPCBattleActor a, NPCBattleActor b) {
            this.host=host;
            expected=Set.of(a,b);
            first=a;second=b;
        }

        private void subscribe() throws Exception {
            existingObserver=WildDropEndObserver.openPrivate(new WildDropEndObserver.Host() {
                public boolean privateSandbox() { return host.isolatedFixture() && host.playerRosterEmpty(); }
                public boolean serverThread() { return host.serverThread(); }
                public Optional<WildDropEndObserver.ManagedBinding> current(Object nativePlayer,
                    Object nativeWildEntity, UUID originalSpecimen, UUID participant, UUID battleId) {
                    if(battle!=null && battle.getBattleId().equals(battleId)) lookups++;
                    return Optional.empty();
                }
                public void observed(WildDropEndObserver.Observation exact) {
                    if(battle!=null && battle.getBattleId().equals(exact.battle())) accepted++;
                }
            }, BattleRegistry.class.getClassLoader());
            victories=CobblemonEvents.BATTLE_VICTORY.subscribe((Consumer<BattleVictoryEvent>) event -> {
                if (!closed && event.getBattle()==battle) {
                    requireHost(host);
                    check(!event.getWasWildCapture() && partition(event.getWinners(), event.getLosers()),
                          "non-NPC victory result");
                    victoryCount++;
                }
            });
            ends=CobblemonEvents.BATTLE_ENDED.subscribe((Consumer<BattleEndedEvent>) event -> {
                if (!closed && event.getBattle()==battle) {
                    requireHost(host);
                    endCount++;
                    qualified=event.getResult()==BattleEndResult.VICTORY && !event.isPvW() &&
                       !battle.isPvW() && battle.getPlayers().isEmpty() && battle.getForfeitedBy()==null &&
                       partition(battle.getWinners(),battle.getLosers());
                }
            });
        }

        private boolean partition(List<BattleActor> win, List<BattleActor> lose) {
            return win.size()==1 && lose.size()==1 && win.getFirst()!=lose.getFirst()
                && expected.contains(win.getFirst()) && expected.contains(lose.getFirst())
                && win.getFirst().getType()==ActorType.NPC && lose.getFirst().getType()==ActorType.NPC;
        }

        public int releaseNativeChoiceBarrier() {
            requireHost(host);
            check(!closed&&battle!=null&&host.exactDisposableNpc(first.getNpc())&&host.exactDisposableNpc(second.getNpc()),
                "private native barrier NPC identities no longer current");
            if(battle.getEnded()||!battle.getStarted())return 0;
            if(first instanceof DeferredNativeNpcChoice a && second instanceof DeferredNativeNpcChoice b) {
                return DeferredNativeNpcChoice.release(a,b);
            }
            return 0;
        }

        public String privateProgress(int tick) {
            requireHost(host);
            check(!closed&&battle!=null&&NpcBattleProgress.checkpoint(tick),"unexpected private probe sample");
            return NpcBattleProgress.read(battle,first,second,tick).toString();
        }

        /** Must run after normal game ticks finish both actual callbacks. No synthetic event API. */
        public Optional<Observation> result() {
            requireHost(host);
            check(!closed && battle!=null,"fixture closed");
            if(endCount==0) return Optional.empty();
            check(qualified && victoryCount==1 && endCount==1 && lookups==0 && accepted==0 &&
                  battle.getTurn()>=1 && !battle.getShowdownMessages().isEmpty(),
                  "missing native turns/events or reward boundary was approached");
            var messages=List.copyOf(battle.getShowdownMessages());
            check(NpcBattleProgress.qualifiedStockEnd(NpcBattleProgress.summarize(messages),
                NpcBattleProgress.actions(List.copyOf(battle.getBattleLog()),messages),
                battle.getWinners().getFirst().getPokemonList().getFirst().getHealth(),
                battle.getLosers().getFirst().getPokemonList().getFirst().getHealth()),
                "native callback did not contain qualified stock choices, damage and final faint");
            int actors=0;
            for(var actor:battle.getActors()) if(actor.getType()==ActorType.PLAYER) actors++;
            check(actors==0,"unexpected native player actor");
            return Optional.of(new Observation(battle.getBattleId(),battle.getTurn(),
                battle.getShowdownMessages().size(),victoryCount,endCount,actors,battle.isPvW(),lookups,accepted));
        }

        /** Unsubscribes only; never forces a victory, fabricates an event or mutates loot. */
        @Override public void close() throws Exception {
            check(host.serverThread(),"close on owning server thread");
            if(closed) return;
            closed=true;
            if(ends!=null) CobblemonEvents.BATTLE_ENDED.unsubscribe(ends);
            if(victories!=null) CobblemonEvents.BATTLE_VICTORY.unsubscribe(victories);
            if(existingObserver!=null) existingObserver.close();
        }
    }
}
