package origins.nativeproof.mixin;
import com.cobblemon.mod.common.net.serverhandling.storage.party.ReleasePCPokemonHandler;
import com.cobblemon.mod.common.net.messages.server.storage.pc.ReleasePCPokemonPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.class_3222;
import origins.nativeproof.ModeCaptureOwnedCustody;
import origins.nativeproof.ModeCaptureSpawnHost;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=ReleasePCPokemonHandler.class,remap=false)
public abstract class ModeCaptureOwnedPCReleaseMixin implements ModeCaptureOwnedCustody.PCMounted{
 @Inject(method="handle(Lcom/cobblemon/mod/common/net/messages/server/storage/pc/ReleasePCPokemonPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$holdOwnedPCRelease(ReleasePCPokemonPacket p,MinecraftServer s,class_3222 actor,CallbackInfo ci){if(p!=null&&actor!=null&&ModeCaptureSpawnHost.pendingOwned(s,actor.method_5667(),p.getPokemonID()))ci.cancel();}
}
