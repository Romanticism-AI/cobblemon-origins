package origins.workshop.mixin;
import com.cobblemon.mod.common.block.ApricornBlock;
import kotlin.Unit;
import kotlin.jvm.functions.Function0;
import net.minecraft.class_1269;
import net.minecraft.class_1657;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3965;
import net.minecraft.class_5819;
import origins.workshop.NativeCaptureNurseryProtection;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Native released crop-specific ordinary harvesting and growth suppression.
 * Explicitly unregistered. This is only one part of protected world closure. */
@Mixin(value=ApricornBlock.class,remap=false)
public abstract class CaptureNurseryApricornMixin implements NativeCaptureNurseryProtection.ApricornMounted{
 @Inject(method="method_55766(Lnet/minecraft/class_2680;Lnet/minecraft/class_1937;Lnet/minecraft/class_2338;Lnet/minecraft/class_1657;Lnet/minecraft/class_3965;)Lnet/minecraft/class_1269;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyUse(class_2680 state,class_1937 w,class_2338 p,class_1657 actor,class_3965 hit,CallbackInfoReturnable<class_1269> ci){
  if(NativeCaptureNurseryProtection.denyOrdinary(w,p))ci.setReturnValue(class_1269.field_5814);
 }
 @Inject(method="method_9606(Lnet/minecraft/class_2680;Lnet/minecraft/class_1937;Lnet/minecraft/class_2338;Lnet/minecraft/class_1657;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyAttack(class_2680 state,class_1937 w,class_2338 p,class_1657 actor,CallbackInfo ci){
  if(NativeCaptureNurseryProtection.denyOrdinary(w,p))ci.cancel();
 }
 @Inject(method="attemptShear(Lnet/minecraft/class_1937;Lnet/minecraft/class_2680;Lnet/minecraft/class_2338;Lkotlin/jvm/functions/Function0;)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyShear(class_1937 w,class_2680 state,class_2338 p,Function0<Unit> success,CallbackInfoReturnable<Boolean> ci){
  if(NativeCaptureNurseryProtection.denyOrdinary(w,p))ci.setReturnValue(false);
 }
 @Inject(method="harvest(Lnet/minecraft/class_1937;Lnet/minecraft/class_2680;Lnet/minecraft/class_2338;)Lnet/minecraft/class_2680;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyGenericHarvest(class_1937 w,class_2680 state,class_2338 p,CallbackInfoReturnable<class_2680> ci){
  if(NativeCaptureNurseryProtection.denyOrdinary(w,p))ci.setReturnValue(state);
 }
 @Inject(method="method_9514(Lnet/minecraft/class_2680;Lnet/minecraft/class_3218;Lnet/minecraft/class_2338;Lnet/minecraft/class_5819;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyRandomGrowth(class_2680 state,class_3218 w,class_2338 p,class_5819 random,CallbackInfo ci){
  if(NativeCaptureNurseryProtection.denyOrdinary(w,p))ci.cancel();
 }
 @Inject(method="method_9652(Lnet/minecraft/class_3218;Lnet/minecraft/class_5819;Lnet/minecraft/class_2338;Lnet/minecraft/class_2680;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyBonemealGrowth(class_3218 w,class_5819 random,class_2338 p,class_2680 state,CallbackInfo ci){
  if(NativeCaptureNurseryProtection.denyOrdinary(w,p))ci.cancel();
 }
}
