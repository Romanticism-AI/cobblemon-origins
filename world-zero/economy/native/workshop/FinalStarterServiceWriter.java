package origins.workshop;
import java.lang.reflect.Method;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_3176;
import net.minecraft.class_9015;
/** Closed future exact first service writer. Replaces, never coexists with legacy service/onboarding writers. */
final class FinalStarterServiceWriter{
 private static final String ACTIVE_RUNTIME=null;
 interface Host extends FinalStarterServiceReceipt.FrozenCustody{
  String independentlyActivatedRuntime(class_3218 world,class_3222 actor);
  /** Independent actual authenticated player/session, one-shot STARTED, prior FIELD marker rev4/digest,
   * issued tool serial and authoritative wear vector, authorized matching offhand, exact court and freeze. */
  boolean sealedStartedAndPriorField(class_3218 world,class_3222 actor,FinalStarterServiceReceipt.Mark mark,String runtime);
  Path directory(class_3218 world);
  void quarantine(class_3218 world,class_3222 actor,FinalStarterServiceReceipt.Mark mark);
 }
 private final Host host;private final AttachmentType<FinalStarterServiceReceipt.Mark> type;private final Method save;
 private FinalStarterServiceWriter(Host h,AttachmentType<FinalStarterServiceReceipt.Mark> t,Method s){host=h;type=t;save=s;}
 static FinalStarterServiceWriter explicitReview(boolean enabled,Host h,AttachmentType<FinalStarterServiceReceipt.Mark> t)throws ReflectiveOperationException{if(!enabled)return new FinalStarterServiceWriter(null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved active starter-runtime composition");if(h==null||!FinalStarterServiceReceipt.descriptor(t))throw new IllegalArgumentException("native service receipt authority required");var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native player save ABI unavailable");return new FinalStarterServiceWriter(h,t,save);}
 static WorkshopAdmission.Realm realm(String name){return switch(name){case "Articuno"->WorkshopAdmission.Realm.ARTICUNO;case "Zapdos"->WorkshopAdmission.Realm.ZAPDOS;case "Moltres"->WorkshopAdmission.Realm.MOLTRES;default->null;};}
 static boolean court(class_3218 w,class_3222 p,WorkshopAdmission.Realm r){return r!=null&&NativeGatherCallback.close(p.method_23317()-r.sx,p.method_23318()-r.sy,p.method_23321()-r.sz,.9)&&WorkshopAdmission.exactCourt(w,r);}
 static boolean legacyOff(class_3218 w){for(String r:List.of("articuno","zapdos","moltres"))if(NativeGatherCallback.score(w,class_9015.method_55422("#"+r),"owxw_gate")!=0)return false;return NativeGatherCallback.score(w,class_9015.method_55422("#onboard"),"owxw_xp_gate")==0;}
 FinalStarterServiceReceipt.Ticket begin(class_3218 w,class_3222 p,FinalStarterServiceReceipt.Mark mark){if(host==null||w==null||p==null||!FinalStarterServiceReceipt.valid(mark))return null;boolean mutation=false;
  try{var i=mark.identity();var c=mark.change();var server=w.method_8503();UUID owner=UUID.fromString(i.owner());var realm=realm(c.realm());if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!owner.equals(p.method_5667())||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||!legacyOff(w)||!court(w,p,realm)||!(p instanceof AttachmentTarget target))return null;
   if(NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0||NativeGatherCallback.score(w,p,"owzp_class")!=c.role())return null;
   String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!host.sealedStartedAndPriorField(w,p,mark,runtime)||target.getAttached(type)!=null)return null;var dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString()))return null;
   var inv=p.method_31548();if(inv.field_7545!=c.selected())return null;var original=new class_1799[41];for(int j=0;j<41;j++)original[j]=inv.method_5438(j);var before=WorkshopNativeProjection.read(original,w.method_30349());var next=FinalStarterServiceReceipt.project(mark,original,w.method_30349());if(next==null||!legacyOff(w)||!host.sealedStartedAndPriorField(w,p,mark,runtime)||target.getAttached(type)!=null)return null;
   mutation=true;inv.method_5447(40,next[40]);inv.method_5431();var observed=new class_1799[41];for(int j=0;j<41;j++)observed[j]=inv.method_5438(j);if(!mark.inventoryAfter().equals(FinalGatherXpReceipt.inventoryDigest(WorkshopNativeProjection.read(observed,w.method_30349()))))throw new IllegalStateException("native offhand debit changed");target.setAttached(type,mark);if(!mark.equals(target.getAttached(type)))throw new IllegalStateException("native starter wear/profile marker changed");save.invoke(server.method_3760(),p);
   var ticket=new FinalStarterServiceReceipt.Ticket(mark,before,dir,w.method_30349(),Thread.currentThread());if(!host.stillFrozen(ticket))throw new IllegalStateException("native service save freeze lost");return ticket;
  }catch(Exception|LinkageError uncertain){if(mutation)host.quarantine(w,p,mark);return null;}
 }
 FinalStarterServiceProof verifyOffThread(FinalStarterServiceReceipt.Ticket ticket){if(host==null)return null;try{return FinalStarterServiceReceipt.readback(ticket,type,host);}catch(Exception|LinkageError refused){return null;}}
}
