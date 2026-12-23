package origins.workshop.mixin;
import origins.workshop.CorrectedCaptureNurseryProtection;
import origins.workshop.OriginsNurseryProtectionGameTest;
import net.minecraft.class_1937;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
/** Isolated GameTest-only substitute for the single protected-world Boolean.
 * No actual operator/native owner claim, permit, approval or writer is faked. */
@Mixin(value=CorrectedCaptureNurseryProtection.class,remap=false)
public abstract class OriginsNurseryProtectionFixtureMixin {
 @Inject(method="protectedWorld(Lnet/minecraft/class_1937;)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private static void origins$fixtureProtectedWorld(class_1937 w,CallbackInfoReturnable<Boolean> ci){if(OriginsNurseryProtectionGameTest.fixtureWorld()==w)ci.setReturnValue(true);}
}
