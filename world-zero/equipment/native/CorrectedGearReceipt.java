package origins.equipment;

import com.google.gson.Gson;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_7225;
import net.minecraft.class_9334;

/** Separate corrected combined GEAR/GEAR_CRAFT same-file receipt and detached projection. */
final class CorrectedGearReceipt{
 static final String ID="origins:corrected_woodland_gear_receipt_v1";
 static final String SCHEMA="origins/corrected-woodland-gear-operation/1";
 static final String CRAFT="GEAR_CRAFT",MOVE="GEAR",TITLE_MOVE="title_move",NONE="none";
 record Mark(CorrectedGearScope scope,String lane,String appearance,String loadedVisualProfile,String titleFingerprint,Optional<Stage33BasicCraftReceipt.Detail> craft,Optional<Stage33GearOperationReceipt.Move> move){}
 record Projection(Stage33GearSlotProjection.Snapshot expected,class_1799 title,int outputSlot,boolean legacyTitle){}
 static boolean hash(String s){return Stage33GearOperationReceipt.hash(s);}
 static boolean valid(Mark m){
  if(m==null||m.scope==null||!m.scope.valid()||m.craft==null||m.move==null||!hash(m.titleFingerprint)||m.appearance==null||m.loadedVisualProfile==null)return false;var s=m.scope;
  if(CRAFT.equals(m.lane))return craftValid(m);
  if(!MOVE.equals(m.lane)||m.move.isEmpty()||m.craft.isPresent()||!TITLE_MOVE.equals(m.appearance)||!(NONE.equals(m.loadedVisualProfile)||hash(m.loadedVisualProfile)&&!CorrectedGearScope.PACKSET.equals(m.loadedVisualProfile)))return false;
  var d=m.move.get();var k=slot(m);var ids=Arrays.asList(s.owner(),s.session(),s.world(),s.deployment(),s.nonce(),d.instance());
  return ids.stream().allMatch(Stage33GearOperationReceipt::uuid)&&new HashSet<>(ids).size()==6&&k!=null&&d.bag()>=0&&d.bag()<36&&d.selected()>=0&&d.selected()<9&&(k.virtual()||k.physical(d.selected())!=d.bag())&&d.epoch()>=1&&d.revision()==s.revision()&&d.tick()==s.observed()&&hash(d.before())&&hash(d.after())&&!d.before().equals(d.after());
 }
 private static boolean craftValid(Mark m){
  if(m.craft.isEmpty()||m.move.isPresent()||!Set.of(CorrectedGearTitle.PLAIN,CorrectedGearTitle.VISUAL).contains(m.appearance))return false;
  if(CorrectedGearTitle.VISUAL.equals(m.appearance)?!hash(m.loadedVisualProfile)||CorrectedGearScope.PACKSET.equals(m.loadedVisualProfile):!NONE.equals(m.loadedVisualProfile))return false;
  var d=m.craft.get();var s=m.scope;var ids=Arrays.asList(s.owner(),s.session(),s.world(),s.deployment(),s.nonce(),d.serial());
  return ids.stream().allMatch(Stage33GearOperationReceipt::uuid)&&new HashSet<>(ids).size()==6&&d.item()!=null&&d.item().matches("origins_equipment:(articuno|zapdos|moltres)/[a-z0-9_]{1,64}")&&d.realm()!=null&&Set.of("Articuno","Zapdos","Moltres").contains(d.realm())&&d.item().startsWith("origins_equipment:"+d.realm().toLowerCase(Locale.ROOT)+"/")&&d.profession()!=null&&Set.of("Artisan","Blacksmith").contains(d.profession())&&d.rank()>=1&&d.rank()<=3&&d.requestedGrade()>=1&&d.actualGrade()>=d.requestedGrade()&&d.actualGrade()<=d.rank()&&d.outputSlot()>=0&&d.outputSlot()<36&&d.tick()==s.observed()&&d.revision()==s.revision()&&hash(d.before())&&hash(d.after())&&!d.before().equals(d.after())&&Stage33BasicCraftProjection.INDEX.equals(d.recipeIndex())&&m.titleFingerprint.equals(d.outputFingerprint());
 }
 static Stage33GearSlotProjection.Slot slot(Mark m){try{return m.move.isPresent()?Stage33GearSlotProjection.Slot.valueOf(m.move.get().slot()):null;}catch(RuntimeException e){return null;}}
 static String before(Mark m){return CRAFT.equals(m.lane)?m.craft.get().before():m.move.get().before();}
 static String after(Mark m){return CRAFT.equals(m.lane)?m.craft.get().after():m.move.get().after();}
 static UUID serial(Mark m){return CRAFT.equals(m.lane)?m.craft.get().serial():m.move.get().instance();}
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(CorrectedGearScope.CODEC.fieldOf("scope").forGetter(Mark::scope),Codec.STRING.fieldOf("lane").forGetter(Mark::lane),Codec.STRING.fieldOf("appearance").forGetter(Mark::appearance),Codec.STRING.fieldOf("loaded_visual_profile").forGetter(Mark::loadedVisualProfile),Codec.STRING.fieldOf("title_fingerprint").forGetter(Mark::titleFingerprint),Stage33BasicCraftReceipt.DETAIL.optionalFieldOf("craft").forGetter(Mark::craft),Stage33GearOperationReceipt.MOVE.optionalFieldOf("move").forGetter(Mark::move)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid corrected gear receipt"));
 static boolean previous(Mark prior,Mark next){if(!valid(next))return false;if(prior==null)return true;return valid(prior)&&next.scope.sameOwnerDeployment(prior.scope)&&prior.scope.revision()<next.scope.revision()&&prior.scope.observed()<=next.scope.observed()&&!prior.scope.nonce().equals(next.scope.nonce())&&(prior.craft.isEmpty()||next.craft.isEmpty()||!serial(prior).equals(serial(next)));}
 static boolean requiresLoadedVisual(class_1799 s){if(s==null||s.method_7960())return false;var d=s.method_57824(class_9334.field_49628);return s.method_57824(class_9334.field_49644)!=null||s.method_57824(class_9334.field_49607)!=null||d!=null&&d.method_57461().method_10541().contains("origins_visual_review");}
 static Projection project(Mark m,Stage33GearSlotProjection.Snapshot before,Stage33BasicCraftProjection.Index recipes,Stage33BasicNativeGear.Index gear,Stage33GearSlotProjection.Authority titles,class_7225.class_7874 registry,SecretKey quality,Stage33BasicVisualStackFactory.Seat visuals){
  if(!valid(m)||before==null||registry==null||!m.scope.owner().equals(before.owner())||!before(m).equals(CorrectedGearSavedProjection.digest(before,registry)))return null;
  if(CRAFT.equals(m.lane)){
   var d=m.craft.get();boolean visual=CorrectedGearTitle.VISUAL.equals(m.appearance);if(visual&&(visuals==null||!visuals.accepts(gear)||!visuals.matches(m.scope.owner(),m.scope.session(),registry))||!visual&&visuals!=null)return null;
   var request=new Stage33BasicCraftProjection.Request(m.scope.owner(),d.serial(),d.item(),d.realm(),d.profession(),d.rank(),d.requestedGrade());var p=visual?Stage33BasicCraftProjection.projectVisual(recipes,gear,request,before,quality,visuals):Stage33BasicCraftProjection.project(recipes,gear,request,before,quality);
   if(p==null||p.outputSlot()!=d.outputSlot()||p.grade()!=d.actualGrade())return null;var output=CorrectedGearTitle.markOrdinary(p.output(),m.appearance);if(output==null||!m.titleFingerprint.equals(Stage33GearOperationReceipt.itemDigest(output,registry)))return null;
   var cells=p.inventory().clone();cells[p.outputSlot()]=output;var s=new Stage33GearSlotProjection.Snapshot(before.owner(),before.selected(),cells,before.virtual());return after(m).equals(CorrectedGearSavedProjection.digest(s,registry))?new Projection(s,output,p.outputSlot(),false):null;
  }
  var d=m.move.get();var k=slot(m);if(d.selected()!=before.selected()||titles==null||visuals!=null)return null;var source=d.equip()?before.stack(d.bag()):before.slot(k);var id=Stage33GearSlotProjection.identity(source);
  if(id==null||!id.instance().equals(d.instance())||id.epoch()!=d.epoch()||!m.titleFingerprint.equals(Stage33GearOperationReceipt.itemDigest(source,registry))||requiresLoadedVisual(source)&&NONE.equals(m.loadedVisualProfile))return null;
  var s=CorrectedGearSlotProjection.move(before,k,d.bag(),d.equip(),titles);return s!=null&&after(m).equals(CorrectedGearSavedProjection.digest(s,registry))?new Projection(s,source,d.equip()?k.physical(d.selected()):d.bag(),!CorrectedGearTitle.correctedOrdinary(source)):null;
 }
 static Mark read(class_2487 root,class_7225.class_7874 reg){
  if(root==null||reg==null||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!CorrectedGearSavedProjection.legacyAbsent(holder)||!holder.method_10573(ID,10))return null;var record=holder.method_10562(ID);var keys=new HashSet<>(Set.of("scope","lane","appearance","loaded_visual_profile","title_fingerprint"));boolean craft=record.method_10573("craft",10),move=record.method_10573("move",10);if(craft==move)return null;keys.add(craft?"craft":"move");if(!record.method_10541().equals(keys)||!record.method_10573("scope",10))return null;
  for(String k:List.of("lane","appearance","loaded_visual_profile","title_fingerprint"))if(!record.method_10573(k,8))return null;
  var s=record.method_10562("scope");if(!s.method_10541().equals(Set.of("owner","session","world","deployment","nonce","stage","geometry","packset","runtime","revision","observed","expires")))return null;
  for(String k:List.of("owner","session","world","deployment","nonce","stage","geometry","packset","runtime"))if(!s.method_10573(k,8))return null;for(String k:List.of("revision","observed","expires"))if(!s.method_10573(k,4))return null;
  var d=record.method_10562(craft?"craft":"move");var texts=craft?List.of("item","realm","profession","serial","before","after","recipe_index","output_fingerprint"):List.of("slot","instance","before","after");var ints=craft?List.of("rank","requested_grade","actual_grade","output_slot"):List.of("bag","selected");var longs=craft?List.of("tick","revision"):List.of("epoch","revision","tick");var all=new HashSet<String>();all.addAll(texts);all.addAll(ints);all.addAll(longs);if(move)all.add("equip");if(!d.method_10541().equals(all))return null;
  for(var k:texts)if(!d.method_10573(k,8))return null;for(var k:ints)if(!d.method_10573(k,3))return null;for(var k:longs)if(!d.method_10573(k,4))return null;if(move&&(!d.method_10573("equip",1)||(d.method_10571("equip")!=0&&d.method_10571("equip")!=1)))return null;
  try{return CODEC.parse(reg.method_57093(class_2509.field_11560),record).getOrThrow();}catch(RuntimeException|LinkageError refused){return null;}
 }
 static boolean readback(Mark m,class_2487 root,Projection expected,class_7225.class_7874 registry){
  if(!valid(m)||expected==null||!m.equals(read(root,registry)))return false;var actual=CorrectedGearSavedProjection.read(root,m.scope.owner(),registry);
  if(actual==null||!CorrectedGearSavedProjection.same(actual,expected.expected)||!after(m).equals(CorrectedGearSavedProjection.digest(actual,registry)))return false;var output=CRAFT.equals(m.lane)?actual.stack(m.craft.get().outputSlot()):m.move.get().equip()?actual.slot(slot(m)):actual.stack(m.move.get().bag());
  return class_1799.method_7973(output,expected.title)&&m.titleFingerprint.equals(Stage33GearOperationReceipt.itemDigest(output,registry));
 }
 static byte[] canonical(Mark m,String file,long committedTick){
  if(!valid(m)||file!=null&&(!hash(file)||committedTick<m.scope.observed()||committedTick>m.scope.expires()||committedTick-m.scope.observed()>40)||file==null&&committedTick!=-1)throw new IllegalArgumentException("invalid corrected gear evidence");
  var fields=new TreeMap<String,Object>();fields.put("schema",SCHEMA);fields.put("scope",m.scope.fields());fields.put("lane",m.lane);fields.put("appearance",m.appearance);fields.put("loadedVisualProfile",m.loadedVisualProfile);fields.put("titleFingerprint",m.titleFingerprint);
  if(m.craft.isPresent()){var d=m.craft.get();var v=new TreeMap<String,Object>();v.put("item",d.item());v.put("realm",d.realm());v.put("profession",d.profession());v.put("rank",d.rank());v.put("requestedGrade",d.requestedGrade());v.put("actualGrade",d.actualGrade());v.put("outputSlot",d.outputSlot());v.put("serial",d.serial().toString());v.put("revision",d.revision());v.put("tick",d.tick());v.put("before",d.before());v.put("after",d.after());v.put("recipeIndex",d.recipeIndex());v.put("outputFingerprint",d.outputFingerprint());fields.put("craft",v);}
  else{var d=m.move.get();var v=new TreeMap<String,Object>();v.put("slot",d.slot());v.put("bag",d.bag());v.put("selected",d.selected());v.put("equip",d.equip());v.put("instance",d.instance().toString());v.put("epoch",d.epoch());v.put("revision",d.revision());v.put("tick",d.tick());v.put("before",d.before());v.put("after",d.after());fields.put("move",v);}
  if(file!=null){fields.put("nativeFileSha",file);fields.put("committedTick",committedTick);}return new Gson().toJson(fields).getBytes(StandardCharsets.US_ASCII);
 }
 static String planSha(Mark m){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(canonical(m,null,-1)));}catch(Exception denied){return null;}}
 private CorrectedGearReceipt(){}
}
