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
import net.minecraft.class_1293;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class FieldUseFabricReceiptTest{
 static void need(boolean b){if(!b)throw new AssertionError("field same-file receipt");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<FieldUseFabricReceipt.Mark>create(class_2960.method_60654(FieldUseFabricReceipt.ID),b->b.persistent(FieldUseFabricReceipt.CODEC).copyOnDeath());
  UUID owner=new UUID(0,1),nonce=new UUID(0,2),world=new UUID(0,3);
  var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);before[40]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("reedlock_poultice",3),reg);var after=before.clone();after[40]=class_1799.field_8037;
  var p=new FieldUseNativeProjection.Plan(owner,nonce,0,"reedlock_poultice",3,-1,-1,false,100,WorkshopNativeProjection.read(before,reg),WorkshopNativeProjection.read(after,reg),null);
  var mark=new FieldUseFabricReceipt.Mark(WorkshopNativeProjection.PHYSICAL_STAGE,owner.toString(),world.toString(),nonce.toString(),1,p.beforeSha(),p.afterSha(),List.of(),200);
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",owner);root.method_10569("SelectedItemSlot",0);root.method_10566("Inventory",new class_2499());
  var effects=new class_2499();effects.add(class_1293.field_48821.encodeStart(reg.method_57093(class_2509.field_11560),FieldUseNativeProjection.speed(p)).getOrThrow());root.method_10566("active_effects",effects);
  var sealed=FieldUseFabricReceipt.fixture(root,mark,type,reg);var temp=Files.createTempDirectory("origins-field-native-");var dir=Files.createDirectory(temp.resolve("playerdata")).toRealPath();var file=dir.resolve(owner+".dat");
  try{
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}need(FieldUseFabricReceipt.readback(dir,p,mark,type,reg)!=null);
   var missing=sealed.method_10553();missing.method_10566("active_effects",new class_2499());try(var out=Files.newOutputStream(file)){class_2507.method_10634(missing,out);}need(FieldUseFabricReceipt.readback(dir,p,mark,type,reg)==null);
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}need(FieldUseFabricReceipt.readback(dir,p,mark,type,reg)==null);
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}var altered=new FieldUseFabricReceipt.Mark(mark.stage(),mark.owner(),mark.world(),mark.nonce(),1,mark.before(),mark.after(),List.of(),201);need(FieldUseFabricReceipt.readback(dir,p,altered,type,reg)==null);
   var alias=dir.resolve("alias.dat");Files.createLink(alias,file);need(FieldUseFabricReceipt.readback(dir,p,mark,type,reg)==null);Files.delete(alias);
   need(FieldUseFabricReceipt.explicitReview(false,null,null).begin(null,null,p,mark)==null);
   var repairBefore=new class_1799[41];Arrays.fill(repairBefore,class_1799.field_8037);
   repairBefore[0]=WorkshopNativeProjectionTest.stack("{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:3,tier:1,tool:1b}},\"minecraft:custom_model_data\":423232},count:1,id:\"minecraft:wooden_pickaxe\"}",reg);
   repairBefore[40]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("cistern_fitting",3),reg).method_46651(2);var repairAfter=repairBefore.clone();repairAfter[40]=repairBefore[40].method_46651(1);
   String tool=WorkshopNativeProjection.cell(repairBefore[0],reg).digest();var repair=new FieldUseNativeProjection.Plan(owner,new UUID(0,4),0,"cistern_fitting",3,2,12,true,0,WorkshopNativeProjection.read(repairBefore,reg),WorkshopNativeProjection.read(repairAfter,reg),tool);
   var wear=new FieldUseFabricReceipt.Wear("owrh_uses3",owner.toString(),world.toString(),new UUID(0,5).toString(),tool,"e".repeat(64),12);
   var repairMark=new FieldUseFabricReceipt.Mark(mark.stage(),mark.owner(),mark.world(),repair.nonce().toString(),2,repair.beforeSha(),repair.afterSha(),List.of(wear),200);
   var repairRoot=new class_2487();repairRoot.method_10569("DataVersion",3955);repairRoot.method_25927("UUID",owner);repairRoot.method_10569("SelectedItemSlot",0);var inv=new class_2499();
   for(int i:new int[]{0,40}){var cell=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),repairAfter[i]).getOrThrow();cell.method_10567("Slot",(byte)(i==40?150:i));inv.add(cell);}repairRoot.method_10566("Inventory",inv);
   var exactRepair=FieldUseFabricReceipt.fixture(repairRoot,repairMark,type,reg);
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(exactRepair,out);}need(FieldUseFabricReceipt.readback(dir,repair,repairMark,type,reg)!=null);
   var badWear=new FieldUseFabricReceipt.Wear(wear.key(),wear.owner(),wear.world(),wear.serial(),wear.nativeUnit(),wear.issuer(),11);
   var wrongRepair=new FieldUseFabricReceipt.Mark(repairMark.stage(),repairMark.owner(),repairMark.world(),repairMark.nonce(),2,repairMark.before(),repairMark.after(),List.of(badWear),200);need(FieldUseFabricReceipt.readback(dir,repair,wrongRepair,type,reg)==null);

  }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(temp);}
  System.out.println("PASS: exact native same-file offhand/effect/wear/field marker, absent/mismatch/hardlink refusal, closed host");
 }
}
