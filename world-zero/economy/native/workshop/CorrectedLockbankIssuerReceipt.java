package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Independent paid Lockbank pick receipt; no starter tool alias. OFF. */
final class CorrectedLockbankIssuerReceipt{
 static final String ID="origins:corrected_lockbank_paid_issuer_v1",WIRE="origins/corrected-lockbank-paid-pick-issuer/1/native",SOURCE="f58332722354249c5453e06b1fae6c9a4be769d37f1d4e2fb3bc64660fef11ba";
 record Mark(String canonical){JsonObject body(){return JsonParser.parseString(canonical).getAsJsonObject();}}
 static String s(JsonObject m,String k){return CorrectedRecurringToolReceipt.s(m,k);}static int n(JsonObject m,String k){return CorrectedRecurringToolReceipt.n(m,k);}static long l(JsonObject m,String k){return CorrectedRecurringToolReceipt.l(m,k);}
 static boolean valid(Mark a){
  try{if(a==null||a.canonical()==null||a.canonical().length()>8192)return false;var m=a.body();if(!a.canonical().equals(new String(FinalGatherXpWire.canonical(m),StandardCharsets.US_ASCII))||!m.keySet().equals(Set.of("schema","source","plan","serial","slot","selected","profileSha","originPaidSha","discovery","stationSha","level","custody","tick","uses","debits","beforeSha","afterSha"))||!WIRE.equals(s(m,"schema"))||!SOURCE.equals(s(m,"source")))return false;
   var p=m.getAsJsonObject("plan");if(!p.keySet().equals(Set.of("schema","stage","geometry","packset","owner","world","deployment","session","nonce","lane","revision","observed","expires","intent"))||!"origins/corrected-owner-fence/1".equals(s(p,"schema"))||!"TOOL_ISSUE".equals(s(p,"lane"))||!CorrectedCaptureStockReceipt.STAGE.equals(s(p,"stage"))||!CorrectedCaptureStockReceipt.GEOMETRY.equals(s(p,"geometry"))||!CorrectedCaptureStockReceipt.PACKSET.equals(s(p,"packset")))return false;
   var ids=List.of(s(p,"owner"),s(p,"world"),s(p,"deployment"),s(p,"session"),s(p,"nonce"),s(m,"serial"));return ids.stream().allMatch(NativeCaptureStockReceipt::uuid)&&new HashSet<>(ids).size()==6&&List.of(s(m,"profileSha"),s(m,"originPaidSha"),s(m,"discovery"),s(m,"stationSha"),s(m,"custody"),s(m,"beforeSha"),s(m,"afterSha"),s(p,"intent")).stream().allMatch(NativeCaptureStockReceipt::hash)&&!s(m,"beforeSha").equals(s(m,"afterSha"))&&l(p,"revision")>0&&l(p,"observed")>=0&&l(p,"expires")-l(p,"observed")>=0&&l(p,"expires")-l(p,"observed")<=80&&l(m,"tick")>=l(p,"observed")&&l(m,"tick")-l(p,"observed")<=40&&n(m,"uses")==12&&n(m,"level")>=3&&n(m,"level")<=10&&n(m,"selected")>=0&&n(m,"selected")<=8&&n(m,"slot")>=0&&n(m,"slot")<36&&m.getAsJsonArray("debits").size()>=2&&m.getAsJsonArray("debits").size()<=3;
  }catch(RuntimeException denied){return false;}
 }
 static final Codec<Mark> CODEC=Codec.STRING.comapFlatMap(raw->{var m=new Mark(raw);return valid(m)?DataResult.success(m):DataResult.error(()->"invalid separate paid Lockbank issuer");},Mark::canonical);
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> t,class_7225.class_7874 reg){
  if(root==null||!descriptor(t)||reg==null)return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,8))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object x=data==null?null:data.get(t);return x instanceof Mark m&&valid(m)?m:null;
 }
 static String material(String key){return key.equals("stormfern_fiber")?CorrectedStarterHarvestReceipt.output(2,1):WorkshopNativeProjection.outputText("stormfern_wrap",1);}
 static String tool(Mark m){var b=m.body();return CorrectedLockbankPaidReceipt.tool(s(b.getAsJsonObject("plan"),"owner"),s(b,"serial"),12);}
 static List<WorkshopNativeProjection.Cell> expected(Mark mark,List<WorkshopNativeProjection.Cell> before){
  if(!valid(mark)||before==null||before.size()!=41)return null;var m=mark.body();int slot=n(m,"slot");if(!s(m,"beforeSha").equals(FinalGatherXpReceipt.inventoryDigest(before)))return null;int first=-1;for(int i=0;i<36;i++)if(before.get(i)==null){first=i;break;}if(slot!=first)return null;
  var next=new ArrayList<>(before);var rows=new JsonArray();
  for(String key:List.of("stormfern_fiber","stormfern_wrap")){String sha=WorkshopNativeProjection.digest(material(key));int available=0;for(int i=0;i<36;i++){var c=next.get(i);if(c!=null&&key.equals(c.key())&&Objects.equals(c.grade(),1)&&sha.equals(c.digest()))available+=c.count();}if(available<2)return null;int remaining=key.equals("stormfern_fiber")?2:1;for(int i=0;i<36&&remaining>0;i++){var c=next.get(i);if(c==null||!key.equals(c.key())||!Objects.equals(c.grade(),1)||!sha.equals(c.digest()))continue;int take=Math.min(remaining,c.count());var row=new JsonArray();row.add(i);row.add(key);row.add(1);row.add(take);rows.add(row);next.set(i,c.count()==take?null:new WorkshopNativeProjection.Cell(c.digest(),c.count()-take,c.key(),c.grade()));remaining-=take;}if(remaining!=0)return null;}
  if(!rows.equals(m.getAsJsonArray("debits")))return null;next.set(slot,new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(tool(mark)),1,null,null));return s(m,"afterSha").equals(FinalGatherXpReceipt.inventoryDigest(next))?Collections.unmodifiableList(next):null;
 }
 static class_1799[] prepare(Mark m,List<WorkshopNativeProjection.Cell> before,class_1799[] orig,class_7225.class_7874 reg){if(!valid(m)||before==null||!before.equals(WorkshopNativeProjection.read(orig,reg)))return null;var ex=expected(m,before);if(ex==null)return null;try{var next=orig.clone();for(int i=0;i<41;i++)if(!Objects.equals(before.get(i),ex.get(i))){var c=ex.get(i);if(c==null)next[i]=class_1799.field_8037;else if(before.get(i)==null)next[i]=Stage33CookPaidReceipt.item(tool(m),reg);else next[i]=next[i].method_46651(c.count());}return ex.equals(WorkshopNativeProjection.read(next,reg))?next:null;}catch(Exception|LinkageError denied){return null;}}
 static byte[] wire(Mark m,String file){if(!valid(m)||!NativeCaptureStockReceipt.hash(file))throw new IllegalArgumentException("exact paid pickup native file");var b=m.body();b.addProperty("nativeFileSha",file);return FinalGatherXpWire.canonical(b);}
 private CorrectedLockbankIssuerReceipt(){}
}
