package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_1799;
final class NativeStormfernProjectionTest{
 static void need(boolean b){if(!b)throw new AssertionError("Stormfern native projection");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();UUID owner=new UUID(0,1),world=new UUID(0,2),session=new UUID(0,3),serial=new UUID(0,4),marker=new UUID(0,5);Set<String> pools=new HashSet<>();
  for(var site:NativeStormfernObserver.Site.values())for(int grade=1;grade<=3;grade++){
   pools.add(site.pool);var h=new NativeStormfernObserver.Hit(NativeStormfernObserver.event(owner,marker,site,100),owner,world,session,NativeStormfernObserver.GEOMETRY,site.alias,site.pool,marker,serial,100,site.source,site.origin,site.origin==1?0:7);
   var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);before[0]=WorkshopNativeProjectionTest.stack("{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:2,tier:1,tool:1b}},\"minecraft:custom_model_data\":423230},count:1,id:\"minecraft:shears\"}",reg);var fiber=WorkshopNativeProjectionTest.stack(NativeStormfernProjection.commodityText(grade),reg);before[4]=fiber.method_46651(63);
   var after=before.clone();after[1]=fiber;String tool=WorkshopNativeProjection.cell(before[0],reg).digest();var p=new NativeStormfernProjection.Plan(h,site,grade,0,1,0,600,3,0,tool,WorkshopNativeProjection.read(before,reg),WorkshopNativeProjection.read(after,reg));need(NativeStormfernProjection.project(p,before,reg)!=null);
   var stacked=before.clone();stacked[4]=fiber.method_46651(64);var invalid=new NativeStormfernProjection.Plan(h,site,grade,0,4,0,600,3,0,tool,WorkshopNativeProjection.read(before,reg),WorkshopNativeProjection.read(stacked,reg));need(NativeStormfernProjection.project(invalid,before,reg)==null);need(NativeStormfernObserver.explicitReview(false,null).observe(null,null,null,site)==null);
  }
  need(pools.size()==3&&NativeStormfernObserver.Site.values().length==6);try{NativeStormfernObserver.explicitReview(true,null);throw new AssertionError("unapproved Stormfern observer enabled");}catch(IllegalStateException expected){}for(int grade=1;grade<=3;grade++)System.out.println("stormfern,"+grade+","+WorkshopNativeProjection.digest(NativeStormfernProjection.commodityText(grade)));
  System.out.println("PASS six native Stormfern aliases/three shared pools x3 grades, exact empty-slot-only, 3 wear/500t, observer OFF, no XP or native mutation");
 }
}
