package origins.equipment;

import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_7225;

/** Native same-file Inventory and attachment readback. No file writer or runtime registration. */
final class Stage33GearSavedProjection {
    static final int VERSION=3955;
    static Stage33GearSlotProjection.Snapshot read(class_2487 root,UUID owner,class_7225.class_7874 registry){
        if(root==null||registry==null||owner==null||!root.method_10573("DataVersion",3)||root.method_10550("DataVersion")!=VERSION||
            !root.method_25928("UUID")||!owner.equals(root.method_25926("UUID"))||!root.method_10573("SelectedItemSlot",3)||
            !root.method_10573("fabric:attachments",10))return null;
        int selected=root.method_10550("SelectedItemSlot");if(selected<0||selected>8)return null;
        var attachments=root.method_10562("fabric:attachments");
        if(!attachments.method_10573(Stage33GearSlotProjection.ATTACHMENT,10))return null;
        if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return null;
        try{
            var inventory=new class_1799[41];Arrays.fill(inventory,class_1799.field_8037);
            var seen=new boolean[41];var ops=registry.method_57093(class_2509.field_11560);
            for(var e:list){
                if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return null;
                int raw=Byte.toUnsignedInt(n.method_10571("Slot"));
                int i=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;
                if(i<0||seen[i])return null;
                seen[i]=true;inventory[i]=class_1799.field_24671.parse(ops,n).getOrThrow();
                if(inventory[i].method_7960())return null;
            }
            var gear=Stage33GearSlotProjection.VIRTUAL_CODEC.parse(ops,attachments.method_10580(Stage33GearSlotProjection.ATTACHMENT)).getOrThrow();
            var virtual=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);
            for(var e:gear.entrySet())virtual.put(Stage33GearSlotProjection.Slot.valueOf(e.getKey()),e.getValue());
            return new Stage33GearSlotProjection.Snapshot(owner,selected,inventory,virtual);
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    static boolean same(Stage33GearSlotProjection.Snapshot a,Stage33GearSlotProjection.Snapshot b){
        if(a==null||b==null||!a.owner().equals(b.owner())||a.selected()!=b.selected())return false;
        for(int i=0;i<41;i++)if(!class_1799.method_31577(a.stack(i),b.stack(i)))return false;
        for(var s:Stage33GearSlotProjection.Slot.values())if(s.virtual()&&!class_1799.method_31577(a.slot(s),b.slot(s)))return false;
        return true;
    }
    static boolean readback(class_2487 saved,Stage33GearSlotProjection.Snapshot before,Stage33GearSlotProjection.Slot slot,
            int bagIndex,boolean equip,Stage33GearSlotProjection.Authority titles,class_7225.class_7874 registry){
        if(before==null)return false;
        var expected=Stage33GearSlotProjection.move(before,slot,bagIndex,equip,titles);
        var found=read(saved,before.owner(),registry);
        return expected!=null&&found!=null&&Stage33GearSlotProjection.view(found,titles)!=null&&same(expected,found);
    }
    private Stage33GearSavedProjection(){}
}
