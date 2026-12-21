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
final class NativeGatherFabricReceiptTest{
 static void need(boolean b){if(!b)throw new AssertionError("native gather current same-file receipt");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var site=NativeGatherCallback.Site.KETTLE;
  var t=AttachmentRegistry.<FieldUseFabricReceipt.Mark>create(class_2960.method_60654(FieldUseFabricReceipt.ID),b->b.persistent(FieldUseFabricReceipt.CODEC).copyOnDeath());
  UUID owner=new UUID(0,1),world=new UUID(0,2),nonce=new UUID(0,3),serial=new UUID(0,4);
  var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);before[0]=WorkshopNativeProjectionTest.stack("{components:{\"minecraft:custom_data\":{stillwing:{tool:1b}},\"minecraft:custom_model_data\":423210},count:1,id:\"minecraft:wooden_axe\"}",reg);
  var after=before.clone();after[1]=WorkshopNativeProjectionTest.stack(NativeGatherProjection.commodityText(site,3),reg);String tool=WorkshopNativeProjection.cell(before[0],reg).digest();
  var p=new NativeGatherProjection.Plan(owner,nonce,WorkshopNativeProjection.PHYSICAL_STAGE,site,3,0,1,0,100,700,3,0,tool,WorkshopNativeProjection.read(before,reg),WorkshopNativeProjection.read(after,reg));
  var wear=new FieldUseFabricReceipt.Wear("owze_dur",owner.toString(),world.toString(),serial.toString(),tool,"e".repeat(64),0);
  var mark=new FieldUseFabricReceipt.Mark(p.stage(),owner.toString(),world.toString(),nonce.toString(),1,"a".repeat(64),"b".repeat(64),List.of(wear),0);var intent=new NativeGatherFabricReceipt.Intent(p,mark);
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",owner);root.method_10569("SelectedItemSlot",0);var inv=new class_2499();
  for(int i:List.of(0,1)){var cell=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),after[i]).getOrThrow();cell.method_10567("Slot",(byte)i);inv.add(cell);}root.method_10566("Inventory",inv);
  var sealed=FieldUseFabricReceipt.fixture(root,mark,t,reg);var tmp=Files.createTempDirectory("origins-current-gather");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();var file=dir.resolve(owner+".dat");
  try{
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}need(NativeGatherFabricReceipt.readback(dir,intent,t,reg)!=null);
   var wrong=new NativeGatherProjection.Plan(owner,nonce,NativeGatherCallback.PHYSICAL_HOSTS,site,3,0,1,0,100,700,3,0,tool,p.before(),p.after());need(NativeGatherFabricReceipt.readback(dir,new NativeGatherFabricReceipt.Intent(wrong,mark),t,reg)==null);
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}need(NativeGatherFabricReceipt.readback(dir,intent,t,reg)==null);
   var missing=sealed.method_10553();missing.method_10566("Inventory",new class_2499());try(var out=Files.newOutputStream(file)){class_2507.method_10634(missing,out);}need(NativeGatherFabricReceipt.readback(dir,intent,t,reg)==null);
   need(NativeGatherFabricReceipt.explicitReview(false,null,null).begin(null,null,intent)==null);
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
  System.out.println("PASS: native current gathering output + wear marker same-file, absent/foreign stage refusal, closed host");
 }
}
