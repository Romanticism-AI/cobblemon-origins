package origins.iceglass;

import java.util.UUID;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_7225;

final class IceglassNativeReadTest {
    static void need(boolean a){if(!a)throw new AssertionError("Iceglass native inventory boundary");}
    static class_1799 stack(String t,class_7225.class_7874 registry)throws Exception{
        return class_1799.field_24671.parse(registry.method_57093(class_2509.field_11560),class_2522.method_10718(t)).getOrThrow();
    }
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        UUID owner=UUID.randomUUID(),serial=UUID.randomUUID();
        var pick=stack(IceglassNativeRead.pickText(owner,serial,15),reg);
        var ore=stack(IceglassNativeRead.materialText(2),reg).method_46651(8);
        var cells=IceglassNativeRead.read(i->i==0?pick:i==2?ore:class_1799.field_8037,0,reg);
        need(cells!=null&&cells.size()==41&&cells.get(0).pick().serial().equals(serial)&&cells.get(0).pick().uses()==15);
        need(cells.get(2).material()==2&&cells.get(2).count()==8&&cells.get(2).unitDigest().equals(IceglassNativeRead.digest(IceglassNativeRead.materialText(2))));
        need(IceglassNativeRead.read(i->i==0||i==40?pick:class_1799.field_8037,0,reg)==null);
        need(IceglassNativeRead.read(i->i==40?null:class_1799.field_8037,0,reg)==null);
        var forged=stack(IceglassNativeRead.pickText(owner,serial,15).replace("commercial:1b","commercial:1"),reg);
        need(IceglassNativeRead.read(i->i==0?forged:class_1799.field_8037,0,reg)==null);
        var wrongMat=stack(IceglassNativeRead.materialText(2).replace("423213","423214"),reg);
        need(IceglassNativeRead.read(i->i==3?wrongMat:class_1799.field_8037,0,reg)==null);
        var root=new class_2487();root.method_25927("UUID",owner);root.method_10569("SelectedItemSlot",0);
        var receipt=new class_2487();receipt.method_10569("schema",1);receipt.method_25927("owner",owner);
        receipt.method_25927("nonce",UUID.randomUUID());receipt.method_25927("world",UUID.randomUUID());receipt.method_25927("session",UUID.randomUUID());
        receipt.method_10544("revision",1);receipt.method_10582("before","0".repeat(64));receipt.method_10582("after","1".repeat(64));
        root.method_10566("origins_iceglass_receipt",receipt);
        var inventory=new class_2499();var p=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),pick).getOrThrow();
        p.method_10567("Slot",(byte)0);inventory.add(p);root.method_10566("Inventory",inventory);
        var saved=IceglassNativeRead.readSaved(root,reg);
        need(saved!=null&&saved.owner().equals(owner)&&saved.cells().get(0).pick().serial().equals(serial));
        var duplicate=(class_2487)p.method_10707();duplicate.method_10567("Slot",(byte)150);inventory.add(duplicate);
        need(IceglassNativeRead.readSaved(root,reg)==null);
        root.method_10566("Inventory",class_2522.method_10718("{Inventory:[1]}").method_10580("Inventory"));
        need(IceglassNativeRead.readSaved(root,reg)==null);
        need(IceglassNativeRead.explicitReview(false,null).capture(null,null)==null);
        System.out.println("Iceglass exact 41-slot native codec and same-file receipt decoding passed");
    }
}
