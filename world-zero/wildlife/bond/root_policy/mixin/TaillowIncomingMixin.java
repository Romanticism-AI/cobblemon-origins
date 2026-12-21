package origins.partybond.root.mixin;
import net.minecraft.class_1282;
import net.minecraft.class_1657;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.partybond.root.PrivateTaillowIncomingHook;
@Mixin(value=class_1657.class,remap=false)
abstract class TaillowIncomingMixin{
    @Inject(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At(value="HEAD",remap=false),remap=false,require=1,expect=1,allow=1)
    private void origins$observeHead(class_1282 src,float received,CallbackInfo ci){PrivateTaillowIncomingHook.head((class_1657)(Object)this,src,received);}
    @Inject(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At(value="RETURN",remap=false),remap=false,require=3,expect=3,allow=3)
    private void origins$observeReturn(class_1282 src,float received,CallbackInfo ci){PrivateTaillowIncomingHook.finish((class_1657)(Object)this,src);}
}
