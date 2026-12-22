package origins.nativeproof.mixin;
import com.cobblemon.mod.common.net.serverhandling.storage.pc.ReleasePartyPokemonHandler;
import com.cobblemon.mod.common.net.messages.server.storage.party.ReleasePartyPokemonPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.class_3222;
import origins.nativeproof.ModeCaptureOwnedCustody;
import origins.nativeproof.ModeCaptureSpawnHost;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=ReleasePartyPokemonHandler.class,remap=false)
public abstract class ModeCaptureOwnedPartyReleaseMixin implements ModeCaptureOwnedCustody.PartyMounted{
 @Inject(method="handle(Lcom/cobblemon/mod/common/net/messages/server/storage/party/ReleasePartyPokemonPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$holdOwnedPartyRelease(ReleasePartyPokemonPacket p,MinecraftServer s,class_3222 actor,CallbackInfo ci){if(p!=null&&actor!=null&&ModeCaptureSpawnHost.pendingOwned(s,actor.method_5667(),p.getPokemonID()))ci.cancel();}
}
