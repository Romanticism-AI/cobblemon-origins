package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Separate actual graded commercial Brace receipt, not old Workshop proof. */
public final class CorrectedFrostironBraceReceipt{
 static final String ID="origins:corrected_frostiron_brace_v1",DOMAIN="origins/corrected-frostiron-brace/1/native",SOURCE="ea2cb23ff63d62be03ac5d64ea18c54298959448b3d6cc40eab573089453bdc2";
 record Mark(String canonical){JsonObject body(){return JsonParser.parseString(canonical).getAsJsonObject();}}
 static String s(JsonObject m,String k){return CorrectedRecurringToolReceipt.s(m,k);}
 static int n(JsonObject m,String k){return CorrectedRecurringToolReceipt.n(m,k);}
 static long l(JsonObject m,String k){return CorrectedRecurringToolReceipt.l(m,k);}
 static boolean valid(Mark a){
  if(a==null||a.canonical==null||a.canonical.length()>8192)return false;
  try{
   var m=a.body();if(!a.canonical.equals(new String(FinalGatherXpWire.canonical(m),StandardCharsets.US_ASCII))||!m.keySet().equals(Set.of("schema","source","plan","grade","selected","slot","debits","commercialProof","timberProof","practiceBefore","practiceAfter","xpBefore","xpAfter","inventoryBefore","inventoryAfter","tick"))||!DOMAIN.equals(s(m,"schema"))||!SOURCE.equals(s(m,"source")))return false;var p=m.getAsJsonObject("plan");
   if(!p.keySet().equals(Set.of("schema","stage","geometry","packset","owner","world","deployment","session","nonce","lane","revision","observed","expires","intent"))||!"origins/corrected-owner-fence/1".equals(s(p,"schema"))||!"FROSTIRON_BRACE".equals(s(p,"lane"))||!CorrectedCaptureStockReceipt.STAGE.equals(s(p,"stage"))||!CorrectedCaptureStockReceipt.GEOMETRY.equals(s(p,"geometry"))||!CorrectedCaptureStockReceipt.PACKSET.equals(s(p,"packset")))return false;
   var ids=List.of(s(p,"owner"),s(p,"world"),s(p,"deployment"),s(p,"session"),s(p,"nonce"));if(!ids.stream().allMatch(NativeCaptureStockReceipt::uuid)||new HashSet<>(ids).size()!=5||!List.of(s(m,"commercialProof"),s(m,"timberProof"),s(m,"inventoryBefore"),s(m,"inventoryAfter"),s(p,"intent")).stream().allMatch(NativeCaptureStockReceipt::hash)||s(m,"inventoryBefore").equals(s(m,"inventoryAfter"))||l(p,"revision")<1||l(p,"expires")-l(p,"observed")<0||l(p,"expires")-l(p,"observed")>80||l(m,"tick")<l(p,"observed")||l(m,"tick")>l(p,"expires")||l(m,"tick")-l(p,"observed")>40)return false;
   int g=n(m,"grade"),xp=n(m,"xpBefore"),practice=n(m,"practiceBefore"),slot=n(m,"slot");return g>=1&&g<=3&&practice>=new int[]{0,1,3}[g-1]&&practice<Integer.MAX_VALUE&&n(m,"practiceAfter")==practice+1&&xp<=576&&n(m,"xpAfter")==Math.min(576,xp+8+2*g+(practice==0?10:0))&&n(m,"selected")<=8&&slot<36&&m.getAsJsonArray("debits").size()==2;
  }catch(RuntimeException denied){return false;}
 }
 static final Codec<Mark> CODEC=Codec.STRING.comapFlatMap(raw->{var m=new Mark(raw);return valid(m)?DataResult.success(m):DataResult.error(()->"invalid corrected Brace");},Mark::canonical);
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> t,class_7225.class_7874 reg){
  if(root==null||!descriptor(t)||reg==null)return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,8))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object x=data==null?null:data.get(t);return x instanceof Mark m&&valid(m)?m:null;
 }
 static boolean previous(Mark prior,Mark next){
  if(!valid(next))return false;var m=next.body();if(prior==null)return n(m,"practiceBefore")==0&&n(m,"xpBefore")==0;if(!valid(prior))return false;var a=prior.body();var p=a.getAsJsonObject("plan");var q=m.getAsJsonObject("plan");return List.of("owner","world","deployment","stage","geometry","packset").stream().allMatch(k->s(p,k).equals(s(q,k)))&&!s(p,"nonce").equals(s(q,"nonce"))&&l(p,"revision")<l(q,"revision")&&l(a,"tick")<l(m,"tick")&&n(a,"practiceAfter")==n(m,"practiceBefore")&&n(a,"xpAfter")==n(m,"xpBefore");
 }
 static List<WorkshopNativeProjection.Cell> expected(Mark mark,List<WorkshopNativeProjection.Cell> before){
  if(!valid(mark)||before==null||before.size()!=41)return null;var m=mark.body();int grade=n(m,"grade"),slot=n(m,"slot");if(!s(m,"inventoryBefore").equals(FinalGatherXpReceipt.inventoryDigest(before)))return null;int first=-1;for(int i=0;i<36;i++)if(before.get(i)==null){first=i;break;}if(slot!=first)return null;
  var next=new ArrayList<>(before);var rows=new JsonArray();
  for(String key:List.of("frostpine_timber","frostiron_ingot")){String nativeText=key.equals("frostpine_timber")?CorrectedStarterHarvestReceipt.output(1,grade):WorkshopNativeProjection.commercialIngot(grade);String sha=WorkshopNativeProjection.digest(nativeText);boolean paid=false;for(int i=0;i<36;i++){var c=next.get(i);if(c==null||!key.equals(c.key())||!Objects.equals(c.grade(),grade)||!sha.equals(c.digest()))continue;var row=new JsonArray();row.add(i);row.add(key);row.add(grade);row.add(1);rows.add(row);next.set(i,c.count()==1?null:new WorkshopNativeProjection.Cell(c.digest(),c.count()-1,c.key(),c.grade()));paid=true;break;}if(!paid)return null;}
  if(!rows.equals(m.getAsJsonArray("debits")))return null;next.set(slot,new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(WorkshopNativeProjection.outputText("frostiron_brace",grade)),1,"frostiron_brace",grade));
  return s(m,"inventoryAfter").equals(FinalGatherXpReceipt.inventoryDigest(next))?Collections.unmodifiableList(next):null;
 }
 static class_1799[] prepare(Mark m,List<WorkshopNativeProjection.Cell> before,class_1799[] orig,class_7225.class_7874 reg){
  if(!valid(m)||before==null||!before.equals(WorkshopNativeProjection.read(orig,reg)))return null;var expected=expected(m,before);if(expected==null)return null;
  try{var next=orig.clone();for(int i=0;i<41;i++)if(!Objects.equals(before.get(i),expected.get(i))){var c=expected.get(i);if(c==null)next[i]=class_1799.field_8037;else if(before.get(i)==null)next[i]=Stage33CookPaidReceipt.item(WorkshopNativeProjection.outputText("frostiron_brace",n(m.body(),"grade")),reg);else next[i]=next[i].method_46651(c.count());}
   return expected.equals(WorkshopNativeProjection.read(next,reg))?next:null;}catch(Exception|LinkageError refused){return null;}
 }
 static byte[] wire(Mark m,String file){if(!valid(m)||!NativeCaptureStockReceipt.hash(file))throw new IllegalArgumentException("exact native Brace");var b=m.body();b.addProperty("nativeFileSha",file);return FinalGatherXpWire.canonical(b);}
 private CorrectedFrostironBraceReceipt(){}
}
