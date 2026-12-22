package origins.nativeproof.mixin;
import com.cobblemon.mod.common.item.PokeBallItem;
import net.minecraft.class_1268;
import net.minecraft.class_1271;
import net.minecraft.class_1657;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import origins.nativeproof.ModeCaptureNativeObserver;
import origins.nativeproof.ModeCaptureSpawnHost;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
/** Optional only: reject incorrect selected/offhand BEFORE native launch/debit. */
@Mixin(value=PokeBallItem.class,remap=false)
public abstract class ModeCaptureUseFenceMixin implements ModeCaptureSpawnHost.UseMounted {
    @Inject(method="method_7836(Lnet/minecraft/class_1937;Lnet/minecraft/class_1657;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1271;",
        at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
    private void origins$denyWrongPaidHand(class_1937 w,class_1657 actor,class_1268 hand,CallbackInfoReturnable<class_1271<class_1799>> result){
        if(ModeCaptureNativeObserver.withholdUse(w,actor,hand))result.setReturnValue(class_1271.method_22431(actor.method_5998(hand)));
    }
}
