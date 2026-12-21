package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_1799;
import net.minecraft.class_7225;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
final class WorkshopNativeProjectionTest {
 static void require(boolean b){if(!b)throw new AssertionError();}
 static class_1799 stack(String snbt,class_7225.class_7874 reg)throws Exception{return class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(snbt)).getOrThrow();}
 public static void main(String[] args)throws Exception{
 class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
 for(var key:new TreeSet<>(WorkshopNativeProjection.OUTPUT.keySet()))for(int q=1;q<=3;q++){
 String s=WorkshopNativeProjection.outputText(key,q);var cell=WorkshopNativeProjection.cell(stack(s,reg),reg);
 System.out.println(key+","+q+","+cell.digest());require(cell.digest().equals(WorkshopNativeProjection.digest(s)));require(key.equals(cell.key()));require(q==cell.grade());
 }
 for(int q=1;q<=3;q++){String s=WorkshopNativeProjection.commercialIngot(q);var cell=WorkshopNativeProjection.cell(stack(s,reg),reg);require(cell.digest().equals(WorkshopNativeProjection.digest(s)));require("frostiron_ingot".equals(cell.key()));}
 var raw=stack("{components:{\"minecraft:custom_data\":{origins_forge_training:{ingot:1b,quality:3,realm:1}},\"minecraft:custom_model_data\":423214,\"minecraft:custom_name\":'\"Frostiron Ingot Q3\"'},count:1,id:\"minecraft:iron_ingot\"}",reg);require(WorkshopNativeProjection.cell(raw,reg).key()==null);

 // Real detached native 41-slot projection, exact grade ordering and untouched old array.
 var items=new class_1799[41];Arrays.fill(items,class_1799.field_8037);
 items[5]=stack(WorkshopNativeProjection.outputText("stormfern_wrap",2),reg);
 items[0]=stack("{components:{\"minecraft:custom_data\":{origins_realm_harvest:{gather:1b,quality:3,realm:2}},\"minecraft:custom_model_data\":423231},count:2,id:\"minecraft:string\"}",reg);
 items[2]=stack("{components:{\"minecraft:custom_data\":{origins_realm_harvest:{gather:1b,quality:1,realm:2}},\"minecraft:custom_model_data\":423231},count:9,id:\"minecraft:string\"}",reg);
 var before=WorkshopNativeProjection.read(items,reg);var debits=WorkshopNativeProjection.orderedDebits(WorkshopNativeProjection.RECIPES.get("reedlock_poultice"),before,2);
 require(debits.equals(List.of(new WorkshopNativeProjection.Debit(5,"stormfern_wrap",2,1),new WorkshopNativeProjection.Debit(0,"stormfern_fiber",3,1))));
 var afterItems=items.clone();afterItems[5]=class_1799.field_8037;afterItems[0]=items[0].method_46651(1);afterItems[1]=stack(WorkshopNativeProjection.outputText("reedlock_poultice",2),reg);
 var after=WorkshopNativeProjection.read(afterItems,reg);String hash="a".repeat(64);
 var plan=new WorkshopNativeProjection.Plan(new UUID(0,1),new UUID(0,2),new UUID(0,3),new UUID(0,4),0,0,"reedlock_poultice",2,hash,hash,hash,hash,before,after,debits,1);
 var projection=WorkshopNativeProjection.prepare(plan,items,reg);require(projection!=null&&WorkshopNativeProjection.read(projection,reg).equals(after));require(WorkshopNativeProjection.read(items,reg).equals(before));
 var changed=items.clone();changed[40]=items[2];require(WorkshopNativeProjection.prepare(plan,changed,reg)==null);
 var malformed=new WorkshopNativeProjection.Plan(plan.nonce(),plan.owner(),plan.world(),plan.session(),0,0,plan.recipe(),2,hash,hash,hash,hash,before,after,List.of(debits.get(1),debits.get(0)),1);
 require(WorkshopNativeProjection.prepare(malformed,items,reg)==null);
 var full=items.clone();for(int i=0;i<36;i++)if(full[i].method_7960())full[i]=items[2];require(WorkshopNativeProjection.prepare(plan,full,reg)==null);
 require(WorkshopNativeProjection.explicitReview(false,null).commit(null,null,null)==null);
 System.out.println("PASS: 15 exact native outputs, 3 commercial grades, training exclusion, 41-slot projection and refusal matrix, closed host");
 }
}
