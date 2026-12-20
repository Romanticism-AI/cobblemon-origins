package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;
import java.util.function.Predicate;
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
        default boolean matchStart(GuardianEvidence.Binding binding,GuardianEvidence.NativeStart start) { return false; }
        default Optional<GuardianEvidence.Binding> activeAtStart(GuardianEvidence.NativeStart start,
                                                                  Predicate<GuardianEvidence.Binding> policy) {
            if (!onServerThread()) return Optional.empty();
            return active(start.guardian(),start.pokemon()).filter(b -> matchStart(b,start) && policy.test(b));
        }
        Instant now();
    }
    @FunctionalInterface
    public interface Handoff {
        /** Persistence owns replay checks. No gameplay side effects on rejected or duplicate receipt. */
        void persist(byte[] canonical, String authentication);
    }
    @FunctionalInterface interface FreshHandoff { boolean persistFresh(byte[] canonical,String mac); }
    @FunctionalInterface interface NativeClear { void mark(GuardianEvidence.Binding binding,UUID eligiblePlayer); }
    private final ServerView server;
    private final Handoff sink;
    private final byte[] key;
    private final FreshHandoff fresh;
    private final NativeClear clear;
    private final java.util.function.Predicate<UUID> authenticated;
    private ReceiptAuthority(ServerView server, Handoff sink, byte[] key) {
        this(server,Objects.requireNonNull(sink),key,null,null,null);
    }
    private ReceiptAuthority(ServerView server,Handoff sink,byte[] key,FreshHandoff fresh,NativeClear clear,java.util.function.Predicate<UUID> authenticated) {
        this.server=Objects.requireNonNull(server);
        this.sink=sink;this.fresh=fresh;this.clear=clear;this.authenticated=authenticated;
        if (key.length < 32) throw new IllegalArgumentException("key length");
        this.key=key.clone();
    }
    public static ReceiptAuthority forOfflineVerification(ServerView server, Handoff sink, byte[] key) {
        return new ReceiptAuthority(server,sink,key);
    }
    @Override public boolean serverThread() { return server.onServerThread(); }
    @Override public Instant now() { return server.now(); }
    static ReceiptAuthority privateRuntime(ServerView server, Handoff sink, byte[] key) {
        return new ReceiptAuthority(server,sink,key);
    }
    static ReceiptAuthority privateCanonicalClear(ServerView server,FreshHandoff fresh,byte[] key,
                                                   java.util.function.Predicate<UUID> authenticated,NativeClear clear) {
        return new ReceiptAuthority(server,null,key,Objects.requireNonNull(fresh),Objects.requireNonNull(clear),
            Objects.requireNonNull(authenticated));
    }
    private boolean admitted(GuardianEvidence.Binding b, UUID e, UUID p) {
        return b.guardian().equals(e) && b.pokemon().equals(p)
            && (authenticated==null || (b.enrolled().size()==1 && b.enrolled().stream().allMatch(authenticated)))
            && b.expires().isAfter(now()) && b.encounterId().matches("[0-9a-f]{32}")
            && b.world().matches("[a-z0-9_.-]+:[a-z0-9_./-]+");
    }
    @Override public Optional<GuardianEvidence.Binding> lookup(UUID e, UUID p) {
        if (!serverThread()) return Optional.empty();
        return server.active(e,p).filter(b -> admitted(b,e,p));
    }
    @Override public Optional<GuardianEvidence.Binding> lookupAtStart(GuardianEvidence.NativeStart start) {
        if (!serverThread()) return Optional.empty();
        Predicate<GuardianEvidence.Binding> policy=b -> !start.participants().isEmpty()
            && b.enrolled().equals(start.participants()) && admitted(b,start.guardian(),start.pokemon());
        return server.activeAtStart(start,policy).filter(policy);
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
        if (fresh==null) { sink.persist(payload,mac(payload)); return; }
        if (run.enrolled().size()!=1 || !authenticated.test(proof.actor()) || !fresh.persistFresh(payload,mac(payload))) return;
        // File I/O doesn't grant authority: recheck the exact current seat,
        // same run, and expiry before marking anything in the server world.
        if (lookup(run.guardian(),run.pokemon()).filter(run::equals).isPresent()
            && eligible(run,proof.actor()) && authenticated.test(proof.actor())) clear.mark(run,proof.actor());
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
