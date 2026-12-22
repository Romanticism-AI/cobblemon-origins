package origins.partybond.root;
import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_8110;
final class NativeGibleReflectionTypeTest{
    public static void main(String[] args){class_155.method_36208();class_2966.method_12851();
        var parsed=class_8110.field_42318.parse(JsonOps.INSTANCE,JsonParser.parseString(NativeGibleReflectionType.JSON)).getOrThrow();
        if(!NativeGibleReflectionType.reviewed(parsed)||NativeGibleReflectionType.current(null)!=null||NativeGibleReflectionType.exact(null)||NativeGibleReflectionType.reflection(null,null)!=null)throw new AssertionError();
        System.out.println("PASS F072 exact native DamageType codec, no tags/bypass, absent live registry refused");}
}
