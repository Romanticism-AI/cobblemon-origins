package origins.workshop;
import java.lang.reflect.Method;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_3176;
import net.minecraft.class_9015;
/** Closed future final gather output + wear + XP same-player-file writer. No initializer,
 * receiver, signer, active pack authority, or native player admission is supplied here. */
final class FinalGatherXpWriter{
 interface Host extends FinalGatherXpReceipt.FrozenCustody{
  /** A separately approved active runtime hash, not the immutable OFF 33 archive. */
  String independentlyActivatedRuntime(class_3218 world,class_3222 player,FinalGatherXpReceipt.Mark mark);
  /** Exact authenticated session/accepted final hit, material source/shape, shared node STARTED,
   * tool serial and actual wear, all inventory/death/save/progress writers frozen. */
  boolean sealedStarted(class_3218 world,class_3222 player,FinalGatherXpReceipt.Mark mark,String activeRuntime);
  boolean verifiedPrevious(class_3218 world,class_3222 player,FinalGatherXpReceipt.Mark previous,FinalGatherXpReceipt.Mark next);
  Path directory(class_3218 world);
  void quarantine(class_3218 world,class_3222 player,FinalGatherXpReceipt.Mark mark);
 }
 private static final String ACTIVE_RUNTIME=null; // no independently approved active composition exists
 private final Host host;private final AttachmentType<FinalGatherXpReceipt.Mark> type;private final Method save;
 private FinalGatherXpWriter(Host h,AttachmentType<FinalGatherXpReceipt.Mark> t,Method s){host=h;type=t;save=s;}
 static FinalGatherXpWriter explicitReview(boolean enabled,Host h,AttachmentType<FinalGatherXpReceipt.Mark> t)throws ReflectiveOperationException{
  if(!enabled)return new FinalGatherXpWriter(null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved final native active runtime");if(h==null||!FinalGatherXpReceipt.descriptor(t))throw new IllegalArgumentException("future final gather custody required");var s=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(s.getReturnType()!=Void.TYPE||!s.trySetAccessible())throw new IllegalStateException("native save ABI unavailable");return new FinalGatherXpWriter(h,t,s);
 }
 static boolean activeNotOff(String digest){return WorkshopNativeProjection.hash(digest)&&!Set.of(FinalPhysicalStageScope.STAGE,FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.PACKSET,FinalPhysicalStageScope.LEVEL,FinalPhysicalStageScope.PARSER,WorkshopNativeProjection.PHYSICAL_STAGE,WorkshopNativeProjection.LEGACY_STAGE,"94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260","e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913").contains(digest);}
 static boolean previous(FinalGatherXpReceipt.Mark prior,FinalGatherXpReceipt.Mark next){if(!FinalGatherXpReceipt.valid(next))return false;if(prior==null)return next.revision()==1&&next.xpBefore().equals(List.of(0,0,0));return FinalGatherXpReceipt.valid(prior)&&prior.owner().equals(next.owner())&&prior.world().equals(next.world())&&prior.stage().equals(next.stage())&&prior.revision()+1==next.revision()&&!prior.event().equals(next.event())&&prior.xpAfter().equals(next.xpBefore())&&prior.wearAfter().equals(next.wearBefore());}
 static boolean oldWritersOff(class_3218 w){for(String key:List.of("owxft_gate","owxb_gate","owxsf_gate","owpg_g1","owpg_g2","owpg_g3"))if(NativeGatherCallback.score(w,class_9015.method_55422("#armed"),key)!=0)return false;return NativeGatherCallback.score(w,class_9015.method_55422("#windfold"),"owwf_gate")==0;}
 static class_1799[] project(FinalGatherXpReceipt.Mark m,class_1799[] original,net.minecraft.class_7225.class_7874 reg){
  if(!FinalGatherXpReceipt.valid(m)||original==null||original.length!=41)return null;var c=m.change();var before=WorkshopNativeProjection.read(original,reg);var award=FinalGatherXpReceipt.AWARDS.get(c.material());if(!m.inventoryBefore().equals(FinalGatherXpReceipt.inventoryDigest(before))||!FieldUseNativeProjection.mainTool(original[c.selected()],reg,award.toolKey(),c.toolDigest()))return null;
  try{String text=switch(c.material()){case "frostpine_timber"->NativeGatherProjection.commodityText(NativeGatherCallback.Site.KETTLE,c.grade());case "blackglass_copper"->NativeGatherProjection.commodityText(NativeGatherCallback.Site.BASALT_SHOULDER,c.grade());case "stormfern_fiber"->NativeStormfernProjection.commodityText(c.grade());default->null;};if(text==null)return null;var next=original.clone();var prior=before.get(c.outputSlot());if(prior==null)next[c.outputSlot()]=class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(text)).getOrThrow();else next[c.outputSlot()]=original[c.outputSlot()].method_46651(prior.count()+1);return FinalGatherXpReceipt.exactDelta(m,before,WorkshopNativeProjection.read(next,reg))?next:null;}catch(Exception|LinkageError refusal){return null;}
 }
 FinalGatherXpReceipt.ReadTicket begin(class_3218 w,class_3222 p,FinalGatherXpReceipt.Mark mark){
  if(host==null||w==null||p==null||!FinalGatherXpReceipt.valid(mark))return null;boolean mutation=false;
  try{var server=w.method_8503();UUID owner=UUID.fromString(mark.owner());if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!owner.equals(p.method_5667())||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||!oldWritersOff(w)||!(p instanceof AttachmentTarget target))return null;
   String active=host.independentlyActivatedRuntime(w,p,mark);if(!activeNotOff(active)||!active.equals(ACTIVE_RUNTIME)||!host.sealedStarted(w,p,mark,active))return null;var prior=target.getAttached(type);if(!previous(prior,mark)||!host.verifiedPrevious(w,p,prior,mark))return null;var dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString()))return null;
   var inv=p.method_31548();var c=mark.change();if(inv.field_7545!=c.selected())return null;var original=new class_1799[41];for(int i=0;i<41;i++)original[i]=inv.method_5438(i);var before=WorkshopNativeProjection.read(original,w.method_30349());var next=project(mark,original,w.method_30349());if(next==null||!active.equals(host.independentlyActivatedRuntime(w,p,mark))||!oldWritersOff(w)||!host.sealedStarted(w,p,mark,active))return null;
   mutation=true;inv.method_5447(c.outputSlot(),next[c.outputSlot()]);inv.method_5431();var observed=new class_1799[41];for(int i=0;i<41;i++)observed[i]=inv.method_5438(i);if(!FinalGatherXpReceipt.exactDelta(mark,before,WorkshopNativeProjection.read(observed,w.method_30349())))throw new IllegalStateException("native gather delta changed");target.setAttached(type,mark);if(!mark.equals(target.getAttached(type)))throw new IllegalStateException("native XP/issued wear marker changed");save.invoke(server.method_3760(),p);var ticket=new FinalGatherXpReceipt.ReadTicket(mark,before,dir,w.method_30349(),Thread.currentThread());if(!host.stillFrozen(ticket))throw new IllegalStateException("after-save freeze lost");return ticket;
  }catch(Exception|LinkageError uncertain){if(mutation)host.quarantine(w,p,mark);return null;}
 }
 FinalGatherXpReceipt.DurableProof verifyOffThread(FinalGatherXpReceipt.ReadTicket ticket){if(host==null)return null;try{return FinalGatherXpReceipt.readback(ticket,type,host);}catch(Exception|LinkageError refused){return null;}}
}
