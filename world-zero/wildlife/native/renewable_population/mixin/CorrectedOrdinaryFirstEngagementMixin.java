package origins.nativeproof.mixin;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.common.battles.BattleStartResult;
import com.cobblemon.mod.common.battles.ErroredBattleStart;
import kotlin.Unit;
import kotlin.jvm.functions.Function1;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedOrdinaryFirstEngagementHost;
/** Optional corrected candidate gate. Never listed in any historical mixin config. */
@Mixin(value=ChallengeHandler.class,remap=false)
public abstract class CorrectedOrdinaryFirstEngagementMixin implements CorrectedOrdinaryFirstEngagementHost.GateMounted {
 @Inject(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$correctedFirst(BattleChallengePacket packet,MinecraftServer server,class_3222 actor,CallbackInfo ci){if(CorrectedOrdinaryFirstEngagementHost.withhold(packet,server,actor))ci.cancel();}
 @Redirect(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At(value="INVOKE",target="Lcom/cobblemon/mod/common/battles/BattleStartResult;ifErrored(Lkotlin/jvm/functions/Function1;)Lcom/cobblemon/mod/common/battles/BattleStartResult;",remap=false),require=1,expect=1,allow=1,remap=false)
 private BattleStartResult origins$correctedReject(BattleStartResult result,Function1<? super ErroredBattleStart,Unit> cb,BattleChallengePacket packet,MinecraftServer server,class_3222 actor){var unchanged=result.ifErrored(cb);if(unchanged==result&&result instanceof ErroredBattleStart denied)CorrectedOrdinaryFirstEngagementHost.rejected(packet,server,actor,denied);return unchanged;}
}
