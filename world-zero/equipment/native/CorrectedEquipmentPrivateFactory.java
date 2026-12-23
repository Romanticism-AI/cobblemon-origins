package origins.equipment;

import java.util.*;
import java.nio.file.Path;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.api.EnvType;
import com.mojang.serialization.Codec;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
import origins.huntxp.CorrectedUnifiedProfileSource;
import origins.partybond.root.CorrectedCombatBondCompositionUnit;

/** Public explicit ordinary equipment factory. Signature commands remain OFF;
 * independently authenticated death/reconnect custody is not promoted. */
public final class CorrectedEquipmentPrivateFactory {
 private CorrectedEquipmentPrivateFactory(){}
 public static final class Descriptors{
  private final AttachmentType<Map<String,class_1799>> virtual;private final AttachmentType<CorrectedGearReceipt.Mark> receipt;private final AttachmentType<CorrectedSignatureCraftReceipt.Mark> signature;private final List<AttachmentType<?>> legacy;
  private Descriptors(AttachmentType<Map<String,class_1799>> v,AttachmentType<CorrectedGearReceipt.Mark> r,AttachmentType<CorrectedSignatureCraftReceipt.Mark> s,List<AttachmentType<?>> legacy){virtual=v;receipt=r;signature=s;this.legacy=List.copyOf(legacy);}
  public AttachmentType<?> virtual(){return virtual;}public AttachmentType<?> receipt(){return receipt;}public AttachmentType<?> signature(){return signature;}
  public boolean exact(){return CorrectedGearNativeWriter.virtualDescriptor(virtual)&&CorrectedGearNativeWriter.receiptDescriptor(receipt)&&CorrectedSignatureNativeWriter.descriptor(signature)&&AttachmentRegistryImpl.get(virtual.identifier())==virtual&&AttachmentRegistryImpl.get(receipt.identifier())==receipt&&AttachmentRegistryImpl.get(signature.identifier())==signature&&legacy.size()==3&&legacy.stream().allMatch(t->t!=null&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&AttachmentRegistryImpl.get(t.identifier())==t);}
 }
 private static Descriptors registered;private static boolean attempted;
 private static <T> AttachmentType<T> dormant(String id,Codec<T> codec){return AttachmentRegistry.<T>create(class_2960.method_60654(id),b->b.persistent(codec).copyOnDeath());}
 /** Pre-world dormant metadata registration only. Old attachment types are
  * detection-only and never bind old writers; signature descriptor is inert. */
 public static synchronized Descriptors registerDormant(boolean explicit,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code){
  if(!explicit||permit==null||code==null||FabricLoader.getInstance().getEnvironmentType()!=EnvType.SERVER||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedEquipmentPrivateFactory.class)||!code.matchesActualClassOrigin(CorrectedGearNativeWriter.class)||!code.matchesActualClassOrigin(CorrectedGearReceipt.class)||!code.matchesActualClassOrigin(CorrectedSignatureCraftReceipt.class))return null;
  if(registered!=null)return registered.exact()?registered:null;if(attempted)return null;attempted=true;
  try{for(String id:List.of(CorrectedGearSavedProjection.VIRTUAL,CorrectedGearReceipt.ID,CorrectedSignatureCraftReceipt.ID,Stage33GearSlotProjection.ATTACHMENT,Stage33GearOperationReceipt.ID,Stage33BasicCraftReceipt.ID))if(AttachmentRegistryImpl.get(class_2960.method_60654(id))!=null)return null;
   var v=dormant(CorrectedGearSavedProjection.VIRTUAL,Stage33GearSlotProjection.VIRTUAL_CODEC);var r=dormant(CorrectedGearReceipt.ID,CorrectedGearReceipt.CODEC);var s=dormant(CorrectedSignatureCraftReceipt.ID,CorrectedSignatureCraftReceipt.CODEC);var old=List.<AttachmentType<?>>of(dormant(Stage33GearSlotProjection.ATTACHMENT,Stage33GearSlotProjection.VIRTUAL_CODEC),dormant(Stage33GearOperationReceipt.ID,Stage33GearOperationReceipt.CODEC),dormant(Stage33BasicCraftReceipt.ID,Stage33BasicCraftReceipt.CODEC));var d=new Descriptors(v,r,s,old);return d.exact()?(registered=d):null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 public record Keys(Map<String,SecretKey> values,Map<String,String> independentlyReviewedPins){
  public Keys{values=Map.copyOf(values);independentlyReviewedPins=Map.copyOf(independentlyReviewedPins);}
  SecretKey get(String name){return values.get(name);}
  boolean exact(){var names=Set.of("quality","receipt","rank","title","physical","reconnect","role","death","signaturePayment","signatureReceipt","signatureBinding","profile","frame","request","mailbox");if(!values.keySet().equals(names)||!independentlyReviewedPins.keySet().equals(names)||!CorrectedGearReadControl.distinct(values.values().toArray(SecretKey[]::new)))return false;for(var n:names)if(!CorrectedGearCombatView.sha(get(n).getEncoded()).equals(independentlyReviewedPins.get(n)))return false;return true;}
 }
 public record SignatureConfig(CorrectedSignatureVisualControl visual,CorrectedCombatBondCompositionUnit combat,SecretKey request,SecretKey offer,SecretKey moveReviewKey,SecretKey moveVisualKey,byte[] moveReviewRaw,byte[] moveReviewTag){
  public SignatureConfig{moveReviewRaw=moveReviewRaw==null?null:moveReviewRaw.clone();moveReviewTag=moveReviewTag==null?null:moveReviewTag.clone();}
  @Override public byte[] moveReviewRaw(){return moveReviewRaw==null?null:moveReviewRaw.clone();}@Override public byte[] moveReviewTag(){return moveReviewTag==null?null:moveReviewTag.clone();}
  boolean exact(CorrectedNativeOwnerFence.Scope scope,Keys keys,long now){if(visual==null||!CorrectedSignatureVisualControl.transformed())return false;var all=new ArrayList<SecretKey>(keys.values().values());Collections.addAll(all,request,offer,moveReviewKey,moveVisualKey);return CorrectedGearReadControl.distinct(all.toArray(SecretKey[]::new))&&CorrectedSignatureMoveReview.exact(scope,visual.approvedProfile(),moveReviewRaw,moveReviewTag,moveReviewKey,request,moveVisualKey,keys.get("signatureBinding"),now);}
 }
 public record Candidate(CorrectedEquipmentCompositionUnit unit,CorrectedEquipmentPrivateAdmission admission,CorrectedEquipmentNativeRead read,SignatureConfig signature,Keys keys){
  /** Complete optional signature native binding after actual private workers are prepared, before composition prepare. */
  public boolean bindSignatureBeforeClients(){return signature==null||signature.combat()!=null&&bindSignatureAfterCombat(signature.combat());}
  public boolean bindSignatureAfterCombat(CorrectedCombatBondCompositionUnit actual){return signature!=null&&actual!=null&&actual.preparedForEquipment(unit)&&(signature.combat()==null||signature.combat()==actual)&&admission.bindSignature(signature.visual(),actual,signature.request(),signature.offer(),keys.get("signaturePayment"),signature.moveVisualKey(),keys.get("signatureBinding"));}

  /** Called on a separate worker before composition prepare, no native actor access. */
  public boolean prepareWorker(Path profiles,Path controls,Path requests,Path responses,Path actualWorld){if(profiles==null||controls==null||requests==null||responses==null||actualWorld==null)return false;var paths=List.of(profiles,controls,requests,responses);for(int i=0;i<paths.size();i++)for(int j=i+1;j<paths.size();j++)if(paths.get(i).startsWith(paths.get(j))||paths.get(j).startsWith(paths.get(i)))return false;return read.prepareWorker(profiles,controls,actualWorld)&&admission.prepareWorker(requests,responses,actualWorld);}
  public void close(){admission.close();read.close();}
 }
 public static Candidate candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache common,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource profiles,AttachmentType<?> virtualDescriptor,AttachmentType<?> receiptDescriptor,AttachmentType<?> signatureDescriptor,byte[] basicIndex,byte[] recipeIndex,byte[] rolePolicy,Keys keys){
  return build(explicit,s,w,fence,common,permit,files,code,profiles,virtualDescriptor,receiptDescriptor,signatureDescriptor,basicIndex,recipeIndex,rolePolicy,keys,null);
 }
 public static Candidate candidateSignature(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache common,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource profiles,AttachmentType<?> virtualDescriptor,AttachmentType<?> receiptDescriptor,AttachmentType<?> signatureDescriptor,byte[] basicIndex,byte[] recipeIndex,byte[] rolePolicy,Keys keys,SignatureConfig config){
  if(!explicit||config==null)return null;return build(true,s,w,fence,common,permit,files,code,profiles,virtualDescriptor,receiptDescriptor,signatureDescriptor,basicIndex,recipeIndex,rolePolicy,keys,config);
 }
 private static Candidate build(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache common,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource profiles,AttachmentType<?> virtualDescriptor,AttachmentType<?> receiptDescriptor,AttachmentType<?> signatureDescriptor,byte[] basicIndex,byte[] recipeIndex,byte[] rolePolicy,Keys keys,SignatureConfig config){
  if(!explicit||s==null||w==null||fence==null||common==null||permit==null||files==null||code==null||profiles==null||keys==null||!keys.exact()||!s.method_18854()||s.method_3788()!=0||!fence.accepts(s,fence.scope())||!common.exact(fence.scope(),permit.boot(),Thread.currentThread())||!common.ready()||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedEquipmentPrivateFactory.class)||!code.matchesActualClassOrigin(CorrectedEquipmentPrivateAdmission.class)||!code.matchesActualClassOrigin(CorrectedOrdinaryGearMailbox.class)||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("EQUIPMENT") instanceof String adapter))return null;
  try{
   @SuppressWarnings("unchecked") var virtual=(AttachmentType<Map<String,class_1799>>)virtualDescriptor;
   @SuppressWarnings("unchecked") var receipt=(AttachmentType<CorrectedGearReceipt.Mark>)receiptDescriptor;
   @SuppressWarnings("unchecked") var signature=(AttachmentType<CorrectedSignatureCraftReceipt.Mark>)signatureDescriptor;
   if(registered==null||!registered.exact()||registered.virtual()!=virtual||registered.receipt()!=receipt||registered.signature()!=signature||!CorrectedGearNativeWriter.virtualDescriptor(virtual)||!CorrectedGearNativeWriter.receiptDescriptor(receipt)||!CorrectedSignatureNativeWriter.descriptor(signature))return null;
   var book=new Stage33BasicNativeGear.Index(basicIndex);var recipes=new Stage33BasicCraftProjection.Index(recipeIndex,w.method_30349());var roles=new CorrectedGearRolePolicy(rolePolicy);var p=new TreeMap<String,String>();for(String n:List.of("quality","profile","frame","physical","role"))p.put(n,keys.independentlyReviewedPins().get(n));
   var reader=CorrectedEquipmentNativeRead.candidate(true,s,w,fence,code,profiles,permit.boot(),basicIndex,virtual,new CorrectedEquipmentNativeRead.Keys(keys.get("quality"),keys.get("profile"),keys.get("frame"),keys.get("physical"),keys.get("role"),p));
   if(reader==null||config!=null&&(!config.exact(fence.scope(),keys,w.method_8510())||!code.matchesActualClassOrigin(CorrectedSignaturePrivateAdmission.class)||!code.matchesActualClassOrigin(CorrectedSignatureBindingControl.class)||!code.matchesActualClassOrigin(CorrectedSignatureMoveReview.class)||!reader.bindSignatureVisual(config.visual())))return null;var admission=new CorrectedEquipmentPrivateAdmission(s,w,fence,common,code,reader,virtual,keys.get("mailbox"),keys.get("reconnect"));var unit=new CorrectedEquipmentCompositionUnit(permit,files,code,adapter,admission,virtual,receipt,recipes,book,roles,keys.get("quality"),keys.get("receipt"),keys.get("rank"),keys.get("title"),config==null?null:config.moveVisualKey(),keys.get("physical"),keys.get("reconnect"),keys.get("role"),keys.get("death"),signature,keys.get("signaturePayment"),keys.get("signatureReceipt"),keys.get("signatureBinding"));if(config==null&&!unit.ordinaryOnlyMode()||!unit.bindConcreteRead(reader)||!unit.bindOrdinaryRequestKey(keys.get("request"),keys.independentlyReviewedPins().get("request")))return null;return new Candidate(unit,admission,reader,config,keys);
  }catch(Exception|LinkageError denied){return null;}
 }
}
