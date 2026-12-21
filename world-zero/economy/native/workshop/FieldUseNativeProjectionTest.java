package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_1799;
import net.minecraft.class_1293;
import net.minecraft.class_2509;
final class FieldUseNativeProjectionTest{
 static void need(boolean b){if(!b)throw new AssertionError("native field projection");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  for(int q=1;q<=3;q++){
   var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);
   slots[40]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("reedlock_poultice",q),reg);
   var after=slots.clone();after[40]=class_1799.field_8037;
   var p=new FieldUseNativeProjection.Plan(new UUID(0,1),new UUID(0,2),0,"reedlock_poultice",q,-1,-1,false,20*(2+q),WorkshopNativeProjection.read(slots,reg),WorkshopNativeProjection.read(after,reg),null);
   need(FieldUseNativeProjection.project(p,slots,reg,false)!=null&&FieldUseNativeProjection.project(p,slots,reg,true)==null);
   var effect=FieldUseNativeProjection.speed(p);var nbt=class_1293.field_48821.encodeStart(reg.method_57093(class_2509.field_11560),effect).getOrThrow();String text=nbt.toString();System.out.println(text);need(text.contains("minecraft:speed")&&text.contains("show_icon:0b")&&text.contains("show_particles:0b")&&effect.method_5584()==20*(2+q)&&effect.method_5578()==0);
  }
  for(int q=1;q<=3;q++){
   String timber="{components:{\"minecraft:custom_data\":{stillwing:{quality:"+q+",timber:1b}},\"minecraft:custom_model_data\":423211,\"minecraft:custom_name\":'\"Frostpine Timber · Q"+q+"\"'},count:1,id:\"minecraft:stick\"}";
   String copper="{components:{\"minecraft:custom_data\":{origins_realm_harvest:{gather:1b,quality:"+q+",realm:3}},\"minecraft:custom_model_data\":423233,\"minecraft:custom_name\":'\"Blackglass Copper Q"+q+"\"'},count:1,id:\"minecraft:raw_copper\"}";
   var t=WorkshopNativeProjection.cell(WorkshopNativeProjectionTest.stack(timber,reg),reg);var c=WorkshopNativeProjection.cell(WorkshopNativeProjectionTest.stack(copper,reg),reg);
   need(t.digest().equals(WorkshopNativeProjection.digest(timber))&&c.digest().equals(WorkshopNativeProjection.digest(copper)));
   System.out.println("gather_frostpine_timber,"+q+","+t.digest());System.out.println("gather_blackglass_copper,"+q+","+c.digest());
  }
  var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);
  slots[0]=WorkshopNativeProjectionTest.stack("{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:3,tier:1,tool:1b}},\"minecraft:custom_model_data\":423232},count:1,id:\"minecraft:wooden_pickaxe\"}",reg);
  slots[40]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("cistern_fitting",3),reg).method_46651(2);var after=slots.clone();after[40]=slots[40].method_46651(1);
  var p=new FieldUseNativeProjection.Plan(new UUID(0,1),new UUID(0,2),0,"cistern_fitting",3,2,12,true,0,WorkshopNativeProjection.read(slots,reg),WorkshopNativeProjection.read(after,reg),WorkshopNativeProjection.cell(slots[0],reg).digest());
  need(FieldUseNativeProjection.project(p,slots,reg,false)!=null);need(FieldUseNativeProjection.explicitReview(false,null).commit(null,null,p)==false);
  var wrong=slots.clone();wrong[0]=slots[40];need(FieldUseNativeProjection.project(p,wrong,reg,false)==null);
  for(int q=1;q<=3;q++){
   var shears=new class_1799[41];Arrays.fill(shears,class_1799.field_8037);
   shears[0]=WorkshopNativeProjectionTest.stack("{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:2,tier:1,tool:1b}},\"minecraft:custom_model_data\":423230},count:1,id:\"minecraft:shears\"}",reg);
   shears[40]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("stormfern_wrap",q),reg);var next=shears.clone();next[40]=class_1799.field_8037;
   var st=new FieldUseNativeProjection.Plan(new UUID(0,1),new UUID(0,2),0,"stormfern_wrap",q,0,6+2*q,false,0,WorkshopNativeProjection.read(shears,reg),WorkshopNativeProjection.read(next,reg),WorkshopNativeProjection.cell(shears[0],reg).digest());
   need(FieldUseNativeProjection.project(st,shears,reg,false)!=null);need(FieldUseAdmission.stormfernServiceNear(672.5,79,290.5)&&!FieldUseAdmission.stormfernServiceNear(673.751,79,290.5));
  }
  System.out.println("PASS: exact native Speed I durations, active Speed refusal, exact repair tool and offhand decrement, closed host");
 }
}
