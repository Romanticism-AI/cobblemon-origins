package origins.nativeproof.mixin;
import com.cobblemon.mod.common.trade.ActiveTrade;
import com.cobblemon.mod.common.trade.TradeManager;
import com.cobblemon.mod.common.trade.TradeParticipant;
import com.cobblemon.mod.common.pokemon.Pokemon;
import origins.nativeproof.ModeCaptureOwnedCustody;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=TradeManager.class,remap=false)
public abstract class ModeCaptureOwnedTradeManagerMixin implements ModeCaptureOwnedCustody.TradeManagerMounted{
 @Inject(method="performTrade(Lcom/cobblemon/mod/common/trade/ActiveTrade;Lcom/cobblemon/mod/common/trade/TradeParticipant;Lcom/cobblemon/mod/common/pokemon/Pokemon;Lcom/cobblemon/mod/common/trade/TradeParticipant;Lcom/cobblemon/mod/common/pokemon/Pokemon;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$holdOwnedActualTrade(ActiveTrade trade,TradeParticipant who,Pokemon first,TradeParticipant other,Pokemon second,CallbackInfo ci){if(ModeCaptureOwnedCustody.trade(first)||ModeCaptureOwnedCustody.trade(second))ci.cancel();}
}
