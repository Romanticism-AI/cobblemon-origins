package origins.nativeproof;

import java.io.InputStream;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;

/** Optional, pinned observer only. Nothing registers it or consumes its observations. */
public final class WildDropEndObserver {
    private static final String PREFIX = "com.cobblemon.mod.common.";
    private static final String JAR_SHA = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";

    public record ManagedBinding(UUID encounter, UUID originalSpecimen, UUID exactParticipant,
                                 UUID exactBattle, String instance, String nativeSpecies) {}
    public record Observation(UUID encounter, UUID battle, UUID participant, UUID originalSpecimen,
                              String instance, String nativeSpecies) {}

    public interface Host {
        boolean privateSandbox();
        boolean serverThread();
        /**
         * Must check the passed native player and wild entities together against the same
         * live server instance; confirm the active exact reservation in durable storage
         * and admission of the live player. No callback registration is provided here.
         */
        Optional<ManagedBinding> current(Object nativePlayer, Object nativeWildEntity,
                                         UUID originalSpecimen, UUID participant, UUID battle);
        /** Observation only; not proof of delivery, authority to award, or an inventory write. */
        void observed(Observation exact);
    }

    private final Host host;
    private final Class<?> ended, playerActor, wildActor;
    private boolean closed;

    private WildDropEndObserver(Host host, ClassLoader loader, Path source) throws Exception {
        this.host = host;
        ended = sameSource("api.events.battles.BattleEndedEvent",loader,source);
        playerActor = sameSource("battles.actor.PlayerBattleActor",loader,source);
        wildActor = sameSource("battles.actor.PokemonBattleActor",loader,source);
    }

    public static AutoCloseable openPrivate(Host host, ClassLoader loader) throws Exception {
        Objects.requireNonNull(host);
        if (!host.privateSandbox() || !host.serverThread()) throw new IllegalStateException("private server only");
        var events = Class.forName(PREFIX+"api.events.CobblemonEvents",false,loader);
        Path jar = source(events);
        if (!Files.isRegularFile(jar)) throw new IllegalStateException("Cobblemon pin needs the actual loaded jar");
        byte[] digest;
        try (InputStream stream = Files.newInputStream(jar)) {
            MessageDigest hasher = MessageDigest.getInstance("SHA-256");
            byte[] buffer = new byte[65536];
            for (int length; (length=stream.read(buffer))!=-1;) hasher.update(buffer,0,length);
            digest = hasher.digest();
        }
        if (!JAR_SHA.equals(HexFormat.of().formatHex(digest))) throw new IllegalStateException("unreviewed Cobblemon");
        var observer = new WildDropEndObserver(host,loader,jar);
        Object signal = events.getField("BATTLE_ENDED").get(null);
        Method unsubscribe = signal.getClass().getMethod("unsubscribe",
            sameSource("api.reactive.ObservableSubscription",loader,jar));
        Object token = signal.getClass().getMethod("subscribe",Consumer.class)
            .invoke(signal,(Consumer<Object>)observer::finish);
        return () -> {
            if (!host.serverThread()) throw new IllegalStateException("close on server thread");
            if (!observer.closed) {
                observer.closed = true;
                unsubscribe.invoke(signal,token);
            }
        };
    }

    private static Path source(Class<?> type) throws Exception {
        var provenance = type.getProtectionDomain().getCodeSource();
        if (provenance == null) throw new IllegalStateException("unknown Cobblemon source");
        return Path.of(provenance.getLocation().toURI()).toRealPath();
    }

    private static Class<?> sameSource(String key, ClassLoader loader, Path jar) throws Exception {
        Class<?> cls = Class.forName(PREFIX+key,false,loader);
        if (!jar.equals(source(cls))) throw new IllegalStateException("inconsistent Cobblemon source");
        return cls;
    }

    private static Object call(Object o, String method) throws ReflectiveOperationException {
        return o == null ? null : o.getClass().getMethod(method).invoke(o);
    }

    private static boolean yes(Object o, String method) throws ReflectiveOperationException {
        return Boolean.TRUE.equals(call(o,method));
    }

    private static UUID uuid(Object o, String method) throws ReflectiveOperationException {
        Object v = call(o,method);
        return v instanceof UUID id && (id.getMostSignificantBits()!=0 || id.getLeastSignificantBits()!=0) ? id : null;
    }

    private void finish(Object event) {
        if (closed || !host.privateSandbox() || !host.serverThread() || event == null || event.getClass()!=ended) return;
        Optional<Observation> snapshot;
        try {
            snapshot = inspect(event);
        } catch (ReflectiveOperationException | ClassCastException | IllegalArgumentException incompatible) {
            return; // fail closed for missing native facts; no attempted recovery or payout.
        }
        snapshot.ifPresent(host::observed);
    }

    private Optional<Observation> inspect(Object event) throws ReflectiveOperationException {
        if (!yes(event,"isPvW") || !(call(event,"getResult") instanceof Enum<?> result)
                || !result.name().equals("VICTORY")
                || !Boolean.FALSE.equals(call(event,"getWasCapture"))
                || !Boolean.FALSE.equals(call(event,"getWasForfeit"))
                || !Boolean.FALSE.equals(call(event,"getWasFled"))
                || !Boolean.FALSE.equals(call(event,"getWasStopped"))) return Optional.empty();
        Object battle = call(event,"getBattle");
        UUID battleId = uuid(battle,"getBattleId");
        if (battleId == null || !yes(battle,"isPvW")
                || !(call(battle,"getWinners") instanceof List<?> winners) || winners.size()!=1
                || !(call(battle,"getLosers") instanceof List<?> losers) || losers.size()!=1) return Optional.empty();
        Object player = winners.getFirst(), wild = losers.getFirst();
        if (player == null || wild == null || player.getClass()!=playerActor || wild.getClass()!=wildActor)
            return Optional.empty();
        UUID participant = uuid(player,"getUuid");
        Object playerEntity = call(player,"getEntity"), entity = call(wild,"getEntity");
        if (participant == null || playerEntity == null || entity == null
                || !Boolean.FALSE.equals(call(entity,"isBattleClone"))) return Optional.empty();
        Object defeated = call(wild,"getPokemon"), original = call(defeated,"getOriginalPokemon");
        UUID specimen = uuid(original,"getUuid");
        if (specimen == null || !specimen.equals(uuid(call(entity,"getPokemon"),"getUuid"))
                || call(original,"getOwnerUUID")!=null
                || !(call(original,"getOriginalTrainerType") instanceof Enum<?> trainer) || !trainer.name().equals("NONE")
                || !Integer.valueOf(0).equals(call(defeated,"getHealth"))
                || call(defeated,"getFaintedAt")==null) return Optional.empty();
        if (!(call(player,"getPokemonList") instanceof List<?> roster)) return Optional.empty();
        boolean faced = false;
        for (Object mon : roster) {
            if (call(mon,"getFacedOpponents") instanceof Set<?> opponents
                    && opponents.stream().anyMatch(opponent -> opponent == defeated)) faced = true;
        }
        Object species = call(original,"getSpecies"), form = call(original,"getForm");
        Object identifier = call(species,"getResourceIdentifier");
        if (!faced || identifier==null || form==null || !form.equals(call(species,"getStandardForm"))) return Optional.empty();
        String canonicalSpecies = identifier.toString();
        if (!canonicalSpecies.matches("cobblemon:[a-z][a-z0-9_]{0,63}")) return Optional.empty();
        Optional<ManagedBinding> current = host.current(playerEntity,entity,specimen,participant,battleId);
        return current.filter(b -> b.encounter()!=null && b.instance()!=null && !b.instance().isBlank()
                && battleId.equals(b.exactBattle()) && participant.equals(b.exactParticipant())
                && specimen.equals(b.originalSpecimen()) && canonicalSpecies.equals(b.nativeSpecies()))
            .map(b -> new Observation(b.encounter(),battleId,participant,specimen,b.instance(),canonicalSpecies));
    }
}
