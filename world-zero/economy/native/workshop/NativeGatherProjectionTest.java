package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_1799;
final class NativeGatherProjectionTest{
 static void need(boolean b){if(!b)throw new AssertionError("native gather projection");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  for(var site:NativeGatherCallback.Site.values())for(int q=1;q<=3;q++){
   var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);
   String tool=site.realm==1?"{components:{\"minecraft:custom_data\":{stillwing:{tool:1b}},\"minecraft:custom_model_data\":423210},count:1,id:\"minecraft:wooden_axe\"}":"{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:3,tier:1,tool:1b}},\"minecraft:custom_model_data\":423232},count:1,id:\"minecraft:wooden_pickaxe\"}";
   before[0]=WorkshopNativeProjectionTest.stack(tool,reg);int out=1;var commodity=WorkshopNativeProjectionTest.stack(NativeGatherProjection.commodityText(site,q),reg);
   if(site.realm==3){before[4]=commodity.method_46651(63);out=4;}
   var after=before.clone();after[out]=site.realm==1?commodity:commodity.method_46651(64);
   var p=new NativeGatherProjection.Plan(new UUID(0,1),new UUID(0,2),NativeGatherCallback.PHYSICAL_HOSTS,site,q,0,out,0,100,100+(site.realm==1?600:700),3,0,WorkshopNativeProjection.cell(before[0],reg).digest(),WorkshopNativeProjection.read(before,reg),WorkshopNativeProjection.read(after,reg));
   need(NativeGatherProjection.project(p,before,reg)!=null);need(NativeGatherProjection.explicitReview(false,null).commit(null,null,p)==false);need(NativeGatherProjection.explicitPhysicalHostsReview(false,null).commit(null,null,p)==false);
  }
  System.out.println("PASS: all six native gather sites x3 grades, first empty/stack output, closed writer");
 }
}
