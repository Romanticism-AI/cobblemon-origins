package origins.population.signed.mixin;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.battles.BattleStartResult;
import com.cobblemon.mod.common.battles.SuccessfulBattleStart;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import kotlin.Unit;
import origins.population.signed.IcewashNaturalChallenge;
import kotlin.jvm.functions.Function1;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Source-only exact seam; no mixin descriptor is mounted or distributed. */
@Mixin(value=ChallengeHandler.class,remap=false)
public abstract class IcewashChallengeSuccessMixin {
    @Redirect(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",
        at=@At(value="INVOKE",target="Lcom/cobblemon/mod/common/battles/BattleStartResult;ifSuccessful(Lkotlin/jvm/functions/Function1;)Lcom/cobblemon/mod/common/battles/BattleStartResult;",remap=false),
        require=1,expect=1,allow=1,remap=false)
    private BattleStartResult origins$observeExistingChallenge(BattleStartResult result,
            Function1<? super PokemonBattle,Unit> original,BattleChallengePacket packet,MinecraftServer server,class_3222 actor){
        var unchanged=result.ifSuccessful(original);
        if(result==unchanged&&result instanceof SuccessfulBattleStart accepted){
            try{IcewashNaturalChallenge.afterNativeSuccess(packet,server,actor,accepted);}
            catch(RuntimeException|LinkageError unavailable){/* Evidence failure does not change native result. */}
        }
        return unchanged;
    }
}
