package origins.workshop.mixin;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.class_1927;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import origins.workshop.NativeCaptureNurseryTerrainGuard;
import origins.workshop.NativeCaptureNurseryProtection;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
@Mixin(value=class_1927.class,remap=false)
public abstract class CaptureNurseryExplosionMixin implements NativeCaptureNurseryProtection.ExplosionMounted{
 @Shadow @Final private class_1937 field_9187;
 @Shadow @Final private ObjectArrayList<class_2338> field_9188;
 @Inject(method="method_8350(Z)V",at=@At("HEAD"),cancellable=false,require=1,expect=1,allow=1,remap=false)
 private void origins$restrictNurseryExplosion(boolean particles,CallbackInfo ci){NativeCaptureNurseryTerrainGuard.restrictExplosion(field_9187,field_9188);}
}
