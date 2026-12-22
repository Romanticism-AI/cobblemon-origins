package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import java.util.*;
import java.nio.charset.StandardCharsets;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Actual repeatable basic kit and paid offhand repair marker,
 * no character XP/route, no profession XP grant, exact physical tool custody. */
public final class CorrectedRecurringToolReceipt{
 static final String CRAFT_ID="origins:corrected_routine_tool_kit_v1",REPAIR_ID="origins:corrected_routine_tool_repair_v1",CRAFT="origins/corrected-routine-tool-kit/1/native",REPAIR="origins/corrected-routine-tool-repair/1/native",SOURCE="da1494c6964af8413821b8134da3611679ff67d5596c3311f8c29a3ada512b77";
 record Mark(String canonical){JsonObject body(){return JsonParser.parseString(canonical).getAsJsonObject();}String digest(){return FinalPhysicalStageScope.digest(canonical.getBytes(StandardCharsets.US_ASCII));}}
 static String s(JsonObject m,String k){var x=m.get(k);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isString())throw new IllegalArgumentException("exact native string");return x.getAsString();}
 static long integer(JsonElement x){if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("exact native unsigned integer");return Long.parseLong(x.getAsString());}
 static int n(JsonObject m,String k){return Math.toIntExact(integer(m.get(k)));}static long l(JsonObject m,String k){return integer(m.get(k));}
 static boolean hash(String s){return NativeCaptureStockReceipt.hash(s);}
 static String part(int realm,int grade){return FinalStarterServiceReceipt.partText(List.of("Articuno","Zapdos","Moltres").get(realm-1),grade);}
 static boolean valid(Mark mark){
  if(mark==null||mark.canonical==null||mark.canonical.length()>8192)return false;
  try{
   var m=mark.body();if(!mark.canonical.equals(new String(FinalGatherXpWire.canonical(m),StandardCharsets.US_ASCII))||!m.keySet().equals(Set.of("schema","source","plan","realm","serial","toolSha","issueSha","harvestRevision","priorHarvest","wearBefore","wearAfter","xp","earnedStock","kind","grade","residual","partSha","partIssue","sourceProof","selected","slot","debits","inventoryBefore","inventoryAfter","tick"))||!SOURCE.equals(s(m,"source")))return false;
   var p=m.getAsJsonObject("plan");if(!p.keySet().equals(Set.of("schema","stage","geometry","packset","owner","world","deployment","session","nonce","lane","revision","observed","expires","intent"))||!"origins/corrected-owner-fence/1".equals(s(p,"schema"))||!CorrectedCaptureStockReceipt.STAGE.equals(s(p,"stage"))||!CorrectedCaptureStockReceipt.GEOMETRY.equals(s(p,"geometry"))||!CorrectedCaptureStockReceipt.PACKSET.equals(s(p,"packset"))||l(p,"revision")<1||l(p,"observed")<0||l(p,"expires")<l(p,"observed")||l(p,"expires")-l(p,"observed")>80||l(m,"tick")<l(p,"observed")||l(m,"tick")>l(p,"expires")||l(m,"tick")-l(p,"observed")>40||!hash(s(p,"intent")))return false;
   var ids=List.of(s(p,"owner"),s(p,"world"),s(p,"deployment"),s(p,"session"),s(p,"nonce"),s(m,"serial"));if(!ids.stream().allMatch(NativeCaptureStockReceipt::uuid)||new HashSet<>(ids).size()!=6||!NativeCaptureStockReceipt.uuid(s(m,"priorHarvest"))||l(m,"harvestRevision")<4||!List.of(s(m,"toolSha"),s(m,"issueSha"),s(m,"partSha"),s(m,"partIssue"),s(m,"sourceProof"),s(m,"inventoryBefore"),s(m,"inventoryAfter")).stream().allMatch(CorrectedRecurringToolReceipt::hash)||s(m,"inventoryBefore").equals(s(m,"inventoryAfter")))return false;
   int realm=n(m,"realm"),grade=n(m,"grade"),before=n(m,"wearBefore"),after=n(m,"wearAfter"),sel=n(m,"selected"),slot=n(m,"slot");if(realm<1||realm>3||before<0||before>3||after<before||after>12||sel<0||sel>8||n(m,"xp")<0||n(m,"xp")>720||!s(m,"toolSha").equals(WorkshopNativeProjection.digest(CorrectedStarterToolReceipt.tool(realm,s(p,"owner"),s(m,"serial")))))return false;
   var stock=m.getAsJsonArray("earnedStock");if(stock.size()!=3||stock.asList().stream().anyMatch(x->integer(x)>Integer.MAX_VALUE)||stock.asList().stream().mapToLong(CorrectedRecurringToolReceipt::integer).sum()!=l(m,"harvestRevision"))return false;
   if(realm==1?grade!=0:grade<1||grade>3)return false;String item=part(realm,grade);if(item==null||!s(m,"partSha").equals(WorkshopNativeProjection.digest(item)))return false;if(!m.get("residual").isJsonPrimitive()||!m.get("residual").getAsJsonPrimitive().isBoolean())return false;boolean residual=m.get("residual").getAsBoolean();
   if("craft".equals(s(m,"kind")))return CRAFT.equals(s(m,"schema"))&&"TOOL_REPAIR_CRAFT".equals(s(p,"lane"))&&realm==1&&!residual&&before==after&&slot>=0&&slot<36&&sel!=slot&&s(m,"partIssue").equals(s(m,"sourceProof"));
   if(!"repair".equals(s(m,"kind"))||!REPAIR.equals(s(m,"schema"))||!"TOOL_REPAIR_USE".equals(s(p,"lane"))||slot!=40)return false;
   int gain=realm==1?9:realm==2?6+2*grade:residual?12-before:grade==1?10:12;
   return (!residual||realm==3&&grade>=2&&before>=1&&before<=2)&&after==before+gain&&m.getAsJsonArray("debits").size()==1&&m.getAsJsonArray("debits").get(0).equals(JsonParser.parseString("[40,"+grade+",1]"));
  }catch(RuntimeException denied){return false;}
 }
 static final Codec<Mark> CODEC=Codec.STRING.comapFlatMap(raw->{var m=new Mark(raw);return valid(m)?DataResult.success(m):DataResult.error(()->"invalid corrected routine tool marker");},Mark::canonical);
 static boolean descriptor(AttachmentType<Mark> t,boolean craft){return t!=null&&(craft?CRAFT_ID:REPAIR_ID).equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> t,boolean craft,class_7225.class_7874 reg){
  if(root==null||!descriptor(t,craft)||reg==null)return null;String id=craft?CRAFT_ID:REPAIR_ID;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(id,8))return null;var only=new class_2487();only.method_10566(id,holder.method_10580(id));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object x=data==null?null:data.get(t);return x instanceof Mark m&&valid(m)&&craft=="craft".equals(s(m.body(),"kind"))?m:null;
 }
 static List<WorkshopNativeProjection.Cell> expected(Mark mark,List<WorkshopNativeProjection.Cell> before){
  if(!valid(mark)||before==null||before.size()!=41)return null;var m=mark.body();int realm=n(m,"realm"),slot=n(m,"slot"),selected=n(m,"selected");String part=s(m,"partSha");
  if(!s(m,"inventoryBefore").equals(FinalGatherXpReceipt.inventoryDigest(before))||!new WorkshopNativeProjection.Cell(s(m,"toolSha"),1,null,null).equals(before.get(selected))||before.stream().filter(Objects::nonNull).filter(c->c.digest().equals(s(m,"toolSha"))).mapToInt(WorkshopNativeProjection.Cell::count).sum()!=1)return null;
  var a=new ArrayList<>(before);
  if("craft".equals(s(m,"kind"))){
   int first=-1;for(int j=0;j<36;j++)if(before.get(j)==null){first=j;break;}if(first!=slot)return null;int left=2;var debits=new JsonArray();
   for(int g=1;g<=3;g++)for(int j=0;j<36&&left>0;j++){var c=a.get(j);String d=WorkshopNativeProjection.digest(CorrectedStarterHarvestReceipt.output(1,g));if(c!=null&&"frostpine_timber".equals(c.key())&&Objects.equals(c.grade(),g)&&d.equals(c.digest())){int take=Math.min(c.count(),left);left-=take;var row=new JsonArray();row.add(j);row.add(g);row.add(take);debits.add(row);a.set(j,take==c.count()?null:new WorkshopNativeProjection.Cell(c.digest(),c.count()-take,c.key(),c.grade()));}}
   if(left!=0||!debits.equals(m.getAsJsonArray("debits")))return null;a.set(slot,new WorkshopNativeProjection.Cell(part,1,null,null));
  }else{var c=before.get(40);if(c==null||!part.equals(c.digest())||realm==1&&(c.count()!=1||c.key()!=null||c.grade()!=null)||realm!=1&&(!Objects.equals(c.key(),realm==2?"stormfern_wrap":"cistern_fitting")||!Objects.equals(c.grade(),n(m,"grade"))))return null;a.set(40,c.count()==1?null:new WorkshopNativeProjection.Cell(c.digest(),c.count()-1,c.key(),c.grade()));}
  return s(m,"inventoryAfter").equals(FinalGatherXpReceipt.inventoryDigest(a))?Collections.unmodifiableList(a):null;
 }
 static class_1799[] prepare(Mark mark,List<WorkshopNativeProjection.Cell> before,class_1799[] original,class_7225.class_7874 reg){
  if(!valid(mark)||before==null||!before.equals(WorkshopNativeProjection.read(original,reg)))return null;
  var expected=expected(mark,before);if(expected==null)return null;try{var next=original.clone();var m=mark.body();for(int j=0;j<41;j++)if(!Objects.equals(before.get(j),expected.get(j))){var c=expected.get(j);if(c==null)next[j]=class_1799.field_8037;else if(before.get(j)==null)next[j]=Stage33CookPaidReceipt.item(part(n(m,"realm"),n(m,"grade")),reg);else next[j]=next[j].method_46651(c.count());}return expected.equals(WorkshopNativeProjection.read(next,reg))?next:null;}catch(Exception|LinkageError denied){return null;}
 }
 static byte[] wire(Mark mark,String file){if(!valid(mark)||!hash(file))throw new IllegalArgumentException("exact routine marker");var m=mark.body();m.addProperty("nativeFileSha",file);return FinalGatherXpWire.canonical(m);}
 private CorrectedRecurringToolReceipt(){}
}
