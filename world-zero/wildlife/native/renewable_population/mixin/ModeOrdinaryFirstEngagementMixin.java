package origins.nativeproof.mixin;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import com.cobblemon.mod.common.battles.BattleStartResult;
import com.cobblemon.mod.common.battles.ErroredBattleStart;
import kotlin.Unit;
import kotlin.jvm.functions.Function1;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.ModeOrdinaryFirstEngagementHost;
/** Candidate only; not listed in a mixin config. Ordinary stock handler unchanged. */
@Mixin(value=ChallengeHandler.class,remap=false)
public abstract class ModeOrdinaryFirstEngagementMixin implements ModeOrdinaryFirstEngagementHost.GateMounted {
 @Inject(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$withholdV2OrdinaryFirstPacket(BattleChallengePacket packet,MinecraftServer server,class_3222 actor,CallbackInfo ci){
   if(ModeOrdinaryFirstEngagementHost.withhold(packet,server,actor))ci.cancel();
 }
 @Redirect(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",
   at=@At(value="INVOKE",target="Lcom/cobblemon/mod/common/battles/BattleStartResult;ifErrored(Lkotlin/jvm/functions/Function1;)Lcom/cobblemon/mod/common/battles/BattleStartResult;",remap=false),require=1,expect=1,allow=1,remap=false)
 private BattleStartResult origins$observeV2OrdinaryRejection(BattleStartResult result,Function1<? super ErroredBattleStart,Unit> original,BattleChallengePacket packet,MinecraftServer server,class_3222 actor){
   var unchanged=result.ifErrored(original);
   if(result==unchanged&&result instanceof ErroredBattleStart rejected)try{ModeOrdinaryFirstEngagementHost.observedNativeRejected(packet,server,actor,rejected);}catch(RuntimeException|LinkageError denied){}
   return unchanged;
 }
}
