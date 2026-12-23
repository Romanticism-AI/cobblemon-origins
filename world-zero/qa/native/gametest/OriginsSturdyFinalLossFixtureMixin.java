package origins.partybond.root.fixture;
import net.minecraft.class_1282;
import net.minecraft.class_1657;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.Slice;
import origins.partybond.root.OriginsSturdyFinalLossGameTest;
/** Standalone fixture identical original native injection coordinate; only tagged mock receives policy. */
@Mixin(value=class_1657.class,remap=false)
abstract class OriginsSturdyFinalLossFixtureMixin{
 @ModifyVariable(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At(value="INVOKE",target="Lnet/minecraft/class_1282;method_5528()F",remap=false),index=2,argsOnly=true,slice=@Slice(from=@At(value="INVOKE",target="Lnet/minecraft/class_1657;method_6073(F)V",remap=false),to=@At(value="INVOKE",target="Lnet/minecraft/class_1283;method_5547(Lnet/minecraft/class_1282;F)V",remap=false)),remap=false,require=1,expect=1,allow=1)
 private float origins$fixtureSturdyLoss(float stock,class_1282 source,float received){return OriginsSturdyFinalLossGameTest.fixture((class_1657)(Object)this,stock);}
}
