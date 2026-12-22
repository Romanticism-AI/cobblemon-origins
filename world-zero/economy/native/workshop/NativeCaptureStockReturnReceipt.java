package origins.workshop;

import com.google.gson.JsonObject;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.ByteArrayInputStream;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_7225;

/** Distinct credit-only actual native missed return marker. No item addition,
 * terminal capture/failure authority, default host or migration. */
public final class NativeCaptureStockReturnReceipt{
 public static final String ID="origins:final_capture_stock_miss_return_v1",WIRE="origins/final-native-capture-miss-return/1";
 public record Binding(String deployment,long sharedRevision,String fencePlanSha,String planSha,String priorThrow,String returnedItemEntity,String priorStockReceipt,String priorNativeFile,String missProofSha,int receivedSlot){}
 public record Mark(NativeCaptureStockReceipt.Identity identity,Binding binding,String creditHeadBefore,String creditHeadAfter,String beforeInventory,String afterInventory,String modeBeforeInventory,String modeAfterInventory,List<Integer> creditsBefore,List<Integer> creditsAfter,List<String> stockDigests){
  public Mark{creditsBefore=List.copyOf(creditsBefore);creditsAfter=List.copyOf(creditsAfter);stockDigests=List.copyOf(stockDigests);}
 }
 static NativeCaptureCreditHead.Head before(Mark m){var i=m.identity;return new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision()-1,m.binding.priorThrow,m.creditsBefore,m.stockDigests);}
 static NativeCaptureCreditHead.Head after(Mark m){var i=m.identity;return new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision(),i.nonce(),m.creditsAfter,m.stockDigests);}
 public static boolean valid(Mark m){
  if(m==null||!NativeCaptureStockReceipt.valid(m.identity)||m.identity.revision()<2||m.binding==null)return false;var b=m.binding;var i=m.identity;
  if(!NativeCaptureStockReceipt.uuid(b.deployment)||!NativeCaptureStockReceipt.uuid(b.priorThrow)||!NativeCaptureStockReceipt.uuid(b.returnedItemEntity)||new HashSet<>(List.of(b.deployment,b.priorThrow,b.returnedItemEntity,i.world(),i.owner(),i.session(),i.nonce())).size()!=7||b.sharedRevision<1||b.receivedSlot<0||b.receivedSlot>=36)return false;
  if(!Arrays.asList(b.fencePlanSha,b.planSha,b.priorStockReceipt,b.priorNativeFile,b.missProofSha,m.creditHeadBefore,m.creditHeadAfter,m.beforeInventory,m.afterInventory,m.modeBeforeInventory,m.modeAfterInventory).stream().allMatch(NativeCaptureStockReceipt::hash)||m.beforeInventory.equals(m.afterInventory)||m.modeBeforeInventory.equals(m.modeAfterInventory))return false;
  if(!NativeCaptureSupplyProjection.credits(m.creditsBefore)||!NativeCaptureSupplyProjection.credits(m.creditsAfter)||m.stockDigests.size()!=4||m.stockDigests.stream().distinct().count()!=4||!m.stockDigests.stream().allMatch(NativeCaptureStockReceipt::hash))return false;
  for(int k=0;k<4;k++)if((long)m.creditsBefore.get(k)+(k==3?1:0)!=m.creditsAfter.get(k))return false;
  return m.creditHeadBefore.equals(NativeCaptureCreditHead.digest(before(m)))&&m.creditHeadAfter.equals(NativeCaptureCreditHead.digest(after(m)));
 }
 static boolean previous(Mark next,NativeCaptureStockReceipt.Mark old,NativeCaptureBarterReceipt.Mark barter,NativeCaptureStockV2Receipt.Mark priorThrow,NativeCaptureThrowCorrelation.Mark correlation,Mark priorReturn){
  if(!valid(next)||!NativeCaptureStockV2Receipt.valid(priorThrow)||!NativeCaptureThrowCorrelation.valid(correlation)||!priorThrow.equals(correlation.stock())||!"ball_throw".equals(priorThrow.transition().action()))return false;
  var i=next.identity;var p=priorThrow.transition().identity();var b=next.binding;
  if(!b.priorThrow.equals(p.nonce())||!i.owner().equals(p.owner())||!i.world().equals(p.world())||!i.realm().equals(p.realm())||!i.session().equals(p.session())||!b.deployment.equals(priorThrow.deployment())||i.revision()!=p.revision()+1||i.tick()<p.tick()||b.returnedItemEntity.equals(correlation.projectile())||b.returnedItemEntity.equals(correlation.entity())||b.returnedItemEntity.equals(correlation.pokemon()))return false;
  var h=NativeCaptureCreditHead.exactAll(next.creditHeadBefore,old,barter,priorThrow,priorReturn);
  return before(next).equals(h);
 }
 static List<NativeCaptureSupplyProjection.Cell> expected(Mark m,List<NativeCaptureSupplyProjection.Cell> before){
  if(!valid(m)||before==null||before.size()!=41||!m.beforeInventory.equals(NativeCaptureStockReceipt.inventoryDigest(before)))return null;
  var a=new ArrayList<>(before);int idx=m.binding.receivedSlot;var c=a.get(idx);String ball=NativeCaptureBallStock.BALL,d=m.stockDigests.get(3);
  if(c!=null&&(!c.plainStock()||!ball.equals(c.item())||!d.equals(c.digest())||c.count()>=64))return null;
  a.set(idx,new NativeCaptureSupplyProjection.Cell(ball,d,c==null?1:c.count()+1,true));
  return m.afterInventory.equals(NativeCaptureStockReceipt.inventoryDigest(a))?Collections.unmodifiableList(a):null;
 }
 static Map<String,String> stock(Mark m){var a=new TreeMap<String,String>();for(int k=0;k<4;k++)a.put(NativeCaptureSupplyProjection.ITEMS.get(k),m.stockDigests.get(k));return Map.copyOf(a);}
 static final Codec<Binding> BINDING=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("deployment").forGetter(Binding::deployment),Codec.LONG.fieldOf("shared_revision").forGetter(Binding::sharedRevision),Codec.STRING.fieldOf("fence_plan_sha").forGetter(Binding::fencePlanSha),Codec.STRING.fieldOf("plan_sha").forGetter(Binding::planSha),Codec.STRING.fieldOf("prior_throw").forGetter(Binding::priorThrow),Codec.STRING.fieldOf("returned_item_entity").forGetter(Binding::returnedItemEntity),Codec.STRING.fieldOf("prior_stock_receipt").forGetter(Binding::priorStockReceipt),Codec.STRING.fieldOf("prior_native_file").forGetter(Binding::priorNativeFile),Codec.STRING.fieldOf("miss_proof_sha").forGetter(Binding::missProofSha),Codec.INT.fieldOf("received_slot").forGetter(Binding::receivedSlot)).apply(x,Binding::new));
 public static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(NativeCaptureStockReceipt.IDENTITY.fieldOf("identity").forGetter(Mark::identity),BINDING.fieldOf("binding").forGetter(Mark::binding),Codec.STRING.fieldOf("credit_head_before").forGetter(Mark::creditHeadBefore),Codec.STRING.fieldOf("credit_head_after").forGetter(Mark::creditHeadAfter),Codec.STRING.fieldOf("before_inventory").forGetter(Mark::beforeInventory),Codec.STRING.fieldOf("after_inventory").forGetter(Mark::afterInventory),Codec.STRING.fieldOf("mode_before_inventory").forGetter(Mark::modeBeforeInventory),Codec.STRING.fieldOf("mode_after_inventory").forGetter(Mark::modeAfterInventory),Codec.INT.listOf().fieldOf("credits_before").forGetter(Mark::creditsBefore),Codec.INT.listOf().fieldOf("credits_after").forGetter(Mark::creditsAfter),Codec.STRING.listOf().fieldOf("stock_digests").forGetter(Mark::stockDigests)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid exact physical missed return"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> t,class_7225.class_7874 r){
  if(root==null||r==null||!descriptor(t)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
  var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,r);Object m=data==null?null:data.get(t);return m instanceof Mark a&&valid(a)?a:null;
 }
 record Ticket(Mark mark,List<NativeCaptureSupplyProjection.Cell> before,NativeCaptureStockReceipt.Mark historical,NativeCaptureBarterReceipt.Mark barter,NativeCaptureStockV2Receipt.Mark priorThrow,NativeCaptureThrowCorrelation.Mark correlation,Mark priorReturn,Path directory,class_7225.class_7874 registry,Thread nativeThread){
  Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));}
 }
 interface Frozen{boolean stillFrozen(Ticket t);}
 static boolean exact(Ticket t){return t!=null&&previous(t.mark,t.historical,t.barter,t.priorThrow,t.correlation,t.priorReturn)&&expected(t.mark,t.before)!=null;}
 static boolean sameRoot(class_2487 root,Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> old,AttachmentType<NativeCaptureBarterReceipt.Mark> barter,AttachmentType<NativeCaptureStockV2Receipt.Mark> stockV2,AttachmentType<NativeCaptureThrowCorrelation.Mark> correlation){
  if(root==null||!exact(t)||t.registry==null||!descriptor(type)||!NativeCaptureStockReceipt.descriptor(old)||!NativeCaptureBarterReceipt.descriptor(barter)||!NativeCaptureStockV2Receipt.descriptor(stockV2)||!NativeCaptureThrowCorrelation.descriptor(correlation))return false;
  var m=t.mark;var i=m.identity;var r=t.registry;var nativeStock=NativeCaptureBallStock.fingerprints(r);
  if(nativeStock==null||!nativeStock.equals(stock(m))||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!i.owner().equals(root.method_25926("UUID").toString())||!root.method_10573("SelectedItemSlot",3)||i.selected()!=root.method_10550("SelectedItemSlot")||
     !m.equals(extract(root,type,r))||!Objects.equals(t.historical,NativeCaptureStockReceipt.extract(root,old,r))||!Objects.equals(t.barter,NativeCaptureBarterReceipt.extract(root,barter,r))||!t.priorThrow.equals(NativeCaptureStockV2Receipt.extract(root,stockV2,r))||!t.correlation.equals(NativeCaptureThrowCorrelation.extract(root,correlation,r)))return false;
  try{
   if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var cells=new class_1799[41];Arrays.fill(cells,class_1799.field_8037);var seen=new boolean[41];var ops=r.method_57093(class_2509.field_11560);
   for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(n.method_10571("Slot")),k=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(k<0||seen[k])return false;seen[k]=true;cells[k]=class_1799.field_24671.parse(ops,n).getOrThrow();if(cells[k].method_7960())return false;}
   return expected(m,t.before).equals(NativeCaptureSupplyProjection.read(cells,r,nativeStock));
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 public static final class Proof{private final Mark m;private final String file;private Proof(Mark m,String file){this.m=m;this.file=file;}public byte[] canonical(){return wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> old,AttachmentType<NativeCaptureBarterReceipt.Mark> barter,AttachmentType<NativeCaptureStockV2Receipt.Mark> v2,AttachmentType<NativeCaptureThrowCorrelation.Mark> correlation,Frozen frozen)throws Exception{
  if(!exact(t)||t.nativeThread==null||t.nativeThread==Thread.currentThread()||frozen==null||!frozen.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity.owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var oldAttr=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(oldAttr.fileKey()==null||oldAttr.size()<1||oldAttr.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)oldAttr.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=oldAttr.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!oldAttr.fileKey().equals(a.fileKey())||oldAttr.size()!=a.size()||!oldAttr.lastModifiedTime().equals(a.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!frozen.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));
  String sha=FinalPhysicalStageScope.digest(bytes);return !sha.equals(t.mark.binding.priorNativeFile)&&sameRoot(root,t,type,old,barter,v2,correlation)&&frozen.stillFrozen(t)?new Proof(t.mark,sha):null;
 }
 static byte[] wire(Mark m,String file){
  if(!valid(m)||!NativeCaptureStockReceipt.hash(file)||file.equals(m.binding.priorNativeFile))throw new IllegalArgumentException("exact actual native missed return marker");var i=m.identity;var b=m.binding;var o=new JsonObject();
  o.addProperty("schema",WIRE);o.addProperty("world",i.world());o.addProperty("owner",i.owner());o.addProperty("realm",i.realm());o.addProperty("session",i.session());o.addProperty("nonce",i.nonce());o.addProperty("deployment",b.deployment);o.addProperty("sharedRevision",b.sharedRevision);o.addProperty("fencePlanSha",b.fencePlanSha);o.addProperty("planSha",b.planSha);o.addProperty("tick",i.tick());o.addProperty("selected",i.selected());o.addProperty("receivedSlot",b.receivedSlot);o.addProperty("revision",i.revision());o.addProperty("priorThrow",b.priorThrow);o.addProperty("returnedItemEntity",b.returnedItemEntity);o.addProperty("missProofSha",b.missProofSha);o.addProperty("priorStockReceipt",b.priorStockReceipt);o.addProperty("priorNativeFile",b.priorNativeFile);o.addProperty("creditHeadBefore",m.creditHeadBefore);o.addProperty("creditHeadAfter",m.creditHeadAfter);o.addProperty("beforeInventory",m.beforeInventory);o.addProperty("afterInventory",m.afterInventory);o.addProperty("modeBeforeInventory",m.modeBeforeInventory);o.addProperty("modeAfterInventory",m.modeAfterInventory);
  var cb=new com.google.gson.JsonArray();m.creditsBefore.forEach(cb::add);var ca=new com.google.gson.JsonArray();m.creditsAfter.forEach(ca::add);var ds=new com.google.gson.JsonArray();m.stockDigests.forEach(ds::add);o.add("creditsBefore",cb);o.add("creditsAfter",ca);o.add("stockDigests",ds);o.addProperty("nativeFileSha",file);return FinalGatherXpWire.canonical(o);
 }
 private NativeCaptureStockReturnReceipt(){}
}
