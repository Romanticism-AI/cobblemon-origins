package origins.equipment;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
import origins.partybond.root.CorrectedSignatureAffinityWitness;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Exact actual equipped corrected signature pilot witness, no combat effect or coefficient.
 * F028/F075 native controllers may separately consume this proof for their already-reviewed effects. */
public final class CorrectedEquippedSignatureView{
 static final String DOMAIN="origins/corrected-woodland-equipped-signature/1";
 interface Authority{
  Stage33GearSlotProjection.Authority titles(class_3218 w,class_3222 p);
  CorrectedSignatureAffinityWitness affinity(class_3218 w,class_3222 p);
  Stage33CompleteSignatureVisualFactory.Seat visual(class_3218 w,class_3222 p);
  Signed currentBinding(class_3218 w,class_3222 p,Stage33GearSlotProjection.Slot slot,Stage33GearSlotProjection.Identity id,String fingerprint,CorrectedSignatureAffinityWitness affinity,long observed);
 }
 record Binding(UUID owner,UUID session,UUID serial,UUID specimen,String item,String family,String species,String slot,int grade,long epoch,String profileSha,long profileRevision,long observed,String fingerprint,String titleReceipt,String equipReceipt,CorrectedNativeOwnerFence.Scope scope){
  Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("owner",owner.toString());m.put("session",session.toString());m.put("serial",serial.toString());m.put("specimen",specimen.toString());m.put("item",item);m.put("family",family);m.put("species",species);m.put("slot",slot);m.put("grade",grade);m.put("epoch",epoch);m.put("profileSha",profileSha);m.put("profileRevision",profileRevision);m.put("observed",observed);m.put("fingerprint",fingerprint);m.put("titleReceipt",titleReceipt);m.put("equipReceipt",equipReceipt);m.put("world",scope.world().toString());m.put("deployment",scope.deployment().toString());m.put("stage",scope.stage());m.put("geometry",scope.geometry());m.put("packset",scope.packset());m.put("runtime",scope.runtime());return m;}
 }
 record Signed(Binding binding,byte[] tag){Signed{tag=tag==null?null:tag.clone();}@Override public byte[] tag(){return tag==null?null:tag.clone();}}
 private final Authority host;private final CorrectedNativeOwnerFence.Scope scope;private final AttachmentType<Map<String,class_1799>> virtual;private final SecretKey key;
 CorrectedEquippedSignatureView(Authority h,CorrectedNativeOwnerFence.Scope scope,AttachmentType<Map<String,class_1799>> virtual,SecretKey key){if(h==null||scope==null||!scope.valid()||!CorrectedGearScope.STAGE.equals(scope.stage())||!CorrectedGearNativeWriter.virtualDescriptor(virtual)||!CorrectedGearAdmissionProof.key(key))throw new IllegalArgumentException("exact signature equipped authority");host=h;this.scope=scope;this.virtual=virtual;this.key=key;}
 static boolean authentic(Signed s,Binding wanted,SecretKey key){try{if(s==null||wanted==null||!wanted.equals(s.binding())||s.tag()==null||s.tag().length!=32||!CorrectedGearAdmissionProof.key(key))return false;var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(s.tag(),mac.doFinal(new com.google.gson.Gson().toJson(wanted.fields()).getBytes(StandardCharsets.US_ASCII)));}catch(Exception denied){return false;}}
 private Stage33GearSlotProjection.Snapshot capture(class_3222 p){
  try{var map=((AttachmentTarget)p).getAttached(virtual);if(map==null)return null;var v=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);map.forEach((k,s)->v.put(Stage33GearSlotProjection.Slot.valueOf(k),s));var inv=p.method_31548();var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=inv.method_5438(i);return new Stage33GearSlotProjection.Snapshot(p.method_5667(),inv.field_7545,a,v);}catch(RuntimeException|LinkageError denied){return null;}
 }
 private record Exact(Binding binding,CorrectedSignatureAffinityWitness affinity,Stage33GearSlotProjection.Snapshot inventory){}
 private Exact read(class_3218 w,class_3222 p,Stage33GearSlotProjection.Slot slot,long now,String item){
  if(w==null||p==null||slot==null||now!=w.method_8510()||p.method_37908()!=w||!p.method_5805()||p.method_45163()==null||w.method_8503().method_3760().method_14602(p.method_5667())!=p)return null;
  var before=capture(p);if(before==null)return null;var gear=CorrectedGearSlotProjection.view(before,host.titles(w,p));if(gear==null)return null;var stack=before.slot(slot);if(!CorrectedSignatureTitle.valid(stack))return null;var id=Stage33GearSlotProjection.identity(stack);if(!id.item().equals(item)||gear.stream().noneMatch(v->v.slot()==slot&&v.identity().equals(id)&&v.eligible()))return null;
  var r=CorrectedSignaturePilotPolicy.item(id.item(),id.grade());var affinity=host.affinity(w,p);var visual=host.visual(w,p);
  if(!CorrectedSignaturePilotPolicy.affinity(r,affinity,w,p)||visual==null||!visual.matches(id.owner(),p.method_45163().comp_1085(),w.method_30349())||!CorrectedSignatureTitle.exact(visual,stack))return null;
  String fp=CorrectedGearSlotProjection.fingerprint(stack,w.method_30349());if(!CorrectedGearReceipt.hash(fp))return null;var signed=host.currentBinding(w,p,slot,id,fp,affinity,now);if(signed==null||signed.binding()==null)return null;var got=signed.binding();
  if(!CorrectedGearReceipt.hash(got.titleReceipt())||!CorrectedGearReceipt.hash(got.equipReceipt())||got.titleReceipt().equals(got.equipReceipt()))return null;
  var wanted=new Binding(id.owner(),p.method_45163().comp_1085(),id.instance(),affinity.specimen(),id.item(),id.family(),id.species(),slot.name(),id.grade(),id.epoch(),affinity.nativeProfileSha(),affinity.profileRevision(),now,fp,got.titleReceipt(),got.equipReceipt(),scope);
  return authentic(signed,wanted,key)?new Exact(wanted,affinity,before):null;
 }
 public static final class Verified{
  private final CorrectedEquippedSignatureView source;private final class_3218 world;private final class_3222 actor;private final Stage33GearSlotProjection.Slot slot;private final Exact exact;
  private Verified(CorrectedEquippedSignatureView s,class_3218 w,class_3222 p,Stage33GearSlotProjection.Slot slot,Exact exact){source=s;world=w;actor=p;this.slot=slot;this.exact=exact;}
  public UUID serial(){return exact.binding.serial();}public UUID specimen(){return exact.binding.specimen();}public String item(){return exact.binding.item();}public int grade(){return exact.binding.grade();}
  public boolean current(class_3218 w,class_3222 p,long tick){if(w!=world||p!=actor||tick!=exact.binding.observed())return false;var live=source.read(w,p,slot,tick,item());return same(exact,live);}
  public boolean sameTitle(Verified other){return other!=null&&source==other.source&&world==other.world&&actor==other.actor&&slot==other.slot&&serial().equals(other.serial())&&specimen().equals(other.specimen())&&item().equals(other.item())&&grade()==other.grade()&&exact.binding.epoch()==other.exact.binding.epoch()&&exact.binding.fingerprint().equals(other.exact.binding.fingerprint())&&exact.binding.titleReceipt().equals(other.exact.binding.titleReceipt())&&exact.binding.equipReceipt().equals(other.exact.binding.equipReceipt())&&exact.binding.session().equals(other.exact.binding.session())&&exact.binding.profileSha().equals(other.exact.binding.profileSha())&&exact.binding.profileRevision()==other.exact.binding.profileRevision();}
 }
 private static boolean same(Exact a,Exact b){return a!=null&&b!=null&&a.binding.equals(b.binding)&&a.affinity.same(b.affinity)&&CorrectedGearSavedProjection.same(a.inventory,b.inventory);}
 public Verified exact(class_3218 w,class_3222 p,String item,long now){
  var slot=CorrectedSignaturePilotPolicy.TRACK.equals(item)?Stage33GearSlotProjection.Slot.FEET:CorrectedSignaturePilotPolicy.HORN.equals(item)?Stage33GearSlotProjection.Slot.RELIC:null;if(slot==null)return null;
  try{var a=read(w,p,slot,now,item);var b=read(w,p,slot,now,item);return same(a,b)?new Verified(this,w,p,slot,b):null;}catch(RuntimeException|LinkageError refused){return null;}
 }
}
