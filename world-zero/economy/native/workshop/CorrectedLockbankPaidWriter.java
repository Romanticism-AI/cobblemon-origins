package origins.workshop;
import java.io.ByteArrayInputStream;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_7225;
import net.minecraft.class_9015;
/** OFF exact native two slot clay and paid tool wear writer. */
final class CorrectedLockbankPaidWriter{
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 record Ticket(CorrectedLockbankPaidReceipt.Mark mark,List<WorkshopNativeProjection.Cell> before,CorrectedLockbankPaidReceipt.Mark prior,Path directory,class_7225.class_7874 registry,Thread nativeThread){Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));}}
 interface Host{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Native independently authenticated current earned ingredient custody, source and fresh trigger/court/leave-count; one shared HARVEST STARTED exact plan. */
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t,String runtime);
  Path directory(class_3218 w);
  boolean stillFrozen(Ticket t);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final Host host;private final AttachmentType<CorrectedLockbankPaidReceipt.Mark> type;private final Method save;
 private CorrectedLockbankPaidWriter(Host h,AttachmentType<CorrectedLockbankPaidReceipt.Mark> t,Method s){host=h;type=t;save=s;}
 static CorrectedLockbankPaidWriter explicitReview(boolean enabled,Host h,AttachmentType<CorrectedLockbankPaidReceipt.Mark> t)throws ReflectiveOperationException{
  if(!enabled)return new CorrectedLockbankPaidWriter(null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved corrected native Lockbank clay runtime");if(h==null||!CorrectedLockbankPaidReceipt.descriptor(t))throw new IllegalArgumentException("exact distinct Lockbank clay marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");return new CorrectedLockbankPaidWriter(h,t,m);
 }
 static CorrectedLockbankPaidWriter composed(CorrectedProfessionEconomyUnit.Seat seat,Host h,AttachmentType<CorrectedLockbankPaidReceipt.Mark> t)throws ReflectiveOperationException{
  if(seat==null||!seat.current())return null;
  if(h==null||!CorrectedLockbankPaidReceipt.descriptor(t))throw new IllegalArgumentException("exact distinct Lockbank clay marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");var writer=new CorrectedLockbankPaidWriter(h,t,m);writer.composition=seat;return writer;

 }

 static boolean exact(Ticket t){return t!=null&&CorrectedLockbankPaidReceipt.previous(t.prior,t.mark)&&t.before.size()==41&&t.mark.inventoryBefore().equals(FinalGatherXpReceipt.inventoryDigest(t.before));}
 static boolean oldOff(class_3218 w){return NativeGatherCallback.score(w,class_9015.method_55422("#build"),"owz_state")==0&&NativeGatherCallback.score(w,class_9015.method_55422("#zapdos"),"owxg_gate")==0;}
 static boolean shape(class_3218 w){
  int[][] xyz={{1397,66,318},{1398,66,318},{1398,67,318},{1398,68,318},{1397,67,318}};String[] keys={"clay","andesite","air","air","air"};
  for(int n=0;n<xyz.length;n++){int[] v=xyz[n];if(!w.method_8398().method_12123(v[0]>>4,v[2]>>4)||!("minecraft:"+keys[n]).equals(net.minecraft.class_7923.field_41175.method_10221(w.method_8320(new net.minecraft.class_2338(v[0],v[1],v[2])).method_26204()).toString()))return false;}return true;
 }
 private boolean prior(AttachmentTarget a,Ticket t){return Objects.equals(a.getAttached(type),t.prior)&&CorrectedLockbankPaidReceipt.previous(a.getAttached(type),t.mark);}
 private static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return a;}
 static boolean near(WorkshopAdmission.Realm r,double x,double y,double z){double dx=x-r.sx,dy=y-r.sy,dz=z-r.sz;double dist=dx*dx+dy*dy+dz*dz;return Double.isFinite(dist)&&dist<=1.25*1.25;}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var i=t.mark.identity();var server=w.method_8503();var owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5667().equals(owner)||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||!oldOff(w)||!shape(w)||!NativeGatherCallback.close(p.method_23317()-1398.5,p.method_23318()-67,p.method_23321()-318.5,.79)||NativeGatherCallback.score(w,p,"owz_realm")!=2||NativeGatherCallback.score(w,p,"owpa_home")!=2||NativeGatherCallback.score(w,p,"owzp_lv")<3||NativeGatherCallback.score(w,p,"owzp_lv")>10||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   var marker=w.method_14190(UUID.fromString(i.marker()));if(!(marker instanceof net.minecraft.class_8150 m)||!m.method_5805()||!m.method_5752().equals(Set.of("owln.corrected.lockbank"))||!NativeGatherCallback.close(m.method_23317()-1398.13,m.method_23318()-67,m.method_23321()-318.5,.04)||!p.method_6057(m))return null;String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!(composition==null?runtime.equals(ACTIVE_RUNTIME):composition.acceptsActor(w,p,runtime))||!prior(a,t)||!host.sealedSharedStarted(w,p,t,runtime))return null;claimed=true;if(!host.stillFrozen(t))return null;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory))return null;
   var inv=p.method_31548();if(inv.field_7545!=t.mark.change().selected())return null;var original=inventory(p);var next=CorrectedLockbankPaidReceipt.prepare(t.mark,t.before,original,w.method_30349());
   if(next==null||!host.sealedSharedStarted(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t)||!oldOff(w)||!shape(w))return null;
   inv.method_5447(t.mark.change().selected(),next[t.mark.change().selected()]);inv.method_5447(t.mark.change().slot(),next[t.mark.change().slot()]);inv.method_5431();
   if(!CorrectedLockbankPaidReceipt.exactDelta(t.mark,t.before,WorkshopNativeProjection.read(inventory(p),w.method_30349())))throw new IllegalStateException("native Lockbank clay exact two-slot result differs");
   a.setAttached(type,t.mark);if(!t.mark.equals(a.getAttached(type)))throw new IllegalStateException("native Lockbank clay marker differs");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native Lockbank clay save freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static final class Proof{private final CorrectedLockbankPaidReceipt.Mark m;private final String file;private Proof(CorrectedLockbankPaidReceipt.Mark m,String f){this.m=m;file=f;}byte[] canonical(){return CorrectedLockbankPaidReceipt.wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<CorrectedLockbankPaidReceipt.Mark> type,Host host)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!CorrectedLockbankPaidReceipt.descriptor(type)||host==null||!host.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return CorrectedLockbankPaidReceipt.exactSameRoot(root,t.mark,t.before,type,t.registry)&&host.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){if(host==null||composition!=null&&!composition.worker())return null;try{return readback(t,type,host);}catch(Exception|LinkageError refusal){return null;}}
}
