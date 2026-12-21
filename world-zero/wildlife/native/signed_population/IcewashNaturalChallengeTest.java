package origins.population.signed;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.BattleStartResult;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.fabric.net.FabricPacketInfo;
import java.lang.reflect.InvocationTargetException;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import kotlin.Unit;
import origins.population.signed.mixin.IcewashChallengeSuccessMixin;
import kotlin.jvm.functions.Function1;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.population.signed.IcewashChallengeIngress.*;

final class IcewashNaturalChallengeTest {
    private static int n;
    private static void need(boolean x){if(!x)throw new AssertionError("case "+(n+1));n++;}
    public static void main(String[] args)throws Exception{
        var typed=new Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
        var bridge=new Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
        var fabric=new Frame(FabricPacketInfo.class,"registerServerHandler$lambda$0","(Lcom/cobblemon/mod/fabric/net/FabricPacketInfo;Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/fabricmc/fabric/api/networking/v1/ServerPlayNetworking$Context;)V");
        var fake=new Frame(IcewashNaturalChallengeTest.class,fabric.method(),fabric.descriptor());
        need(path(List.of(typed,bridge,fabric))); // parser decision, not native game proof
        need(!path(List.of()));need(!path(List.of(typed,bridge)));
        need(!path(List.of(typed,bridge,fake)));
        need(!path(List.of(typed,bridge,new Frame(FabricPacketInfo.class,"handle",fabric.descriptor()))));
        need(!path(List.of(typed,bridge,new Frame(FabricPacketInfo.class,fabric.method(),"()V"))));
        need(!path(List.of(typed,fabric,bridge)));
        need(!path(List.of(typed,fake,bridge,fabric)));
        need(!path(List.of(typed,bridge,typed,bridge,fabric)));
        need(!nativeStack());
        need(IcewashNaturalChallenge.arm(false,null,null,null,null,null)==null);
        need(IcewashNaturalChallenge.arm(true,null,null,null,null,null)==null);
        need(IcewashNaturalChallenge.armReviewedCurrentMap(false,null,null,null,null,null)==null);
        need(IcewashNaturalChallenge.armReviewedCurrentMap(true,null,null,null,null,null)==null);
        var host=(IcewashNaturalChallenge.PrivateHost)(a,b,c,d,e)->null;
        need(!host.approvedCurrentMap(null,null,null,null,null,null,null,0));
        need(!host.approvedComposedMap(null,null,null,null,null,null,null,0));
        need(java.lang.reflect.Modifier.isPrivate(IcewashNaturalChallenge.Started.class.getDeclaredConstructors()[0].getModifiers()));

        need(IcewashNaturalChallenge.armReviewedCommercialMap(false,null,null,null,null,null)==null);
        need(IcewashNaturalChallenge.armReviewedCommercialMap(true,null,null,null,null,null)==null);
        need(!host.approvedCommercialMap(null,null,null,null,null,null,null,0));
        var instance=new IcewashChallengeSuccessMixin(){};
        var seam=IcewashChallengeSuccessMixin.class.getDeclaredMethod("origins$observeExistingChallenge",
            BattleStartResult.class,Function1.class,BattleChallengePacket.class,MinecraftServer.class,class_3222.class);
        seam.setAccessible(true);
        var calls=new AtomicInteger();
        var seen=new AtomicReference<Function1<? super PokemonBattle,Unit>>();
        Function1<PokemonBattle,Unit> callback=ignored->Unit.INSTANCE;
        var nativeResult=new BattleStartResult(){
            @Override public BattleStartResult ifSuccessful(Function1<? super PokemonBattle,Unit> supplied){
                seen.set(supplied);calls.incrementAndGet();return this;
            }
        };
        need(seam.invoke(instance,nativeResult,callback,null,null,null)==nativeResult);
        need(calls.get()==1&&seen.get()==callback);
        var rejected=new IllegalStateException("native sentinel");
        var failing=new BattleStartResult(){
            @Override public BattleStartResult ifSuccessful(Function1<? super PokemonBattle,Unit> supplied){
                calls.incrementAndGet();throw rejected;
            }
        };
        try{seam.invoke(instance,failing,callback,null,null,null);throw new AssertionError();}
        catch(InvocationTargetException expected){need(expected.getCause()==rejected);}
        need(calls.get()==2);
        System.out.println(n+" native challenge route/refusal/no-altered-callback assertions passed");
    }
}
