package origins.nativeproof;
import java.util.*;
import com.mojang.serialization.JsonOps;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
public final class CorrectedStarterServiceWriterTest{
 static int count;static void check(boolean x){if(!x)throw new AssertionError("starter case "+count);count++;}
 static UUID u(int n){return new UUID(0,n);}static String h(char c){return String.valueOf(c).repeat(64);}
 static class_1799 stack(String s,class_7225.class_7874 reg)throws Exception{return class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(s)).getOrThrow();}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var scope=new CorrectedOriginScope(u(1),u(2),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  var type=AttachmentRegistry.<CorrectedStarterServiceWriter.Mark>create(class_2960.method_60654(CorrectedStarterServiceWriter.ID),b->b.persistent(CorrectedStarterServiceWriter.CODEC).copyOnDeath());
  int good=0,bad=0;
  for(int realm=1;realm<=3;realm++){
   var base=List.of("wooden_axe","shears","wooden_pickaxe").get(realm-1);int model=List.of(423210,423230,423232).get(realm-1);String flag=realm==1?"stillwing:{tool:1b}":"origins_realm_harvest:{realm:"+realm+",tier:1,tool:1b}";
   String title=List.of("Stillwing Hand Axe","Stormkeeper Shears","Ashford Pick").get(realm-1);
   var tool=stack("{components:{\"minecraft:custom_data\":{origins_issued:{owner:[I;0,0,0,3],realm:"+realm+",schema:1,serial:[I;0,0,0,6]},"+flag+"},\"minecraft:custom_model_data\":"+model+",\"minecraft:custom_name\":'\""+title+"\"'"+(realm==1?",\"minecraft:unbreakable\":{}":"")+"},count:1,id:\"minecraft:"+base+"\"}",reg);
   check(CorrectedStarterServiceWriter.unitSha(CorrectedStarterServiceWriter.unit(tool,reg)).equals(List.of("9caf06d2f7f0e24e5d8ef4664b06566e2fd071f8f031a3f3365b2fa934445913","bc5c614bc337edfec3bb7d6b636d453c97e9d1de84ae4a6acf5dc1dc6e76a255","961cd57a07a6dd1098977df7c0734ce25abbebdd21e31a76beaac79792ca2a9e").get(realm-1)));
   for(int grade=realm==1?0:1;grade<=(realm==1?0:3);grade++){
    var part=stack(CorrectedStarterServiceWriter.partText(realm,grade),reg);var items=new class_1799[41];Arrays.fill(items,class_1799.field_8037);items[0]=tool;items[40]=realm==1?part:part.method_46651(2);var after=CorrectedStarterServiceWriter.debit(items);
    var ts=CorrectedStarterServiceWriter.unitSha(CorrectedStarterServiceWriter.unit(tool,reg));var ps=CorrectedStarterServiceWriter.unitSha(CorrectedStarterServiceWriter.unit(part,reg));
    check(CorrectedStarterServiceWriter.grade(items[40],reg,realm,ps)==grade);check(after[40].method_7947()==(realm==1?0:1)&&CorrectedOriginNativeObserver.sameInventory(Arrays.copyOf(items,41),items));
    for(int wear=0;wear<=12;wear++){
     var c=new CorrectedStarterServiceWriter.Custody(u(3),u(6),realm,ts,h('a'),wear,ps,h('b'));check(CorrectedStarterServiceWriter.tool(tool,reg,c));check(!CorrectedStarterServiceWriter.tool(tool,reg,new CorrectedStarterServiceWriter.Custody(u(9),u(6),realm,ts,h('a'),wear,ps,h('b'))));
     var m=new CorrectedStarterServiceWriter.Mark(scope,u(3),u(4),u(5),h('c'),realm,6,grade,0,u(6),ts,h('a'),wear,wear+CorrectedStarterServiceWriter.restore(realm,grade),ps,h('b'),CorrectedStarterServiceWriter.invSha(items,reg),CorrectedStarterServiceWriter.invSha(after,reg),1,List.of(0,0,0,0),100);
     if(m.wearAfter()>12){check(!m.valid());bad++;continue;}check(m.valid());good++;
     check(m.equals(CorrectedStarterServiceWriter.CODEC.parse(JsonOps.INSTANCE,CorrectedStarterServiceWriter.CODEC.encodeStart(JsonOps.INSTANCE,m).getOrThrow()).getOrThrow()));
     if(wear==0){var root=new class_2487();var map=new IdentityHashMap<net.fabricmc.fabric.api.attachment.v1.AttachmentType<?>,Object>();map.put(type,m);AttachmentSerializingImpl.serializeAttachmentData(root,reg,map);check(m.equals(CorrectedStarterServiceWriter.extract(root,type,reg)));root.method_10562("fabric:attachments").method_10582("origins:final_native_starter_service_v1","foreign");check(CorrectedStarterServiceWriter.extract(root,type,reg)==null);}
    }
   }
  }
  check(good==18&&bad==73);check(CorrectedStarterServiceWriter.registerWoodland(false,null,null)==null);System.out.println("PASS "+count+" corrected starter actual native item/serial/owner and grade/wear cases "+good+"/"+bad+", detached Fabric marker codec, no native writes");
 }
}
