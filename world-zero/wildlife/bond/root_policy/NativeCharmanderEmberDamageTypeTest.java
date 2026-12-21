package origins.partybond.root;
import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_8110;
final class NativeCharmanderEmberDamageTypeTest{
    public static void main(String[] args){class_155.method_36208();class_2966.method_12851();
        var parsed=class_8110.field_42318.parse(JsonOps.INSTANCE,JsonParser.parseString(NativeCharmanderEmberDamageType.JSON)).getOrThrow();
        if(!NativeCharmanderEmberDamageType.reviewed(parsed)||NativeCharmanderEmberDamageType.current(null)!=null||NativeCharmanderEmberDamageType.exact(null)||NativeCharmanderEmberDamageType.periodic(null,null)!=null)throw new AssertionError();
        System.out.println("PASS F065 exact native DamageType codec, no tags/bypass, absent live registry refused");}
}
