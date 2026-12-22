package origins.equipment;

import com.google.gson.Gson;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import net.minecraft.*;
import origins.partybond.root.CorrectedSignatureAffinityWitness;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Separate corrected SIGNATURE_CRAFT same-file wire. Old basic GEAR_CRAFT and historical
 * signature escrow are never reused or migrated. Exact per-slot debit set is part of plan. */
final class CorrectedSignatureCraftReceipt{
 static final String ID="origins:corrected_woodland_signature_craft_v1",LANE="SIGNATURE_CRAFT",SCHEMA="origins/corrected-woodland-signature-craft/1";
 record Detail(String recipe,int outputSlot,UUID serial,UUID specimen,String profileSha,long profileRevision,int characterLevel,int rank,int paidPractice,String before,String after,List<CorrectedSignatureCraftProjection.Debit> debits){
  Detail{debits=debits==null?null:List.copyOf(debits);}
 }
 record Mark(CorrectedGearScope scope,String loadedVisualProfile,String titleFingerprint,Detail craft){}
 record Proposal(Mark mark,CorrectedOwnerPermit.Plan common,CorrectedSignatureCraftProjection.Result expected){}
 private static boolean hash(String s){return CorrectedGearReceipt.hash(s);}
 private static List<CorrectedSignatureCraftProjection.Debit> sorted(List<CorrectedSignatureCraftProjection.Debit> x){return x.stream().sorted(Comparator.comparingInt(CorrectedSignatureCraftProjection.Debit::slot)).toList();}
 static boolean valid(Mark m){
  if(m==null||m.scope()==null||!m.scope().valid()||!hash(m.loadedVisualProfile())||CorrectedGearScope.PACKSET.equals(m.loadedVisualProfile())||!hash(m.titleFingerprint())||m.craft()==null)return false;
  var d=m.craft();var r=CorrectedSignaturePilotPolicy.rule(d.recipe());var s=m.scope();if(r==null||d.outputSlot()<0||d.outputSlot()>=36||!hash(d.profileSha())||d.profileRevision()<0||d.characterLevel()<r.level()||d.characterLevel()>10||d.rank()<r.rank()||d.rank()>3||d.paidPractice()<r.paidPractice()||d.paidPractice()>1000000||!hash(d.before())||!hash(d.after())||d.before().equals(d.after())||d.debits()==null||d.debits().isEmpty()||d.debits().size()>35)return false;
  var ids=Arrays.asList(s.owner(),s.session(),s.world(),s.deployment(),s.nonce(),d.serial(),d.specimen());if(!ids.stream().allMatch(Stage33GearOperationReceipt::uuid)||new HashSet<>(ids).size()!=ids.size())return false;
  var expected=new TreeMap<String,Integer>();for(var x:r.debits())expected.put(x.key()+"/"+x.grade(),x.units());var got=new TreeMap<String,Integer>();int prior=-1;
  for(var x:d.debits()){if(x==null||x.slot()<=prior||x.slot()>=36||x.slot()==d.outputSlot()||x.before()<1||x.before()>64||x.after()<0||x.after()>=x.before())return false;prior=x.slot();String k=x.key()+"/"+x.grade();if(!expected.containsKey(k))return false;got.merge(k,x.before()-x.after(),Integer::sum);}
  return got.equals(expected);
 }
 static final Codec<CorrectedSignatureCraftProjection.Debit> DEBIT=RecordCodecBuilder.create(x->x.group(Codec.INT.fieldOf("slot").forGetter(CorrectedSignatureCraftProjection.Debit::slot),Codec.STRING.fieldOf("key").forGetter(CorrectedSignatureCraftProjection.Debit::key),Codec.INT.fieldOf("grade").forGetter(CorrectedSignatureCraftProjection.Debit::grade),Codec.INT.fieldOf("before").forGetter(CorrectedSignatureCraftProjection.Debit::before),Codec.INT.fieldOf("after").forGetter(CorrectedSignatureCraftProjection.Debit::after)).apply(x,CorrectedSignatureCraftProjection.Debit::new));
 static final Codec<Detail> DETAIL=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("recipe").forGetter(Detail::recipe),Codec.INT.fieldOf("output_slot").forGetter(Detail::outputSlot),Stage33GearOperationReceipt.UUID_CODEC.fieldOf("serial").forGetter(Detail::serial),Stage33GearOperationReceipt.UUID_CODEC.fieldOf("specimen").forGetter(Detail::specimen),Codec.STRING.fieldOf("profile_sha").forGetter(Detail::profileSha),Codec.LONG.fieldOf("profile_revision").forGetter(Detail::profileRevision),Codec.INT.fieldOf("character_level").forGetter(Detail::characterLevel),Codec.INT.fieldOf("rank").forGetter(Detail::rank),Codec.INT.fieldOf("paid_practice").forGetter(Detail::paidPractice),Codec.STRING.fieldOf("before").forGetter(Detail::before),Codec.STRING.fieldOf("after").forGetter(Detail::after),DEBIT.listOf().fieldOf("debits").forGetter(Detail::debits)).apply(x,Detail::new));
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(CorrectedGearScope.CODEC.fieldOf("scope").forGetter(Mark::scope),Codec.STRING.fieldOf("loaded_visual_profile").forGetter(Mark::loadedVisualProfile),Codec.STRING.fieldOf("title_fingerprint").forGetter(Mark::titleFingerprint),DETAIL.fieldOf("craft").forGetter(Mark::craft)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid corrected signature craft"));
 static byte[] canonical(Mark m,String file,long committedTick){
  if(!valid(m)||file!=null&&(!hash(file)||committedTick<m.scope().observed()||committedTick>m.scope().expires()||committedTick-m.scope().observed()>40)||file==null&&committedTick!=-1)throw new IllegalArgumentException("invalid corrected signature receipt");
  var d=m.craft();var r=CorrectedSignaturePilotPolicy.rule(d.recipe());var fields=new TreeMap<String,Object>();fields.put("schema",SCHEMA);fields.put("scope",m.scope().fields());fields.put("lane",LANE);fields.put("appearance",CorrectedSignatureTitle.APPEARANCE);fields.put("loadedVisualProfile",m.loadedVisualProfile());fields.put("titleFingerprint",m.titleFingerprint());
  var c=new TreeMap<String,Object>();c.put("recipe",d.recipe());c.put("item",r.item());c.put("family",r.family());c.put("species",r.species());c.put("realm",r.realm());c.put("profession",r.profession());c.put("grade",r.grade());c.put("outputSlot",d.outputSlot());c.put("serial",d.serial().toString());c.put("specimen",d.specimen().toString());c.put("profileSha",d.profileSha());c.put("profileRevision",d.profileRevision());c.put("characterLevel",d.characterLevel());c.put("rank",d.rank());c.put("paidPractice",d.paidPractice());c.put("before",d.before());c.put("after",d.after());c.put("recipeIndex",Stage33SignatureNativeFactory.RECIPES);
  var debits=new ArrayList<Map<String,Object>>();for(var x:d.debits()){var v=new TreeMap<String,Object>();v.put("slot",x.slot());v.put("key",x.key());v.put("grade",x.grade());v.put("before",x.before());v.put("after",x.after());debits.add(v);}c.put("debits",debits);fields.put("craft",c);
  if(file!=null){fields.put("nativeFileSha",file);fields.put("committedTick",committedTick);}return new Gson().toJson(fields).getBytes(StandardCharsets.US_ASCII);
 }
 static String planSha(Mark m){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(canonical(m,null,-1)));}catch(Exception denied){return null;}}
 static CorrectedSignatureCraftProjection.Result project(Mark m,Stage33GearSlotProjection.Snapshot before,Stage33CompleteSignatureVisualFactory.Seat visual,class_7225.class_7874 registry){
  if(!valid(m)||before==null||registry==null||!m.craft().before().equals(CorrectedGearSavedProjection.digest(before,registry)))return null;var d=m.craft();var q=new CorrectedSignatureCraftProjection.Request(m.scope().owner(),d.serial(),d.recipe(),d.outputSlot());
  var p=CorrectedSignatureCraftProjection.project(q,before,visual,m.scope().session(),registry);if(p==null||!d.debits().equals(sorted(p.debits()))||!d.after().equals(CorrectedGearSavedProjection.digest(p.expected(),registry))||!m.titleFingerprint().equals(CorrectedGearSlotProjection.fingerprint(p.title(),registry)))return null;return p;
 }
 static Proposal propose(CorrectedGearScope scope,CorrectedSignatureCraftProjection.Request q,Stage33GearSlotProjection.Snapshot before,Stage33CompleteSignatureVisualFactory.Seat visual,String loadedProfile,CorrectedSignatureAffinityWitness affinity,int rank,int paidPractice,class_3218 w,class_3222 actor){
  if(scope==null||!scope.valid()||q==null||before==null||actor==null||w==null||actor.method_45163()==null||!scope.owner().equals(actor.method_5667())||!scope.owner().equals(q.owner())||!scope.session().equals(actor.method_45163().comp_1085())||scope.observed()!=w.method_8510()||!CorrectedSignaturePilotPolicy.affinity(CorrectedSignaturePilotPolicy.rule(q.recipe()),affinity,w,actor))return null;
  var reg=w.method_30349();var p=CorrectedSignatureCraftProjection.project(q,before,visual,scope.session(),reg);if(p==null)return null;
  var d=new Detail(q.recipe(),q.outputSlot(),q.serial(),affinity.specimen(),affinity.nativeProfileSha(),affinity.profileRevision(),affinity.level(),rank,paidPractice,CorrectedGearSavedProjection.digest(before,reg),CorrectedGearSavedProjection.digest(p.expected(),reg),sorted(p.debits()));
  var m=new Mark(scope,loadedProfile,CorrectedGearSlotProjection.fingerprint(p.title(),reg),d);String intent=planSha(m);if(intent==null)return null;var repeat=project(m,before,visual,reg);if(repeat==null)return null;var common=new CorrectedOwnerPermit.Plan(scope.stage(),scope.geometry(),scope.packset(),scope.world(),scope.deployment(),scope.owner(),scope.session(),scope.nonce(),LANE,scope.revision(),scope.observed(),scope.expires(),intent);
  return scope.matches(common,LANE,intent)?new Proposal(m,common,repeat):null;
 }
 static Mark read(class_2487 root,class_7225.class_7874 reg){
  if(root==null||reg==null||!root.method_10573("fabric:attachments",10))return null;var att=root.method_10562("fabric:attachments");if(!CorrectedGearSavedProjection.legacyAbsent(att)||!att.method_10573(ID,10))return null;var n=att.method_10562(ID);
  if(!n.method_10541().equals(Set.of("scope","loaded_visual_profile","title_fingerprint","craft"))||!n.method_10573("scope",10)||!n.method_10573("craft",10)||!n.method_10573("loaded_visual_profile",8)||!n.method_10573("title_fingerprint",8))return null;
  var s=n.method_10562("scope");if(!s.method_10541().equals(Set.of("owner","session","world","deployment","nonce","stage","geometry","packset","runtime","revision","observed","expires")))return null;
  for(String k:List.of("owner","session","world","deployment","nonce","stage","geometry","packset","runtime"))if(!s.method_10573(k,8))return null;for(String k:List.of("revision","observed","expires"))if(!s.method_10573(k,4))return null;
  var d=n.method_10562("craft");if(!d.method_10541().equals(Set.of("recipe","output_slot","serial","specimen","profile_sha","profile_revision","character_level","rank","paid_practice","before","after","debits")))return null;
  for(String k:List.of("recipe","serial","specimen","profile_sha","before","after"))if(!d.method_10573(k,8))return null;for(String k:List.of("output_slot","character_level","rank","paid_practice"))if(!d.method_10573(k,3))return null;if(!d.method_10573("profile_revision",4)||!d.method_10573("debits",9))return null;
  var list=d.method_10554("debits",10);if(list.isEmpty()||list.size()>35)return null;for(var x:list){if(!(x instanceof class_2487 row)||!row.method_10541().equals(Set.of("slot","key","grade","before","after"))||!row.method_10573("key",8))return null;for(String k:List.of("slot","grade","before","after"))if(!row.method_10573(k,3))return null;}
  try{return CODEC.parse(reg.method_57093(class_2509.field_11560),n).getOrThrow();}catch(RuntimeException|LinkageError denied){return null;}
 }
 static boolean previous(Mark prior,Mark next){return valid(next)&&(prior==null||valid(prior)&&next.scope().sameOwnerDeployment(prior.scope())&&prior.scope().revision()<next.scope().revision()&&prior.scope().observed()<=next.scope().observed()&&!prior.scope().nonce().equals(next.scope().nonce())&&!prior.craft().serial().equals(next.craft().serial()));}
 static boolean readback(Mark m,class_2487 root,CorrectedSignatureCraftProjection.Result expected,class_7225.class_7874 registry){
  if(!valid(m)||expected==null||!m.equals(read(root,registry)))return false;var actual=CorrectedGearSavedProjection.read(root,m.scope().owner(),registry);return actual!=null&&CorrectedGearSavedProjection.same(actual,expected.expected())&&m.craft().after().equals(CorrectedGearSavedProjection.digest(actual,registry))&&class_1799.method_7973(actual.stack(m.craft().outputSlot()),expected.title())&&m.titleFingerprint().equals(CorrectedGearSlotProjection.fingerprint(actual.stack(m.craft().outputSlot()),registry));
 }
 private CorrectedSignatureCraftReceipt(){}
}
