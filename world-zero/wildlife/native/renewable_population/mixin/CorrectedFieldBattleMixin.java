package origins.nativeproof.mixin;

import com.cobblemon.mod.common.net.messages.server.BattleChallengePacket;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedFieldCombatHost;

/** Optional field candidate does not convert marker-bearing field targets into stock battles. */
@Mixin(value=ChallengeHandler.class,remap=false)
public abstract class CorrectedFieldBattleMixin implements CorrectedFieldCombatHost.BattleMounted {
 @Inject(method="handle(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$fieldBattle(BattleChallengePacket packet,MinecraftServer server,class_3222 actor,CallbackInfo ci){
  if(CorrectedFieldCombatHost.blockBattle(packet,server,actor))ci.cancel();
 }
}
