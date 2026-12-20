package origins.partybond.root.mixin;

import net.minecraft.class_1282;
import net.minecraft.class_1657;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.Slice;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.partybond.root.PrivateAronDamageHook;

/** Private required exact pin. Not in any released mount; nothing happens with a closed supervisor. */
@Mixin(value=class_1657.class,remap=false)
abstract class AronPostArmorMixin{
    @Inject(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At(value="HEAD",remap=false),
        remap=false,require=1,expect=1,allow=1)
    private void origins$enter(class_1282 source,float amount,CallbackInfo ci){
        PrivateAronDamageHook.head((class_1657)(Object)this,source);
    }

    @ModifyVariable(method="method_6074(Lnet/minecraft/class_1282;F)V",
        at=@At(value="STORE",ordinal=0,remap=false),index=2,argsOnly=true,
        slice=@Slice(from=@At(value="INVOKE",target="Lnet/minecraft/class_1657;method_6036(Lnet/minecraft/class_1282;F)F",remap=false),
                     to=@At(value="INVOKE",target="Lnet/minecraft/class_1657;method_6067()F",ordinal=0,remap=false)),
        remap=false,require=1,expect=1,allow=1)
    private float origins$postArmor(float stock,class_1282 source,float received){
        return PrivateAronDamageHook.postArmor((class_1657)(Object)this,source,stock);
    }

    @Inject(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At(value="RETURN",remap=false),
        remap=false,require=3,expect=3,allow=3)
    private void origins$finish(class_1282 source,float amount,CallbackInfo ci){
        PrivateAronDamageHook.finish((class_1657)(Object)this,source);
    }
}
