package origins.partybond.root;
public final class NativeRiftRingBlinkClosedTest {
    public static void main(String[] args) throws Exception {
        var closed=NativeRiftRingBlink.candidateOnly(false,null,null,null,null,null,null);
        if(closed.cast(1,null,null,1,null)!=RiftRingBlink.Outcome.OFF)
            throw new AssertionError("closed Blink touched a missing host");
        closed.revoke();
        var closedWriter=NativeRiftRingBlink.candidateNativeWriterOnly(false,null,null,null,null,null,null);
        if(closedWriter.cast(1,null,null,1,null)!=RiftRingBlink.Outcome.OFF)
            throw new AssertionError("closed native writer touched a missing host");
        try {
            NativeRiftRingBlink.candidateNativeWriterOnly(true,null,null,null,null,null,null);
            throw new AssertionError("missing native writer authority accepted");
        } catch(IllegalArgumentException refused) { /* required */ }
        try {
            NativeRiftRingBlink.candidateOnly(true,null,null,null,null,null,null);
            throw new AssertionError("missing native authority accepted");
        } catch(IllegalArgumentException refused) {
            System.out.println("F007 typed Blink: dormant and missing authority rejected; no server launch");
        }
    }
}
