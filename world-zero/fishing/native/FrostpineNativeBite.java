package origins.fishing;

import net.minecraft.class_1536;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Server-thread observation of the exact current vanilla bobber; never calls retrieve. */
public final class FrostpineNativeBite {
    private FrostpineNativeBite() {}

    public static FrostpineBiteState readCurrent(class_3222 owner, class_1536 hook) {
        int left=readyFromNative(owner,hook);
        return FrostpineBiteState.ofNativeValues(left,left>0);
    }

    // 0=coherent waiting, 1..40=coherent READY, -1=unverified.
    static int readyFromNative(class_3222 owner,class_1536 hook) {
        if (owner==null || hook==null) return -1;
        try {
            if (!(owner.method_37908() instanceof class_3218 level) || !level.method_8503().method_18854()
                    || owner.field_7513!=hook || hook.method_6947()!=owner || hook.method_37908()!=level
                    || hook.method_31481() || hook.method_26957()!=null || !hook.method_5799()
                    || !(hook instanceof FrostpineBiteAccessor read)) return -1;
            int left=read.origins$getHookCountdown();
            return FrostpineBiteState.ofNativeValues(left,read.origins$getTrackedBiteMirror())==FrostpineBiteState.UNKNOWN
                ? -1 : left;
        } catch (RuntimeException | LinkageError unavailable) {
            return -1;
        }
    }
}
