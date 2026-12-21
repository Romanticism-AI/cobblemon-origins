package origins.workshop;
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
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_2509;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;
/** Same current field wear attachment for native gathering output. No stage migration or registered host. */
final class NativeGatherFabricReceipt{
 record Intent(NativeGatherProjection.Plan plan,FieldUseFabricReceipt.Mark mark){}
 record Ticket(Intent intent,Path directory,class_7225.class_7874 registry,Thread game){}
 record Proof(String fileSha,FieldUseFabricReceipt.Mark mark){}
 interface Host{
  boolean frozen(class_3218 w,class_3222 p,Intent i);
  boolean previous(class_3218 w,class_3222 p,FieldUseFabricReceipt.Mark prior,Intent i);
  Path directory(class_3218 w);
  boolean frozenTicket(Ticket t);
 }
 private final Host host;private final AttachmentType<FieldUseFabricReceipt.Mark> type;private final Method save;
 private NativeGatherFabricReceipt(Host h,AttachmentType<FieldUseFabricReceipt.Mark> t,Method s){host=h;type=t;save=s;}
 static NativeGatherFabricReceipt explicitReview(boolean enabled,Host h,AttachmentType<FieldUseFabricReceipt.Mark> t)throws ReflectiveOperationException{
  if(!enabled)return new NativeGatherFabricReceipt(null,null,null);if(h==null||!FieldUseFabricReceipt.descriptor(t))throw new IllegalArgumentException("exact current attachment required");var s=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(s.getReturnType()!=Void.TYPE||!s.trySetAccessible())throw new IllegalStateException("native save ABI");return new NativeGatherFabricReceipt(h,t,s);
 }
 static boolean matches(Intent i){
  if(i==null||!NativeGatherProjection.valid(i.plan)||!FieldUseFabricReceipt.valid(i.mark)||!i.plan.stage().equals(WorkshopNativeProjection.PHYSICAL_STAGE)||!i.mark.stage().equals(i.plan.stage())||!i.mark.owner().equals(i.plan.owner().toString())||!i.mark.nonce().equals(i.plan.nonce().toString()))return false;
  String key=i.plan.site().realm==1?"owze_dur":"owrh_uses3";return i.mark.wear().stream().anyMatch(w->w.key().equals(key)&&w.uses()==i.plan.wearAfter()&&w.nativeUnit().equals(i.plan.toolDigest()));
 }
 static boolean inventory(class_2487 root,NativeGatherProjection.Plan p,class_7225.class_7874 reg){
  if(root==null||!root.method_25928("UUID")||!root.method_25926("UUID").equals(p.owner())||!root.method_10573("Inventory",9)||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=p.selected())return false;
  try{
   if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);
   for(var element:list){if(!(element instanceof class_2487 slot)||!slot.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(slot.method_10571("Slot"));int n=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(n<0||seen[n])return false;seen[n]=true;slots[n]=class_1799.field_24671.parse(ops,slot).getOrThrow();if(slots[n].method_7960())return false;}
   return p.after().equals(WorkshopNativeProjection.read(slots,reg));
  }catch(RuntimeException|LinkageError e){return false;}
 }
 static Proof readback(Path dir,Intent i,AttachmentType<FieldUseFabricReceipt.Mark> t,class_7225.class_7874 reg)throws Exception{
  if(!matches(i)||!FieldUseFabricReceipt.descriptor(t)||dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  var file=dir.resolve(i.plan.owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var attrs=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(attrs.fileKey()==null||attrs.size()<1||attrs.size()>FieldUseFabricReceipt.LIMIT)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)attrs.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=attrs.size())return null;bytes=b.array();}
  try(var ch=FileChannel.open(dir,StandardOpenOption.READ)){ch.force(true);}
  var next=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!attrs.fileKey().equals(next.fileKey())||attrs.size()!=next.size()||!attrs.lastModifiedTime().equals(next.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file)))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(FieldUseFabricReceipt.LIMIT));
  if(root.method_10550("DataVersion")!=3955||!i.mark.equals(FieldUseFabricReceipt.extract(root,t,reg))||!inventory(root,i.plan,reg))return null;
  return new Proof(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)),i.mark);
 }
 Ticket begin(class_3218 w,class_3222 player,Intent i){
  if(host==null||w==null||player==null||!matches(i))return null;
  try{var server=w.method_8503();var p=i.plan;var m=i.mark;if(!server.method_18854()||player.method_37908()!=w||!player.method_5667().equals(p.owner())||server.method_3760().method_14602(p.owner())!=player||!host.frozen(w,player,i)||!(player instanceof AttachmentTarget target))return null;
   var prior=target.getAttached(type);if(prior==null||!FieldUseFabricReceipt.valid(prior)||!prior.stage().equals(m.stage())||!prior.owner().equals(m.owner())||!prior.world().equals(m.world())||prior.revision()+1!=m.revision()||prior.nonce().equals(m.nonce())||prior.speedUntil()!=m.speedUntil()||!host.previous(w,player,prior,i))return null;
   String wear=p.site().realm==1?"owze_dur":"owrh_uses3";var expected=new ArrayList<FieldUseFabricReceipt.Wear>();boolean found=false;
   for(var old:prior.wear()){if(old.key().equals(wear)){if(found||old.uses()!=p.wearBefore()||!old.nativeUnit().equals(p.toolDigest()))return null;found=true;expected.add(new FieldUseFabricReceipt.Wear(old.key(),old.owner(),old.world(),old.serial(),old.nativeUnit(),old.issuer(),p.wearAfter()));}else expected.add(old);}
   if(!found||!expected.equals(m.wear()))return null;var inv=player.method_31548();var items=new class_1799[41];for(int n=0;n<41;n++)items[n]=inv.method_5438(n);
   if(inv.field_7545!=p.selected()||!p.after().equals(WorkshopNativeProjection.read(items,w.method_30349())))return null;
   Path d=host.directory(w);if(d==null||!d.isAbsolute()||!d.equals(d.normalize())||!"playerdata".equals(d.getFileName().toString()))return null;
   target.setAttached(type,m);if(!m.equals(target.getAttached(type)))return null;save.invoke(server.method_3760(),player);return host.frozen(w,player,i)?new Ticket(i,d,w.method_30349(),Thread.currentThread()):null;
  }catch(Exception|LinkageError e){return null;}
 }
 Proof verifyOffThread(Ticket t){if(host==null||t==null||Thread.currentThread()==t.game||!host.frozenTicket(t))return null;try{var p=readback(t.directory,t.intent,type,t.registry);return host.frozenTicket(t)?p:null;}catch(Exception|LinkageError e){return null;}}
}
