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
final class Stage33AlchemyUseWriter{
 private static final String ACTIVE_RUNTIME=null;
 record Ticket(Stage33AlchemyUseReceipt.Mark mark,List<WorkshopNativeProjection.Cell> before,List<Stage33AlchemyUseReceipt.EffectCell> beforeEffects,Stage33AlchemyUseReceipt.Mark prior,Path directory,class_7225.class_7874 registry,Thread nativeThread){Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));beforeEffects=List.copyOf(beforeEffects);}}
 interface Host{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Native independently authenticated current earned ingredient custody, source and fresh trigger/court/leave-count; one shared ALCHEMY_USE STARTED exact plan. */
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t,String runtime);
  Path directory(class_3218 w);
  boolean stillFrozen(Ticket t);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final Host host;private final AttachmentType<Stage33AlchemyUseReceipt.Mark> type;private final Method save;
 private Stage33AlchemyUseWriter(Host h,AttachmentType<Stage33AlchemyUseReceipt.Mark> t,Method s){host=h;type=t;save=s;}
 static Stage33AlchemyUseWriter explicitReview(boolean enabled,Host h,AttachmentType<Stage33AlchemyUseReceipt.Mark> t)throws ReflectiveOperationException{
  if(!enabled)return new Stage33AlchemyUseWriter(null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved Stage33 native Alchemy field runtime");if(h==null||!Stage33AlchemyUseReceipt.descriptor(t))throw new IllegalArgumentException("exact distinct Alchemy field marker");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");return new Stage33AlchemyUseWriter(h,t,m);
 }
 static boolean exact(Ticket t){return t!=null&&Stage33AlchemyUseReceipt.previous(t.prior,t.mark)&&t.before.size()==41&&t.mark.beforeSha().equals(FinalGatherXpReceipt.inventoryDigest(t.before))&&t.mark.effectsBefore().equals(Stage33AlchemyUseReceipt.effectsSha(t.beforeEffects));}
 static boolean oldOff(class_3218 w){for(String gate:List.of("owml_gate","owmc_gate","owxsh_gate","owxsh_cook","owrc_gate","owsc_gate","owcse_gate"))if(NativeGatherCallback.score(w,class_9015.method_55422("#armed"),gate)!=0)return false;return true;}
 private boolean prior(AttachmentTarget a,Ticket t){return Objects.equals(a.getAttached(type),t.prior)&&Stage33AlchemyUseReceipt.previous(a.getAttached(type),t.mark);}
 private static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return a;}
 static boolean shape(class_3218 w,class_3222 p,Stage33AlchemyUseReceipt.Context c){
  if(c.realm()==1){
   var s=Stage33FoodHarvestReceipt.SITES.get(c.site());if(s==null||!Stage33FoodNativeObserver.basicShape(w,Stage33FoodHarvestReceipt.SITES.get("pith_west"))||!Stage33FoodNativeObserver.basicShape(w,Stage33FoodHarvestReceipt.SITES.get("pith_south")))return false;
   for(int[] v:new int[][]{{-1288,104,-442},{-1287,104,-442},{-1288,104,-441},{-1287,104,-441},{-1286,104,-441}}){if(!w.method_8398().method_12123(v[0]>>4,v[2]>>4)||!w.method_8320(new net.minecraft.class_2338(v[0],v[1],v[2])).toString().equals("Block{minecraft:water}[level=0]"))return false;}
   return NativeGatherCallback.close(p.method_23317()-s.sx()-.5,p.method_23318()-s.sy(),p.method_23321()-s.sz()-.5,.75);
  }
  var s=switch(c.site()){case "basalt_shoulder"->NativeGatherCallback.Site.BASALT_SHOULDER;case "calcite_rib"->NativeGatherCallback.Site.CALCITE_RIB;case "dry_fan"->NativeGatherCallback.Site.DRY_FAN;default->null;};return s!=null&&NativeGatherCallback.siteShape(w,s)&&NativeGatherCallback.close(p.method_23317()-s.x,p.method_23318()-s.y,p.method_23321()-s.z,.65);
 }
 static int activeTicks(class_3222 p){return p.method_14248().method_15024(net.minecraft.class_3468.field_15419,net.minecraft.class_3468.field_15417);}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var i=t.mark.identity();var server=w.method_8503();var c=t.mark.context();var owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!p.method_5667().equals(owner)||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||!oldOff(w)||!shape(w,p,c)||activeTicks(p)!=c.activeTicks()||NativeGatherCallback.score(w,p,"owrp_leaves")!=c.leaveCount()||NativeGatherCallback.score(w,p,"owz_realm")!=c.realm()||NativeGatherCallback.score(w,p,"owpa_home")!=c.realm()||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!prior(a,t)||!host.sealedSharedStarted(w,p,t,runtime))return null;claimed=true;if(!host.stillFrozen(t))return null;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory))return null;
   var inv=p.method_31548();if(inv.field_7545!=c.selected())return null;var original=inventory(p);var next=Stage33AlchemyUseReceipt.prepare(t.mark,t.before,original,w.method_30349());var expected=Stage33AlchemyUseReceipt.effectProjection(t.mark,t.beforeEffects,w.method_30349());if(expected==null||!t.beforeEffects.equals(Stage33AlchemyUseReceipt.effects(p.method_6026(),w.method_30349()))||(c.realm()==3&&!FieldUseNativeProjection.mainTool(original[c.selected()],w.method_30349(),"cistern_fitting",Stage33GatherContinuityReceipt.toolDigest("owrh_uses3"))))return null;
   if(next==null||!host.sealedSharedStarted(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t)||!oldOff(w))return null;
   inv.method_5447(40,next[40]);inv.method_5431();
   if(c.realm()==1&&!p.method_6092(Stage33AlchemyUseReceipt.night(c.duration())))throw new IllegalStateException("actual Night Vision refused");if(!expected.equals(Stage33AlchemyUseReceipt.effects(p.method_6026(),w.method_30349())))throw new IllegalStateException("actual exact native effects changed");
   if(!Stage33AlchemyUseReceipt.exactDelta(t.mark,t.before,WorkshopNativeProjection.read(inventory(p),w.method_30349())))throw new IllegalStateException("native Alchemy field exact offhand field-use result differs");
   a.setAttached(type,t.mark);if(!t.mark.equals(a.getAttached(type)))throw new IllegalStateException("native Alchemy field marker differs");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native Alchemy field save freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static final class Proof{private final Stage33AlchemyUseReceipt.Mark m;private final String file;private Proof(Stage33AlchemyUseReceipt.Mark m,String f){this.m=m;file=f;}byte[] canonical(){return Stage33AlchemyUseReceipt.wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<Stage33AlchemyUseReceipt.Mark> type,Host host)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||!Stage33AlchemyUseReceipt.descriptor(type)||host==null||!host.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return Stage33AlchemyUseReceipt.exactSameRoot(root,t.mark,t.before,t.beforeEffects,type,t.registry)&&host.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){if(host==null)return null;try{return readback(t,type,host);}catch(Exception|LinkageError refusal){return null;}}
}
