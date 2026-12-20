package origins.nativeproof;

import com.cobblemon.mod.common.api.reactive.EventObservable;
import com.cobblemon.mod.common.api.reactive.Observable;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;

/** Actual pinned reactive classes only, with no Minecraft server or Pokémon battle. */
public final class GuardianCobblemonObservableProbe {
    private GuardianCobblemonObservableProbe(){}
    public static void main(String[] args){
        var observable=new EventObservable<String>();
        var callbackCount=new AtomicInteger();
        var walker=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
        Consumer<String> checked=token->{
            if(!"offline-proof-control".equals(token))throw new AssertionError("sentinel changed");
            List<GuardianEvidence.CallSite> frames=walker.walk(stream->stream.limit(10)
                .map(f->new GuardianEvidence.CallSite(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor(),f.getByteCodeIndex()))
                .toList());
            int i=0;
            while(i<frames.size()&&frames.get(i).owner()!=Observable.class)i++;
            if(i+3>=frames.size())throw new AssertionError("adapter/scope frames absent: "+frames);
            var expected=List.of(
                new GuardianEvidence.CallSite(Observable.class,"subscribe$lambda$0",
                    "(Ljava/util/function/Consumer;Ljava/lang/Object;)Lkotlin/Unit;",2),
                new GuardianEvidence.CallSite(ObservableSubscription.class,"handle","(Ljava/lang/Object;)V",5),
                new GuardianEvidence.CallSite(SimpleObservable.class,"emit","([Ljava/lang/Object;)V",112));
            if(!frames.subList(i,i+3).equals(expected))throw new AssertionError("reactive adapter differs: "+frames);
            var boundary=new GuardianEvidence.Publishers(Observable.class,ObservableSubscription.class,SimpleObservable.class,
                Double.class,Boolean.class,Integer.class);
            if(boundary.direct(GuardianEvidence.Phase.START,frames)||boundary.direct(GuardianEvidence.Phase.END,frames)
                ||boundary.direct(GuardianEvidence.Phase.VICTORY,frames))throw new AssertionError("ordinary offline emitter accepted");
            callbackCount.incrementAndGet();
        };
        var lease=observable.subscribe(checked);
        emitControl(observable);
        lease.unsubscribe();
        emitControl(observable);
        if(callbackCount.get()!=1)throw new AssertionError("native consumer not delivered/removed exactly once");
        System.out.println("Exact Cobblemon Observable/Subscription/Emitter stack verified; unrelated publisher denied.");
    }
    private static void emitControl(EventObservable<String> o){o.emit("offline-proof-control");}
}
