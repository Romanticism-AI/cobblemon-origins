package origins.fishing;

import net.minecraft.class_1536;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Read-only 1.21.1 intermediary accessor candidate. No mixin JSON/registration exists. */
@Mixin(value=class_1536.class,remap=false)
interface FrostpineBiteAccessor {
    @Accessor(value="field_7173",remap=false)
    int origins$getHookCountdown();

    @Accessor(value="field_23232",remap=false)
    boolean origins$getTrackedBiteMirror();
}
