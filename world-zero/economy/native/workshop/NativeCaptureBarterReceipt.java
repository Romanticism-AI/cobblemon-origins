package origins.workshop;

import com.google.gson.*;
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

/** Separate typed native barter side marker and exact two-file readback.
 * Historical capture stock v1 marker is unchanged. No attachment registration,
 * native inventory writer, active runtime, signing key or shared pair release. */
public final class NativeCaptureBarterReceipt{
 public static final String ID="origins:final_capture_barter_side_v1",WIRE="origins/capture-stock-barter-native/1";
 public record Source(String geometry,String stage,String survey,String recipe,String releasedJar){}
 public static final Source STOCK_SOURCE=new Source(FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,NativeCaptureStockReceipt.SURVEY,NativeCaptureStockReceipt.RECIPE,NativeCaptureBallStock.RELEASE);
 public record Identity(String owner,String world,String deployment,String session,String nonce,String trade,String realm,String side,String intent,String fencePlanSha,long revision,long sharedRevision,long tick,Source source){}
 public record Mark(Identity identity,String priorNonce,String beforeInventory,String afterInventory,List<Integer> creditsBefore,List<Integer> creditsAfter,List<String> stockDigests,String creditHeadBefore,String creditHeadAfter){
  public Mark{creditsBefore=List.copyOf(creditsBefore);creditsAfter=List.copyOf(creditsAfter);stockDigests=List.copyOf(stockDigests);}
 }
 static boolean hash(String x){return NativeCaptureStockReceipt.hash(x);}
 static boolean valid(Identity i){
  return i!=null&&NativeCaptureStockReceipt.uuid(i.owner)&&NativeCaptureStockReceipt.uuid(i.world)&&NativeCaptureStockReceipt.uuid(i.deployment)&&
    NativeCaptureStockReceipt.uuid(i.session)&&NativeCaptureStockReceipt.uuid(i.nonce)&&NativeCaptureStockReceipt.uuid(i.trade)&&
    new HashSet<>(List.of(i.owner,i.world,i.deployment,i.session,i.nonce,i.trade)).size()==6&&Set.of("Articuno","Zapdos","Moltres").contains(i.realm)&&
    Set.of("apricorn","metal").contains(i.side)&&hash(i.intent)&&hash(i.fencePlanSha)&&i.revision>=2&&i.sharedRevision>=1&&i.tick>=0&&STOCK_SOURCE.equals(i.source);
 }
 static NativeCaptureCreditHead.Head beforeHead(Mark m){
  var i=m.identity;return new NativeCaptureCreditHead.Head(i.owner,i.world,i.realm,i.revision-1,m.priorNonce,m.creditsBefore,m.stockDigests);
 }
 static NativeCaptureCreditHead.Head afterHead(Mark m){
  var i=m.identity;return new NativeCaptureCreditHead.Head(i.owner,i.world,i.realm,i.revision,i.nonce,m.creditsAfter,m.stockDigests);
 }
 public static boolean valid(Mark m){
  if(m==null||!valid(m.identity)||!NativeCaptureStockReceipt.uuid(m.priorNonce)||m.identity.nonce.equals(m.priorNonce)||
     !hash(m.beforeInventory)||!hash(m.afterInventory)||m.beforeInventory.equals(m.afterInventory)||
     !NativeCaptureSupplyProjection.credits(m.creditsBefore)||!NativeCaptureSupplyProjection.credits(m.creditsAfter)||m.stockDigests.size()!=4||m.stockDigests.stream().distinct().count()!=4||!m.stockDigests.stream().allMatch(NativeCaptureBarterReceipt::hash)||
     !hash(m.creditHeadBefore)||!hash(m.creditHeadAfter))return false;
  int d=m.identity.side.equals("apricorn")?-1:1;
  if((long)m.creditsBefore.get(0)+4*d!=m.creditsAfter.get(0)||(long)m.creditsBefore.get(2)-d!=m.creditsAfter.get(2)||
     !m.creditsBefore.get(1).equals(m.creditsAfter.get(1))||!m.creditsBefore.get(3).equals(m.creditsAfter.get(3)))return false;
  return m.creditHeadBefore.equals(NativeCaptureCreditHead.digest(beforeHead(m)))&&m.creditHeadAfter.equals(NativeCaptureCreditHead.digest(afterHead(m)));
 }
 static boolean previous(Mark next,String independentlyDurableHead,NativeCaptureStockReceipt.Mark stock,Mark barter){
  return previous(next,independentlyDurableHead,stock,barter,null);
 }
 static boolean previous(Mark next,String independentlyDurableHead,NativeCaptureStockReceipt.Mark stock,Mark barter,NativeCaptureStockV2Receipt.Mark v2){
  return previous(next,independentlyDurableHead,stock,barter,v2,null);
 }
 static boolean previous(Mark next,String independentlyDurableHead,NativeCaptureStockReceipt.Mark stock,Mark barter,NativeCaptureStockV2Receipt.Mark v2,NativeCaptureStockReturnReceipt.Mark returned){
  if(!valid(next)||!next.creditHeadBefore.equals(independentlyDurableHead))return false;
  var head=NativeCaptureCreditHead.exactAll(independentlyDurableHead,stock,barter,v2,returned);
  return beforeHead(next).equals(head);
 }
 static boolean pair(Mark a,Mark b){
  if(!valid(a)||!valid(b))return false;
  var x=a.identity;var y=b.identity;
  return x.side.equals("apricorn")&&y.side.equals("metal")&&x.world.equals(y.world)&&x.deployment.equals(y.deployment)&&x.trade.equals(y.trade)&&
   x.realm.equals(y.realm)&&x.intent.equals(y.intent)&&x.tick==y.tick&&a.stockDigests.equals(b.stockDigests)&&!x.fencePlanSha.equals(y.fencePlanSha)&&
   new HashSet<>(List.of(x.owner,x.session,x.nonce,y.owner,y.session,y.nonce,x.world,x.deployment,x.trade)).size()==9;
 }
 static final Codec<Source> SOURCE=RecordCodecBuilder.create(x->x.group(
  Codec.STRING.fieldOf("geometry").forGetter(Source::geometry),Codec.STRING.fieldOf("stage").forGetter(Source::stage),Codec.STRING.fieldOf("survey").forGetter(Source::survey),
  Codec.STRING.fieldOf("recipe").forGetter(Source::recipe),Codec.STRING.fieldOf("released_jar").forGetter(Source::releasedJar)).apply(x,Source::new));
 static final Codec<Identity> IDENTITY=RecordCodecBuilder.<Identity>create(x->x.group(
  Codec.STRING.fieldOf("owner").forGetter(Identity::owner),Codec.STRING.fieldOf("world").forGetter(Identity::world),Codec.STRING.fieldOf("deployment").forGetter(Identity::deployment),
  Codec.STRING.fieldOf("session").forGetter(Identity::session),Codec.STRING.fieldOf("nonce").forGetter(Identity::nonce),Codec.STRING.fieldOf("trade").forGetter(Identity::trade),
  Codec.STRING.fieldOf("realm").forGetter(Identity::realm),Codec.STRING.fieldOf("side").forGetter(Identity::side),Codec.STRING.fieldOf("intent").forGetter(Identity::intent),
  Codec.STRING.fieldOf("fence_plan_sha").forGetter(Identity::fencePlanSha),Codec.LONG.fieldOf("revision").forGetter(Identity::revision),Codec.LONG.fieldOf("shared_revision").forGetter(Identity::sharedRevision),
  Codec.LONG.fieldOf("tick").forGetter(Identity::tick),SOURCE.fieldOf("source").forGetter(Identity::source)).apply(x,Identity::new)).validate(v->valid(v)?DataResult.success(v):DataResult.error(()->"invalid capture barter side identity"));
 public static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(
  IDENTITY.fieldOf("identity").forGetter(Mark::identity),Codec.STRING.fieldOf("prior_nonce").forGetter(Mark::priorNonce),
  Codec.STRING.fieldOf("before_inventory").forGetter(Mark::beforeInventory),Codec.STRING.fieldOf("after_inventory").forGetter(Mark::afterInventory),
  Codec.INT.listOf().fieldOf("credits_before").forGetter(Mark::creditsBefore),Codec.INT.listOf().fieldOf("credits_after").forGetter(Mark::creditsAfter),
  Codec.STRING.listOf().fieldOf("stock_digests").forGetter(Mark::stockDigests),Codec.STRING.fieldOf("head_before").forGetter(Mark::creditHeadBefore),Codec.STRING.fieldOf("head_after").forGetter(Mark::creditHeadAfter)).apply(x,Mark::new)).validate(v->valid(v)?DataResult.success(v):DataResult.error(()->"invalid capture barter side marker"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> t,class_7225.class_7874 reg){
  if(root==null||!descriptor(t)||reg==null||!root.method_10573("fabric:attachments",10))return null;
  var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
  var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
  var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object m=data==null?null:data.get(t);return m instanceof Mark v&&valid(v)?v:null;
 }
 static Map<String,String> stock(Mark m){
  Map<String,String> s=new TreeMap<>();for(int k=0;k<4;k++)s.put(NativeCaptureSupplyProjection.ITEMS.get(k),m.stockDigests.get(k));return Map.copyOf(s);
 }
 record SideTicket(Mark mark,NativeCaptureBarterProjection.Side projection,String independentPriorHead,NativeCaptureStockReceipt.Mark priorStock,Mark priorBarter,NativeCaptureStockV2Receipt.Mark priorV2,NativeCaptureStockReturnReceipt.Mark priorReturn){
  SideTicket(Mark mark,NativeCaptureBarterProjection.Side projection,String independentPriorHead,NativeCaptureStockReceipt.Mark priorStock,Mark priorBarter,NativeCaptureStockV2Receipt.Mark priorV2){this(mark,projection,independentPriorHead,priorStock,priorBarter,priorV2,null);}
 }
 record Ticket(SideTicket apricorn,SideTicket metal,Path directory,class_7225.class_7874 registry,Thread nativeThread){}
 interface JointFrozen{boolean bothStillFrozen(Ticket t);}
 static boolean exactSide(SideTicket t){
  if(t==null||!valid(t.mark)||t.projection==null||!previous(t.mark,t.independentPriorHead,t.priorStock,t.priorBarter,t.priorV2,t.priorReturn))return false;
  var m=t.mark;var s=t.projection;
  return m.identity.owner.equals(s.owner())&&m.creditsBefore.equals(s.creditsBefore())&&m.creditsAfter.equals(s.creditsAfter())&&
    m.beforeInventory.equals(NativeCaptureStockReceipt.inventoryDigest(s.before()))&&m.afterInventory.equals(NativeCaptureStockReceipt.inventoryDigest(s.after()));
 }
 static boolean exactTicket(Ticket t){
  return t!=null&&exactSide(t.apricorn)&&exactSide(t.metal)&&pair(t.apricorn.mark,t.metal.mark)&&
   NativeCaptureBarterProjection.valid(new NativeCaptureBarterProjection.Plan(t.apricorn.mark.identity.world,t.apricorn.mark.identity.trade,t.apricorn.projection,t.metal.projection),stock(t.apricorn.mark));
 }
 static boolean sameRoot(class_2487 root,SideTicket side,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> historicalType,AttachmentType<NativeCaptureStockV2Receipt.Mark> v2Type,class_7225.class_7874 reg){
  return sameRoot(root,side,type,historicalType,v2Type,null,reg);
 }
 static boolean sameRoot(class_2487 root,SideTicket side,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> historicalType,AttachmentType<NativeCaptureStockV2Receipt.Mark> v2Type,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType,class_7225.class_7874 reg){
  if(!exactSide(side)||root==null||(returnType==null?side.priorReturn!=null||root.method_10562("fabric:attachments").method_10573(NativeCaptureStockReturnReceipt.ID,10):!NativeCaptureStockReturnReceipt.descriptor(returnType)||!Objects.equals(side.priorReturn,NativeCaptureStockReturnReceipt.extract(root,returnType,reg)))||!descriptor(type)||!NativeCaptureStockReceipt.descriptor(historicalType)||!NativeCaptureStockV2Receipt.descriptor(v2Type)||reg==null)return false;
  var m=side.mark;var p=side.projection;
  var nativeStock=NativeCaptureBallStock.fingerprints(reg);if(nativeStock==null||!nativeStock.equals(stock(m))||
   root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!m.identity.owner.equals(root.method_25926("UUID").toString())||!m.equals(extract(root,type,reg))||
   !Objects.equals(side.priorStock,NativeCaptureStockReceipt.extract(root,historicalType,reg))||!Objects.equals(side.priorV2,NativeCaptureStockV2Receipt.extract(root,v2Type,reg)))return false;
  String offer=m.identity.side.equals("apricorn")?NativeCaptureBallStock.APR:NativeCaptureBallStock.METAL,receive=m.identity.side.equals("apricorn")?NativeCaptureBallStock.METAL:NativeCaptureBallStock.APR;
  if(!Objects.equals(p.after(),NativeCaptureBarterProjection.expected(p,offer,offer.equals(NativeCaptureBallStock.APR)?4:1,receive,receive.equals(NativeCaptureBallStock.APR)?4:1,nativeStock)))return false;
  try{
   if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;
   var cells=new class_1799[41];Arrays.fill(cells,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);
   for(var e:list){
    if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;
    int raw=Byte.toUnsignedInt(n.method_10571("Slot")),i=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;
    if(i<0||seen[i])return false;seen[i]=true;cells[i]=class_1799.field_24671.parse(ops,n).getOrThrow();if(cells[i].method_7960())return false;
   }
   return p.after().equals(NativeCaptureSupplyProjection.read(cells,reg,nativeStock));
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 private record FileRead(byte[] raw,BasicFileAttributes metadata,Path file){}
 private static FileRead read(Path dir,String owner)throws Exception{
  Path file=dir.resolve(owner+".dat");
  if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>8*1024*1024)return null;
  byte[] bytes;try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){
   ch.force(true);var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=before.size())return null;bytes=b.array();
  }
  var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  return before.fileKey().equals(after.fileKey())&&before.size()==after.size()&&before.lastModifiedTime().equals(after.lastModifiedTime())?new FileRead(bytes,after,file):null;
 }
 private static boolean unchanged(FileRead f)throws Exception{
  if(f==null||!f.file.toRealPath().equals(f.file)||!Integer.valueOf(1).equals(Files.getAttribute(f.file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;
  var a=Files.readAttributes(f.file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  return f.metadata.fileKey().equals(a.fileKey())&&f.metadata.size()==a.size()&&f.metadata.lastModifiedTime().equals(a.lastModifiedTime())&&Arrays.equals(f.raw,Files.readAllBytes(f.file));
 }
 public static final class JointProof{
  private final Mark apricorn,metal;private final String apricornFile,metalFile;
  private JointProof(Mark a,Mark m,String af,String mf){apricorn=a;metal=m;apricornFile=af;metalFile=mf;}
  public byte[] apricornWire(){return wire(apricorn,apricornFile);}
  public byte[] metalWire(){return wire(metal,metalFile);}
 }
 /** Two distinct actual durable player files while both shared owner freezes
  * remain. No partial proof object even when one save exists. */
 static JointProof readback(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> historicalType,AttachmentType<NativeCaptureStockV2Receipt.Mark> v2Type,JointFrozen frozen)throws Exception{
  return readback(t,type,historicalType,v2Type,null,frozen);
 }
 static JointProof readback(Ticket t,AttachmentType<Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> historicalType,AttachmentType<NativeCaptureStockV2Receipt.Mark> v2Type,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType,JointFrozen frozen)throws Exception{
  if(!exactTicket(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!descriptor(type)||!NativeCaptureStockReceipt.descriptor(historicalType)||!NativeCaptureStockV2Receipt.descriptor(v2Type)||frozen==null||!frozen.bothStillFrozen(t))return null;
  Path dir=t.directory;if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  var a=read(dir,t.apricorn.mark.identity.owner);var b=read(dir,t.metal.mark.identity.owner);
  if(a==null||b==null||a.metadata.fileKey().equals(b.metadata.fileKey())||!frozen.bothStillFrozen(t))return null;
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}
  if(!unchanged(a)||!unchanged(b)||!frozen.bothStillFrozen(t))return null;
  var ar=class_2507.method_10629(new ByteArrayInputStream(a.raw),class_2505.method_53899(8*1024*1024));var br=class_2507.method_10629(new ByteArrayInputStream(b.raw),class_2505.method_53899(8*1024*1024));
  if(!sameRoot(ar,t.apricorn,type,historicalType,v2Type,returnType,t.registry)||!sameRoot(br,t.metal,type,historicalType,v2Type,returnType,t.registry)||!unchanged(a)||!unchanged(b)||!frozen.bothStillFrozen(t))return null;
  String af=FinalPhysicalStageScope.digest(a.raw),bf=FinalPhysicalStageScope.digest(b.raw);
  return af.equals(bf)?null:new JointProof(t.apricorn.mark,t.metal.mark,af,bf);
 }
 /** Only private JointProof exposes this as actual native evidence. Package
  * fixture may compare canonical fields without ever constructing a proof. */
 static byte[] wire(Mark m,String nativeFileSha){
  if(!valid(m)||!hash(nativeFileSha))throw new IllegalArgumentException("invalid native barter side wire");
  var i=m.identity;var s=i.source;var o=new JsonObject();o.addProperty("schema",WIRE);o.addProperty("stage",s.stage);o.addProperty("geometry",s.geometry);o.addProperty("survey",s.survey);o.addProperty("recipe",s.recipe);o.addProperty("releasedJar",s.releasedJar);
  o.addProperty("intent",i.intent);o.addProperty("trade",i.trade);o.addProperty("side",i.side);o.addProperty("world",i.world);o.addProperty("realm",i.realm);o.addProperty("owner",i.owner);o.addProperty("session",i.session);o.addProperty("nonce",i.nonce);
  o.addProperty("deployment",i.deployment);o.addProperty("sharedRevision",i.sharedRevision);o.addProperty("fencePlanSha",i.fencePlanSha);o.addProperty("revision",i.revision);o.addProperty("tick",i.tick);o.addProperty("priorNonce",m.priorNonce);
  o.addProperty("creditHeadBefore",m.creditHeadBefore);o.addProperty("creditHeadAfter",m.creditHeadAfter);o.addProperty("beforeInventory",m.beforeInventory);o.addProperty("afterInventory",m.afterInventory);
  var cb=new JsonArray();m.creditsBefore.forEach(cb::add);o.add("creditsBefore",cb);var ca=new JsonArray();m.creditsAfter.forEach(ca::add);o.add("creditsAfter",ca);var d=new JsonArray();m.stockDigests.forEach(d::add);o.add("stockDigests",d);o.addProperty("nativeFileSha",nativeFileSha);
  return FinalGatherXpWire.canonical(o);
 }
 private NativeCaptureBarterReceipt(){}
}
