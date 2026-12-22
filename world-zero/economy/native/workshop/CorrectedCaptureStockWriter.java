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
/** OFF exact native single slot food + paid Cook XP writer. */
final class CorrectedCaptureStockWriter{
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 record Ticket(CorrectedCaptureStockReceipt.Mark mark,List<NativeCaptureSupplyProjection.Cell> before,CorrectedCaptureStockReceipt.Mark prior,CorrectedCaptureReturnReceipt.Mark priorReturn,Path directory,class_7225.class_7874 registry,Thread nativeThread){Ticket(CorrectedCaptureStockReceipt.Mark mark,List<NativeCaptureSupplyProjection.Cell> before,CorrectedCaptureStockReceipt.Mark prior,Path directory,class_7225.class_7874 registry,Thread nativeThread){this(mark,before,prior,null,directory,registry,nativeThread);}Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));}}
 interface Host{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Native independently authenticated current earned ingredient custody, source and fresh trigger/court/leave-count; one shared COOK STARTED exact plan. */
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t,String runtime);
  boolean actualNativeThrowDebit(class_3218 w,class_3222 p,Ticket t,String runtime);
  boolean historicalStockMarkersAbsent(class_3222 p);
  Path directory(class_3218 w);
  boolean stillFrozen(Ticket t);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final Host host;private final AttachmentType<CorrectedCaptureStockReceipt.Mark> type;private final AttachmentType<CorrectedCaptureReturnReceipt.Mark> returnType;private final Method save;
 private CorrectedCaptureStockWriter(Host h,AttachmentType<CorrectedCaptureStockReceipt.Mark> t,AttachmentType<CorrectedCaptureReturnReceipt.Mark> r,Method s){host=h;type=t;returnType=r;save=s;}
 static CorrectedCaptureStockWriter explicitReview(boolean enabled,Host h,AttachmentType<CorrectedCaptureStockReceipt.Mark> t)throws ReflectiveOperationException{
  return explicitReview(enabled,h,t,null);}
 static CorrectedCaptureStockWriter explicitReview(boolean enabled,Host h,AttachmentType<CorrectedCaptureStockReceipt.Mark> t,AttachmentType<CorrectedCaptureReturnReceipt.Mark> r)throws ReflectiveOperationException{
  if(!enabled)return new CorrectedCaptureStockWriter(null,null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved corrected native stock runtime");if(h==null||!CorrectedCaptureStockReceipt.descriptor(t)||!CorrectedCaptureReturnReceipt.descriptor(r))throw new IllegalArgumentException("exact distinct stock marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");return new CorrectedCaptureStockWriter(h,t,r,m);
 }
 static CorrectedCaptureStockWriter composed(CorrectedProfessionEconomyUnit.Seat seat,Host h,AttachmentType<CorrectedCaptureStockReceipt.Mark> t,AttachmentType<CorrectedCaptureReturnReceipt.Mark> r)throws ReflectiveOperationException{
  if(seat==null||!seat.current())return null;
  if(h==null||!CorrectedCaptureStockReceipt.descriptor(t)||!CorrectedCaptureReturnReceipt.descriptor(r))throw new IllegalArgumentException("exact distinct stock marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");var writer=new CorrectedCaptureStockWriter(h,t,r,m);writer.composition=seat;return writer;

 }

 static boolean exact(Ticket t){return t!=null&&previous(t.prior,t.priorReturn,t.mark)&&t.before.size()==41&&CorrectedCaptureStockReceipt.expected(t.mark,t.before)!=null;}
 static boolean oldOff(class_3218 w){for(String gate:List.of("owxsh_cook","owxsh_gate","owrc_gate","owsc_gate","owcpx_gate"))if(NativeGatherCallback.score(w,class_9015.method_55422("#armed"),gate)!=0)return false;return true;}
 static boolean previous(CorrectedCaptureStockReceipt.Mark p,CorrectedCaptureReturnReceipt.Mark r,CorrectedCaptureStockReceipt.Mark n){
  if(r==null)return CorrectedCaptureStockReceipt.previous(p,n);
  if(p==null||!CorrectedCaptureReturnReceipt.valid(r)||!CorrectedCaptureStockReceipt.valid(p)||p.identity().revision()==r.identity().revision())return false;
  if(p.identity().revision()>r.identity().revision())return CorrectedCaptureStockReceipt.previous(p,n);
  return CorrectedCaptureReturnReceipt.previous(p,r)&&CorrectedCaptureReturnReceipt.continues(r,n);
 }
 private boolean prior(AttachmentTarget a,Ticket t){return Objects.equals(a.getAttached(type),t.prior)&&Objects.equals(a.getAttached(returnType),t.priorReturn)&&previous(a.getAttached(type),a.getAttached(returnType),t.mark);}
 private static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return a;}
 static boolean near(WorkshopAdmission.Realm r,double x,double y,double z){double dx=x-r.sx,dy=y-r.sy,dz=z-r.sz;double dist=dx*dx+dy*dy+dz*dz;return Double.isFinite(dist)&&dist<=1.25*1.25;}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var i=t.mark.identity();var server=w.method_8503();var realm=FinalStarterServiceWriter.realm(i.realm());var owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5667().equals(owner)||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||realm==null||!oldOff(w)||!FinalGatherXpWriter.oldWritersOff(w)||!FinalStarterServiceWriter.legacyOff(w)||NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!(composition==null?runtime.equals(ACTIVE_RUNTIME):composition.acceptsActor(w,p,runtime))||!prior(a,t)||!host.historicalStockMarkersAbsent(p)||!host.sealedSharedStarted(w,p,t,runtime))return null;claimed=true;if(!host.stillFrozen(t))return null;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory))return null;
   var inv=p.method_31548();if(inv.field_7545!=i.selected())return null;
   var original=inventory(p);var stock=NativeCaptureBallStock.fingerprints(w.method_30349());var after=CorrectedCaptureStockReceipt.expected(t.mark,t.before);if(stock==null||!stock.equals(CorrectedCaptureStockReceipt.stock(t.mark))||after==null)return null;
   boolean thrown="ball_throw".equals(t.mark.action());
   if(thrown){
    if(!host.actualNativeThrowDebit(w,p,t,runtime)||!after.equals(NativeCaptureSupplyProjection.read(original,w.method_30349(),stock)))return null;
   }else{
    if(!t.before.equals(NativeCaptureSupplyProjection.read(original,w.method_30349(),stock)))return null;
    class_1799[] next;
    if(t.mark.action().startsWith("harvest_")){
     next=original.clone();
     for(int n=0;n<36;n++)if(!Objects.equals(t.before.get(n),after.get(n))){
      var c=after.get(n);if(c==null||!c.plainStock())return null;
      next[n]=NativeCaptureBallStock.stock(c.item(),c.count());if(next[n]==null)return null;
     }
     if(!after.equals(NativeCaptureSupplyProjection.read(next,w.method_30349(),stock)))return null;
    }else{
     var p1=new NativeCaptureSupplyProjection.Plan(t.mark.action(),t.mark.creditsBefore(),t.mark.creditsAfter(),t.before,after);
     next=NativeCaptureSupplyProjection.project(p1,original,w.method_30349());
    }
    if(next==null||!host.sealedSharedStarted(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t)||!oldOff(w))return null;
    for(int n=0;n<36;n++)if(!Objects.equals(t.before.get(n),after.get(n)))inv.method_5447(n,next[n]);inv.method_5431();
   }
   if(!after.equals(NativeCaptureSupplyProjection.read(inventory(p),w.method_30349(),stock)))throw new IllegalStateException("native corrected stock inventory differs");
   a.setAttached(type,t.mark);if(!t.mark.equals(a.getAttached(type)))throw new IllegalStateException("native stock marker differs");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native Cook save freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static final class Proof{private final CorrectedCaptureStockReceipt.Mark m;private final String file;private Proof(CorrectedCaptureStockReceipt.Mark m,String f){this.m=m;file=f;}public byte[] canonical(){return CorrectedCaptureStockReceipt.wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<CorrectedCaptureStockReceipt.Mark> type,AttachmentType<CorrectedCaptureReturnReceipt.Mark> returnType,Host host)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!CorrectedCaptureStockReceipt.descriptor(type)||!CorrectedCaptureReturnReceipt.descriptor(returnType)||host==null||!host.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return CorrectedCaptureStockReceipt.sameRoot(root,t.mark,t.before,type,t.registry)&&Objects.equals(t.priorReturn,CorrectedCaptureReturnReceipt.extract(root,returnType,t.registry))&&host.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){if(host==null||composition!=null&&!composition.worker())return null;try{return readback(t,type,returnType,host);}catch(Exception|LinkageError refusal){return null;}}
}
