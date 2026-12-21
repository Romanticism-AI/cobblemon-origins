package origins.nativeproof;

import com.cobblemon.mod.common.api.battles.model.BattleEndResult;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import java.util.List;
import static origins.nativeproof.NativeBattleEndIngress.*;

public final class NativeBattleEndIngressTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    public static void main(String[] args){
        var ingress=new NativeBattleEndIngress(PokemonBattle.class,ObservableSubscription.class,SimpleObservable.class);
        var sub=new Frame(ObservableSubscription.class,"handle","(Ljava/lang/Object;)V");
        var emit=new Frame(SimpleObservable.class,"emit","([Ljava/lang/Object;)V");
        var end=new Frame(PokemonBattle.class,"end","()V");
        var fake=new Frame(NativeBattleEndIngressTest.class,"emit","([Ljava/lang/Object;)V");
        var observer=new Frame(WildDropEndObserver.class,"finish","(Ljava/lang/Object;)V");
        need(ingress.path(List.of(observer,sub,emit,end))); // parser shape only, not a native emission
        need(!ingress.path(List.of()));need(!ingress.path(List.of(observer,sub,emit)));
        need(!ingress.path(List.of(observer,sub,emit,fake,end)));
        need(!ingress.path(List.of(observer,sub,fake,emit,end)));
        need(!ingress.path(List.of(observer,sub,emit,new Frame(PokemonBattle.class,"end","(I)V"))));
        need(!ingress.path(List.of(observer,sub,emit,new Frame(PokemonBattle.class,"stop","()V"))));
        need(!ingress.path(List.of(observer,new Frame(ObservableSubscription.class,"handle","()V"),emit,end)));
        need(!ingress.path(List.of(observer,sub,new Frame(SimpleObservable.class,"emit","()V"),end)));
        need(!ingress.path(List.of(observer,sub,emit,fake,sub,emit,end))); // nested spoof cannot borrow outer native stack
        need(!ingress.path(List.of(observer,emit,fake,sub,emit,end)));
        need(!ingress.path(List.of(observer,end,sub,emit,end)));
        need(!ingress.nativeStack());
        // A real released Observable subscription and emit stack without
        // PokemonBattle.end is still caller data, not terminal proof.
        var outer=new SimpleObservable<Object>();
        var inner=new SimpleObservable<Object>();
        var innerSubscription=inner.subscribe(v->need(!ingress.nativeStack()));
        var outerSubscription=outer.subscribe(v->{need(!ingress.nativeStack());inner.emit(v);});
        outer.emit(new Object());
        outer.unsubscribe(outerSubscription);inner.unsubscribe(innerSubscription);

        for(var a:BattleEndResult.values())for(var b:BattleEndResult.values())need(exactResult(a,b)==(a==b));
        need(!exactResult(null,null));need(!exactResult("VICTORY","VICTORY"));
        Object winner=new String("winner"),loser=new String("loser");
        need(WildDropEndObserver.sameTerminalActors(List.of(winner),List.of(loser),winner,loser));
        need(!WildDropEndObserver.sameTerminalActors(List.of(new String("winner")),List.of(loser),winner,loser));
        need(!WildDropEndObserver.sameTerminalActors(List.of(loser),List.of(winner),winner,loser));
        need(!WildDropEndObserver.sameTerminalActors(List.of(winner,winner),List.of(loser),winner,loser));
        need(!WildDropEndObserver.sameTerminalActors(List.of(winner),List.of(winner),winner,winner));
        need(!WildDropEndObserver.sameTerminalActors(null,List.of(loser),winner,loser));

        System.out.println(n+" exact real-emitter path, nested re-emission and native terminal enum assertions passed");
    }
}
