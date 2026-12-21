package origins.workshop;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.ByteArrayInputStream;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.lang.reflect.Method;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;
/** OFF private current field inventory + authoritative wear/effect marker on same native player file. */
final class FieldUseFabricReceipt{
 static final String ID="origins:current_field_use_receipt";
 static final int LIMIT=8*1024*1024;
 record Wear(String key,String owner,String world,String serial,String nativeUnit,String issuer,int uses){}
 record Mark(String stage,String owner,String world,String nonce,long revision,String before,String after,List<Wear> wear,long speedUntil){Mark{wear=List.copyOf(wear);}}
 static boolean uuid(String s){try{return WorkshopNativeProjection.uuid(UUID.fromString(s))&&UUID.fromString(s).toString().equals(s);}catch(RuntimeException e){return false;}}
 static boolean valid(Wear w){return w!=null&&Set.of("owze_dur","owrh_uses2","owrh_uses3").contains(w.key)&&uuid(w.owner)&&uuid(w.world)&&uuid(w.serial)&&WorkshopNativeProjection.hash(w.nativeUnit)&&WorkshopNativeProjection.hash(w.issuer)&&w.uses>=0&&w.uses<=12;}
 static final Codec<Wear> WEAR=RecordCodecBuilder.<Wear>create(x->x.group(Codec.STRING.fieldOf("key").forGetter(Wear::key),Codec.STRING.fieldOf("owner").forGetter(Wear::owner),Codec.STRING.fieldOf("world").forGetter(Wear::world),Codec.STRING.fieldOf("serial").forGetter(Wear::serial),Codec.STRING.fieldOf("native_unit_sha").forGetter(Wear::nativeUnit),Codec.STRING.fieldOf("issued_receipt_sha").forGetter(Wear::issuer),Codec.INT.fieldOf("uses").forGetter(Wear::uses)).apply(x,Wear::new)).validate(v->valid(v)?DataResult.success(v):DataResult.error(()->"invalid field wear"));
 static boolean valid(Mark m){return m!=null&&WorkshopNativeProjection.PHYSICAL_STAGE.equals(m.stage)&&uuid(m.owner)&&uuid(m.world)&&uuid(m.nonce)&&m.revision>0&&WorkshopNativeProjection.hash(m.before)&&WorkshopNativeProjection.hash(m.after)&&m.speedUntil>=0&&m.wear.size()<=3&&m.wear.stream().allMatch(w->valid(w)&&w.owner.equals(m.owner)&&w.world.equals(m.world))&&m.wear.stream().map(Wear::key).distinct().count()==m.wear.size();}
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(Codec.STRING.fieldOf("stage").forGetter(Mark::stage),Codec.STRING.fieldOf("owner").forGetter(Mark::owner),Codec.STRING.fieldOf("world").forGetter(Mark::world),Codec.STRING.fieldOf("nonce").forGetter(Mark::nonce),Codec.LONG.fieldOf("revision").forGetter(Mark::revision),Codec.STRING.fieldOf("before").forGetter(Mark::before),Codec.STRING.fieldOf("after").forGetter(Mark::after),WEAR.listOf().fieldOf("wear").forGetter(Mark::wear),Codec.LONG.fieldOf("speed_until").forGetter(Mark::speedUntil)).apply(x,Mark::new)).validate(v->valid(v)?DataResult.success(v):DataResult.error(()->"invalid field marker"));
 record Ticket(FieldUseNativeProjection.Plan plan,Mark mark,Path directory,class_7225.class_7874 registry,Thread game){}
 record Proof(String fileSha,Mark mark){}
 interface Host{
  boolean frozen(class_3218 w,class_3222 p,FieldUseNativeProjection.Plan plan,Mark next);
  Path directory(class_3218 w);
  boolean frozenTicket(Ticket t);
  /** Independent exact previous authoritative field state, including fresh enrollment if no marker. */
  boolean previous(class_3218 w,class_3222 p,Mark prior,Mark next);
 }
 private final Host host;private final AttachmentType<Mark> type;private final Method save;
 private FieldUseFabricReceipt(Host h,AttachmentType<Mark> t,Method s){host=h;type=t;save=s;}
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&t.identifier().toString().equals(ID)&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static FieldUseFabricReceipt explicitReview(boolean enabled,Host h,AttachmentType<Mark> t)throws ReflectiveOperationException{
  if(!enabled)return new FieldUseFabricReceipt(null,null,null);if(h==null||!descriptor(t))throw new IllegalArgumentException("exact field attachment authority missing");
  var s=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(s.getReturnType()!=Void.TYPE||!s.trySetAccessible())throw new IllegalStateException("native save ABI");return new FieldUseFabricReceipt(h,t,s);
 }
 static Mark extract(class_2487 root,AttachmentType<Mark> t,class_7225.class_7874 reg){
  if(root==null||!descriptor(t)||reg==null||!root.method_10573("fabric:attachments",10))return null;
  var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);
  var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object m=data==null?null:data.get(t);return m instanceof Mark v&&valid(v)?v:null;
 }
 static class_2487 fixture(class_2487 root,Mark m,AttachmentType<Mark> t,class_7225.class_7874 reg){
  var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(t,m);var encoded=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(encoded,reg,map);
  var copy=root.method_10553();var retained=copy.method_10562("fabric:attachments");retained.method_10566(ID,encoded.method_10562("fabric:attachments").method_10580(ID));copy.method_10566("fabric:attachments",retained);if(!m.equals(extract(copy,t,reg)))throw new IllegalStateException("field fixture marker");return copy;
 }
 static boolean matches(FieldUseNativeProjection.Plan p,Mark m){return FieldUseNativeProjection.valid(p)&&valid(m)&&m.owner.equals(p.owner().toString())&&m.nonce.equals(p.nonce().toString())&&m.before.equals(p.beforeSha())&&m.after.equals(p.afterSha())&&(p.effectTicks()>0?m.speedUntil==p.tick()+p.effectTicks():m.wear.stream().anyMatch(t->t.key.equals(p.key().equals("frostiron_brace")?"owze_dur":p.key().equals("stormfern_wrap")?"owrh_uses2":"owrh_uses3")&&t.uses==p.wearAfter()&&t.nativeUnit.equals(p.mainDigest())));}
 static boolean inventory(class_2487 root,FieldUseNativeProjection.Plan p,class_7225.class_7874 reg){
  if(root==null||!root.method_25928("UUID")||!root.method_25926("UUID").equals(p.owner())||!root.method_10573("Inventory",9)||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=p.selected())return false;
  try{
   if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;
   var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);
   for(var element:list){if(!(element instanceof class_2487 slot)||!slot.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(slot.method_10571("Slot"));int i=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(i<0||seen[i])return false;seen[i]=true;slots[i]=class_1799.field_24671.parse(ops,slot).getOrThrow();if(slots[i].method_7960())return false;}
   if(!p.after().equals(WorkshopNativeProjection.read(slots,reg)))return false;
   if(p.effectTicks()==0)return true;
   if(!(root.method_10580("active_effects") instanceof class_2499 effects))return false;int speed=0;
   for(var e:effects){var effect=class_1293.field_48821.parse(ops,e).getOrThrow();if(effect.method_5579().equals(class_1294.field_5904)){if(!effect.equals(FieldUseNativeProjection.speed(p)))return false;speed++;}}
   return speed==1;
  }catch(RuntimeException|LinkageError e){return false;}
 }
 static Proof readback(Path dir,FieldUseNativeProjection.Plan p,Mark m,AttachmentType<Mark> t,class_7225.class_7874 reg)throws Exception{
  if(!matches(p,m)||!descriptor(t)||dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  var file=dir.resolve(p.owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var attrs=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(attrs.fileKey()==null||attrs.size()<1||attrs.size()>LIMIT)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)attrs.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=attrs.size())return null;bytes=b.array();}
  try(var ch=FileChannel.open(dir,StandardOpenOption.READ)){ch.force(true);}
  var next=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!attrs.fileKey().equals(next.fileKey())||attrs.size()!=next.size()||!attrs.lastModifiedTime().equals(next.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file)))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(LIMIT));if(root.method_10550("DataVersion")!=3955||!m.equals(extract(root,t,reg))||!inventory(root,p,reg))return null;
  return new Proof(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)),m);
 }
 Ticket begin(class_3218 w,class_3222 p,FieldUseNativeProjection.Plan plan,Mark next){
  if(host==null||w==null||p==null||!matches(plan,next))return null;
  try{var server=w.method_8503();if(!server.method_18854()||p.method_37908()!=w||!p.method_5667().equals(plan.owner())||server.method_3760().method_14602(plan.owner())!=p||!host.frozen(w,p,plan,next)||!(p instanceof AttachmentTarget target))return null;
   var previous=target.getAttached(type);if(previous!=null&&(!valid(previous)||!previous.owner.equals(next.owner)||!previous.world.equals(next.world)||previous.revision+1!=next.revision||previous.nonce.equals(next.nonce)))return null;
   if(!host.previous(w,p,previous,next))return null;Path directory=host.directory(w);if(directory==null||!directory.isAbsolute()||!directory.equals(directory.normalize())||!"playerdata".equals(directory.getFileName().toString()))return null;
   var inv=p.method_31548();var items=new class_1799[41];for(int i=0;i<41;i++)items[i]=inv.method_5438(i);if(inv.field_7545!=plan.selected()||!plan.after().equals(WorkshopNativeProjection.read(items,w.method_30349())))return null;
   target.setAttached(type,next);if(!next.equals(target.getAttached(type)))return null;save.invoke(server.method_3760(),p);
   return host.frozen(w,p,plan,next)?new Ticket(plan,next,directory,w.method_30349(),Thread.currentThread()):null;
  }catch(Exception|LinkageError e){return null;}
 }
 Proof verifyOffThread(Ticket t){
  if(host==null||t==null||Thread.currentThread()==t.game||!host.frozenTicket(t))return null;
  try{var p=readback(t.directory,t.plan,t.mark,type,t.registry);return host.frozenTicket(t)?p:null;}catch(Exception|LinkageError e){return null;}
 }
}
