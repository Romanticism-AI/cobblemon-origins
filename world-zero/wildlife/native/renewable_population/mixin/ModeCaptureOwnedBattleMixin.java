package origins.nativeproof.mixin;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.battles.BattleFormat;
import com.cobblemon.mod.common.battles.BattleSide;
import com.cobblemon.mod.common.battles.BattleStartResult;
import origins.nativeproof.ModeCaptureOwnedCustody;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(value=BattleRegistry.class,remap=false)
public abstract class ModeCaptureOwnedBattleMixin implements ModeCaptureOwnedCustody.BattleMounted{
 @Inject(method="startBattle(Lcom/cobblemon/mod/common/battles/BattleFormat;Lcom/cobblemon/mod/common/battles/BattleSide;Lcom/cobblemon/mod/common/battles/BattleSide;Z)Lcom/cobblemon/mod/common/battles/BattleStartResult;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private static void origins$holdOwnedBattle(BattleFormat format,BattleSide a,BattleSide b,boolean simulate,CallbackInfoReturnable<BattleStartResult> ci){var denied=ModeCaptureOwnedCustody.pendingBattle(a,b);if(denied!=null)ci.setReturnValue(denied);}
}
