package origins.nativeproof;

import java.util.Collections;
import java.util.List;
import java.util.UUID;

public final class NativeCaptureInspectionTest {
    public static void main(String[] args) throws Exception {
        var attempt = new NativeCaptureInspection.Attempt(UUID.randomUUID(), UUID.randomUUID(),
            UUID.randomUUID(), UUID.randomUUID(), "cobblemon:swinub");
        check(!NativeCaptureInspection.populationNonmatch(null,null,attempt),"absent durable signed fence denies");
        var ball = UUID.randomUUID();
        var live = new NativeCaptureInspection.Observation(attempt, attempt.originBoot(), ball,
            NativeCaptureInspection.Location.PARTY);
        var restarted = UUID.randomUUID();
        check(NativeCaptureInspection.matchesRestart(attempt, restarted, live), "fresh boot");
        check(!NativeCaptureInspection.matchesRestart(attempt, attempt.originBoot(), live), "same boot");
        var stale = new NativeCaptureInspection.Attempt(UUID.randomUUID(), attempt.originBoot(),
            attempt.profile(), attempt.specimen(), attempt.species());
        check(!NativeCaptureInspection.matchesRestart(stale, restarted, live), "stale attempt");
        check(!NativeCaptureInspection.matchesRestart(attempt, restarted,
            new NativeCaptureInspection.Observation(attempt, restarted, ball, live.location())), "forged boot");
        check(!NativeCaptureInspection.matchesRestart(attempt, restarted,
            new NativeCaptureInspection.Observation(attempt, attempt.originBoot(), new UUID(0, 0), live.location())),
            "missing native ball");
        Object hit = new Object(), sameUuidDifferentObject = new Object(), unrelated = new Object(), badOwner = new Object();
        NativeCaptureInspection.Classify classify = mon ->
            mon == hit || mon == sameUuidDifferentObject ? NativeCaptureInspection.Match.EXACT
                : mon == badOwner ? NativeCaptureInspection.Match.CONFLICT : NativeCaptureInspection.Match.OTHER;
        check(NativeCaptureInspection.scan(List.of(hit), List.of(), hit, classify).orElseThrow()
            == NativeCaptureInspection.Location.PARTY, "callback object in party");
        check(NativeCaptureInspection.scan(List.of(), List.of(sameUuidDifferentObject), null, classify).orElseThrow()
            == NativeCaptureInspection.Location.PC, "new persisted object may now be in PC");
        check(NativeCaptureInspection.scan(Collections.nCopies(6, unrelated), Collections.nCopies(900, unrelated),
            hit, classify).isEmpty(), "full party/PC, callback alone");
        check(NativeCaptureInspection.scan(List.of(), List.of(sameUuidDifferentObject), hit, classify).isEmpty(),
            "false same-UUID callback");
        check(NativeCaptureInspection.scan(List.of(hit), List.of(sameUuidDifferentObject), null, classify).isEmpty(),
            "duplicate UUID across party/PC");
        check(NativeCaptureInspection.scan(List.of(), List.of(badOwner), null, classify).isEmpty(), "wrong owner/form");
        check(NativeCaptureInspection.scan(Collections.nCopies(10_001, unrelated), List.of(hit), null, classify)
            .isEmpty(), "bounded scan");
        System.out.println("13 private capture policy cases passed (no native event supplied)");
    }

    private static void check(boolean result, String reason) {
        if (!result) throw new AssertionError(reason);
    }
}
