package origins.partybond.root;
import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_8110;
import net.minecraft.class_8103;
public final class NativeSpikeVolleyDamageTypeTest{
    public static void main(String[] ignored){
        class_155.method_36208();class_2966.method_12851();
        var parsed=class_8110.field_42318.parse(JsonOps.INSTANCE,JsonParser.parseString(NativeSpikeVolleyDamageType.JSON)).getOrThrow();
        if(!NativeSpikeVolleyDamageType.reviewed(parsed)||NativeSpikeVolleyDamageType.current(null)!=null||NativeSpikeVolleyDamageType.exact(null)
            ||NativeSpikeVolleyDamageType.followup(null,null)!=null||!"minecraft:bypasses_cooldown".equals(class_8103.field_42969.comp_327().toString()))
            throw new AssertionError();
        System.out.println("PASS official DamageType codec fixture + exact bypasses_cooldown tag identity; absent native registry refused");
    }
}
