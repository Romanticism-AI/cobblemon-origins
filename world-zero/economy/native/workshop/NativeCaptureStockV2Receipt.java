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

/** Separate native common credit-head continuation receipt. Historical v1
 * stock and distinct barter-side marker remain untouched. No automatic
 * migration, runtime mount, native save writer or signer. */
public final class NativeCaptureStockV2Receipt{
 public static final String ID="origins:final_capture_stock_v2",WIRE="origins/final-native-capture-stock/2",GENESIS="GENESIS";
 public record Mark(NativeCaptureStockReceipt.Mark transition,String deployment,long sharedRevision,String fencePlanSha,String priorNonce,String creditHeadBefore,String creditHeadAfter){}
 static NativeCaptureCreditHead.Head before(Mark m){
  var t=m.transition;var i=t.identity();
  return new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision()-1,m.priorNonce,t.creditsBefore(),t.stockDigests());
 }
 static NativeCaptureCreditHead.Head after(Mark m){
  var t=m.transition;var i=t.identity();
  return new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision(),i.nonce(),t.creditsAfter(),t.stockDigests());
 }
 public static boolean valid(Mark m){
  if(m==null||!NativeCaptureStockReceipt.valid(m.transition)||!NativeCaptureStockReceipt.uuid(m.deployment)||m.sharedRevision<1||!NativeCaptureStockReceipt.hash(m.fencePlanSha)||!NativeCaptureStockReceipt.hash(m.creditHeadAfter))return false;
  var i=m.transition.identity();
  if(new HashSet<>(List.of(i.owner(),i.world(),i.session(),i.nonce(),m.deployment)).size()!=5||!m.creditHeadAfter.equals(NativeCaptureCreditHead.digest(after(m))))return false;
  if(i.revision()==1)return "".equals(m.priorNonce)&&GENESIS.equals(m.creditHeadBefore)&&m.transition.creditsBefore().equals(List.of(0,0,0,0));
  return NativeCaptureStockReceipt.uuid(m.priorNonce)&&!m.priorNonce.equals(i.nonce())&&NativeCaptureStockReceipt.hash(m.creditHeadBefore)&&m.creditHeadBefore.equals(NativeCaptureCreditHead.digest(before(m)));
 }
 static boolean previous(Mark next,String durable,NativeCaptureStockReceipt.Mark priorStock,NativeCaptureBarterReceipt.Mark priorBarter,Mark priorV2){
  return previous(next,durable,priorStock,priorBarter,priorV2,null);
 }
 static boolean previous(Mark next,String durable,NativeCaptureStockReceipt.Mark priorStock,NativeCaptureBarterReceipt.Mark priorBarter,Mark priorV2,NativeCaptureStockReturnReceipt.Mark priorReturn){
  if(!valid(next)||!next.creditHeadBefore.equals(durable))return false;
  if(next.transition.identity().revision()==1)return GENESIS.equals(durable)&&priorStock==null&&priorBarter==null&&priorV2==null&&priorReturn==null;
  var h=NativeCaptureCreditHead.exactAll(durable,priorStock,priorBarter,priorV2,priorReturn);
  return before(next).equals(h);
 }
 public static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(
  NativeCaptureStockReceipt.CODEC.fieldOf("transition").forGetter(Mark::transition),Codec.STRING.fieldOf("deployment").forGetter(Mark::deployment),
  Codec.LONG.fieldOf("shared_revision").forGetter(Mark::sharedRevision),Codec.STRING.fieldOf("fence_plan_sha").forGetter(Mark::fencePlanSha),
  Codec.STRING.fieldOf("prior_nonce").forGetter(Mark::priorNonce),Codec.STRING.fieldOf("credit_head_before").forGetter(Mark::creditHeadBefore),Codec.STRING.fieldOf("credit_head_after").forGetter(Mark::creditHeadAfter)).apply(x,Mark::new)).validate(v->valid(v)?DataResult.success(v):DataResult.error(()->"invalid common native stock v2 receipt"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){
  if(root==null||reg==null||!descriptor(type)||!root.method_10573("fabric:attachments",10))return null;
  var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
  var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
  var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object mark=data==null?null:data.get(type);return mark instanceof Mark m&&valid(m)?m:null;
 }
 record Ticket(Mark mark,String durablePrior,NativeCaptureStockReceipt.Mark priorStock,NativeCaptureBarterReceipt.Mark priorBarter,Mark priorV2,NativeCaptureStockReturnReceipt.Mark priorReturn,List<NativeCaptureSupplyProjection.Cell> before,Path directory,class_7225.class_7874 registry,Thread nativeThread){
  Ticket(Mark mark,String durablePrior,NativeCaptureStockReceipt.Mark priorStock,NativeCaptureBarterReceipt.Mark priorBarter,Mark priorV2,List<NativeCaptureSupplyProjection.Cell> before,Path directory,class_7225.class_7874 registry,Thread nativeThread){this(mark,durablePrior,priorStock,priorBarter,priorV2,null,before,directory,registry,nativeThread);}
  Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));}
 }
 interface Frozen{boolean stillFrozen(Ticket ticket);}
 static boolean exact(Ticket t){
  return t!=null&&previous(t.mark,t.durablePrior,t.priorStock,t.priorBarter,t.priorV2,t.priorReturn)&&NativeCaptureStockReceipt.expected(t.mark.transition,t.before)!=null;
 }
 static boolean sameRoot(class_2487 root,Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> oldStock,AttachmentType<NativeCaptureBarterReceipt.Mark> oldBarter){
  return sameRoot(root,t,type,oldStock,oldBarter,null);
 }
 static boolean sameRoot(class_2487 root,Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> oldStock,AttachmentType<NativeCaptureBarterReceipt.Mark> oldBarter,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType){
  if(!exact(t)||root==null||(returnType==null?t.priorReturn!=null||root.method_10562("fabric:attachments").method_10573(NativeCaptureStockReturnReceipt.ID,10):!NativeCaptureStockReturnReceipt.descriptor(returnType)||!Objects.equals(t.priorReturn,NativeCaptureStockReturnReceipt.extract(root,returnType,t.registry)))||!descriptor(type)||!NativeCaptureStockReceipt.descriptor(oldStock)||!NativeCaptureBarterReceipt.descriptor(oldBarter)||t.registry==null)return false;
  var reg=t.registry;var nativeStock=NativeCaptureBallStock.fingerprints(reg);var m=t.mark;var transition=m.transition;var i=transition.identity();
  var expected=NativeCaptureStockReceipt.expected(transition,t.before);
  if(nativeStock==null||!nativeStock.equals(NativeCaptureStockReceipt.stock(transition))||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!i.owner().equals(root.method_25926("UUID").toString())||
    !root.method_10573("SelectedItemSlot",3)||i.selected()!=root.method_10550("SelectedItemSlot")||!m.equals(extract(root,type,reg))||
    !Objects.equals(t.priorStock,NativeCaptureStockReceipt.extract(root,oldStock,reg))||!Objects.equals(t.priorBarter,NativeCaptureBarterReceipt.extract(root,oldBarter,reg)))return false;
  try{
   if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;
   var cells=new class_1799[41];Arrays.fill(cells,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);
   for(var e:list){
    if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;
    int raw=Byte.toUnsignedInt(n.method_10571("Slot")),k=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;
    if(k<0||seen[k])return false;seen[k]=true;cells[k]=class_1799.field_24671.parse(ops,n).getOrThrow();if(cells[k].method_7960())return false;
   }
   return expected.equals(NativeCaptureSupplyProjection.read(cells,reg,nativeStock));
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 public static final class Proof{
  private final Mark mark;private final String file;private final NativeCaptureThrowCorrelation.Mark correlation;
  private Proof(Mark m,String f,NativeCaptureThrowCorrelation.Mark c){mark=m;file=f;correlation=c;}
  public byte[] canonical(){return wire(mark,file);}
  public byte[] throwCorrelationCanonical(){return correlation==null?null:NativeCaptureThrowCorrelation.wire(correlation,file,FinalPhysicalStageScope.digest(canonical()));}
 }
 static Proof readback(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> oldStock,AttachmentType<NativeCaptureBarterReceipt.Mark> oldBarter,Frozen frozen)throws Exception{
  return readback(t,type,oldStock,oldBarter,null,frozen);
 }
 static Proof readback(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> oldStock,AttachmentType<NativeCaptureBarterReceipt.Mark> oldBarter,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType,Frozen frozen)throws Exception{
  if(!exact(t)||"ball_throw".equals(t.mark.transition.action()))return null;
  return readbackBoth(t,type,oldStock,oldBarter,returnType,frozen,null,null);
 }
 static Proof readbackThrow(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> oldStock,AttachmentType<NativeCaptureBarterReceipt.Mark> oldBarter,Frozen frozen,NativeCaptureThrowCorrelation.Mark correlation,AttachmentType<NativeCaptureThrowCorrelation.Mark> correlationType)throws Exception{
  return readbackThrow(t,type,oldStock,oldBarter,null,frozen,correlation,correlationType);
 }
 static Proof readbackThrow(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> oldStock,AttachmentType<NativeCaptureBarterReceipt.Mark> oldBarter,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType,Frozen frozen,NativeCaptureThrowCorrelation.Mark correlation,AttachmentType<NativeCaptureThrowCorrelation.Mark> correlationType)throws Exception{
  if(!NativeCaptureThrowCorrelation.valid(correlation)||t==null||!t.mark.equals(correlation.stock())||!NativeCaptureThrowCorrelation.descriptor(correlationType))return null;
  return readbackBoth(t,type,oldStock,oldBarter,returnType,frozen,correlation,correlationType);
 }
 private static Proof readbackBoth(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> oldStock,AttachmentType<NativeCaptureBarterReceipt.Mark> oldBarter,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType,Frozen frozen,NativeCaptureThrowCorrelation.Mark correlation,AttachmentType<NativeCaptureThrowCorrelation.Mark> correlationType)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!descriptor(type)||!NativeCaptureStockReceipt.descriptor(oldStock)||!NativeCaptureBarterReceipt.descriptor(oldBarter)||frozen==null||!frozen.stillFrozen(t))return null;
  Path dir=t.directory;if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.transition.identity().owner()+".dat");
  if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>8*1024*1024)return null;
  byte[] bytes;try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
   ch.force(true);var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=before.size())return null;bytes=b.array();
  }
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}
  var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||
    !Arrays.equals(bytes,Files.readAllBytes(file))||!frozen.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));
  return sameRoot(root,t,type,oldStock,oldBarter,returnType)&&(correlation==null||correlation.equals(NativeCaptureThrowCorrelation.extract(root,correlationType,t.registry)))&&frozen.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes),correlation):null;
 }
 static byte[] wire(Mark m,String file){
  if(!valid(m)||!NativeCaptureStockReceipt.hash(file))throw new IllegalArgumentException("native v2 proof required");
  JsonObject o=NativeCaptureStockWire.mark(m.transition);o.addProperty("schema",WIRE);o.addProperty("deployment",m.deployment);o.addProperty("sharedRevision",m.sharedRevision);o.addProperty("fencePlanSha",m.fencePlanSha);o.addProperty("priorNonce",m.priorNonce);o.addProperty("creditHeadBefore",m.creditHeadBefore);o.addProperty("creditHeadAfter",m.creditHeadAfter);o.addProperty("nativeFileSha",file);
  return FinalGatherXpWire.canonical(o);
 }
 private NativeCaptureStockV2Receipt(){}
}
