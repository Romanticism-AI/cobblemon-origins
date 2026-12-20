package origins.nativeproof;

import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.function.Consumer;
import origins.population.signed.SignedPopulationCaptureExclusion;

/** Read-only inspection of an already reserved private attempt. Not loaded or registered by default. */
public final class NativeCaptureInspection implements AutoCloseable {
    private static final String PACKAGE = "com.cobblemon.mod.common.";
    private static final String PIN = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
    public record Attempt(UUID reservation, UUID originBoot, UUID profile, UUID specimen, String species) {
        public Attempt {
            if (!id(reservation) || !id(originBoot) || !id(profile) || !id(specimen)
                || species == null || !species.matches("cobblemon:[a-z][a-z0-9_]{0,63}"))
                throw new IllegalArgumentException("malformed capture attempt");
        }
    }
    public enum Location { PARTY, PC }
    public record Observation(Attempt attempt, UUID boot, UUID ball, Location location) {}
    /** Created only after the exact native callback and unique owner-store re-read. */
    public static final class CallbackObservation {
        private final Observation observation;
        private CallbackObservation(Observation observation){this.observation=observation;}
        Observation data(){return observation;}
    }
    public record PrivateCaptureScope(UUID deployment,UUID world,Path canonicalIdentityFence) {}
    public interface Host {
        boolean sealedPrivateServerThread();
        UUID boot();
        /**
         * Reviewed retained-world scope for this exact capture. The production authority is not
         * supplied by this observer; callback data alone must never fill it.
         */
        default PrivateCaptureScope approvedPopulationScope(Attempt attempt){return null;}
        /** Match exact current authenticated native player (instance by reference), and reserved live capture. */
        boolean acceptsLive(Attempt attempt, Object nativePlayer, Object nativeBall);
        /**
         * Match current authenticated native player and original attempt against a trusted private journal;
         * require orderly stop and clean restart of the same save. Never accept a caller-supplied receipt.
         * Require this player to have loaded ordinary storage through normal lifecycle already.
         */
        boolean acceptsRestart(Observation prior, Object nativePlayer);
        /** Private in-memory diagnostic only; no gameplay authority, registration or storage writer. */
        void observed(Observation observation);
        /** Native wrapper for a private worker journal; old diagnostic hosts remain compatible. */
        default void observedNative(CallbackObservation observation){observed(observation.data());}
    }

    private final Host host;
    private final Attempt attempt;
    private final UUID boot;
    private final Class<?> event,pokemon,party,pc,nativePlayer,nativeBall;
    private final PrivateCaptureScope scope;
    private final SignedPopulationCaptureExclusion exclusion;
    private final Method getParty, getPC, unsubscribe, consumeDebit;
    private final Object storage, signal, token;
    private boolean closed, observed;

    private NativeCaptureInspection(Host host,Attempt attempt,ClassLoader loader,
        SignedPopulationCaptureExclusion exclusion,boolean subscribe)throws Exception {
        this.host = Objects.requireNonNull(host);
        this.attempt = Objects.requireNonNull(attempt);
        this.boot = host.boot();
        this.exclusion=exclusion;
        if(!host.sealedPrivateServerThread()||!id(boot)||subscribe!=attempt.originBoot().equals(boot))
            throw new IllegalStateException("wrong capture scope");
        scope=host.approvedPopulationScope(attempt);
        if(!populationNonmatch(exclusion,scope,attempt))throw new IllegalStateException("capture terrain identity not proven");
        Class<?> cobblemon = Class.forName(PACKAGE + "Cobblemon", false, loader);
        Path jar = source(cobblemon);
        try (var stream = Files.newInputStream(jar)) {
            var digest = MessageDigest.getInstance("SHA-256");
            byte[] data = new byte[65536];
            for (int n; (n = stream.read(data)) != -1;) digest.update(data, 0, n);
            if (!PIN.equals(HexFormat.of().formatHex(digest.digest()))) throw new IllegalStateException("wrong native ABI");
        }
        var manager = nativeClass(loader, jar, "api.storage.PokemonStoreManager");
        nativePlayer=Class.forName("net.minecraft.class_3222",false,loader);
        nativeBall=nativeClass(loader,jar,"entity.pokeball.EmptyPokeBallEntity");
        event = nativeClass(loader, jar, "api.events.pokemon.PokemonCapturedEvent");
        pokemon = nativeClass(loader, jar, "pokemon.Pokemon");
        party = nativeClass(loader, jar, "api.storage.party.PlayerPartyStore");
        pc = nativeClass(loader, jar, "api.storage.pc.PCStore");
        storage = cobblemon.getMethod("getStorage").invoke(cobblemon.getField("INSTANCE").get(null));
        getParty = manager.getMethod("getParty", nativePlayer);
        getPC = manager.getMethod("getPC", nativePlayer);
        if (subscribe) {
            // Fail closed if the separate optional exact C2S launch/debit adapter isn't provisioned.
            // Its bridge only consumes evidence from the real native captured publisher; no mock Host boolean is used.
            consumeDebit=Class.forName("origins.nativeproof.capturethrow.CaptureThrowWitness",false,
                NativeCaptureInspection.class.getClassLoader()).getMethod("consumeForNativeInspection",
                    UUID.class,Object.class,Object.class);
            var events = nativeClass(loader, jar, "api.events.CobblemonEvents");
            signal = events.getField("POKEMON_CAPTURED").get(null);
            unsubscribe = signal.getClass().getMethod("unsubscribe",
                nativeClass(loader, jar, "api.reactive.ObservableSubscription"));
            token = signal.getClass().getMethod("subscribe", Consumer.class)
                .invoke(signal, (Consumer<Object>) this::onNativeCapture);
        } else {
            signal = token = null;
            unsubscribe = null;
            consumeDebit = null;
        }
    }

    public static NativeCaptureInspection observePrivate(Host host,Attempt attempt,ClassLoader loader,
            SignedPopulationCaptureExclusion exclusion)throws Exception {
        return new NativeCaptureInspection(host,attempt,loader,exclusion,true);
    }

    public static NativeCaptureInspection inspectAfterRestartPrivate(Host host,Attempt attempt,ClassLoader loader,
            SignedPopulationCaptureExclusion exclusion)throws Exception {
        return new NativeCaptureInspection(host,attempt,loader,exclusion,false);
    }

    static boolean populationNonmatch(SignedPopulationCaptureExclusion exclusion,PrivateCaptureScope scope,Attempt a){
        return exclusion!=null&&scope!=null&&a!=null
            &&exclusion.omits(scope.deployment(),scope.world(),scope.canonicalIdentityFence(),a.specimen());
    }
    private boolean currentPopulationNonmatch(){
        return populationNonmatch(exclusion,scope,attempt)&&scope.equals(host.approvedPopulationScope(attempt));
    }

    private static Path source(Class<?> type) throws Exception {
        var code = type.getProtectionDomain().getCodeSource();
        if (code == null) throw new IllegalStateException("unknown native ABI source");
        Path source = Path.of(code.getLocation().toURI()).toRealPath();
        if (!Files.isRegularFile(source)) throw new IllegalStateException("expected native jar");
        return source;
    }

    private static Class<?> nativeClass(ClassLoader loader, Path jar, String name) throws Exception {
        Class<?> cls = Class.forName(PACKAGE + name, false, loader);
        if (!jar.equals(source(cls))) throw new IllegalStateException("mixed native ABI");
        return cls;
    }

    private static boolean id(UUID value) {
        return value != null && (value.getMostSignificantBits() != 0 || value.getLeastSignificantBits() != 0);
    }

    private static Object read(Object o, String name) throws ReflectiveOperationException {
        return o == null ? null : o.getClass().getMethod(name).invoke(o);
    }

    private static UUID uuid(Object o, String name) throws ReflectiveOperationException {
        return read(o, name) instanceof UUID value && id(value) ? value : null;
    }

    private boolean specimenMatches(Object mon, boolean owned) throws ReflectiveOperationException {
        if (mon == null || mon.getClass() != pokemon || !attempt.specimen().equals(uuid(mon, "getUuid"))
            || !Boolean.FALSE.equals(read(mon,"isUncatchable"))
            || (owned && !attempt.profile().equals(uuid(mon, "getOwnerUUID")))) return false;
        Object species = read(mon, "getSpecies");
        return attempt.species().equals(Objects.toString(read(species, "getResourceIdentifier"), ""))
            && read(mon, "getForm") != null && read(mon, "getForm").equals(read(species, "getStandardForm"));
    }

    private Optional<Location> lookup(Object player, Object callbackMon) throws ReflectiveOperationException {
        if (player==null||player.getClass()!=nativePlayer||!attempt.profile().equals(uuid(player,"method_5667"))) return Optional.empty();
        Object activeParty = getParty.invoke(storage, player), activePC = getPC.invoke(storage, player);
        if (activeParty == null || activePC == null || activeParty.getClass() != party || activePC.getClass() != pc
            || !attempt.profile().equals(uuid(activeParty, "getPlayerUUID"))
            || !attempt.profile().equals(uuid(activePC, "getUuid"))) return Optional.empty();
        return scan((Iterable<?>) activeParty, (Iterable<?>) activePC, callbackMon,
            mon -> !attempt.specimen().equals(uuid(mon, "getUuid")) ? Match.OTHER
                : specimenMatches(mon, true) ? Match.EXACT : Match.CONFLICT);
    }

    enum Match { OTHER, EXACT, CONFLICT }
    @FunctionalInterface interface Classify { Match evaluate(Object mon) throws ReflectiveOperationException; }

    static Optional<Location> scan(Iterable<?> party, Iterable<?> pc, Object callbackMon, Classify classify)
            throws ReflectiveOperationException {
        // Scan capacity-bounded native stores rather than trusting their UUID index (would mask duplicates).
        Object found = null;
        Location location = null;
        for (int store = 0; store < 2; store++) {
            int checked = 0;
            for (Object mon : store == 0 ? party : pc) {
                if (++checked > 10_000) return Optional.empty();
                Match match = classify.evaluate(mon);
                if (match == Match.OTHER) continue;
                if (found != null || match != Match.EXACT) return Optional.empty();
                found = mon;
                location = store == 0 ? Location.PARTY : Location.PC;
            }
        }
        return found == null || (callbackMon != null && callbackMon != found)
            ? Optional.empty() : Optional.of(location);
    }

    private void onNativeCapture(Object payload) {
        if (closed || observed || payload == null || payload.getClass() != event
            || !host.sealedPrivateServerThread() || !boot.equals(host.boot())) return;
        Observation result;
        try {
            Object mon = read(payload, "getPokemon"), player = read(payload, "getPlayer"),
                ball = read(payload, "getPokeBallEntity");
            if(player==null||player.getClass()!=nativePlayer||ball==null||ball.getClass()!=nativeBall
                ||read(ball,"method_24921")!=player||!currentPopulationNonmatch())return;
            UUID ballId = uuid(ball, "method_5667");
            if (!id(ballId) || !specimenMatches(mon, true) || !attempt.profile().equals(uuid(player, "method_5667"))
                || !host.acceptsLive(attempt, player, ball)) return;
            var location = lookup(player, mon);
            if (location.isEmpty()||!currentPopulationNonmatch()||!Boolean.TRUE.equals(
                    consumeDebit.invoke(null,attempt.reservation(),player,ball))) return; // Neither event nor storage alone is authority.
            result = new Observation(attempt, boot, ballId, location.get());
        } catch (ReflectiveOperationException | RuntimeException incompatible) {
            return;
        }
        observed = true;
        host.observedNative(new CallbackObservation(result));
    }

    static boolean matchesRestart(Attempt attempt, UUID currentBoot, Observation prior) {
        return prior != null && attempt.equals(prior.attempt()) && id(currentBoot) && id(prior.ball())
            && attempt.originBoot().equals(prior.boot()) && !currentBoot.equals(prior.boot()) && prior.location() != null;
    }

    public Optional<Location> verifyAfterRestart(Observation prior, Object currentNativePlayer) {
        if (closed || signal != null || !host.sealedPrivateServerThread()
            || !boot.equals(host.boot()) || !matchesRestart(attempt, boot, prior)) return Optional.empty();
        try {
            if (!currentPopulationNonmatch()||!attempt.profile().equals(uuid(currentNativePlayer, "method_5667"))
                || !host.acceptsRestart(prior, currentNativePlayer)) return Optional.empty();
            var found=lookup(currentNativePlayer,null);
            return currentPopulationNonmatch()?found:Optional.empty();
        } catch (ReflectiveOperationException | RuntimeException incompatible) {
            return Optional.empty();
        }
    }

    Optional<Location> verifyAfterRestartJournalPrivate(PrivateCaptureAuditJournal.RestartView journal,
            UUID actualWorld,UUID actualSeal,Object currentNativePlayer) {
        if(journal==null||!journal.matches(actualWorld,actualSeal,boot,attempt))return Optional.empty();
        return verifyAfterRestart(journal.observation(),currentNativePlayer);
    }

    @Override public void close() throws ReflectiveOperationException {
        if (!host.sealedPrivateServerThread()) throw new IllegalStateException("close within private server thread");
        if (!closed) {
            closed = true;
            if (signal != null) unsubscribe.invoke(signal, token);
        }
    }
}
