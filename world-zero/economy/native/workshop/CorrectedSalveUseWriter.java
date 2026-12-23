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
/** OFF exact native single slot food + paid Alchemy field XP writer. */
final class CorrectedSalveUseWriter{
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 record Ticket(CorrectedSalveUseReceipt.Mark mark,List<WorkshopNativeProjection.Cell> before,List<CorrectedSalveUseReceipt.EffectCell> beforeEffects,CorrectedSalveUseReceipt.Mark prior,Path directory,class_7225.class_7874 registry,Thread nativeThread){Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));beforeEffects=List.copyOf(beforeEffects);}}
 interface Host extends origins.fishing.CorrectedMeltwaterPhysicalReview.Custody{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Native independently authenticated current earned ingredient custody, source and fresh trigger/court/leave-count; one shared ALCHEMY_USE STARTED exact plan. */
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t,String runtime);
  Path directory(class_3218 w);
  boolean stillFrozen(Ticket t);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final Host host;private final AttachmentType<CorrectedSalveUseReceipt.Mark> type;private final Method save;
 private CorrectedSalveUseWriter(Host h,AttachmentType<CorrectedSalveUseReceipt.Mark> t,Method s){host=h;type=t;save=s;}
 static CorrectedSalveUseWriter explicitReview(boolean enabled,Host h,AttachmentType<CorrectedSalveUseReceipt.Mark> t)throws ReflectiveOperationException{
  if(!enabled)return new CorrectedSalveUseWriter(null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved corrected Woodland Salve field runtime");if(h==null||!CorrectedSalveUseReceipt.descriptor(t))throw new IllegalArgumentException("exact distinct Alchemy field marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");return new CorrectedSalveUseWriter(h,t,m);
 }
 static CorrectedSalveUseWriter composed(CorrectedProfessionEconomyUnit.Seat seat,Host h,AttachmentType<CorrectedSalveUseReceipt.Mark> t)throws ReflectiveOperationException{
  if(seat==null||!seat.current())return null;if(h==null||!CorrectedSalveUseReceipt.descriptor(t))throw new IllegalArgumentException("exact distinct Salve marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("actual native player save ABI");var writer=new CorrectedSalveUseWriter(h,t,m);writer.composition=seat;return writer;
 }
 static boolean exact(Ticket t){return t!=null&&CorrectedSalveUseReceipt.previous(t.prior,t.mark)&&t.before.size()==41&&t.mark.beforeSha().equals(FinalGatherXpReceipt.inventoryDigest(t.before))&&t.mark.effectsBefore().equals(CorrectedSalveUseReceipt.effectsSha(t.beforeEffects));}
 static boolean oldOff(class_3218 w){for(String gate:List.of("owml_gate","owmc_gate","owxsh_gate","owxsh_cook","owrc_gate","owsc_gate","owcse_gate"))if(NativeGatherCallback.score(w,class_9015.method_55422("#armed"),gate)!=0)return false;return true;}
 private boolean prior(AttachmentTarget a,Ticket t){return Objects.equals(a.getAttached(type),t.prior)&&CorrectedSalveUseReceipt.previous(a.getAttached(type),t.mark);}
 private static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return a;}
 static boolean shape(class_3218 w,class_3222 p,CorrectedSalveUseReceipt.Context c,Host host){
  if(c.realm()!=1||!origins.fishing.CorrectedMeltwaterPhysicalReview.inspect(w,host))return false;
  var s=CorrectedFoodHarvestReceipt.SITES.get(c.site());if(s==null||!Set.of("pith_west","pith_south").contains(c.site()))return false;
  return (int)Math.floor(p.method_23317())==s.sx()&&(int)Math.floor(p.method_23318())==s.sy()&&(int)Math.floor(p.method_23321())==s.sz()&&CorrectedFoodNativeObserver.basicShape(w,s);
 }
 static int activeTicks(class_3222 p){return p.method_14248().method_15024(net.minecraft.class_3468.field_15419,net.minecraft.class_3468.field_15417);}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var i=t.mark.identity();var server=w.method_8503();var c=t.mark.context();var owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5667().equals(owner)||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||!oldOff(w)||!shape(w,p,c,host)||activeTicks(p)!=c.activeTicks()||NativeGatherCallback.score(w,p,"owrp_leaves")!=c.leaveCount()||NativeGatherCallback.score(w,p,"owz_realm")!=c.realm()||NativeGatherCallback.score(w,p,"owpa_home")!=c.realm()||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!(composition==null?runtime.equals(ACTIVE_RUNTIME):composition.acceptsActor(w,p,runtime))||!prior(a,t)||!host.sealedSharedStarted(w,p,t,runtime))return null;claimed=true;if(!host.stillFrozen(t))return null;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory))return null;
   var inv=p.method_31548();if(inv.field_7545!=c.selected())return null;var original=inventory(p);var next=CorrectedSalveUseReceipt.prepare(t.mark,t.before,original,w.method_30349());var expected=CorrectedSalveUseReceipt.effectProjection(t.mark,t.beforeEffects,w.method_30349());if(expected==null||!t.beforeEffects.equals(CorrectedSalveUseReceipt.effects(p.method_6026(),w.method_30349())))return null;
   if(next==null||!host.sealedSharedStarted(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t)||!oldOff(w))return null;
   inv.method_5447(40,next[40]);inv.method_5431();
   if(c.realm()==1&&!p.method_6092(CorrectedSalveUseReceipt.night(c.duration())))throw new IllegalStateException("actual Night Vision refused");if(!expected.equals(CorrectedSalveUseReceipt.effects(p.method_6026(),w.method_30349())))throw new IllegalStateException("actual exact native effects changed");
   if(!CorrectedSalveUseReceipt.exactDelta(t.mark,t.before,WorkshopNativeProjection.read(inventory(p),w.method_30349())))throw new IllegalStateException("native Alchemy field exact offhand field-use result differs");
   a.setAttached(type,t.mark);if(!t.mark.equals(a.getAttached(type)))throw new IllegalStateException("native Alchemy field marker differs");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native Alchemy field save freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static final class Proof{private final CorrectedSalveUseReceipt.Mark m;private final String file;private Proof(CorrectedSalveUseReceipt.Mark m,String f){this.m=m;file=f;}byte[] canonical(){return CorrectedSalveUseReceipt.wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<CorrectedSalveUseReceipt.Mark> type,Host host)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!CorrectedSalveUseReceipt.descriptor(type)||host==null||!host.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return CorrectedSalveUseReceipt.exactSameRoot(root,t.mark,t.before,t.beforeEffects,type,t.registry)&&host.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 origins.qa.lifecycle.CorrectedNativeOwnerFence.WriteToken commonToken(Ticket t){return host instanceof CorrectedSalveCommonHost h?h.heldToken(t):null;}
 boolean retireCommon(Ticket t){return host instanceof CorrectedSalveCommonHost h&&h.retireReleased(t);}
 Proof verifyOffThread(Ticket t){if(host==null||composition!=null&&!composition.worker())return null;try{return readback(t,type,host);}catch(Exception|LinkageError refusal){return null;}}
}
