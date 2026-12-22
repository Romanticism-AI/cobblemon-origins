package origins.nativeproof.mixin;
import com.cobblemon.mod.common.trade.ActiveTrade;
import com.cobblemon.mod.common.trade.TradeParticipant;
import com.cobblemon.mod.common.pokemon.Pokemon;
import origins.nativeproof.ModeCaptureOwnedCustody;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=ActiveTrade.class,remap=false)
public abstract class ModeCaptureOwnedTradeMixin implements ModeCaptureOwnedCustody.TradeMounted{
 @Inject(method="updateOffer(Lcom/cobblemon/mod/common/trade/TradeParticipant;Lcom/cobblemon/mod/common/pokemon/Pokemon;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$holdOwnedOffer(TradeParticipant who,Pokemon p,CallbackInfo ci){if(ModeCaptureOwnedCustody.trade(p))ci.cancel();}
 @Inject(method="updateAcceptance(Lcom/cobblemon/mod/common/trade/TradeParticipant;Z)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$holdOwnedAcceptance(TradeParticipant who,boolean yes,CallbackInfo ci){if(yes&&ModeCaptureOwnedCustody.trade((ActiveTrade)(Object)this))ci.cancel();}
 @Inject(method="performTrade(Lcom/cobblemon/mod/common/trade/TradeParticipant;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$holdOwnedPerform(TradeParticipant who,CallbackInfo ci){if(ModeCaptureOwnedCustody.trade((ActiveTrade)(Object)this))ci.cancel();}
}
