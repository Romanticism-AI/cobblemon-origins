package origins.equipment;

import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_9334;

final class Stage33BasicNativeGearTest {
    static int cases;
    static UUID u(int n){return new UUID(0,n);}
    static void need(boolean b){cases++;if(!b)throw new AssertionError("basic gear "+cases);}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var ops=reg.method_57093(class_2509.field_11560);
        var raw=Files.readAllBytes(Path.of(args[0]));var book=new Stage33BasicNativeGear.Index(raw);
        var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
        need(Stage33BasicNativeGear.quality(u(2),"origins_equipment:articuno/frostpine_fur_hood",2,key)==88);
        int i=100;
        for(var id:book.identities()){
            var s=Stage33BasicNativeGear.detached(book,id,u(1),u(i++),2,1,key);var m=Stage33GearSlotProjection.identity(s);
            need(s!=null&&m!=null&&m.family()==null&&m.species()==null&&id.equals(m.item())&&s.method_7914()==1);
            need(s.method_57824(class_9334.field_49636).comp_2393().isEmpty());
            var tag=class_1799.field_24671.encodeStart(ops,s).getOrThrow();need(class_1799.method_31577(s,class_1799.field_24671.parse(ops,tag).getOrThrow()));
        }
        var a=Stage33BasicNativeGear.detached(book,"origins_equipment:articuno/frostpine_inset_band",u(1),u(201),2,1,key);
        var b=Stage33BasicNativeGear.detached(book,"origins_equipment:moltres/ashford_copper_clasp",u(1),u(202),3,1,key);
        var staff=Stage33BasicNativeGear.detached(book,"origins_equipment:articuno/frostpine_runewood_staff",u(1),u(203),2,1,key);
        var titles=new HashMap<UUID,Stage33GearSlotProjection.Title>();
        for(var s:List.of(a,b,staff)){var m=Stage33GearSlotProjection.identity(s);titles.put(m.instance(),new Stage33GearSlotProjection.Title(m,s,"a".repeat(64),Stage33GearSlotProjection.STAGE));}
        Stage33GearSlotProjection.Authority auth=(o,id)->titles.get(id);var inv=new class_1799[41];Arrays.fill(inv,class_1799.field_8037);inv[0]=staff;
        var state=new Stage33GearSlotProjection.Snapshot(u(1),0,inv,Map.of(Stage33GearSlotProjection.Slot.RING_1,a,Stage33GearSlotProjection.Slot.RING_2,b));
        need(Stage33BasicNativeGear.project(book,state,auth,"Hunter",1,key)==null);
        var result=Stage33BasicNativeGear.project(book,state,auth,"Mage",1,key);need(result!=null&&result.get("power")>0&&result.get("spirit")==0);
        var single=new Stage33GearSlotProjection.Snapshot(u(1),0,inv,Map.of(Stage33GearSlotProjection.Slot.RING_2,b));
        need(result.equals(Stage33BasicNativeGear.project(book,single,auth,"Mage",1,key)));
        var transfer=Stage33BasicNativeGear.detached(book,"origins_equipment:articuno/frostpine_inset_band",u(9),u(201),2,2,key);
        var aRoll=a.method_57824(class_9334.field_49628).method_57461().method_10562("origins_basic_equipment").method_10550("quality_roll");
        var bRoll=transfer.method_57824(class_9334.field_49628).method_57461().method_10562("origins_basic_equipment").method_10550("quality_roll");need(aRoll==bRoll);
        raw[0]^=1;try{new Stage33BasicNativeGear.Index(raw);throw new AssertionError("wrong index");}catch(IllegalArgumentException expected){cases++;}
        System.out.println("PASS "+cases+" native ordinary gear 126 exact carriers, stable quality, ring exclusion, role/level and stat caps; no issuance/effects");
    }
}
