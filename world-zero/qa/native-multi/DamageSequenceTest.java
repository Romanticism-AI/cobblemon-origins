package origins.preflight;

/** Synthetic control-line regression. Never references Cobblemon or emits evidence. */
final class DamageSequenceTest {
    public static void main(String[] ignored) throws InterruptedException {
        var observer = new DamageSequence();
        var first = new Object();
        check(!observer.observe(first,1,1,30,30,40)); // substitute/miss/equal health
        check(!observer.observe(first,2,1,30,22,40)); // same instruction cannot be replayed
        check(observer.observe(new Object(),3,1,30,22,40)); // synthetic nonlethal delta
        check(!observer.observe(new Object(),3,1,22,20,40)); // duplicate sequence
        check(!observer.observe(new Object(),2,1,22,20,40)); // stale sequence
        check(!observer.observe(new Object(),4,0,22,20,40)); // no battle turn
        check(!observer.observe(new Object(),5,2,22,0,40)); // other native path: faint
        check(!observer.observe(new Object(),6,2,22,45,40)); // heal
        check(!observer.observe(new Object(),7,1,22,20,40)); // prior turn
        check(!observer.observe(new Object(),8,2,50,20,40)); // malformed max HP
        var asyncAccepted = new boolean[1];
        var background = new Thread(() -> asyncAccepted[0] = observer.observe(new Object(),9,2,22,20,40));
        background.start();
        background.join();
        check(!asyncAccepted[0]);
        check(observer.observe(new Object(),9,2,22,20,40));
        System.out.println("Synthetic nonlethal health sequence only: passed");
    }

    private static void check(boolean valid) {
        if (!valid) throw new AssertionError("synthetic health sequence check failed");
    }
}
