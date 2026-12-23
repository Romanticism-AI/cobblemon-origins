package origins.equipment;

import java.util.*;
import java.nio.file.Path;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
import origins.huntxp.CorrectedUnifiedProfileSource;

/** Public explicit ordinary equipment factory. Signature commands remain OFF;
 * independently authenticated death/reconnect custody is not promoted. */
public final class CorrectedEquipmentPrivateFactory {
 private CorrectedEquipmentPrivateFactory(){}
 public record Keys(Map<String,SecretKey> values,Map<String,String> independentlyReviewedPins){
  public Keys{values=Map.copyOf(values);independentlyReviewedPins=Map.copyOf(independentlyReviewedPins);}
  SecretKey get(String name){return values.get(name);}
  boolean exact(){var names=Set.of("quality","receipt","rank","title","physical","reconnect","role","death","signaturePayment","signatureReceipt","signatureBinding","profile","frame","request","mailbox");if(!values.keySet().equals(names)||!independentlyReviewedPins.keySet().equals(names)||!CorrectedGearReadControl.distinct(values.values().toArray(SecretKey[]::new)))return false;for(var n:names)if(!CorrectedGearCombatView.sha(get(n).getEncoded()).equals(independentlyReviewedPins.get(n)))return false;return true;}
 }
 public record Candidate(CorrectedEquipmentCompositionUnit unit,CorrectedEquipmentPrivateAdmission admission,CorrectedEquipmentNativeRead read){
  /** Called on a separate worker before composition prepare, no native actor access. */
  public boolean prepareWorker(Path profiles,Path controls,Path requests,Path responses,Path actualWorld){if(profiles==null||controls==null||requests==null||responses==null||actualWorld==null)return false;var paths=List.of(profiles,controls,requests,responses);for(int i=0;i<paths.size();i++)for(int j=i+1;j<paths.size();j++)if(paths.get(i).startsWith(paths.get(j))||paths.get(j).startsWith(paths.get(i)))return false;return read.prepareWorker(profiles,controls,actualWorld)&&admission.prepareWorker(requests,responses,actualWorld);}
  public void close(){admission.close();read.close();}
 }
 public static Candidate candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache common,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource profiles,AttachmentType<?> virtualDescriptor,AttachmentType<?> receiptDescriptor,AttachmentType<?> signatureDescriptor,byte[] basicIndex,byte[] recipeIndex,byte[] rolePolicy,Keys keys){
  if(!explicit||s==null||w==null||fence==null||common==null||permit==null||files==null||code==null||profiles==null||keys==null||!keys.exact()||!s.method_18854()||s.method_3788()!=0||!fence.accepts(s,fence.scope())||!common.exact(fence.scope(),permit.boot(),Thread.currentThread())||!common.ready()||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedEquipmentPrivateFactory.class)||!code.matchesActualClassOrigin(CorrectedEquipmentPrivateAdmission.class)||!code.matchesActualClassOrigin(CorrectedOrdinaryGearMailbox.class)||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("EQUIPMENT") instanceof String adapter))return null;
  try{
   @SuppressWarnings("unchecked") var virtual=(AttachmentType<Map<String,class_1799>>)virtualDescriptor;
   @SuppressWarnings("unchecked") var receipt=(AttachmentType<CorrectedGearReceipt.Mark>)receiptDescriptor;
   @SuppressWarnings("unchecked") var signature=(AttachmentType<CorrectedSignatureCraftReceipt.Mark>)signatureDescriptor;
   if(!CorrectedGearNativeWriter.virtualDescriptor(virtual)||!CorrectedGearNativeWriter.receiptDescriptor(receipt)||!CorrectedSignatureNativeWriter.descriptor(signature))return null;
   var book=new Stage33BasicNativeGear.Index(basicIndex);var recipes=new Stage33BasicCraftProjection.Index(recipeIndex,w.method_30349());var roles=new CorrectedGearRolePolicy(rolePolicy);var p=new TreeMap<String,String>();for(String n:List.of("quality","profile","frame","physical","role"))p.put(n,keys.independentlyReviewedPins().get(n));
   var reader=CorrectedEquipmentNativeRead.candidate(true,s,w,fence,code,profiles,permit.boot(),basicIndex,virtual,new CorrectedEquipmentNativeRead.Keys(keys.get("quality"),keys.get("profile"),keys.get("frame"),keys.get("physical"),keys.get("role"),p));
   if(reader==null)return null;var admission=new CorrectedEquipmentPrivateAdmission(s,w,fence,common,code,reader,virtual,keys.get("mailbox"),keys.get("reconnect"));var unit=new CorrectedEquipmentCompositionUnit(permit,files,code,adapter,admission,virtual,receipt,recipes,book,roles,keys.get("quality"),keys.get("receipt"),keys.get("rank"),keys.get("title"),null,keys.get("physical"),keys.get("reconnect"),keys.get("role"),keys.get("death"),signature,keys.get("signaturePayment"),keys.get("signatureReceipt"),keys.get("signatureBinding"));if(!unit.ordinaryOnlyMode()||!unit.bindConcreteRead(reader)||!unit.bindOrdinaryRequestKey(keys.get("request"),keys.independentlyReviewedPins().get("request")))return null;return new Candidate(unit,admission,reader);
  }catch(Exception|LinkageError denied){return null;}
 }
}
