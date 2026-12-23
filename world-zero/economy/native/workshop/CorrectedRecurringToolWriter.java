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
/** Actual exact routine kit debit or paid offhand repair; no first-service
 * character or profession XP writer. Main-thread CAS, worker readback. */
final class CorrectedRecurringToolWriter{
 record Ticket(CorrectedRecurringToolReceipt.Mark mark,List<WorkshopNativeProjection.Cell> before,CorrectedRecurringToolReceipt.Mark priorKit,CorrectedRecurringToolReceipt.Mark priorRepair,Path directory,class_7225.class_7874 registry,Thread nativeThread){Ticket{before=Collections.unmodifiableList(new ArrayList<>(before));}}
 interface Host{
  boolean exactPaidSourceAndPriorWear(class_3218 w,class_3222 p,Ticket t);
  boolean sealedSharedStarted(class_3218 w,class_3222 p,Ticket t);
  boolean stillFrozen(Ticket t);
  Path directory(class_3218 w);
  void quarantine(class_3218 w,class_3222 p,Ticket t);
 }
 private final CorrectedProfessionEconomyUnit.Seat seat;private final Host host;private final AttachmentType<CorrectedRecurringToolReceipt.Mark> kit,repair;private final Method save;
 private CorrectedRecurringToolWriter(CorrectedProfessionEconomyUnit.Seat seat,Host h,AttachmentType<CorrectedRecurringToolReceipt.Mark> k,AttachmentType<CorrectedRecurringToolReceipt.Mark> r,Method m){this.seat=seat;host=h;kit=k;repair=r;save=m;}
 static CorrectedRecurringToolWriter composed(CorrectedProfessionEconomyUnit.Seat seat,Host h,AttachmentType<CorrectedRecurringToolReceipt.Mark> k,AttachmentType<CorrectedRecurringToolReceipt.Mark> r)throws Exception{
  if(seat==null||!seat.current()||h==null||!CorrectedRecurringToolReceipt.descriptor(k,true)||!CorrectedRecurringToolReceipt.descriptor(r,false))return null;
  var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);return m.getReturnType()==Void.TYPE&&m.trySetAccessible()?new CorrectedRecurringToolWriter(seat,h,k,r,m):null;
 }
 static boolean exact(Ticket t){return t!=null&&CorrectedRecurringToolReceipt.expected(t.mark,t.before)!=null;}
 private boolean prior(AttachmentTarget a,Ticket t){return Objects.equals(a.getAttached(kit),t.priorKit)&&Objects.equals(a.getAttached(repair),t.priorRepair);}
 static class_1799[] inventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i);return a;}
 Ticket commit(class_3218 w,class_3222 p,Ticket t){
  if(host==null||w==null||p==null||!seat.current()||!exact(t))return null;boolean claimed=false,done=false;
  try{
   var m=t.mark.body();var plan=m.getAsJsonObject("plan");int realm=CorrectedRecurringToolReceipt.n(m,"realm"),before=CorrectedRecurringToolReceipt.n(m,"wearBefore"),after=CorrectedRecurringToolReceipt.n(m,"wearAfter");boolean crafting="craft".equals(CorrectedRecurringToolReceipt.s(m,"kind"));var court=WorkshopAdmission.Realm.values()[realm-1];var server=w.method_8503();
   if(!seat.acceptsActor(w,p,seat.scope().runtime())||!(p instanceof AttachmentTarget a)||server.method_30002()!=w||p.method_37908()!=w||!p.method_5667().toString().equals(CorrectedRecurringToolReceipt.s(plan,"owner"))||p.method_31548().field_7545!=CorrectedRecurringToolReceipt.n(m,"selected")||w.method_8510()!=CorrectedRecurringToolReceipt.l(m,"tick")||t.nativeThread!=Thread.currentThread()||t.registry!=w.method_30349()||!CorrectedStarterHarvestWriter.oldOff(w)||!CorrectedWorkshopPaidWriter.oldOff(w)||!WorkshopAdmission.exactCourt(w,court)||!WorkshopAdmission.near(court,p.method_23317(),p.method_23318(),p.method_23321())||NativeGatherCallback.score(w,p,"owxw_r"+realm)!=4||!CorrectedStarterWearProjection.current(w,p,realm,before,false)||!prior(a,t)||!host.exactPaidSourceAndPriorWear(w,p,t)||!host.sealedSharedStarted(w,p,t))return null;
   claimed=true;Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(t.directory)||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!host.stillFrozen(t))return null;
   var orig=inventory(p);var next=CorrectedRecurringToolReceipt.prepare(t.mark,t.before,orig,w.method_30349());if(next==null||!prior(a,t)||!host.stillFrozen(t)||!host.exactPaidSourceAndPriorWear(w,p,t))return null;
   var inv=p.method_31548();for(int j=0;j<41;j++)if(!class_1799.method_7973(orig[j],next[j]))inv.method_5447(j,next[j]);inv.method_5431();
   if(!CorrectedRecurringToolReceipt.expected(t.mark,t.before).equals(WorkshopNativeProjection.read(inventory(p),w.method_30349())))throw new IllegalStateException("exact routine native debit/output changed");
   var target=crafting?kit:repair;a.setAttached(target,t.mark);if(!t.mark.equals(a.getAttached(target))||!crafting&&!CorrectedStarterWearProjection.write(w,p,realm,before,after,false))throw new IllegalStateException("exact routine native paid wear marker changed");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("routine native save freeze lost");done=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(claimed&&!done)host.quarantine(w,p,t);}
 }
 private record HarvestHead(String owner,String serial,String nonce,String tool,String issue,int realm,long revision,int wear,int xp,List<Integer> stock){}
 static boolean exactCustodyRoot(class_2487 root,CorrectedRecurringToolReceipt.Mark mark){
  if(root==null||!CorrectedRecurringToolReceipt.valid(mark))return false;
  try{
   var m=mark.body();var p=m.getAsJsonObject("plan");var a=root.method_10562("fabric:attachments");
   var i=CorrectedStarterToolReceipt.CODEC.parse(class_2509.field_11560,a.method_10562(CorrectedStarterToolReceipt.ID)).getOrThrow();
   var owner=CorrectedRecurringToolReceipt.s(p,"owner");var serial=CorrectedRecurringToolReceipt.s(m,"serial");var tool=CorrectedRecurringToolReceipt.s(m,"toolSha");var issue=CorrectedRecurringToolReceipt.s(m,"issueSha");int realm=CorrectedRecurringToolReceipt.n(m,"realm");
   if(!i.identity().owner().equals(owner)||!i.identity().serial().equals(serial)||!i.identity().world().equals(CorrectedRecurringToolReceipt.s(p,"world"))||!i.identity().deployment().equals(CorrectedRecurringToolReceipt.s(p,"deployment"))||!i.scope().geometry().equals(CorrectedRecurringToolReceipt.s(p,"geometry"))||!i.scope().stage().equals(CorrectedRecurringToolReceipt.s(p,"stage"))||!i.scope().packset().equals(CorrectedRecurringToolReceipt.s(p,"packset"))||i.evidence().realm()!=realm||!i.evidence().toolUnitSHA().equals(tool))return false;
   String raw=a.method_10558(origins.nativeproof.CorrectedStarterServiceWriter.ID);var service=com.google.gson.JsonParser.parseString(raw).getAsJsonObject();var scope=service.getAsJsonObject("scope");
   if(!raw.equals(new String(FinalGatherXpWire.canonical(service),java.nio.charset.StandardCharsets.US_ASCII))||!scope.get("archive").getAsString().equals(CorrectedRecurringToolReceipt.s(p,"geometry"))||!scope.get("stage").getAsString().equals(CorrectedRecurringToolReceipt.s(p,"stage"))||!scope.get("packset").getAsString().equals(CorrectedRecurringToolReceipt.s(p,"packset"))||!scope.get("world").getAsString().equals(CorrectedRecurringToolReceipt.s(p,"world").replace("-",""))||!scope.get("deployment").getAsString().equals(CorrectedRecurringToolReceipt.s(p,"deployment").replace("-",""))||!service.get("owner").getAsString().equals(owner.replace("-",""))||!service.get("toolSerial").getAsString().equals(serial.replace("-",""))||!service.get("toolSha").getAsString().equals(tool)||!service.get("toolIssueSha").getAsString().equals(issue)||service.get("realm").getAsInt()!=realm||service.get("tick").getAsLong()>=CorrectedRecurringToolReceipt.l(m,"tick"))return false;
   HarvestHead head;
   if(a.method_10573(CorrectedRoutineHarvestReceipt.ID,10)){
    var h=CorrectedRoutineHarvestReceipt.CODEC.parse(class_2509.field_11560,a.method_10562(CorrectedRoutineHarvestReceipt.ID)).getOrThrow();var x=h.identity();var e=h.evidence();var g=h.progress();head=new HarvestHead(x.owner(),x.serial(),x.nonce(),e.toolSha(),e.issueSha(),e.realm(),x.revision(),g.usesAfter(),g.xpAfter(),g.stockAfter());
   }else{
    var h=CorrectedStarterHarvestContinuationReceipt.CODEC.parse(class_2509.field_11560,a.method_10562(CorrectedStarterHarvestContinuationReceipt.ID)).getOrThrow();var x=h.identity();var e=h.evidence();var g=h.progress();head=new HarvestHead(x.owner(),x.serial(),x.nonce(),e.toolSha(),e.issueSha(),e.realm(),x.revision(),g.usesAfter(),g.xpAfter(),g.stockAfter());
   }
   var stock=m.getAsJsonArray("earnedStock");return head.owner.equals(owner)&&head.serial.equals(serial)&&head.nonce.equals(CorrectedRecurringToolReceipt.s(m,"priorHarvest"))&&head.tool.equals(tool)&&head.issue.equals(issue)&&head.realm==realm&&head.revision==CorrectedRecurringToolReceipt.l(m,"harvestRevision")&&head.wear==CorrectedRecurringToolReceipt.n(m,"wearBefore")&&head.xp==CorrectedRecurringToolReceipt.n(m,"xp")&&head.stock.equals(stock.asList().stream().map(com.google.gson.JsonElement::getAsInt).toList());
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 static boolean sameRoot(class_2487 root,Ticket t,AttachmentType<CorrectedRecurringToolReceipt.Mark> kit,AttachmentType<CorrectedRecurringToolReceipt.Mark> repair){
  if(root==null||!exact(t))return false;var m=t.mark.body();var p=m.getAsJsonObject("plan");boolean crafting="craft".equals(CorrectedRecurringToolReceipt.s(m,"kind"));
  if(root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!root.method_25926("UUID").toString().equals(CorrectedRecurringToolReceipt.s(p,"owner"))||root.method_10550("SelectedItemSlot")!=CorrectedRecurringToolReceipt.n(m,"selected")||!Objects.equals(CorrectedRecurringToolReceipt.extract(root,kit,true,t.registry),crafting?t.mark:t.priorKit)||!Objects.equals(CorrectedRecurringToolReceipt.extract(root,repair,false,t.registry),crafting?t.priorRepair:t.mark)||!exactCustodyRoot(root,t.mark))return false;
  try{if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);var seen=new boolean[41];var ops=t.registry.method_57093(class_2509.field_11560);for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(n.method_10571("Slot")),k=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(k<0||seen[k])return false;seen[k]=true;slots[k]=class_1799.field_24671.parse(ops,n).getOrThrow();if(slots[k].method_7960())return false;}return CorrectedRecurringToolReceipt.expected(t.mark,t.before).equals(WorkshopNativeProjection.read(slots,t.registry));}catch(RuntimeException|LinkageError refused){return false;}
 }
 static final class Proof{private final CorrectedRecurringToolReceipt.Mark m;private final String file;private Proof(CorrectedRecurringToolReceipt.Mark m,String f){this.m=m;file=f;}byte[] canonical(){return CorrectedRecurringToolReceipt.wire(m,file);}}
 static Proof readback(Ticket t,AttachmentType<CorrectedRecurringToolReceipt.Mark> kit,AttachmentType<CorrectedRecurringToolReceipt.Mark> repair,Host h)throws Exception{
  if(!exact(t)||h==null||Thread.currentThread()==t.nativeThread||!CorrectedRecurringToolReceipt.descriptor(kit,true)||!CorrectedRecurringToolReceipt.descriptor(repair,false)||!h.stillFrozen(t))return null;var d=t.directory;
  if(d==null||!d.isAbsolute()||!d.equals(d.normalize())||!d.toRealPath().equals(d)||!Files.isDirectory(d,LinkOption.NOFOLLOW_LINKS)||!"playerdata".equals(d.getFileName().toString()))return null;
  Path f=d.resolve(CorrectedRecurringToolReceipt.s(t.mark.body().getAsJsonObject("plan"),"owner")+".dat");if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)||!f.toRealPath().equals(f)||!Integer.valueOf(1).equals(Files.getAttribute(f,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<1||a.size()>8*1024*1024)return null;byte[] bytes;
  try(var ch=FileChannel.open(f,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(ch.read(b)<0)return null;if(ch.size()!=a.size())return null;bytes=b.array();}
  try(var parent=FileChannel.open(d,StandardOpenOption.READ)){parent.force(true);}var b=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(f))||!h.stillFrozen(t))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(bytes),class_2505.method_53899(8*1024*1024));return sameRoot(root,t,kit,repair)&&h.stillFrozen(t)?new Proof(t.mark,FinalPhysicalStageScope.digest(bytes)):null;
 }
 Proof verifyOffThread(Ticket t){try{return seat.worker()?readback(t,kit,repair,host):null;}catch(Exception|LinkageError refused){return null;}}
 origins.qa.lifecycle.CorrectedNativeOwnerFence.WriteToken commonToken(Ticket t){return host instanceof CorrectedRecurringToolCommonHost h?h.heldToken(t):null;}
 boolean retireCommon(Ticket t){return host instanceof CorrectedRecurringToolCommonHost h&&h.retireReleased(t);}
}
