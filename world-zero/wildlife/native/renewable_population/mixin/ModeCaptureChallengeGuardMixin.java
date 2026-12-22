package origins.nativeproof.mixin;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.ModeCaptureNativeObserver;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=ChallengeHandler.class,remap=false)
public abstract class ModeCaptureChallengeGuardMixin implements origins.nativeproof.ModeCaptureSpawnHost.ChallengeMounted {
 @Inject(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyManagedCaptureChallenge(BattleChallengePacket packet,MinecraftServer s,class_3222 actor,CallbackInfo ci){if(ModeCaptureNativeObserver.withholdChallenge(packet,s,actor))ci.cancel();}
}
