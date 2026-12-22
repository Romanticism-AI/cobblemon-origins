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
import net.minecraft.*;
/** Closed new current gather/issue/repair writer; exactly one native
 * inventory mutation + unified wear and XP marker per shared operation.
 * First onboarding service writes its existing typed marker in the SAME
 * save, not a second item debit or character XP grant. */
final class Stage33GatherContinuityWriter{
 private static final String ACTIVE_RUNTIME=null;
 record Ticket(Stage33GatherContinuityReceipt.Mark mark,Stage33GatherContinuityReceipt.Mark prior,FinalStarterServiceReceipt.Mark firstService,FinalStarterServiceReceipt.Mark priorStarter,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after,Path directory,class_7225.class_7874 registry,Thread nativeThread){
  Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));after=Collections.unmodifiableList(new ArrayList<>(after));}
 }
 interface Host{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Exact shared one-use HARVEST/TOOL_ISSUE/FIELD_USE plan + authentic
   * current owner/tool, native accepted hit or paid part/issuer/court
   * and prior authoritative field profile if first service. */
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t,String runtime);
  Path directory(class_3218 w);
  boolean stillFrozen(Ticket t);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final Host host;private final AttachmentType<Stage33GatherContinuityReceipt.Mark> type;private final AttachmentType<FinalGatherXpReceipt.Mark> historical;private final AttachmentType<FinalStarterServiceReceipt.Mark> starter;private final Method save;
 private Stage33GatherContinuityWriter(Host h,AttachmentType<Stage33GatherContinuityReceipt.Mark> t,AttachmentType<FinalGatherXpReceipt.Mark> old,AttachmentType<FinalStarterServiceReceipt.Mark> s,Method m){host=h;type=t;historical=old;starter=s;save=m;}
 static Stage33GatherContinuityWriter explicitReview(boolean enabled,Host h,AttachmentType<Stage33GatherContinuityReceipt.Mark> t,AttachmentType<FinalGatherXpReceipt.Mark> old,AttachmentType<FinalStarterServiceReceipt.Mark> s)throws ReflectiveOperationException{
  if(!enabled)return new Stage33GatherContinuityWriter(null,null,null,null,null);
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved active final gather wear continuity runtime");
  if(h==null||!Stage33GatherContinuityReceipt.descriptor(t)||!FinalGatherXpReceipt.descriptor(old)||!FinalStarterServiceReceipt.descriptor(s))throw new IllegalArgumentException("exact final wearable proof scope");var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(m.getReturnType()!=Void.TYPE||!m.trySetAccessible())throw new IllegalStateException("native player save ABI");
  return new Stage33GatherContinuityWriter(h,t,old,s,m);
 }
 static boolean exactFirst(Stage33GatherContinuityReceipt.Mark m,FinalStarterServiceReceipt.Mark f){
  if(m.service().isEmpty()||!"FIRST_SERVICE".equals(m.service().get().kind()))return f==null;if(!FinalStarterServiceReceipt.valid(f))return false;
  var q=m.service().get();var i=m.identity();var x=f.identity();var c=f.change();
  return x.owner().equals(i.owner())&&x.world().equals(i.world())&&x.session().equals(i.session())&&x.deployment().equals(i.deployment())&&x.nonce().equals(i.nonce())&&x.tick()==i.tick()&&c.realm().equalsIgnoreCase(q.realm())&&c.grade()==q.grade()&&c.selected()==q.selected()&&c.toolSerial().equals(q.serial())&&c.toolDigest().equals(Stage33GatherContinuityReceipt.toolDigest(q.key()))&&f.wearBefore().equals(m.before().wear())&&f.wearAfter().equals(m.after().wear())&&f.inventoryBefore().equals(q.inventoryBefore())&&f.inventoryAfter().equals(q.inventoryAfter());
 }
 static boolean exact(Ticket t){return t!=null&&Stage33GatherContinuityReceipt.previous(t.prior,t.mark)&&exactFirst(t.mark,t.firstService)&&(t.firstService==null||t.priorStarter==null)&&(t.priorStarter==null||FinalStarterServiceReceipt.valid(t.priorStarter))&&t.before.size()==41&&t.after.size()==41&&exactCells(t.mark,t.before,t.after);}
 static int selected(Stage33GatherContinuityReceipt.Mark m){return m.gather().isPresent()?m.gather().get().change().selected():m.service().get().selected();}
 static boolean exactCells(Stage33GatherContinuityReceipt.Mark m,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after){
  if(!Stage33GatherContinuityReceipt.valid(m)||before==null||after==null||before.size()!=41||after.size()!=41)return false;
  if(m.gather().isPresent())return FinalGatherXpReceipt.exactDelta(m.gather().get(),before,after);
  var q=m.service().get();int slot=q.outputSlot();
  if(!q.inventoryBefore().equals(FinalGatherXpReceipt.inventoryDigest(before))||!q.inventoryAfter().equals(FinalGatherXpReceipt.inventoryDigest(after)))return false;
  for(int i=0;i<41;i++)if(i!=slot&&!Objects.equals(before.get(i),after.get(i)))return false;
  var old=before.get(slot);var next=after.get(slot);
  if("ISSUE_STARTER".equals(q.kind())){
   int first=-1;for(int k=0;k<36;k++)if(before.get(k)==null){first=k;break;}
   String digest=Stage33GatherContinuityReceipt.toolDigest(q.key());
   if(before.stream().anyMatch(c->c!=null&&digest.equals(c.digest())))return false;
   return first==slot&&old==null&&next!=null&&next.count()==1&&digest.equals(next.digest());
  }
  String digest="stillwing_repair_kit".equals(q.part())?WorkshopNativeProjection.digest(FinalStarterServiceReceipt.partText("Articuno",0)):WorkshopNativeProjection.digest(WorkshopNativeProjection.outputText(q.part(),q.grade()));
  var tool=before.get(q.selected());return slot==40&&tool!=null&&tool.count()==1&&Stage33GatherContinuityReceipt.toolDigest(q.key()).equals(tool.digest())&&old!=null&&digest.equals(old.digest())&&(old.count()==1?next==null:next!=null&&old.digest().equals(next.digest())&&old.count()-1==next.count());
 }
 static class_1799[] project(Stage33GatherContinuityReceipt.Mark m,FinalStarterServiceReceipt.Mark starter,class_1799[] actual,class_7225.class_7874 reg){
  if(!Stage33GatherContinuityReceipt.valid(m)||!exactFirst(m,starter)||actual==null||actual.length!=41)return null;
  if(m.gather().isPresent())return FinalGatherXpWriter.project(m.gather().get(),actual,reg);
  var q=m.service().get();var before=WorkshopNativeProjection.read(actual,reg);var next=actual.clone();
  try{
   if("ISSUE_STARTER".equals(q.kind()))next[q.outputSlot()]=class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(Stage33GatherContinuityReceipt.TOOL_TEXT.get(q.key()))).getOrThrow();
   else if("FIRST_SERVICE".equals(q.kind()))next=FinalStarterServiceReceipt.project(starter,actual,reg);
   else{
    if(!FieldUseNativeProjection.mainTool(actual[q.selected()],reg,Stage33GatherContinuityReceipt.part(q.key()),Stage33GatherContinuityReceipt.toolDigest(q.key())))return null;
    var off=before.get(40);if(off==null)return null;next[40]=off.count()==1?class_1799.field_8037:actual[40].method_46651(off.count()-1);
   }
   return next!=null&&exactCells(m,before,WorkshopNativeProjection.read(next,reg))?next:null;
  }catch(Exception|LinkageError refused){return null;}
 }
 private boolean prior(AttachmentTarget a,Ticket t){return a.getAttached(historical)==null&&Objects.equals(a.getAttached(type),t.prior)&&Stage33GatherContinuityReceipt.previous(a.getAttached(type),t.mark)&&Objects.equals(a.getAttached(starter),t.priorStarter);}
 private static class_1799[] actual(class_3222 p){var a=new class_1799[41];for(int k=0;k<41;k++)a[k]=p.method_31548().method_5438(k);return a;}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var i=t.mark.identity();var server=w.method_8503();UUID owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!owner.equals(p.method_5667())||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||!FinalGatherXpWriter.oldWritersOff(w)||!FinalStarterServiceWriter.legacyOff(w)||!prior(a,t))return null;
   if(t.mark.service().isPresent()){
    var q=t.mark.service().get();var realm=WorkshopAdmission.realm(Stage33GatherContinuityReceipt.part(q.key()));if(realm==null||NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
    if(t.firstService!=null&&(!FinalStarterServiceWriter.court(w,p,realm)||NativeGatherCallback.score(w,p,"owzp_class")!=t.firstService.change().role()))return null;
    if(q.residual()&&(!WorkshopAdmission.exactCourt(w,realm)||!WorkshopAdmission.near(realm,p.method_23317(),p.method_23318(),p.method_23321())))return null;
    if("owrh_uses2".equals(q.key())&&"PAID_REPAIR".equals(q.kind())&&(!WorkshopAdmission.exactCourt(w,realm)||!FieldUseAdmission.stormfernServiceNear(p.method_23317(),p.method_23318(),p.method_23321())))return null;
   }
   String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!host.sealedSharedStarted(w,p,t,runtime))return null;claimed=true;
   if(!host.stillFrozen(t))return null;Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory()))return null;
   var inv=p.method_31548();if(inv.field_7545!=selected(t.mark))return null;var original=actual(p);var next=project(t.mark,t.firstService,original,w.method_30349());
   if(next==null||!t.before.equals(WorkshopNativeProjection.read(original,w.method_30349()))||!t.after.equals(WorkshopNativeProjection.read(next,w.method_30349()))||!host.sealedSharedStarted(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t))return null;
   for(int k=0;k<41;k++)if(!class_1799.method_7973(original[k],next[k]))inv.method_5447(k,next[k]);inv.method_5431();
   if(!t.after.equals(WorkshopNativeProjection.read(actual(p),w.method_30349())))throw new IllegalStateException("actual native wear inventory delta differs");
   a.setAttached(type,t.mark);if(t.firstService!=null)a.setAttached(starter,t.firstService);
   if(!t.mark.equals(a.getAttached(type))||a.getAttached(historical)!=null||!Objects.equals(t.firstService!=null?t.firstService:t.priorStarter,a.getAttached(starter)))throw new IllegalStateException("new wear/first service typed marker changed");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("native wear save freeze lost");done=true;return t;
  }catch(Exception|LinkageError denied){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 static final class Proof{private final Stage33GatherContinuityReceipt.Mark m;private final String file;private Proof(Stage33GatherContinuityReceipt.Mark m,String f){this.m=m;file=f;}byte[] canonical(){return Stage33GatherContinuityReceipt.wire(m,file);}}
 static boolean sameRoot(class_2487 root,Ticket t,AttachmentType<Stage33GatherContinuityReceipt.Mark> type,AttachmentType<FinalGatherXpReceipt.Mark> historical,AttachmentType<FinalStarterServiceReceipt.Mark> starter){
  if(root==null||!exact(t)||t.registry==null||!Stage33GatherContinuityReceipt.descriptor(type)||!FinalGatherXpReceipt.descriptor(historical)||!FinalStarterServiceReceipt.descriptor(starter)||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!t.mark.identity().owner().equals(root.method_25926("UUID").toString())||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=selected(t.mark)||!t.mark.equals(Stage33GatherContinuityReceipt.extract(root,type,t.registry))||root.method_10562("fabric:attachments").method_10573(FinalGatherXpReceipt.ID,10)||!Objects.equals(t.firstService!=null?t.firstService:t.priorStarter,FinalStarterServiceReceipt.extract(root,starter,t.registry))||((t.firstService==null&&t.priorStarter==null)&&root.method_10562("fabric:attachments").method_10573(FinalStarterServiceReceipt.ID,10)))return false;
  try{if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var cells=new class_1799[41];Arrays.fill(cells,class_1799.field_8037);var seen=new boolean[41];var ops=t.registry.method_57093(class_2509.field_11560);
   for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(n.method_10571("Slot")),k=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(k<0||seen[k])return false;seen[k]=true;cells[k]=class_1799.field_24671.parse(ops,n).getOrThrow();if(cells[k].method_7960())return false;}
   return t.after.equals(WorkshopNativeProjection.read(cells,t.registry));
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 static Proof readback(Ticket t,AttachmentType<Stage33GatherContinuityReceipt.Mark> type,AttachmentType<FinalGatherXpReceipt.Mark> historical,AttachmentType<FinalStarterServiceReceipt.Mark> starter,Host host)throws Exception{
  if(!exact(t)||t.nativeThread==null||Thread.currentThread()==t.nativeThread||host==null||!host.stillFrozen(t))return null;Path dir=t.directory;
  if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path file=dir.resolve(t.mark.identity().owner()+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(file,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(dir,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(file))||!host.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return sameRoot(root,t,type,historical,starter)&&host.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){if(host==null)return null;try{return readback(t,type,historical,starter,host);}catch(Exception|LinkageError denied){return null;}}
}
