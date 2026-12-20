package origins.nativeproof.capturethrow;

import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.item.PokeBallItem;
import com.cobblemon.mod.common.api.reactive.Observable;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import java.util.List;
import net.minecraft.class_1799;
import net.minecraft.class_3225;
import net.minecraft.class_3244;

final class CaptureThrowWitnessTest {
    private static int n;
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(n+1));n++;}
    public static void main(String[] args){
        String use="(Lnet/minecraft/class_1937;Lnet/minecraft/class_1657;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1271;";
        String manager="(Lnet/minecraft/class_3222;Lnet/minecraft/class_1937;Lnet/minecraft/class_1799;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1269;";
        var a=new CaptureThrowWitness.Frame(PokeBallItem.class,"method_7836",use,48);
        var b=new CaptureThrowWitness.Frame(class_1799.class,"method_7913",use,7);
        var c=new CaptureThrowWitness.Frame(class_3225.class,"method_14256",manager,49);
        var d=new CaptureThrowWitness.Frame(class_3244.class,"method_12065","(Lnet/minecraft/class_2886;)V",141);
        need(CaptureThrowWitness.ordinaryPath(List.of(a,b,c,d)));
        need(!CaptureThrowWitness.ordinaryPath(List.of(a,b,c)));
        need(!CaptureThrowWitness.ordinaryPath(List.of(a,b,c,new CaptureThrowWitness.Frame(class_3244.class,"method_12065",d.descriptor(),140))));
        need(!CaptureThrowWitness.ordinaryPath(List.of(a,b,c,new CaptureThrowWitness.Frame(class_3244.class,"method_12046",d.descriptor(),141))));
        need(!CaptureThrowWitness.ordinaryPath(List.of(a,b,b,c,d)));
        need(!CaptureThrowWitness.ordinaryPath(List.of(a,new CaptureThrowWitness.Frame(Object.class,b.name(),b.descriptor(),7),c,d)));
        need(!CaptureThrowWitness.ordinaryPath(List.of(a,b,c,b,a,b,c,d)));
        need(!CaptureThrowWitness.ordinaryPath(List.of()));
        var e=new CaptureThrowWitness.Frame(Observable.class,"subscribe$lambda$0","(Ljava/util/function/Consumer;Ljava/lang/Object;)Lkotlin/Unit;",2);
        var f=new CaptureThrowWitness.Frame(ObservableSubscription.class,"handle","(Ljava/lang/Object;)V",5);
        var g=new CaptureThrowWitness.Frame(SimpleObservable.class,"emit","([Ljava/lang/Object;)V",112);
        var h=new CaptureThrowWitness.Frame(EmptyPokeBallEntity.class,"shakeBall$lambda$0",
            "(Lcom/cobblemon/mod/common/entity/pokemon/PokemonEntity;Lcom/cobblemon/mod/common/entity/pokeball/EmptyPokeBallEntity;Lnet/minecraft/class_3222;)Lkotlin/Unit;",263);
        need(CaptureThrowWitness.capturePath(List.of(e,f,g,h)));
        need(!CaptureThrowWitness.capturePath(List.of(e,f,g)));
        need(!CaptureThrowWitness.capturePath(List.of(e,f,g,new CaptureThrowWitness.Frame(Object.class,h.name(),h.descriptor(),263),e,f,g,h)));
        need(!CaptureThrowWitness.capturePath(List.of(e,f,g,new CaptureThrowWitness.Frame(EmptyPokeBallEntity.class,h.name(),h.descriptor(),262))));
        need(CaptureThrowWitness.oneDebit(1,0,1));
        need(CaptureThrowWitness.oneDebit(64,63,1));
        need(!CaptureThrowWitness.oneDebit(0,-1,1));
        need(!CaptureThrowWitness.oneDebit(1,1,1));
        need(!CaptureThrowWitness.oneDebit(64,62,2));
        need(!CaptureThrowWitness.oneDebit(64,62,1));
        need(!CaptureThrowWitness.oneDebit(Integer.MIN_VALUE,Integer.MAX_VALUE,1));
        need(CaptureThrowWitness.arm(false,null,null,null,null)==null);
        need(CaptureThrowWitness.arm(true,null,null,null,null)==null);
        need(!CaptureThrowWitness.consumeForNativeInspection(null,null,null));
        System.out.println(n+" native capture throw/debit publisher and OFF refusal assertions passed");
    }
}
