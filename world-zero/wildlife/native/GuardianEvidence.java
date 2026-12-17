package origins.nativeproof;

import java.lang.reflect.Method;
import java.time.Instant;
import java.util.*;
import java.util.function.Consumer;

/** Private reader for the pinned Fabric Cobblemon 1.8.4 ABI. Nothing self-registers. */
public final class GuardianEvidence {
    public record Binding(String encounterId, String world, UUID guardian, UUID pokemon,
                          Set<UUID> enrolled, Instant expires) {
        public Binding { Objects.requireNonNull(encounterId); Objects.requireNonNull(world);
                         Objects.requireNonNull(guardian); Objects.requireNonNull(pokemon);
                         Objects.requireNonNull(expires); enrolled = Set.copyOf(enrolled); }
    }
    public record Proof(String eventId, String encounterId, UUID actor, String phase, String source,
                        Instant observedAt, UUID guardianEntity, Set<UUID> participants) {}
    public interface Authority {
        // The server-owned scheduler must return only the current bound run for these native IDs.
        Optional<Binding> lookup(UUID guardianEntity, UUID pokemon);
        // Includes online, same instance, world, party membership, and respawn protection.
        boolean eligible(Binding run, UUID player);
        default boolean guardianAtStart(Binding run) { return false; }
        // Persist and deduplicate atomically before driving the scheduler; may reject stale bindings.
        void submit(Binding run, Proof proof);
        boolean serverThread();
        Instant now();
    }
    private record Active(Binding run, Set<UUID> players, UUID wildActor) {}
    private final Map<UUID,Active> battle = new HashMap<>();
    private final Authority host;
    private final Class<?> wildType, playerType;
    private final List<Runnable> close = new ArrayList<>();

    private GuardianEvidence(Authority host, ClassLoader l) throws ReflectiveOperationException {
        this.host = Objects.requireNonNull(host);
        wildType = Class.forName("com.cobblemon.mod.common.battles.actor.PokemonBattleActor", false, l);
        playerType = Class.forName("com.cobblemon.mod.common.battles.actor.PlayerBattleActor", false, l);
    }
    // Pass the pinned Cobblemon classloader ONLY from an opt-in private server integration.
    public static AutoCloseable openPrivate(Authority host, ClassLoader l) throws ReflectiveOperationException {
        GuardianEvidence r = new GuardianEvidence(host, l);
        var events = Class.forName("com.cobblemon.mod.common.api.events.CobblemonEvents", true, l);
        try {
            r.subscribe(events, "BATTLE_STARTED_POST", r::start);
            r.subscribe(events, "BATTLE_ENDED", r::finish);
        } catch (ReflectiveOperationException | RuntimeException e) { r.close(); throw e; }
        return r::close;
    }
    private void subscribe(Class<?> events, String name, Consumer<Object> consumer) throws ReflectiveOperationException {
        Object signal = events.getField(name).get(null);
        Method unsubscribe = signal.getClass().getMethod("unsubscribe", Class.forName(
            "com.cobblemon.mod.common.api.reactive.ObservableSubscription", false, events.getClassLoader()));
        Object token = signal.getClass().getMethod("subscribe", Consumer.class).invoke(signal, consumer);
        close.add(() -> { try { unsubscribe.invoke(signal, token); }
                          catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } });
    }
    private boolean closed;
    private void close() { closed = true; battle.clear(); close.forEach(Runnable::run); close.clear(); }
    private static Object call(Object o, String method) throws ReflectiveOperationException {
        return o.getClass().getMethod(method).invoke(o);
    }
    private static UUID id(Object o, String method) throws ReflectiveOperationException { return (UUID) call(o, method); }
    private void start(Object event) {
        if (closed || !host.serverThread()) return;
        try {
            Object b = call(event, "getBattle");
            if (!Boolean.TRUE.equals(call(b, "isPvW"))) return;
            UUID id = id(b, "getBattleId"), guardian = null, pokemon = null, wildActor = null;
            Object wild = null;
            var players = new HashSet<UUID>();
            for (Object a : (Iterable<?>) call(b, "getActors")) {
                if (a.getClass() == playerType) {
                    if (!players.add(id(a, "getUuid"))) return;
                } else if (a.getClass() == wildType && wild == null) {
                    Object bp = call(a, "getPokemon"), e = call(a, "getEntity");
                    if (e == null || !Boolean.TRUE.equals(call(e, "isUncatchable"))
                        || !Boolean.FALSE.equals(call(e, "isBattleClone"))) return;
                    Object original = call(bp,"getOriginalPokemon");
                    if (call(original,"getOwnerUUID") != null ||
                        !"NONE".equals(((Enum<?>) call(original,"getOriginalTrainerType")).name())) return;
                    guardian = id(e, "method_5667");
                    pokemon = id(bp, "getUuid");
                    wildActor = id(a, "getUuid");
                    wild = a;
                } else return;
            }
            if (wild == null || players.isEmpty() || players.contains(null)) return;
            Instant now = host.now();
            battle.values().removeIf(x -> !x.run.expires.isAfter(now));
            Binding run = host.lookup(guardian, pokemon).orElse(null);
            if (run == null || !run.guardian.equals(guardian) || !run.pokemon.equals(pokemon)
                || !run.expires.isAfter(now) || !host.guardianAtStart(run) || !run.enrolled.containsAll(players)
                || players.stream().anyMatch(p -> !host.eligible(run,p))
                || battle.size() >= 128 || battle.values().stream().anyMatch(x -> x.run.guardian.equals(run.guardian))) return;
            battle.putIfAbsent(id, new Active(run, Set.copyOf(players), wildActor));
        } catch (ReflectiveOperationException | ClassCastException ignored) { /* Incompatible ABI: no proof. */ }
    }
    private void finish(Object event) {
        if (closed || !host.serverThread()) return;
        try {
            Object b = call(event,"getBattle");
            UUID id = id(b, "getBattleId");
            Active match = battle.remove(id);
            if (match == null || !"VICTORY".equals(((Enum<?>) call(event,"getResult")).name())) return;
            Binding run = match.run;
            Instant now = host.now();
            if (!run.expires.isAfter(now) || !host.lookup(run.guardian,run.pokemon).filter(run::equals).isPresent()) return;
            List<?> losers = (List<?>) call(b,"getLosers");
            if (losers.size() != 1 || losers.getFirst().getClass() != wildType ||
                !match.wildActor.equals(id(losers.getFirst(),"getUuid"))) return;
            Object guardianPokemon = call(losers.getFirst(),"getPokemon");
            var winners = new HashSet<UUID>();
            var eligible = new HashSet<UUID>();
            for (Object a : (List<?>) call(b,"getWinners")) {
                if (a.getClass() != playerType) return;
                UUID player = id(a,"getUuid");
                if (!winners.add(player) || !match.players.contains(player) || !host.eligible(run,player)) return;
                for (Object p : (List<?>) call(a,"getPokemonList"))
                    if (((Set<?>)call(p,"getFacedOpponents")).contains(guardianPokemon)) eligible.add(player);
            }
            Optional<Proof> proof = receipt(run, id, now, match.players, winners, eligible,
                run.pokemon.equals(id(guardianPokemon,"getUuid")),
                ((Integer)call(guardianPokemon,"getHealth")) == 0 && call(guardianPokemon,"getFaintedAt") != null);
            proof.ifPresent(p -> host.submit(run, p));
        } catch (ReflectiveOperationException | ClassCastException ignored) { /* Never synthesize missing data. */ }
    }
    static Optional<Proof> receipt(Binding run, UUID id, Instant now, Set<UUID> start,
                                   Set<UUID> winners, Set<UUID> engaged, boolean exact, boolean fainted) {
        if (!exact || !fainted || !run.expires.isAfter(now) || !winners.equals(start)
            || engaged.isEmpty() || !winners.containsAll(engaged) || !run.enrolled.containsAll(winners)) return Optional.empty();
        UUID claimant = engaged.stream().min(Comparator.naturalOrder()).orElseThrow();
        return Optional.of(new Proof("cobblemon:" + id, run.encounterId, claimant, "guardian", "native-victory",
            now, run.guardian, Set.copyOf(engaged)));
    }
}

