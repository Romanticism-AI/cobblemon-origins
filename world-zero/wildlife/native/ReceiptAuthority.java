package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Exact-instance admission and handoff payload. No automatic activation or scheduler mutation. */
public final class ReceiptAuthority implements GuardianEvidence.Authority {
    public record Seat(String run, String world, boolean active, boolean protectedArrival,
                       boolean alive, boolean eligibleRoleAndLevel) {}
    public interface ServerView {
        Optional<GuardianEvidence.Binding> active(UUID entity, UUID pokemon);
        Optional<Seat> currentSeat(UUID player);
        boolean onServerThread();
        default boolean guardianAtStart(GuardianEvidence.Binding binding) { return false; }
        Instant now();
    }
    @FunctionalInterface
    public interface Handoff {
        /** Persistence owns replay checks. No gameplay side effects on rejected or duplicate receipt. */
        void persist(byte[] canonical, String authentication);
    }
    private final ServerView server;
    private final Handoff sink;
    private final byte[] key;
    private ReceiptAuthority(ServerView server, Handoff sink, byte[] key) {
        this.server=Objects.requireNonNull(server);
        this.sink=Objects.requireNonNull(sink);
        if (key.length < 32) throw new IllegalArgumentException("key length");
        this.key=key.clone();
    }
    public static ReceiptAuthority forOfflineVerification(ServerView server, Handoff sink, byte[] key) {
        return new ReceiptAuthority(server,sink,key);
    }
    @Override public boolean guardianAtStart(GuardianEvidence.Binding binding) {
        return serverThread() && server.guardianAtStart(binding);
    }
    @Override public boolean serverThread() { return server.onServerThread(); }
    @Override public Instant now() { return server.now(); }
    static ReceiptAuthority privateRuntime(ServerView server, Handoff sink, byte[] key) {
        return new ReceiptAuthority(server,sink,key);
    }
    @Override public Optional<GuardianEvidence.Binding> lookup(UUID e, UUID p) {
        if (!serverThread()) return Optional.empty();
        return server.active(e,p).filter(b -> b.guardian().equals(e) && b.pokemon().equals(p)
            && b.expires().isAfter(now()) && b.encounterId().matches("[0-9a-f]{32}")
            && b.world().matches("[a-z0-9_.-]+:[a-z0-9_./-]+"));
    }
    @Override public boolean eligible(GuardianEvidence.Binding run, UUID p) {
        return serverThread() && run.enrolled().contains(p) && server.currentSeat(p).filter(s ->
            s.run().equals(run.encounterId()) && s.world().equals(run.world()) && s.active()
            && !s.protectedArrival() && s.alive() && s.eligibleRoleAndLevel()).isPresent();
    }
    @Override public void submit(GuardianEvidence.Binding run, GuardianEvidence.Proof proof) {
        // Re-check the current epoch and each actual contributor immediately before handoff.
        if (!lookup(run.guardian(),run.pokemon()).filter(run::equals).isPresent()
            || !proof.encounterId().equals(run.encounterId()) || !proof.guardianEntity().equals(run.guardian())
            || proof.observedAt().isAfter(now()) || !proof.source().equals("native-victory")
            || !proof.phase().equals("guardian") || !proof.participants().contains(proof.actor())
            || proof.participants().size()>16
            || !proof.participants().equals(run.enrolled())
            || proof.participants().stream().anyMatch(p -> !eligible(run,p))) return;
        byte[] payload = canonical(run, proof);
        sink.persist(payload, mac(payload));
    }
    static byte[] canonical(GuardianEvidence.Binding run, GuardianEvidence.Proof p) {
        UUID battle = UUID.fromString(p.eventId().substring("cobblemon:".length()));
        if (!p.eventId().equals("cobblemon:" + battle)) throw new IllegalArgumentException("noncanonical battle UUID");
        var players = p.participants().stream().map(UUID::toString).sorted().toList();
        return String.join("\n","ORIGINS-GUARDIAN-1",run.encounterId(),run.world(),run.guardian().toString(),
            run.pokemon().toString(),p.eventId(),Long.toString(p.observedAt().getEpochSecond()),
            p.actor().toString(),String.join(",",players)).getBytes(StandardCharsets.US_ASCII);
    }
    private String mac(byte[] payload) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(key,"HmacSHA256"));
            return HexFormat.of().formatHex(mac.doFinal(payload));
        } catch (java.security.GeneralSecurityException ex) {
            throw new IllegalStateException("cannot authenticate a receipt",ex);
        }
    }
}
