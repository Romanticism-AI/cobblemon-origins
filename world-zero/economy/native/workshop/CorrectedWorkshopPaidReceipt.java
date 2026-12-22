package origins.workshop;

import com.google.gson.JsonObject;
import com.google.gson.JsonArray;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_2487;
import net.minecraft.class_7225;

/** Separate final-stage paid profession marker. Prior historical Workshop
 * marker and legacy mutation path are never adopted or promoted. */
final class CorrectedWorkshopPaidReceipt{
 static final String ID="origins:corrected_workshop_paid_v1",WIRE="origins/corrected-native-workshop-paid/1",GRAPH="e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6",WORKSHOP="b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630";
 record Recipe(String realm,String profession,int regionIndex,int profIndex,int weight,int code){}
 static final Map<String,Recipe> RECIPES=Map.of("stormfern_wrap",new Recipe("zapdos","art",1,0,8,20),"reedlock_poultice",new Recipe("zapdos","alch",1,2,12,30),"blackglass_rivet",new Recipe("moltres","black",2,1,8,40),"cistern_fitting",new Recipe("moltres","art",2,0,12,50));
 record Identity(String owner,String world,String deployment,String session,String nonce,long tick,long revision,long sharedRevision,String fencePlanSha,String intent,String recipe,int grade,String priorNonce){}
 record Scope(String stage,String geometry,String packset,String source){
  boolean valid(){return "ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390".equals(packset)&&(("444eb0882d4cecdc530683e21b6fa2f9c0197656843b7486747e33aa2e78d3df".equals(stage)&&"cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1".equals(geometry)&&"2354d1ec86b1fea408786c1d70ffa04146ab18567bdd1ee2949baea1b00e3a6b".equals(source))||("cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65".equals(stage)&&"60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba".equals(geometry)&&"39c52f9cb090196a0b68305d59cf02b746c6007a9f07536c0bf073da13859f81".equals(source)));}
 }
 record Mark(Scope scope,Identity identity,String beforeSha,String afterSha,WorkshopProgress before,WorkshopProgress after,int award,String gateSha,String xpSource){}
 static boolean valid(Mark m){
  if(m==null||m.scope==null||!m.scope.valid()||m.identity==null||m.before==null||m.after==null||!m.before.valid()||!m.after.valid())return false;var i=m.identity;
  if(!Arrays.asList(i.owner,i.world,i.deployment,i.session,i.nonce).stream().allMatch(NativeCaptureStockReceipt::uuid)||new HashSet<>(List.of(i.owner,i.world,i.deployment,i.session,i.nonce)).size()!=5||i.tick<0||i.revision<1||i.sharedRevision<1||i.grade<1||i.grade>3||i.priorNonce==null||(i.revision==1?!i.priorNonce.isEmpty():!NativeCaptureStockReceipt.uuid(i.priorNonce)||i.priorNonce.equals(i.nonce))||!Arrays.asList(i.fencePlanSha,i.intent,m.beforeSha,m.afterSha,m.gateSha,m.xpSource).stream().allMatch(NativeCaptureStockReceipt::hash)||m.beforeSha.equals(m.afterSha))return false;
  var r=i.recipe==null?null:RECIPES.get(i.recipe);if(r==null||m.before.firstPaid().contains(10)||m.after.firstPaid().contains(10)||m.before.rank().getFirst()!=0||!m.before.practice().subList(0,3).equals(List.of(0,0,0)))return false;
  for(int j=0;j<3;j++)if((long)m.before.rank().get(j)!=m.before.practice().subList(j*3,j*3+3).stream().mapToLong(Integer::longValue).sum())return false;int practice=r.regionIndex*3+r.profIndex,threshold=switch(i.grade){case 1->0;case 2->1;default->3;};
  if(m.before.practice().get(practice)<threshold)return false;
  var ranks=new ArrayList<>(m.before.rank());var pc=new ArrayList<>(m.before.practice());var xp=new ArrayList<>(m.before.xp());var first=new TreeSet<>(m.before.firstPaid());
  if(ranks.get(r.regionIndex)>=Integer.MAX_VALUE-1||pc.get(practice)>=Integer.MAX_VALUE-1)return false;
  ranks.set(r.regionIndex,ranks.get(r.regionIndex)+1);pc.set(practice,pc.get(practice)+1);
  int award=r.weight+2*(i.grade-1)+(first.add(r.code)?r.weight:0);int old=xp.get(r.profIndex);xp.set(r.profIndex,Math.min(576,old+award));
  return m.award==xp.get(r.profIndex)-old&&m.after.equals(new WorkshopProgress(ranks,pc,xp,List.copyOf(first)));
 }
 static boolean previous(Mark prior,Mark next){
  if(!valid(next))return false;var i=next.identity;
  if(prior==null)return i.revision==1&&i.priorNonce.isEmpty()&&next.before.equals(new WorkshopProgress(List.of(0,0,0),Collections.nCopies(9,0),List.of(0,0,0),List.of()));
  if(!valid(prior))return false;var p=prior.identity;
  return prior.scope.equals(next.scope)&&p.owner.equals(i.owner)&&p.world.equals(i.world)&&p.deployment.equals(i.deployment)&&p.revision<Long.MAX_VALUE&&p.revision+1==i.revision&&p.nonce.equals(i.priorNonce)&&p.sharedRevision<i.sharedRevision&&p.tick<=i.tick&&!p.nonce.equals(i.nonce)&&prior.after.equals(next.before);
 }
 static final Codec<Identity> IDENTITY=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("owner").forGetter(Identity::owner),Codec.STRING.fieldOf("world").forGetter(Identity::world),Codec.STRING.fieldOf("deployment").forGetter(Identity::deployment),Codec.STRING.fieldOf("session").forGetter(Identity::session),Codec.STRING.fieldOf("nonce").forGetter(Identity::nonce),Codec.LONG.fieldOf("tick").forGetter(Identity::tick),Codec.LONG.fieldOf("revision").forGetter(Identity::revision),Codec.LONG.fieldOf("shared_revision").forGetter(Identity::sharedRevision),Codec.STRING.fieldOf("fence_plan_sha").forGetter(Identity::fencePlanSha),Codec.STRING.fieldOf("intent").forGetter(Identity::intent),Codec.STRING.fieldOf("recipe").forGetter(Identity::recipe),Codec.INT.fieldOf("grade").forGetter(Identity::grade),Codec.STRING.fieldOf("prior_nonce").forGetter(Identity::priorNonce)).apply(x,Identity::new));
 static final Codec<Scope> SCOPE=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("stage").forGetter(Scope::stage),Codec.STRING.fieldOf("geometry").forGetter(Scope::geometry),Codec.STRING.fieldOf("packset").forGetter(Scope::packset),Codec.STRING.fieldOf("source").forGetter(Scope::source)).apply(x,Scope::new));
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(SCOPE.fieldOf("scope").forGetter(Mark::scope),IDENTITY.fieldOf("identity").forGetter(Mark::identity),Codec.STRING.fieldOf("before_sha").forGetter(Mark::beforeSha),Codec.STRING.fieldOf("after_sha").forGetter(Mark::afterSha),WorkshopProgress.CODEC.fieldOf("before_progress").forGetter(Mark::before),WorkshopProgress.CODEC.fieldOf("after_progress").forGetter(Mark::after),Codec.INT.fieldOf("award").forGetter(Mark::award),Codec.STRING.fieldOf("gate_sha").forGetter(Mark::gateSha),Codec.STRING.fieldOf("xp_source").forGetter(Mark::xpSource)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid exact final Workshop paid progress"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){
  if(root==null||reg==null||!descriptor(type)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;
  var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object m=data==null?null:data.get(type);return m instanceof Mark a&&valid(a)?a:null;
 }
 static boolean plan(Mark m,WorkshopNativeProjection.Plan p){
  if(!valid(m)||!WorkshopNativeProjection.validStage33(p))return false;var i=m.identity;
  return i.owner.equals(p.owner().toString())&&i.world.equals(p.world().toString())&&i.session.equals(p.session().toString())&&i.nonce.equals(p.nonce().toString())&&i.recipe.equals(p.recipe())&&i.grade==p.grade()&&i.revision==p.revision()+1&&m.beforeSha.equals(p.beforeSha())&&m.afterSha.equals(p.afterSha())&&m.before.digest().equals(p.beforeProgressSha())&&m.after.digest().equals(p.afterProgressSha());
 }
 static byte[] wire(Mark m,String file){
  if(!valid(m)||!NativeCaptureStockReceipt.hash(file))throw new IllegalArgumentException("exact Stage33 paid native receipt");var i=m.identity;var r=RECIPES.get(i.recipe);var o=new JsonObject();
  o.addProperty("schema",WIRE);o.addProperty("geometry",m.scope.geometry);o.addProperty("stage",m.scope.stage);o.addProperty("packset",m.scope.packset);o.addProperty("correctedSource",m.scope.source);o.addProperty("workshop",WORKSHOP);o.addProperty("graph",GRAPH);o.addProperty("world",i.world);o.addProperty("owner",i.owner);o.addProperty("session",i.session);o.addProperty("nonce",i.nonce);o.addProperty("deployment",i.deployment);o.addProperty("sharedRevision",i.sharedRevision);o.addProperty("fencePlanSha",i.fencePlanSha);o.addProperty("intent",i.intent);o.addProperty("tick",i.tick);o.addProperty("recipe",i.recipe);o.addProperty("grade",i.grade);o.addProperty("profession",r.profession);o.addProperty("realm",r.realm);o.addProperty("revision",i.revision);o.addProperty("priorNonce",i.priorNonce);o.addProperty("beforeSha",m.beforeSha);o.addProperty("afterSha",m.afterSha);o.addProperty("progressBefore",m.before.digest());o.addProperty("progressAfter",m.after.digest());o.addProperty("award",m.award);
  o.add("practiceBefore",array(m.before.practice()));o.add("practiceAfter",array(m.after.practice()));o.add("nativeXpBefore",array(m.before.xp()));o.add("nativeXpAfter",array(m.after.xp()));o.add("firstPaidAfter",array(m.after.firstPaid()));o.addProperty("gateSha",m.gateSha);o.addProperty("xpSource",m.xpSource);o.addProperty("nativeFileSha",file);
  return FinalGatherXpWire.canonical(o);
 }
 private static JsonArray array(List<Integer> xs){var a=new JsonArray();xs.forEach(a::add);return a;}
 private CorrectedWorkshopPaidReceipt(){}
}
