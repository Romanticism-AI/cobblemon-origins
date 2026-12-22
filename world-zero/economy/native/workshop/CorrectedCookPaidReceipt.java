package origins.workshop;

import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_2487;
import net.minecraft.class_7225;
import net.minecraft.class_1799;
import net.minecraft.class_2522;
import net.minecraft.class_2509;
import net.minecraft.class_2499;

/** Independent Cook food/progression same native player file. OFF. */
final class CorrectedCookPaidReceipt{
 static final String ID="origins:corrected_cook_paid_v1",WIRE="origins/corrected-native-cook-paid/1";
 record Recipe(int cost,int xp,int bonus,String source,String raw,String food){}
 static final Map<Integer,Recipe> RECIPES=Map.ofEntries(
Map.entry(11,new Recipe(2,8,8,"f5a9c5857db1089647a04881b5f137f1cd2e02ad3a4a885aa04692427b7404da","{components:{\"minecraft:custom_data\":{origins_seed:{key:\"river_pith\",quality:1}}},count:1,id:\"minecraft:wheat\"}","{components:{\"minecraft:custom_data\":{origins_craft:{key:\"meltwater_cake\",quality:1}},\"minecraft:custom_model_data\":423245,\"minecraft:custom_name\":'\"Meltwater Trail Cake Q1\"'},count:1,id:\"minecraft:bread\"}")),
Map.entry(21,new Recipe(2,6,6,"0e5049291985ea536d7cba8b67f4085de88ec6fe50386f05b96764e1e425917c","{components:{\"minecraft:custom_data\":{origins_rushwater:{quality:1,siltbud:1b}},\"minecraft:custom_name\":'\"Rushwater Siltbud Q1\"'},count:1,id:\"minecraft:fern\"}","{components:{\"minecraft:custom_data\":{origins_rushwater:{quality:1,ration:1b}},\"minecraft:custom_name\":'\"Rushwater Trail Ration Q1\"',\"minecraft:food\":{nutrition:2,saturation:0.4f}},count:1,id:\"minecraft:bread\"}")),
Map.entry(22,new Recipe(2,8,6,"0e5049291985ea536d7cba8b67f4085de88ec6fe50386f05b96764e1e425917c","{components:{\"minecraft:custom_data\":{origins_rushwater:{quality:2,siltbud:1b}},\"minecraft:custom_name\":'\"Rushwater Siltbud Q2\"'},count:1,id:\"minecraft:fern\"}","{components:{\"minecraft:custom_data\":{origins_rushwater:{quality:2,ration:1b}},\"minecraft:custom_name\":'\"Rushwater Trail Ration Q2\"',\"minecraft:food\":{nutrition:3,saturation:0.6f}},count:1,id:\"minecraft:bread\"}")),
Map.entry(31,new Recipe(3,8,8,"3d0ccf723ef4b0d0f450910ee369727bd4cbb214d535628154743491c8a01886","{components:{\"minecraft:custom_data\":{origins_ember_scrape:{quality:1,sootcap:1b}},\"minecraft:custom_name\":'\"Sootcap Q1\"'},count:1,id:\"minecraft:nether_sprouts\"}","{components:{\"minecraft:custom_data\":{origins_ember_scrape:{crumble:1b,quality:1}},\"minecraft:custom_name\":'\"Cinder Cap Crumble Q1\"',\"minecraft:food\":{eat_seconds:2.4f,nutrition:1,saturation:1.0f}},count:1,id:\"minecraft:cookie\"}")),
Map.entry(32,new Recipe(3,10,8,"3d0ccf723ef4b0d0f450910ee369727bd4cbb214d535628154743491c8a01886","{components:{\"minecraft:custom_data\":{origins_ember_scrape:{quality:2,sootcap:1b}},\"minecraft:custom_name\":'\"Sootcap Q2\"'},count:1,id:\"minecraft:nether_sprouts\"}","{components:{\"minecraft:custom_data\":{origins_ember_scrape:{crumble:1b,quality:2}},\"minecraft:custom_name\":'\"Cinder Cap Crumble Q2\"',\"minecraft:food\":{eat_seconds:2.4f,nutrition:2,saturation:1.2f}},count:1,id:\"minecraft:cookie\"}")),
Map.entry(33,new Recipe(3,12,8,"3d0ccf723ef4b0d0f450910ee369727bd4cbb214d535628154743491c8a01886","{components:{\"minecraft:custom_data\":{origins_ember_scrape:{quality:3,sootcap:1b}},\"minecraft:custom_name\":'\"Sootcap Q3\"'},count:1,id:\"minecraft:nether_sprouts\"}","{components:{\"minecraft:custom_data\":{origins_ember_scrape:{crumble:1b,quality:3}},\"minecraft:custom_name\":'\"Cinder Cap Crumble Q3\"',\"minecraft:food\":{eat_seconds:2.4f,nutrition:3,saturation:1.4f}},count:1,id:\"minecraft:cookie\"}"))
 );
 record Progress(int xp,List<Integer> first,List<Integer> practice){
  Progress{first=List.copyOf(first);practice=List.copyOf(practice);}
  boolean valid(){if(xp<0||xp>576||practice.size()!=3||!first.equals(List.copyOf(new TreeSet<>(first)))||first.stream().anyMatch(x->x<1||x>3))return false;for(int i=0;i<3;i++)if(practice.get(i)<0||practice.get(i)>3||first.contains(i+1)!=(practice.get(i)>0))return false;return true;}
  JsonObject json(){var o=new JsonObject();o.addProperty("xp",xp);o.add("first",array(first));o.add("practice",array(practice));return o;}
 }
 static final Progress FRESH=new Progress(0,List.of(),List.of(0,0,0));
 record Identity(String owner,String world,String deployment,String session,String nonce,long tick,long revision,long sharedRevision,String fencePlanSha,String intent,int realm,int quality,String priorNonce){}
 record Scope(String stage,String geometry,String packset,String source){
  boolean valid(){return "ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390".equals(packset)&&(("444eb0882d4cecdc530683e21b6fa2f9c0197656843b7486747e33aa2e78d3df".equals(stage)&&"cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1".equals(geometry)&&"2354d1ec86b1fea408786c1d70ffa04146ab18567bdd1ee2949baea1b00e3a6b".equals(source))||("cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65".equals(stage)&&"60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba".equals(geometry)&&"39c52f9cb090196a0b68305d59cf02b746c6007a9f07536c0bf073da13859f81".equals(source)));}
 }
 record Mark(Scope scope,Identity identity,int selected,int slot,String gateSha,String beforeSha,String afterSha,Progress before,Progress after,int award){}
 static Recipe recipe(Identity i){return i==null?null:RECIPES.get(i.realm*10+i.quality);}
 static boolean valid(Mark m){
  if(m==null||m.scope==null||!m.scope.valid()||m.identity==null||m.before==null||m.after==null||!m.before.valid()||!m.after.valid())return false;var i=m.identity;var r=recipe(i);
  if(r==null||i.realm<1||i.realm>3||i.quality<1||i.quality>3||!Arrays.asList(i.owner,i.world,i.deployment,i.session,i.nonce).stream().allMatch(NativeCaptureStockReceipt::uuid)||new HashSet<>(List.of(i.owner,i.world,i.deployment,i.session,i.nonce)).size()!=5||i.tick<0||i.revision<1||i.sharedRevision<1||i.priorNonce==null||(i.revision==1?!i.priorNonce.isEmpty():!NativeCaptureStockReceipt.uuid(i.priorNonce)||i.priorNonce.equals(i.nonce))||!Arrays.asList(i.fencePlanSha,i.intent,m.beforeSha,m.afterSha,m.gateSha).stream().allMatch(NativeCaptureStockReceipt::hash)||m.beforeSha.equals(m.afterSha)||m.selected<0||m.selected>8||m.slot<0||m.slot>35)return false;
  var prior=new TreeSet<>(m.before.first);var practice=new ArrayList<>(m.before.practice);practice.set(i.realm-1,Math.min(3,practice.get(i.realm-1)+1));int xp=Math.min(576,m.before.xp+r.xp+(prior.add(i.realm)?r.bonus:0));return m.award==xp-m.before.xp&&m.after.equals(new Progress(xp,List.copyOf(prior),practice));
 }
 static boolean previous(Mark p,Mark n){if(!valid(n))return false;var i=n.identity;if(p==null)return i.revision==1&&i.priorNonce.isEmpty()&&n.before.equals(FRESH);if(!valid(p))return false;var o=p.identity;return p.scope.equals(n.scope)&&o.owner.equals(i.owner)&&o.world.equals(i.world)&&o.deployment.equals(i.deployment)&&o.revision<Long.MAX_VALUE&&o.revision+1==i.revision&&o.nonce.equals(i.priorNonce)&&o.sharedRevision<i.sharedRevision&&o.tick<=i.tick&&p.after.equals(n.before);}
 static final Codec<Progress> PROGRESS=RecordCodecBuilder.create(x->x.group(Codec.INT.fieldOf("xp").forGetter(Progress::xp),Codec.INT.listOf().fieldOf("first").forGetter(Progress::first),Codec.INT.listOf().fieldOf("practice").forGetter(Progress::practice)).apply(x,Progress::new));
 static final Codec<Identity> IDENTITY=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("owner").forGetter(Identity::owner),Codec.STRING.fieldOf("world").forGetter(Identity::world),Codec.STRING.fieldOf("deployment").forGetter(Identity::deployment),Codec.STRING.fieldOf("session").forGetter(Identity::session),Codec.STRING.fieldOf("nonce").forGetter(Identity::nonce),Codec.LONG.fieldOf("tick").forGetter(Identity::tick),Codec.LONG.fieldOf("revision").forGetter(Identity::revision),Codec.LONG.fieldOf("shared_revision").forGetter(Identity::sharedRevision),Codec.STRING.fieldOf("fence_plan_sha").forGetter(Identity::fencePlanSha),Codec.STRING.fieldOf("intent").forGetter(Identity::intent),Codec.INT.fieldOf("realm").forGetter(Identity::realm),Codec.INT.fieldOf("quality").forGetter(Identity::quality),Codec.STRING.fieldOf("prior_nonce").forGetter(Identity::priorNonce)).apply(x,Identity::new));
 static final Codec<Scope> SCOPE=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("stage").forGetter(Scope::stage),Codec.STRING.fieldOf("geometry").forGetter(Scope::geometry),Codec.STRING.fieldOf("packset").forGetter(Scope::packset),Codec.STRING.fieldOf("source").forGetter(Scope::source)).apply(x,Scope::new));
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(SCOPE.fieldOf("scope").forGetter(Mark::scope),IDENTITY.fieldOf("identity").forGetter(Mark::identity),Codec.INT.fieldOf("selected").forGetter(Mark::selected),Codec.INT.fieldOf("slot").forGetter(Mark::slot),Codec.STRING.fieldOf("gate_sha").forGetter(Mark::gateSha),Codec.STRING.fieldOf("before_sha").forGetter(Mark::beforeSha),Codec.STRING.fieldOf("after_sha").forGetter(Mark::afterSha),PROGRESS.fieldOf("before").forGetter(Mark::before),PROGRESS.fieldOf("after").forGetter(Mark::after),Codec.INT.fieldOf("award").forGetter(Mark::award)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid paid Cook native proof"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){if(root==null||reg==null||!descriptor(type)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object m=data==null?null:data.get(type);return m instanceof Mark a&&valid(a)?a:null;}
 static class_1799 item(String text,class_7225.class_7874 reg)throws Exception{return class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(text)).getOrThrow();}
 static boolean exactDelta(Mark m,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after){
  if(!valid(m)||before==null||after==null||before.size()!=41||after.size()!=41||!m.beforeSha.equals(FinalGatherXpReceipt.inventoryDigest(before))||!m.afterSha.equals(FinalGatherXpReceipt.inventoryDigest(after)))return false;var r=recipe(m.identity);var input=new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(r.raw),r.cost,null,null);var output=new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(r.food),1,null,null);int first=-1;for(int n=0;n<36;n++)if(input.equals(before.get(n))){first=n;break;}if(first!=m.slot||!output.equals(after.get(first)))return false;for(int n=0;n<41;n++)if(n!=first&&!Objects.equals(before.get(n),after.get(n)))return false;return true;
 }
 static class_1799[] prepare(Mark m,List<WorkshopNativeProjection.Cell> before,class_1799[] original,class_7225.class_7874 reg){
  if(!valid(m)||before==null||!before.equals(WorkshopNativeProjection.read(original,reg)))return null;
  try{var next=original.clone();next[m.slot]=item(recipe(m.identity).food,reg);return exactDelta(m,before,WorkshopNativeProjection.read(next,reg))?next:null;}catch(Exception|LinkageError refusal){return null;}
 }
 static boolean exactSameRoot(class_2487 root,Mark mark,List<WorkshopNativeProjection.Cell> before,AttachmentType<Mark> type,class_7225.class_7874 reg){
  if(!valid(mark)||root==null||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!mark.identity.owner.equals(root.method_25926("UUID").toString())||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=mark.selected||!mark.equals(extract(root,type,reg)))return false;
  try{if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(n.method_10571("Slot")),i=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(i<0||seen[i])return false;seen[i]=true;slots[i]=class_1799.field_24671.parse(ops,n).getOrThrow();if(slots[i].method_7960())return false;}
   return exactDelta(mark,before,WorkshopNativeProjection.read(slots,reg));
  }catch(RuntimeException|LinkageError refusal){return false;}
 }
 static byte[] wire(Mark m,String file){if(!valid(m)||!NativeCaptureStockReceipt.hash(file))throw new IllegalArgumentException("exact Cook native proof");var i=m.identity;var o=new JsonObject();
  o.addProperty("schema",WIRE);o.addProperty("geometry",m.scope.geometry);o.addProperty("stage",m.scope.stage);o.addProperty("packset",m.scope.packset);o.addProperty("correctedSource",m.scope.source);o.addProperty("source",recipe(i).source);o.addProperty("owner",i.owner);o.addProperty("world",i.world);o.addProperty("session",i.session);o.addProperty("deployment",i.deployment);o.addProperty("nonce",i.nonce);o.addProperty("tick",i.tick);o.addProperty("realm",i.realm);o.addProperty("quality",i.quality);o.addProperty("revision",i.revision);o.addProperty("priorNonce",i.priorNonce);o.addProperty("selected",m.selected);o.addProperty("slot",m.slot);o.addProperty("sharedRevision",i.sharedRevision);o.addProperty("fencePlanSha",i.fencePlanSha);o.addProperty("intent",i.intent);o.addProperty("gateSha",m.gateSha);o.addProperty("beforeSha",m.beforeSha);o.addProperty("afterSha",m.afterSha);o.add("beforeProgress",m.before.json());o.add("afterProgress",m.after.json());o.addProperty("award",m.award);o.addProperty("nativeFileSha",file);return FinalGatherXpWire.canonical(o);
 }
 private static JsonArray array(List<Integer> xs){var a=new JsonArray();xs.forEach(a::add);return a;}
 private CorrectedCookPaidReceipt(){}
}
