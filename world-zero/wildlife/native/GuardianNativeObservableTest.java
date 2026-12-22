package origins.nativeproof;

import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Consumer;

/** Actual release fixture; never a loader-only test or a game event. */
public final class GuardianNativeObservableTest {
  public static void main(String[] args) {
    // Actual pinned native observable takes a snapshot while emitting.
    // Self-unsubscribe must not skip another listener or repeat on later events.
    var signal=new SimpleObservable<String>();
    var token=new AtomicReference<ObservableSubscription<String>>();
    var one=new AtomicInteger();
    var two=new AtomicInteger();
    token.set(signal.subscribe((Consumer<String>)x->{one.incrementAndGet();signal.unsubscribe(token.get());}));
    signal.subscribe((Consumer<String>)x->two.incrementAndGet());
    signal.emit("first");signal.emit("second");
    if(one.get()!=1||two.get()!=2) throw new AssertionError("native listener self-close preserves peer delivery");
    System.out.println("Pinned native observable self-unsubscribe preserves peer delivery; no game event fired.");
  }
}
