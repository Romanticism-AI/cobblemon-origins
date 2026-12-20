package origins.partybond.root.mixin;

import origins.partybond.root.HunterVanillaPrimaryBridge;

import net.minecraft.class_1282;
import net.minecraft.class_1297;
import net.minecraft.class_1657;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Optional isolated private staging candidate; never mounted or invoked by ORIGINS defaults. */
@Mixin(value=class_1657.class,remap=false)
abstract class HunterPrimaryDamageMixin {
    @Redirect(method="method_7324(Lnet/minecraft/class_1297;)V",
        at=@At(value="INVOKE",target="Lnet/minecraft/class_1297;method_5643(Lnet/minecraft/class_1282;F)Z",remap=false),
        remap=false,require=1,expect=1,allow=1)
    private boolean origins$witnessPrimaryHunt(class_1297 target,class_1282 source,float amount) {
        return HunterVanillaPrimaryBridge.originalDamage((class_1657)(Object)this,target,source,amount);
    }
}
