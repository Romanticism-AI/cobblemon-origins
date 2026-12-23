package origins.nativeproof;
import net.minecraft.class_1928;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
/** Explicit OFF climate review predicate. No writes, mount or runtime entry.
 * The initial review profile is CLEAR_ONLY; later curated precipitation
 * would need its own native weather and protection authority. */
final class NativeCuratedClimateRules {
    private NativeCuratedClimateRules(){}
    static boolean settings(int randomTickSpeed,boolean weatherCycle,boolean fireTick,boolean raining,boolean thundering,boolean stockCurated) {
        return randomTickSpeed==0&&!weatherCycle&&!fireTick&&!raining&&!thundering&&stockCurated;
    }
    static boolean currentSettings(MinecraftServer s,class_3218 w){
        try {
            // The original curated spawn check already requires the actual
            // native server thread and exact overworld; never read a foreign
            // world or client context, never automatically mutate game rules.
            if(!NativeCuratedStockRules.currentSettings(s,w))return false;
            var g=w.method_8450();
            return settings(g.method_8356(class_1928.field_19399),
                            g.method_8355(class_1928.field_19406),
                            g.method_8355(class_1928.field_19387),
                            w.method_8419(),w.method_8546(),true);
        }catch(RuntimeException|LinkageError refused){return false;}
    }
}
