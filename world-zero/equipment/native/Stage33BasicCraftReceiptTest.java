package origins.equipment;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class Stage33BasicCraftReceiptTest{
    static int n;static void need(boolean b){n++;if(!b)throw new AssertionError("basic craft native receipt "+n);}
    static UUID u(int n){return new UUID(0,n);}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
        var recipes=new Stage33BasicCraftProjection.Index(Files.readAllBytes(Path.of(args[0])),reg);
        var gear=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[1])));
        var virtual=AttachmentRegistry.<Map<String,class_1799>>create(class_2960.method_60654(Stage33GearSlotProjection.ATTACHMENT),b->b.persistent(Stage33GearSlotProjection.VIRTUAL_CODEC).copyOnDeath());
        var receipt=AttachmentRegistry.<Stage33BasicCraftReceipt.Mark>create(class_2960.method_60654(Stage33BasicCraftReceipt.ID),b->b.persistent(Stage33BasicCraftReceipt.CODEC).copyOnDeath());
        need(Stage33BasicCraftWriter.descriptor(receipt));
        String id="origins_equipment:articuno/frostpine_fur_hood";var r=recipes.recipe(id);var owner=u(1);var serial=u(6);
        var items=new class_1799[41];Arrays.fill(items,class_1799.field_8037);items[0]=recipes.common(r.common());items[0].method_7939(r.commonCount());
        items[1]=recipes.template(r.frame(),2);items[1].method_7939(r.frameCount());items[2]=recipes.template("frostpine_timber",1);items[2].method_7939(2);
        var before=new Stage33GearSlotProjection.Snapshot(owner,0,items,Map.of());
        var q=new Stage33BasicCraftProjection.Request(owner,serial,id,r.realm(),r.profession(),2,2);
        var expected=Stage33BasicCraftProjection.project(recipes,gear,q,before,key);
        need(expected!=null&&expected.grade()==2&&expected.outputSlot()==0);
        var after=new Stage33GearSlotProjection.Snapshot(owner,0,expected.inventory(),before.virtual());
        String a=Stage33GearOperationReceipt.digest(before,reg),b=Stage33GearOperationReceipt.digest(after,reg),fingerprint=Stage33GearOperationReceipt.itemDigest(expected.output(),reg);
        var scope=new Stage33GearOperationReceipt.Scope(owner,u(2),u(3),u(4),u(5),Stage33GearOperationReceipt.STAGE,Stage33GearOperationReceipt.GEOMETRY);
        var detail=new Stage33BasicCraftReceipt.Detail(id,r.realm(),r.profession(),2,2,2,0,serial,(1L<<33)+1,1,a,b,Stage33BasicCraftProjection.INDEX,fingerprint);
        var mark=new Stage33BasicCraftReceipt.Mark(scope,detail);
        need(Stage33BasicCraftReceipt.valid(mark)&&Stage33BasicCraftReceipt.previous(null,mark));
        need(!Stage33BasicCraftReceipt.previous(mark,mark));
        var projected=Stage33BasicCraftReceipt.project(mark,before,recipes,gear,reg,key);need(projected!=null&&Stage33GearSavedProjection.same(projected.expected(),after));
        var saved=Stage33GearSlotProjectionTest.saved(after,reg);
        var store=new IdentityHashMap<AttachmentType<?>,Object>();store.put(virtual,Map.of());store.put(receipt,mark);
        var encoded=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(encoded,reg,store);saved.method_10566("fabric:attachments",encoded.method_10580("fabric:attachments"));
        need(mark.equals(Stage33BasicCraftReceipt.read(saved,reg))&&Stage33BasicCraftReceipt.readback(mark,saved,projected,reg));
        var stale=Stage33GearSlotProjectionTest.saved(before,reg);stale.method_10566("fabric:attachments",encoded.method_10580("fabric:attachments"));need(!Stage33BasicCraftReceipt.readback(mark,stale,projected,reg));
        var wrong=saved.method_10553();wrong.method_10562("fabric:attachments").method_10562(Stage33BasicCraftReceipt.ID).method_10562("detail").method_10569("tick",1);
        need(Stage33BasicCraftReceipt.read(wrong,reg)==null);
        var changed=new Stage33BasicCraftReceipt.Mark(scope,new Stage33BasicCraftReceipt.Detail(id,r.realm(),r.profession(),2,2,2,0,serial,detail.tick(),1,a,b,detail.recipeIndex(),"f".repeat(64)));
        need(Stage33BasicCraftReceipt.project(changed,before,recipes,gear,reg,key)==null);
        var plan=Stage33BasicCraftReceipt.planSha(mark);need(Stage33GearOperationReceipt.hash(plan));
        System.out.println("Basic craft golden plan="+plan+" output="+fingerprint+" receipt="+java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(Stage33BasicCraftReceipt.canonical(mark,"e".repeat(64)))));
        System.out.println("Basic craft golden body="+new String(Stage33BasicCraftReceipt.canonical(mark,"e".repeat(64)),java.nio.charset.StandardCharsets.US_ASCII));
        System.out.println("Basic craft committed body="+new String(Stage33BasicCraftReceipt.committedCanonical(mark,"e".repeat(64),mark.detail().tick()+7),java.nio.charset.StandardCharsets.US_ASCII));
        var partialItems=items.clone();partialItems[0]=before.stack(0).method_7972();partialItems[0].method_7939(r.commonCount()+3);
        var partialBefore=new Stage33GearSlotProjection.Snapshot(owner,0,partialItems,Map.of());
        var partial=Stage33BasicCraftProjection.project(recipes,gear,q,partialBefore,key);need(partial!=null&&partial.outputSlot()!=0&&partial.inventory()[0].method_7947()==3);
        var partialAfter=new Stage33GearSlotProjection.Snapshot(owner,0,partial.inventory(),Map.of());
        var unchangedMaterial=partial.inventory().clone();unchangedMaterial[0]=partialBefore.stack(0);var staleCount=new Stage33GearSlotProjection.Snapshot(owner,0,unchangedMaterial,Map.of());
        need(class_1799.method_31577(partialBefore.stack(0),partialAfter.stack(0))&&Stage33BasicCraftWriter.changedStack(partialBefore.stack(0),partialAfter.stack(0)));
        need(!Stage33GearSavedProjection.same(partialAfter,staleCount)&&Stage33GearSavedProjection.same(partialAfter,partialAfter));
        need(Stage33BasicCraftWriter.candidate(false,null,null,null,null,null,null,null,null,null)==null);
        try{Stage33BasicCraftWriter.candidate(true,"a".repeat(64),null,null,virtual,receipt,recipes,gear,key,key);throw new AssertionError("unreviewed basic writer mounted");}catch(IllegalStateException expectedRefused){n++;}
        System.out.println("PASS "+n+" exact basic craft Fabric same-file native receipt, output identity and 64-bit tick; native writer OFF");
    }
}
