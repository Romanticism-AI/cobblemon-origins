package origins.equipment;
import java.nio.file.*;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_9334;
final class Stage33SignatureNativeFactoryTest{
    static void check(boolean v){if(!v)throw new AssertionError("native signature factory");}
    public static void main(String[] args)throws Exception{
        if(args.length!=1)throw new IllegalArgumentException("exact native carrier index required");
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var ops=reg.method_57093(class_2509.field_11560);
        var raw=Files.readAllBytes(Path.of(args[0]));var index=new Stage33SignatureNativeFactory.Index(raw);var owner=UUID.randomUUID();int built=0,held=0;
        for(var id:index.identities()){
            var serial=UUID.randomUUID();var item=Stage33SignatureNativeFactory.detached(index,id,owner,serial,2,1);
            if(!index.eligible(id)){check(item==null);held++;continue;}
            check(item!=null&&item.method_7947()==1&&item.method_7914()==1);
            var m=Stage33GearSlotProjection.identity(item);check(m!=null&&m.item().equals(id)&&m.owner().equals(owner)&&m.instance().equals(serial)&&m.grade()==2);
            var attrs=item.method_57824(class_9334.field_49636);check(attrs!=null&&attrs.comp_2393().isEmpty());
            if(item.method_7936()>0)check(item.method_57824(class_9334.field_49630)!=null);
            var saved=class_1799.field_24671.encodeStart(ops,item).getOrThrow();check(class_1799.method_31577(item,class_1799.field_24671.parse(ops,saved).getOrThrow()));
            built++;
        }
        check(built==79&&held==27&&!Stage33SignatureNativeFactory.mounted());
        check(Stage33SignatureNativeFactory.detached(index,"origins_signature:f007/rift_scepter",owner,owner,2,1)==null);
        raw[0]^=1;try{new Stage33SignatureNativeFactory.Index(raw);throw new AssertionError("wrong descriptor admitted");}catch(IllegalArgumentException expected){}
        System.out.println("PASS 79 exact detached native signature carriers, 27 held definitions, native ItemStack codec and zero stock attribute modifiers; no issue");
    }
}
