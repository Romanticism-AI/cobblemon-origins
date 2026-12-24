package origins.workshop;
import java.util.*;
import java.nio.file.Path;
import com.google.gson.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import net.fabricmc.loader.api.*;
import net.fabricmc.api.EnvType;
import origins.nativeproof.Woodland43NativeDeploymentPrerequisite;
import origins.nativeproof.Full43RuntimeCodeWitness;
import net.minecraft.*;
import origins.qa.lifecycle.*;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;

/** Actual registered native fishing attachment and 41-cell snapshot.
 * No caller-provided synthetic inventory or XP head. Optional dormant source.
 */
public final class CorrectedFishingFileBridge{
 public static final class Descriptor{
  private final AttachmentType<CorrectedFishingPaidReceipt.Mark> type;
  private Descriptor(AttachmentType<CorrectedFishingPaidReceipt.Mark> t){type=t;}
  public boolean exact(){return CorrectedFishingPaidReceipt.descriptor(type)&&AttachmentRegistryImpl.get(type.identifier())==type;}
 }
 private static Descriptor registered;private static boolean attempted;
 public static synchronized Descriptor registerDormant(boolean requested,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code){
  if(!requested||permit==null||code==null||!permit.current()||FabricLoader.getInstance().getEnvironmentType()!=EnvType.SERVER||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedFishingFileBridge.class)||!code.matchesActualClassOrigin(CorrectedFishingPaidReceipt.class)||!code.matchesActualClassOrigin(CorrectedFishingPaidWriter.class))return null;
  if(registered!=null)return registered.exact()?registered:null;if(attempted)return null;attempted=true;try{var id=class_2960.method_60654(CorrectedFishingPaidReceipt.ID);if(AttachmentRegistryImpl.get(id)!=null)return null;var t=AttachmentRegistry.<CorrectedFishingPaidReceipt.Mark>create(id,b->b.persistent(CorrectedFishingPaidReceipt.CODEC).copyOnDeath());var d=new Descriptor(t);return d.exact()?(registered=d):null;}catch(RuntimeException|LinkageError refused){return null;}
 }
 static boolean exactActor(CorrectedNativeOwnerFence f,class_3218 w,class_3222 p){return f!=null&&w!=null&&p!=null&&w.method_8503().method_18854()&&w.method_8503().method_30002()==w&&f.accepts(w.method_8503(),f.scope())&&p.method_37908()==w&&p.method_45163()!=null&&p.method_5805()&&w.method_8503().method_3760().method_14602(p.method_5667())==p;}
 public static boolean oldOff(class_3218 w){return w!=null&&w.method_8503().method_18854()&&CorrectedFishingPaidWriter.oldOff(w);}
 static class_1799[] inventory(class_3222 p){var items=new class_1799[41];for(int i=0;i<41;i++)items[i]=p.method_31548().method_5438(i);return items;}
 public static JsonObject snapshot(Descriptor d,CorrectedNativeOwnerFence f,class_3218 w,class_3222 p){
  if(d==null||!d.exact()||!exactActor(f,w,p)||!(p instanceof AttachmentTarget a))return null;
  try{var m=a.getAttached(d.type);if(m!=null&&(!CorrectedFishingPaidReceipt.valid(m)||!m.identity().owner().equals(p.method_5667().toString())||!m.identity().world().equals(f.scope().world().toString())||!m.identity().deployment().equals(f.scope().deployment().toString())))return null;
   var inv=WorkshopNativeProjection.read(inventory(p),w.method_30349());int selected=p.method_31548().field_7545;if(inv==null||selected<0||selected>8||!p.method_31548().method_5438(selected).method_31574(class_1802.field_8378)||inv.get(selected)==null||inv.get(selected).count()!=1)return null;
   var q=new JsonObject();q.addProperty("owner",p.method_5667().toString());q.addProperty("world",f.scope().world().toString());q.addProperty("session",p.method_45163().comp_1085().toString());q.addProperty("revision",m==null?0:m.identity().revision());q.addProperty("last_nonce",m==null?null:m.identity().nonce());q.addProperty("selected",selected);q.add("cells",new GsonBuilder().serializeNulls().create().toJsonTree(inv));q.add("progress",(m==null?CorrectedFishingPaidReceipt.FRESH:m.after()).json());return q;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 public static final class Live {
  private final CorrectedFishingPaidWriter writer;private final Descriptor descriptor;private final origins.fishing.CorrectedFishingFactory.Runtime source;private final CorrectedNativeOwnerFence fence;
  private Live(CorrectedFishingPaidWriter writer,Descriptor descriptor,origins.fishing.CorrectedFishingFactory.Runtime source,CorrectedNativeOwnerFence fence){this.writer=writer;this.descriptor=descriptor;this.source=source;this.fence=fence;}
  public static final class Pending{
   private final CorrectedFishingPaidWriter.Ticket ticket;private Pending(CorrectedFishingPaidWriter.Ticket t){ticket=t;}
  }
  public Pending commit(class_3218 w,class_3222 p,JsonObject marker,JsonArray cells){
   try{if(!exactActor(fence,w,p)||marker==null||cells==null||cells.size()!=41||!source.exactNativePaidMarker(w,p,marker))return null;var i=new CorrectedFishingPaidReceipt.Identity(s(marker,"owner"),s(marker,"world"),s(marker,"deployment"),s(marker,"session"),s(marker,"nonce"),s(marker,"bobber"),n(marker,"tick"),n(marker,"readyWorldTick"),(int)n(marker,"readyCallbackTick"),n(marker,"revision"),n(marker,"sharedRevision"),s(marker,"fencePlanSha"),s(marker,"intent"),s(marker,"priorNonce"));var o=new CorrectedFishingPaidReceipt.Outcome(s(marker,"outcome"),s(marker,"entity"),s(marker,"pokemon"),s(marker,"spawnSha"),s(marker,"entityProofSha"),s(marker,"entityFileSha"),s(marker,"emptySha"));var m=new CorrectedFishingPaidReceipt.Mark(i,o,s(marker,"readySha"),s(marker,"leaseSha"),s(marker,"rodDigest"),(int)n(marker,"selected"),s(marker,"inventorySha"),progress(marker.getAsJsonObject("beforeProgress")),progress(marker.getAsJsonObject("afterProgress")),(int)n(marker,"award"));
    var exact=JsonParser.parseString(new String(CorrectedFishingPaidReceipt.wire(m,"1".repeat(64)),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();exact.remove("nativeFileSha");if(!exact.equals(marker))return null;
    var expected=new ArrayList<WorkshopNativeProjection.Cell>();for(var v:cells){if(v.isJsonNull()){expected.add(null);continue;}var q=v.getAsJsonObject();if(!q.keySet().equals(Set.of("digest","count","key","grade")))return null;expected.add(new WorkshopNativeProjection.Cell(s(q,"digest"),(int)n(q,"count"),q.get("key").isJsonNull()?null:s(q,"key"),q.get("grade").isJsonNull()?null:(int)n(q,"grade")));}
    if(!(p instanceof AttachmentTarget at)||!expected.equals(WorkshopNativeProjection.read(inventory(p),w.method_30349())))return null;var prior=at.getAttached(descriptor.type);Path dir=w.method_8503().method_27050(class_5218.field_24182).toAbsolutePath().normalize();var t=new CorrectedFishingPaidWriter.Ticket(m,expected,prior,dir,w.method_30349(),Thread.currentThread());return writer.commit(w,p,t)!=null?new Pending(t):null;
   }catch(RuntimeException|LinkageError denied){return null;}
  }
  public byte[] readback(Pending t){if(t==null)return null;var p=writer.verifyOffThread(t.ticket);return p==null?null:p.canonical();}
  public boolean retire(Pending t){return t!=null&&writer.retireCommon(t.ticket);}
 }
 static Live compose(CorrectedProfessionEconomyUnit.Seat seat,CorrectedNativeOwnerFence f,Descriptor d,origins.fishing.CorrectedFishingFactory.Runtime source)throws Exception{
  if(seat==null||!seat.current()||d==null||!d.exact()||source==null)return null;var h=CorrectedFishingCommonHost.explicitReview(true,f,new CorrectedFishingCommonHost.Independent(){
   @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return source.exactNativePaidRuntime(w,p);}
   @Override public CorrectedNativeOwnerFence.WriteToken originalFishingToken(class_3218 w,class_3222 p,CorrectedFishingPaidWriter.Ticket t){return source.originalNativeWrite(w,p);}
   @Override public boolean exactSettledNativeOutcome(class_3218 w,class_3222 p,CorrectedFishingPaidWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){var j=JsonParser.parseString(new String(CorrectedFishingPaidReceipt.wire(t.mark(),"1".repeat(64)),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();j.remove("nativeFileSha");return token==source.originalNativeWrite(w,p)&&source.exactNativePaidMarker(w,p,j);}
   @Override public Path directory(class_3218 w){return w==null?null:w.method_8503().method_27050(class_5218.field_24182).toAbsolutePath().normalize();}
  });var writer=CorrectedFishingPaidWriter.composed(seat,h,d.type);return writer==null?null:new Live(writer,d,source,f);
 }
 private static String s(JsonObject q,String k){return q.get(k).getAsString();}
 private static long n(JsonObject q,String k){var v=q.get(k);if(!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException("exact native integer");return v.getAsLong();}
 private static CorrectedFishingPaidReceipt.Progress progress(JsonObject q){return new CorrectedFishingPaidReceipt.Progress((int)n(q,"xp"),n(q,"landings"));}

}
