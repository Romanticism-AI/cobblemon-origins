package origins.nativeproof.mixin;
import origins.nativeproof.GuardianSelectedNativeGuard;
import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=ChallengeHandler.class,remap=false)
public abstract class GuardianSelectedChallengeGuardMixin implements GuardianSelectedNativeGuard.BattleMounted{
 @Inject(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$selectedGuardianChallenge(BattleChallengePacket packet,MinecraftServer server,class_3222 actor,CallbackInfo ci){if(GuardianSelectedNativeGuard.blockBattle(packet,server,actor))ci.cancel();}
}
