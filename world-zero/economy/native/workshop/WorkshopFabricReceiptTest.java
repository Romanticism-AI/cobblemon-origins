package origins.workshop;
import java.nio.file.*;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;

final class WorkshopFabricReceiptTest {
 static void need(boolean b){if(!b)throw new AssertionError("Workshop same-file inventory/progress");}
 public static void main(String[] args)throws Exception{
 class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
 var type=AttachmentRegistry.<WorkshopFabricReceipt.Mark>create(class_2960.method_60654(WorkshopFabricReceipt.ID),b->b.persistent(WorkshopFabricReceipt.CODEC).copyOnDeath());
 need(WorkshopFabricReceipt.descriptor(type));
 var before=new WorkshopProgress(List.of(0,0,0),Collections.nCopies(9,0),List.of(0,0,0),List.of());
 var after=new WorkshopProgress(List.of(0,1,0),List.of(0,0,0,1,0,0,0,0,0),List.of(16,0,0),List.of(20));
 System.out.println("progress_zero="+before.digest());
 var items=new class_1799[41];Arrays.fill(items,class_1799.field_8037);
 var initial=WorkshopNativeProjection.read(items,reg);
 items[0]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("stormfern_wrap",1),reg);
 var cells=WorkshopNativeProjection.read(items,reg);UUID owner=new UUID(0,2);
 var plan=new WorkshopNativeProjection.Plan(new UUID(0,1),owner,new UUID(0,3),new UUID(0,4),0,0,"stormfern_wrap",1,"a".repeat(64),"b".repeat(64),before.digest(),after.digest(),initial,cells,List.of(),0);
 var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",owner);root.method_10569("SelectedItemSlot",0);
 var inv=new class_2499();var cell=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),items[0]).getOrThrow();cell.method_10567("Slot",(byte)0);inv.add(cell);root.method_10566("Inventory",inv);
 var mark=WorkshopFabricReceipt.mark(plan,after);need(mark!=null);need(WorkshopFabricReceipt.mark(plan,before)==null);
 var sealed=WorkshopFabricReceipt.fixtureRoot(root,mark,type,reg);
 var tmp=Files.createTempDirectory("origins-workshop-native-save-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();var file=dir.resolve(owner+".dat");
 try{
 try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
 need(WorkshopFabricReceipt.readback(dir,plan,after,type,reg)!=null);
 try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}
 need(WorkshopFabricReceipt.readback(dir,plan,after,type,reg)==null);
 var wrong=sealed.method_10553();wrong.method_10566("Inventory",new class_2499());
 try(var out=Files.newOutputStream(file)){class_2507.method_10634(wrong,out);}
 need(WorkshopFabricReceipt.readback(dir,plan,after,type,reg)==null);
 try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
 need(WorkshopFabricReceipt.readback(dir,plan,before,type,reg)==null);
 var alias=dir.resolve("hardlink.dat");Files.createLink(alias,file);need(WorkshopFabricReceipt.readback(dir,plan,after,type,reg)==null);Files.delete(alias);
 need(WorkshopFabricReceipt.explicitReview(false,null,null).beginNativeSave(null,null,plan,after)==null);
 }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 System.out.println("PASS: Fabric persistent same-file inventory/progress/nonce, missing/changed and hardlink refusal, no native live save");
 }
}
