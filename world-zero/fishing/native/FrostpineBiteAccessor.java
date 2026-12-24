package origins.fishing.mixin;

import net.minecraft.class_1536;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Read-only 1.21.1 intermediary accessor candidate. Registered only by the explicit private candidate or isolated native fixture. */
@Mixin(value=class_1536.class,remap=false)
public interface FrostpineBiteAccessor {
    @Accessor(value="field_7173",remap=false)
    int origins$getHookCountdown();

    @Accessor(value="field_23232",remap=false)
    boolean origins$getTrackedBiteMirror();
}
