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

/** Independent Alchemy food/progression same native player file. OFF. */
final class CorrectedAlchemyPaidReceipt{
 static final String ID="origins:corrected_alchemy_paid_v1",WIRE="origins/corrected-native-alchemy-paid/1";
 record Recipe(int cost,int xp,int bonus,String source,String raw,String food,String material,int materialGrade,int rawReserve,int materialReserve){}
 static final Map<Integer,Recipe> RECIPES=Map.ofEntries(
Map.entry(11,new Recipe(1,6,6,"93fe1dea1abc0521e11fa0bf9dae1f680be112bfd6f6fa301a551b8d3b0e298c","{components:{\"minecraft:custom_data\":{origins_seed:{key:\"river_pith\",quality:1}}},count:1,id:\"minecraft:wheat\"}","{components:{\"minecraft:custom_data\":{origins_alchemy:{quality:1,recipe:\"meltwater_lantern_salve\"}},\"minecraft:custom_name\":'\"Meltwater Lantern Salve Q1\"',\"minecraft:max_stack_size\":1},count:1,id:\"minecraft:paper\"}","frostpine_timber",1,2,2)),
Map.entry(12,new Recipe(2,9,0,"93fe1dea1abc0521e11fa0bf9dae1f680be112bfd6f6fa301a551b8d3b0e298c","{components:{\"minecraft:custom_data\":{origins_seed:{key:\"river_pith\",quality:1}}},count:1,id:\"minecraft:wheat\"}","{components:{\"minecraft:custom_data\":{origins_alchemy:{quality:2,recipe:\"meltwater_lantern_salve\"}},\"minecraft:custom_name\":'\"Meltwater Lantern Salve Q2\"',\"minecraft:max_stack_size\":1},count:1,id:\"minecraft:paper\"}","frostpine_timber",2,2,2)),
Map.entry(32,new Recipe(1,8,8,"83950a1c3a1252be25cf944e5761943f49cce8151da0579a8ce7425c4229f069","{components:{\"minecraft:custom_data\":{origins_ember_scrape:{quality:2,sootcap:1b}},\"minecraft:custom_name\":'\"Sootcap Q2\"'},count:1,id:\"minecraft:nether_sprouts\"}","{components:{\"minecraft:custom_data\":{origins_alchemy:{quality:2,recipe:\"blackglass_survey_chalk\"}},\"minecraft:custom_name\":'\"Blackglass Survey Chalk Q2\"',\"minecraft:max_stack_size\":1},count:1,id:\"minecraft:paper\"}","blackglass_copper",1,3,3))
 );
 record Progress(int xp,List<Integer> first,List<Integer> practice,int q1paid){
  Progress{first=List.copyOf(first);practice=List.copyOf(practice);}
  boolean valid(){if(xp<0||xp>576||practice.size()!=3||!first.equals(List.copyOf(new TreeSet<>(first)))||first.stream().anyMatch(x->x!=1&&x!=3)||practice.get(0)<0||practice.get(0)>3||practice.get(1)!=0||practice.get(2)!=0||q1paid<0||q1paid>2||q1paid>practice.get(0)||q1paid==1&&practice.get(0)!=1)return false;return first.contains(1)==(practice.get(0)>0)&&(q1paid>0)==(practice.get(0)>0);}
  JsonObject json(){var o=new JsonObject();o.addProperty("xp",xp);o.add("first",array(first));o.add("practice",array(practice));o.addProperty("q1paid",q1paid);return o;}
 }
 static final Progress FRESH=new Progress(0,List.of(),List.of(0,0,0),0);
 record Debit(int slot,int count){}
 record Identity(String owner,String world,String deployment,String session,String nonce,long tick,long revision,long sharedRevision,String fencePlanSha,String intent,int realm,int quality,String priorNonce){}
 record Scope(String stage,String geometry,String packset,String source){
  boolean valid(){return "ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390".equals(packset)&&(("444eb0882d4cecdc530683e21b6fa2f9c0197656843b7486747e33aa2e78d3df".equals(stage)&&"cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1".equals(geometry)&&"2354d1ec86b1fea408786c1d70ffa04146ab18567bdd1ee2949baea1b00e3a6b".equals(source))||("cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65".equals(stage)&&"60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba".equals(geometry)&&"39c52f9cb090196a0b68305d59cf02b746c6007a9f07536c0bf073da13859f81".equals(source)));}
 }
 record Mark(Scope scope,Identity identity,int selected,int slot,String gateSha,String beforeSha,String afterSha,Progress before,Progress after,int award,List<Debit> debits){Mark{debits=List.copyOf(debits);}}
 static Recipe recipe(Identity i){return i==null?null:RECIPES.get(i.realm*10+i.quality);}
 static boolean valid(Mark m){
  if(m==null||m.scope==null||!m.scope.valid()||m.identity==null||m.before==null||m.after==null||!m.before.valid()||!m.after.valid())return false;var i=m.identity;var r=recipe(i);
  if(r==null||i.realm<1||i.realm>3||i.quality<1||i.quality>3||!Arrays.asList(i.owner,i.world,i.deployment,i.session,i.nonce).stream().allMatch(NativeCaptureStockReceipt::uuid)||new HashSet<>(List.of(i.owner,i.world,i.deployment,i.session,i.nonce)).size()!=5||i.tick<0||i.revision<1||i.sharedRevision<1||i.priorNonce==null||(i.revision==1?!i.priorNonce.isEmpty():!NativeCaptureStockReceipt.uuid(i.priorNonce)||i.priorNonce.equals(i.nonce))||!Arrays.asList(i.fencePlanSha,i.intent,m.beforeSha,m.afterSha,m.gateSha).stream().allMatch(NativeCaptureStockReceipt::hash)||m.beforeSha.equals(m.afterSha)||m.selected<0||m.selected>8||m.slot<0||m.slot>35)return false;
  if(m.debits.isEmpty()||m.debits.size()>3||m.debits.stream().anyMatch(d->d.slot<0||d.slot>=41||d.count<1||d.count>2)||i.realm==1&&i.quality==2&&m.before.q1paid!=2)return false;
  var prior=new TreeSet<>(m.before.first);var practice=new ArrayList<>(m.before.practice);int q1=m.before.q1paid;if(i.realm==1){practice.set(0,Math.min(3,practice.get(0)+1));if(i.quality==1)q1=Math.min(2,q1+1);}int xp=Math.min(576,m.before.xp+r.xp+(prior.add(i.realm)?r.bonus:0));return m.award==xp-m.before.xp&&m.after.equals(new Progress(xp,List.copyOf(prior),practice,q1));
 }
 static boolean previous(Mark p,Mark n){if(!valid(n))return false;var i=n.identity;if(p==null)return i.revision==1&&i.priorNonce.isEmpty()&&n.before.equals(FRESH);if(!valid(p))return false;var o=p.identity;return p.scope.equals(n.scope)&&o.owner.equals(i.owner)&&o.world.equals(i.world)&&o.deployment.equals(i.deployment)&&o.revision<Long.MAX_VALUE&&o.revision+1==i.revision&&o.nonce.equals(i.priorNonce)&&o.sharedRevision<i.sharedRevision&&o.tick<=i.tick&&p.after.equals(n.before);}
 static final Codec<Progress> PROGRESS=RecordCodecBuilder.create(x->x.group(Codec.INT.fieldOf("xp").forGetter(Progress::xp),Codec.INT.listOf().fieldOf("first").forGetter(Progress::first),Codec.INT.listOf().fieldOf("practice").forGetter(Progress::practice),Codec.INT.fieldOf("q1paid").forGetter(Progress::q1paid)).apply(x,Progress::new));
 static final Codec<Identity> IDENTITY=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("owner").forGetter(Identity::owner),Codec.STRING.fieldOf("world").forGetter(Identity::world),Codec.STRING.fieldOf("deployment").forGetter(Identity::deployment),Codec.STRING.fieldOf("session").forGetter(Identity::session),Codec.STRING.fieldOf("nonce").forGetter(Identity::nonce),Codec.LONG.fieldOf("tick").forGetter(Identity::tick),Codec.LONG.fieldOf("revision").forGetter(Identity::revision),Codec.LONG.fieldOf("shared_revision").forGetter(Identity::sharedRevision),Codec.STRING.fieldOf("fence_plan_sha").forGetter(Identity::fencePlanSha),Codec.STRING.fieldOf("intent").forGetter(Identity::intent),Codec.INT.fieldOf("realm").forGetter(Identity::realm),Codec.INT.fieldOf("quality").forGetter(Identity::quality),Codec.STRING.fieldOf("prior_nonce").forGetter(Identity::priorNonce)).apply(x,Identity::new));
 static final Codec<Debit> DEBIT=RecordCodecBuilder.create(x->x.group(Codec.INT.fieldOf("slot").forGetter(Debit::slot),Codec.INT.fieldOf("count").forGetter(Debit::count)).apply(x,Debit::new));
 static final Codec<Scope> SCOPE=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("stage").forGetter(Scope::stage),Codec.STRING.fieldOf("geometry").forGetter(Scope::geometry),Codec.STRING.fieldOf("packset").forGetter(Scope::packset),Codec.STRING.fieldOf("source").forGetter(Scope::source)).apply(x,Scope::new));
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(SCOPE.fieldOf("scope").forGetter(Mark::scope),IDENTITY.fieldOf("identity").forGetter(Mark::identity),Codec.INT.fieldOf("selected").forGetter(Mark::selected),Codec.INT.fieldOf("slot").forGetter(Mark::slot),Codec.STRING.fieldOf("gate_sha").forGetter(Mark::gateSha),Codec.STRING.fieldOf("before_sha").forGetter(Mark::beforeSha),Codec.STRING.fieldOf("after_sha").forGetter(Mark::afterSha),PROGRESS.fieldOf("before").forGetter(Mark::before),PROGRESS.fieldOf("after").forGetter(Mark::after),Codec.INT.fieldOf("award").forGetter(Mark::award),DEBIT.listOf().fieldOf("debits").forGetter(Mark::debits)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid paid Alchemy native proof"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){if(root==null||reg==null||!descriptor(type)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object m=data==null?null:data.get(type);return m instanceof Mark a&&valid(a)?a:null;}
 static class_1799 item(String text,class_7225.class_7874 reg)throws Exception{return class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(text)).getOrThrow();}
 static String materialText(Recipe r,int q){return NativeGatherProjection.commodityText(r.material.equals("frostpine_timber")?NativeGatherCallback.Site.KETTLE:NativeGatherCallback.Site.BASALT_SHOULDER,q);}
 static boolean raw(Recipe r,WorkshopNativeProjection.Cell c){return c!=null&&c.key()==null&&c.grade()==null&&WorkshopNativeProjection.digest(r.raw).equals(c.digest());}
 static boolean material(Recipe r,WorkshopNativeProjection.Cell c){return c!=null&&r.material.equals(c.key())&&c.grade()!=null&&c.grade()>=1&&c.grade()<=3&&WorkshopNativeProjection.digest(materialText(r,c.grade())).equals(c.digest());}
 static List<WorkshopNativeProjection.Cell> expected(Mark m,List<WorkshopNativeProjection.Cell> before){
  if(!valid(m)||before==null||before.size()!=41||!m.beforeSha.equals(FinalGatherXpReceipt.inventoryDigest(before)))return null;var r=recipe(m.identity);int first=-1,raw=0,material=0;for(int n=0;n<41;n++){var c=before.get(n);if(n<36&&c==null&&first<0)first=n;if(raw(r,c))raw+=c.count();if(material(r,c))material+=c.count();}if(first!=m.slot||raw<r.cost+r.rawReserve||material<1+r.materialReserve)return null;
  var cells=new ArrayList<>(before);var debits=new ArrayList<Debit>();
  for(int kind=0;kind<2;kind++){int remain=kind==0?r.cost:1;for(int n=0;n<41&&remain>0;n++){var c=cells.get(n);if(kind==0?raw(r,c):material(r,c)&&c.grade()==r.materialGrade){int take=Math.min(remain,c.count());debits.add(new Debit(n,take));cells.set(n,take==c.count()?null:new WorkshopNativeProjection.Cell(c.digest(),c.count()-take,c.key(),c.grade()));remain-=take;}}if(remain!=0)return null;}
  if(!debits.equals(m.debits))return null;cells.set(first,new WorkshopNativeProjection.Cell(WorkshopNativeProjection.digest(r.food),1,null,null));return cells;
 }
 static boolean exactDelta(Mark m,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after){var expected=expected(m,before);return expected!=null&&expected.equals(after)&&m.afterSha.equals(FinalGatherXpReceipt.inventoryDigest(after));}
 static class_1799[] prepare(Mark m,List<WorkshopNativeProjection.Cell> before,class_1799[] original,class_7225.class_7874 reg){
  if(!valid(m)||before==null||!before.equals(WorkshopNativeProjection.read(original,reg))||expected(m,before)==null)return null;
  try{var next=original.clone();for(var d:m.debits){next[d.slot]=original[d.slot].method_7972();next[d.slot].method_7934(d.count);}next[m.slot]=item(recipe(m.identity).food,reg);return exactDelta(m,before,WorkshopNativeProjection.read(next,reg))?next:null;}catch(Exception|LinkageError refusal){return null;}
 }
 static boolean exactSameRoot(class_2487 root,Mark mark,List<WorkshopNativeProjection.Cell> before,AttachmentType<Mark> type,class_7225.class_7874 reg){
  if(!valid(mark)||root==null||root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!mark.identity.owner.equals(root.method_25926("UUID").toString())||!root.method_10573("SelectedItemSlot",3)||root.method_10550("SelectedItemSlot")!=mark.selected||!mark.equals(extract(root,type,reg)))return false;
  try{if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return false;var slots=new class_1799[41];Arrays.fill(slots,class_1799.field_8037);var seen=new boolean[41];var ops=reg.method_57093(class_2509.field_11560);for(var e:list){if(!(e instanceof class_2487 n)||!n.method_10573("Slot",1))return false;int raw=Byte.toUnsignedInt(n.method_10571("Slot")),i=raw<36?raw:raw>=100&&raw<=103?raw-64:raw==150?40:-1;if(i<0||seen[i])return false;seen[i]=true;slots[i]=class_1799.field_24671.parse(ops,n).getOrThrow();if(slots[i].method_7960())return false;}
   return exactDelta(mark,before,WorkshopNativeProjection.read(slots,reg));
  }catch(RuntimeException|LinkageError refusal){return false;}
 }
 static byte[] wire(Mark m,String file){if(!valid(m)||!NativeCaptureStockReceipt.hash(file))throw new IllegalArgumentException("exact Alchemy native proof");var i=m.identity;var o=new JsonObject();
  o.addProperty("schema",WIRE);o.addProperty("geometry",m.scope.geometry);o.addProperty("stage",m.scope.stage);o.addProperty("packset",m.scope.packset);o.addProperty("correctedSource",m.scope.source);o.addProperty("source",recipe(i).source);o.addProperty("owner",i.owner);o.addProperty("world",i.world);o.addProperty("session",i.session);o.addProperty("deployment",i.deployment);o.addProperty("nonce",i.nonce);o.addProperty("tick",i.tick);o.addProperty("realm",i.realm);o.addProperty("quality",i.quality);o.addProperty("revision",i.revision);o.addProperty("priorNonce",i.priorNonce);o.addProperty("selected",m.selected);o.addProperty("slot",m.slot);var debits=new JsonArray();for(var d:m.debits){var pair=new JsonArray();pair.add(d.slot);pair.add(d.count);debits.add(pair);}o.add("debits",debits);o.addProperty("sharedRevision",i.sharedRevision);o.addProperty("fencePlanSha",i.fencePlanSha);o.addProperty("intent",i.intent);o.addProperty("gateSha",m.gateSha);o.addProperty("beforeSha",m.beforeSha);o.addProperty("afterSha",m.afterSha);o.add("beforeProgress",m.before.json());o.add("afterProgress",m.after.json());o.addProperty("award",m.award);o.addProperty("nativeFileSha",file);return FinalGatherXpWire.canonical(o);
 }
 private static JsonArray array(List<Integer> xs){var a=new JsonArray();xs.forEach(a::add);return a;}
 private CorrectedAlchemyPaidReceipt(){}
}
