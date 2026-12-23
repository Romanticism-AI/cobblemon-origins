package origins.partybond.root.mixin;
import net.minecraft.class_1282;
import net.minecraft.class_1657;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.Slice;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.partybond.root.CorrectedSturdyDamageHook;
/** Original final HP loss after actual native absorption was consumed, before damage tracker/HP subtraction.
 * Do not hook the earlier armor store: it would change the absorption debit. */
@Mixin(value=class_1657.class,remap=false)
abstract class CorrectedSturdyFinalLossMixin implements CorrectedSturdyDamageHook.Mounted{
 @Inject(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
 private void origins$sturdyHead(class_1282 source,float damage,CallbackInfo ci){CorrectedSturdyDamageHook.head((class_1657)(Object)this,source);}
 @ModifyVariable(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At(value="INVOKE",target="Lnet/minecraft/class_1282;method_5528()F",remap=false),index=2,argsOnly=true,slice=@Slice(from=@At(value="INVOKE",target="Lnet/minecraft/class_1657;method_6073(F)V",remap=false),to=@At(value="INVOKE",target="Lnet/minecraft/class_1283;method_5547(Lnet/minecraft/class_1282;F)V",remap=false)),remap=false,require=1,expect=1,allow=1)
 private float origins$sturdyFinalLoss(float stock,class_1282 source,float received){return CorrectedSturdyDamageHook.loss((class_1657)(Object)this,source,stock);}
 @Inject(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At("RETURN"),require=3,expect=3,allow=3,remap=false)
 private void origins$sturdyFinish(class_1282 source,float damage,CallbackInfo ci){CorrectedSturdyDamageHook.finish((class_1657)(Object)this,source);}
}
