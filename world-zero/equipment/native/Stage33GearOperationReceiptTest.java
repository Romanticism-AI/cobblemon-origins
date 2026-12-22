package origins.equipment;

import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;

final class Stage33GearOperationReceiptTest {
    static int n;
    static void need(boolean b){n++;if(!b)throw new AssertionError("operation case "+n);}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var gear=AttachmentRegistry.<Map<String,class_1799>>create(class_2960.method_60654(Stage33GearSlotProjection.ATTACHMENT),b->b.persistent(Stage33GearSlotProjection.VIRTUAL_CODEC).copyOnDeath());
        var receipt=AttachmentRegistry.<Stage33GearOperationReceipt.Mark>create(class_2960.method_60654(Stage33GearOperationReceipt.ID),b->b.persistent(Stage33GearOperationReceipt.CODEC).copyOnDeath());
        need(Stage33GearNativeWriter.gearDescriptor(gear)&&Stage33GearNativeWriter.operationDescriptor(receipt));
        var owner=UUID.randomUUID();var specimen=UUID.randomUUID();var item=Stage33GearSlotProjectionTest.item("amethyst_shard",owner,specimen,"ring",7);
        var id=Stage33GearSlotProjection.identity(item);
        Stage33GearSlotProjection.Authority titles=(o,i)->owner.equals(o)&&specimen.equals(i)?new Stage33GearSlotProjection.Title(id,item,"1".repeat(64),Stage33GearSlotProjection.STAGE):null;
        var items=new class_1799[41];Arrays.fill(items,class_1799.field_8037);items[10]=item;
        var before=new Stage33GearSlotProjection.Snapshot(owner,0,items,Map.of());
        var next=Stage33GearSlotProjection.move(before,Stage33GearSlotProjection.Slot.RING_1,10,true,titles);
        var scope=new Stage33GearOperationReceipt.Scope(owner,UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),Stage33GearOperationReceipt.STAGE,Stage33GearOperationReceipt.GEOMETRY);
        String shaA=Stage33GearOperationReceipt.digest(before,reg),shaB=Stage33GearOperationReceipt.digest(next,reg);
        var move=new Stage33GearOperationReceipt.Move("RING_1",10,0,true,specimen,1,1,(1L<<33)+20,shaA,shaB);
        var mark=new Stage33GearOperationReceipt.Mark(scope,move);
        need(Stage33GearOperationReceipt.valid(mark)&&Stage33GearOperationReceipt.follows(null,mark));
        need(Stage33GearSavedProjection.same(next,Stage33GearOperationReceipt.project(mark,before,titles,reg)));
        need(Stage33GearOperationReceipt.project(mark,next,titles,reg)==null);
        need(Stage33GearOperationReceipt.project(mark,before,(o,i)->null,reg)==null);
        var root=Stage33GearSlotProjectionTest.saved(next,reg);
        var data=new IdentityHashMap<net.fabricmc.fabric.api.attachment.v1.AttachmentType<?>,Object>();
        data.put(gear,Map.of("RING_1",item));data.put(receipt,mark);
        var serialized=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(serialized,reg,data);
        root.method_10566("fabric:attachments",serialized.method_10580("fabric:attachments"));
        need(mark.equals(Stage33GearOperationReceipt.read(root,reg)));
        need(Stage33GearOperationReceipt.readback(mark,root,next,reg));
        need(!Stage33GearOperationReceipt.readback(mark,root,before,reg));
        var missing=root.method_10553();missing.method_10562("fabric:attachments").method_10551(Stage33GearOperationReceipt.ID);need(!Stage33GearOperationReceipt.readback(mark,missing,next,reg));
        var wrong=root.method_10553();wrong.method_10562("fabric:attachments").method_10562(Stage33GearOperationReceipt.ID).method_10562("move").method_10569("tick",20);
        need(Stage33GearOperationReceipt.read(wrong,reg)==null);
        var extra=root.method_10553();extra.method_10562("fabric:attachments").method_10562(Stage33GearOperationReceipt.ID).method_10569("extra",0);
        need(Stage33GearOperationReceipt.read(extra,reg)==null);
        var scope2=new Stage33GearOperationReceipt.Scope(owner,UUID.randomUUID(),scope.world(),scope.deployment(),UUID.randomUUID(),scope.stage(),scope.geometry());
        var again=new Stage33GearOperationReceipt.Mark(scope2,new Stage33GearOperationReceipt.Move("RING_1",10,0,false,specimen,1,2,move.tick()+1,shaB,shaA));
        need(Stage33GearOperationReceipt.follows(mark,again)&&!Stage33GearOperationReceipt.follows(mark,mark)&&!Stage33GearOperationReceipt.follows(null,again));
        need(Stage33GearSavedProjection.same(before,Stage33GearOperationReceipt.project(again,next,titles,reg)));
        need(Stage33GearNativeWriter.candidate(false,null,null,null).begin(null,null,null)==null);
        try{Stage33GearNativeWriter.candidate(true,null,gear,receipt);throw new AssertionError("unreviewed mount");}catch(IllegalStateException expected){n++;}
        System.out.println("PASS "+n+" exact Stage33 operation marker, Fabric attachment codec, same-file custody and long saved tick; writer OFF");
    }
}
