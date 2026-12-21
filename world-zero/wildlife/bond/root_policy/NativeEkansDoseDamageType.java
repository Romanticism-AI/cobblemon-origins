package origins.partybond.root;

import java.util.List;
import net.minecraft.class_1282;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_5321;
import net.minecraft.class_6880;
import net.minecraft.class_7924;
import net.minecraft.class_8103;
import net.minecraft.class_8110;

/** Runtime registry readback for the isolated data-only F070 periodic type. No registration or tag mutation. */
final class NativeEkansDoseDamageType {
    static final String ID="origins_private:ekans_needle_dose";
    static final String FIXTURE="582c76373e77ad7e3cd9b00f4b4f194327e0e7334bb48ed06a016823c2bc6c0d";
    static final String JSON="{\"death_message_type\":\"default\",\"effects\":\"hurt\",\"exhaustion\":0.0,\"message_id\":\"player\",\"scaling\":\"never\"}";
    static boolean reviewed(class_8110 type){
        return type!=null&&"player".equals(type.comp_1242())&&"never".equals(type.comp_1243().method_15434())
            &&type.comp_1244()==0f&&"hurt".equals(type.comp_1245().method_15434())&&"default".equals(type.comp_1246().method_15434());
    }
    static class_6880<class_8110> current(class_3218 world){
        if(world==null)return null;
        try{
            var registry=world.method_30349().method_30530(class_7924.field_42534);
            var key=class_5321.method_29179(class_7924.field_42534,class_2960.method_60654(ID));
            var entry=registry.method_40264(key).orElse(null);
            return exact(entry)?entry:null;
        }catch(RuntimeException|LinkageError unavailable){return null;}
    }
    static boolean exact(class_6880<class_8110> entry){
        if(entry==null||!reviewed(entry.comp_349())||entry.method_40230().isEmpty()
            ||!ID.equals(entry.method_40230().orElseThrow().method_29177().toString()))return false;
        // EXACT absence of any damage type tag, not merely absence of known bypasses. Any altered/foreign tag refuses.
        return entry.method_40228().findAny().isEmpty();
    }
    static class_1282 periodic(class_6880<class_8110> entry,class_3222 actor){
        if(actor==null||!exact(entry))return null;
        var source=new class_1282(entry,actor);
        return source.method_48793()==entry&&source.method_5526()==actor&&source.method_5529()==actor
            &&!source.method_48789(class_8103.field_42969)?source:null;
    }
}
