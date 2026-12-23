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
}
