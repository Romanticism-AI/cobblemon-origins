package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
import java.nio.charset.StandardCharsets;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_7225;
/** Distinct physical missed ball return credit marker. Native pickup happened
 * first; this type never grants an item. No historical receipt migration. */
public final class CorrectedCaptureReturnReceipt{
 public static final String ID="origins:corrected_capture_return_v1",DOMAIN="ORIGINS-STAGE33-CORRECTED-MISS-RETURN-SAVE-V1";
 public record Mark(CorrectedCaptureStockReceipt.Identity identity,String intent,String priorReceipt,String priorFile,String paidDebit,String missProof,String returnedItem,String projectile,int received,long pickupTick,String beforeInventory,String afterInventory,List<Integer> beforeCredits,List<Integer> afterCredits,List<String> stockDigests){
  public Mark{beforeCredits=List.copyOf(beforeCredits);afterCredits=List.copyOf(afterCredits);stockDigests=List.copyOf(stockDigests);}
 }
 static boolean hexuuid(String s){return s!=null&&s.matches("[a-f0-9]{32}")&&!s.equals("0".repeat(32));}
 public static boolean valid(Mark m){
  if(m==null||!CorrectedCaptureStockReceipt.valid(m.identity)||m.identity.revision()<2||m.received<0||m.received>=36||m.pickupTick<m.identity.observed()||m.pickupTick>m.identity.expires()||m.pickupTick>m.identity.tick()||!hexuuid(m.returnedItem)||!hexuuid(m.projectile)||m.returnedItem.equals(m.projectile)||!Arrays.asList(m.intent,m.priorReceipt,m.priorFile,m.paidDebit,m.missProof,m.beforeInventory,m.afterInventory).stream().allMatch(CorrectedCaptureStockReceipt::hash)||m.beforeInventory.equals(m.afterInventory)||!NativeCaptureSupplyProjection.credits(m.beforeCredits)||!NativeCaptureSupplyProjection.credits(m.afterCredits)||m.stockDigests.size()!=4||m.stockDigests.stream().distinct().count()!=4||!m.stockDigests.stream().allMatch(CorrectedCaptureStockReceipt::hash))return false;
  for(int j=0;j<4;j++)if((long)m.beforeCredits.get(j)+(j==3?1:0)!=m.afterCredits.get(j))return false;return true;
 }
 static boolean previous(CorrectedCaptureStockReceipt.Mark prior,Mark m){
  if(!valid(m)||!CorrectedCaptureStockReceipt.valid(prior)||!"ball_throw".equals(prior.action()))return false;var i=m.identity;var p=prior.identity();
  return i.owner().equals(p.owner())&&i.world().equals(p.world())&&i.deployment().equals(p.deployment())&&i.session().equals(p.session())&&i.realm().equals(p.realm())&&i.priorNonce().equals(p.nonce())&&i.revision()==p.revision()+1&&i.sharedRevision()>p.sharedRevision()&&i.observed()>=p.tick()&&m.beforeCredits.equals(prior.creditsAfter())&&m.stockDigests.equals(prior.stockDigests())&&m.paidDebit.equals(prior.debitProof())&&m.projectile.equals(prior.projectile());
 }
 static boolean continues(Mark prior,CorrectedCaptureStockReceipt.Mark next){
  if(!valid(prior)||!CorrectedCaptureStockReceipt.valid(next))return false;var p=prior.identity;var i=next.identity();
  return i.owner().equals(p.owner())&&i.world().equals(p.world())&&i.deployment().equals(p.deployment())&&i.realm().equals(p.realm())&&i.priorNonce().equals(p.nonce())&&i.revision()==p.revision()+1&&i.sharedRevision()>p.sharedRevision()&&i.tick()>=p.tick()&&next.creditsBefore().equals(prior.afterCredits)&&next.stockDigests().equals(prior.stockDigests);
 }
 static Map<String,String> stock(Mark m){var map=new TreeMap<String,String>();for(int n=0;n<4;n++)map.put(NativeCaptureSupplyProjection.ITEMS.get(n),m.stockDigests.get(n));return Map.copyOf(map);}
 static List<NativeCaptureSupplyProjection.Cell> expected(Mark m,List<NativeCaptureSupplyProjection.Cell> before){
  if(!valid(m)||before==null||before.size()!=41||!m.beforeInventory.equals(CorrectedCaptureStockReceipt.inventoryDigest(before)))return null;
  var copy=new ArrayList<>(before);var c=copy.get(m.received);String ball=NativeCaptureBallStock.BALL,unit=m.stockDigests.get(3);
  if(c!=null&&(!c.plainStock()||!ball.equals(c.item())||!unit.equals(c.digest())||c.count()>=64))return null;
  copy.set(m.received,new NativeCaptureSupplyProjection.Cell(ball,unit,c==null?1:c.count()+1,true));return m.afterInventory.equals(CorrectedCaptureStockReceipt.inventoryDigest(copy))?Collections.unmodifiableList(copy):null;
 }
 public static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(
  CorrectedCaptureStockReceipt.IDENTITY.fieldOf("identity").forGetter(Mark::identity),Codec.STRING.fieldOf("intent").forGetter(Mark::intent),Codec.STRING.fieldOf("prior_receipt").forGetter(Mark::priorReceipt),Codec.STRING.fieldOf("prior_file").forGetter(Mark::priorFile),Codec.STRING.fieldOf("paid_debit").forGetter(Mark::paidDebit),Codec.STRING.fieldOf("miss_proof").forGetter(Mark::missProof),Codec.STRING.fieldOf("returned_item").forGetter(Mark::returnedItem),Codec.STRING.fieldOf("projectile").forGetter(Mark::projectile),Codec.INT.fieldOf("received").forGetter(Mark::received),Codec.LONG.fieldOf("pickup_tick").forGetter(Mark::pickupTick),Codec.STRING.fieldOf("before_inventory").forGetter(Mark::beforeInventory),Codec.STRING.fieldOf("after_inventory").forGetter(Mark::afterInventory),Codec.INT.listOf().fieldOf("before_credits").forGetter(Mark::beforeCredits),Codec.INT.listOf().fieldOf("after_credits").forGetter(Mark::afterCredits),Codec.STRING.listOf().fieldOf("stock_digests").forGetter(Mark::stockDigests)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid corrected returned ball receipt"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){
  if(root==null||reg==null||!descriptor(type)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object m=data==null?null:data.get(type);return m instanceof Mark a&&valid(a)?a:null;
 }
 static boolean sameRoot(class_2487 root,Mark m,List<NativeCaptureSupplyProjection.Cell> before,AttachmentType<Mark> type,CorrectedCaptureStockReceipt.Mark prior,AttachmentType<CorrectedCaptureStockReceipt.Mark> stockType,class_7225.class_7874 reg){
  var i=m.identity;var expected=expected(m,before);var stock=NativeCaptureBallStock.fingerprints(reg);
  if(!previous(prior,m)||expected==null||stock==null||!stock.equals(stock(m))||root==null||CorrectedCaptureStockReceipt.historical(root)||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!i.owner().equals(root.method_25926("UUID").toString())||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=i.selected()||!m.equals(extract(root,type,reg))||!prior.equals(CorrectedCaptureStockReceipt.extract(root,stockType,reg)))return false;
  try{if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(n.method_10571("Slot")),k=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(k<0||seen[k])return false;seen[k]=true;slots[k]=class_1799.field_24671.parse(ops,n).getOrThrow();if(slots[k].method_7960())return false;}return expected.equals(NativeCaptureSupplyProjection.read(slots,reg,stock));}catch(RuntimeException|LinkageError refused){return false;}
 }
 static byte[] wire(Mark m,String file){
  if(!valid(m)||!CorrectedCaptureStockReceipt.hash(file))throw new IllegalArgumentException("actual corrected return receipt");
  var i=m.identity;var o=new JsonObject();o.add("scope",CorrectedCaptureStockReceipt.scope(i));o.add("plan",CorrectedCaptureStockReceipt.plan(i,m.intent));o.addProperty("source",CorrectedCaptureStockReceipt.SOURCE);o.addProperty("priorThrow",i.priorNonce());o.addProperty("priorReceipt",m.priorReceipt);o.addProperty("priorFile",m.priorFile);o.addProperty("paidDebitProofSha",m.paidDebit);o.addProperty("missProofSha",m.missProof);o.addProperty("returnedItemEntity",m.returnedItem);o.addProperty("projectile",m.projectile);o.addProperty("selected",i.selected());o.addProperty("receivedSlot",m.received);o.addProperty("pickupTick",m.pickupTick);o.addProperty("tick",i.tick());o.addProperty("revision",i.revision());o.addProperty("beforeInventory",m.beforeInventory);o.addProperty("afterInventory",m.afterInventory);var b=new JsonArray();m.beforeCredits.forEach(b::add);o.add("creditsBefore",b);var a=new JsonArray();m.afterCredits.forEach(a::add);o.add("creditsAfter",a);var s=new JsonArray();m.stockDigests.forEach(s::add);o.add("stockDigests",s);o.addProperty("nativeFileSha",file);var row=new JsonArray();row.add(DOMAIN);row.add(o);return FinalGatherXpWire.canonical(row);
 }
 private CorrectedCaptureReturnReceipt(){}
}
