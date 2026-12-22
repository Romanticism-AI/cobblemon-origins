package origins.nativeproof.mixin;
import com.cobblemon.mod.common.net.serverhandling.storage.SendOutPokemonHandler;
import com.cobblemon.mod.common.api.storage.party.PlayerPartyStore;
import com.cobblemon.mod.common.pokemon.Pokemon;
import origins.nativeproof.ModeCaptureOwnedCustody;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
@Mixin(value=SendOutPokemonHandler.class,remap=false)
public abstract class ModeCaptureOwnedSendMixin implements ModeCaptureOwnedCustody.SendMounted{
 @Redirect(method="handle(Lcom/cobblemon/mod/common/net/messages/server/SendOutPokemonPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V",at=@At(value="INVOKE",target="Lcom/cobblemon/mod/common/api/storage/party/PlayerPartyStore;get(I)Lcom/cobblemon/mod/common/pokemon/Pokemon;"),require=1,expect=1,allow=1,remap=false)
 private Pokemon origins$holdOwnedSend(PlayerPartyStore store,int slot){return ModeCaptureOwnedCustody.sendOrRecall(store.get(slot));}
}
