package origins.workshop;

import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.JsonOps;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_2487;
import net.minecraft.class_7225;

/** Distinct unified current tool-wear/gather XP head. Prior detached v2
 * gather receipt is a typed nested transition only, never a migrated head. */
final class Stage33GatherContinuityReceipt{
 static final String ID="origins:stage33_gather_wear_continuity_v1",WIRE="origins/stage33-native-gather-wear-continuity/1",ISSUER="795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3",WORKSHOP=Stage33WorkshopPaidReceipt.WORKSHOP,STARTER="2ad20a63f9260dd0392a03e91e9aae5b30f42a73c4d7f4bc279c6dfd540c1b0d";
 static final Map<String,String> TOOL_TEXT=Map.of(
 "owze_dur","{components:{\"minecraft:custom_data\":{stillwing:{tool:1b}},\"minecraft:custom_model_data\":423210,\"minecraft:custom_name\":'\"Stillwing Hand Axe\"',\"minecraft:unbreakable\":{}},count:1,id:\"minecraft:wooden_axe\"}",
 "owrh_uses2","{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:2,tier:1,tool:1b}},\"minecraft:custom_model_data\":423230,\"minecraft:custom_name\":'\"Stormkeeper Shears\"'},count:1,id:\"minecraft:shears\"}",
 "owrh_uses3","{components:{\"minecraft:custom_data\":{origins_realm_harvest:{realm:3,tier:1,tool:1b}},\"minecraft:custom_model_data\":423232,\"minecraft:custom_name\":'\"Ashford Pick\"'},count:1,id:\"minecraft:wooden_pickaxe\"}");
 record Xp(String owner,String world,long revision,String lastEvent,List<Integer> xp){Xp{xp=List.copyOf(xp);}}
 record Head(String owner,String world,long revision,String lastEvent,Xp xp,List<FinalGatherXpReceipt.Wear> wear){Head{wear=List.copyOf(wear);}}
 record Identity(String owner,String world,String deployment,String session,String nonce,String lane,long tick,long sharedRevision,String fencePlanSha,String intent){}
 record Service(String nonce,String owner,String world,String session,String realm,long tick,String kind,String key,int selected,int outputSlot,String serial,String issuerSha,String part,int grade,boolean residual,String inventoryBefore,String inventoryAfter,String source){}
 record Mark(Identity identity,Head before,Head after,Optional<FinalGatherXpReceipt.Mark> gather,Optional<Service> service){}
 static boolean id(String s){return FinalGatherXpReceipt.uuid(s);}
 static boolean sh(String s){return NativeCaptureStockReceipt.hash(s);}
 static boolean event(long rev,String e){return rev>=0&&e!=null&&(rev==0?e.isEmpty():id(e));}
 static String realm(String key){return switch(key){case "owze_dur"->"articuno";case "owrh_uses2"->"zapdos";case "owrh_uses3"->"moltres";default->"";};}
 static String part(String key){return switch(key){case "owze_dur"->"frostiron_brace";case "owrh_uses2"->"stormfern_wrap";case "owrh_uses3"->"cistern_fitting";default->"";};}
 static String toolDigest(String k){return TOOL_TEXT.containsKey(k)?WorkshopNativeProjection.digest(TOOL_TEXT.get(k)):null;}
 static boolean valid(Head h){
  if(h==null||!id(h.owner)||!id(h.world)||!event(h.revision,h.lastEvent)||h.xp==null||!h.owner.equals(h.xp.owner)||!h.world.equals(h.xp.world)||!event(h.xp.revision,h.xp.lastEvent)||h.xp.revision>h.revision||!FinalGatherXpReceipt.xp(h.xp.xp)||h.wear.size()>3)return false;
  return h.wear.stream().allMatch(v->FinalGatherXpReceipt.wearValid(v)&&h.owner.equals(v.owner())&&h.world.equals(v.world())&&sh(v.issuerSha())&&Objects.equals(v.nativeUnitSha(),toolDigest(v.key())))&&h.wear.stream().map(FinalGatherXpReceipt.Wear::key).toList().equals(h.wear.stream().map(FinalGatherXpReceipt.Wear::key).distinct().sorted().toList())&&h.wear.stream().map(FinalGatherXpReceipt.Wear::serial).distinct().count()==h.wear.size();
 }
 static JsonObject xpJson(Xp x){var o=new JsonObject();o.addProperty("owner",x.owner);o.addProperty("world",x.world);o.addProperty("stage",FinalPhysicalStageScope.GEOMETRY);o.addProperty("revision",x.revision);o.add("last_event",x.lastEvent.isEmpty()?JsonNull.INSTANCE:new JsonPrimitive(x.lastEvent));var a=new JsonArray();x.xp.forEach(a::add);o.add("xp",a);return o;}
 static JsonArray wearJson(List<FinalGatherXpReceipt.Wear> w){var a=new JsonArray();for(var x:w)a.add(FinalGatherXpReceipt.WEAR.encodeStart(JsonOps.INSTANCE,x).getOrThrow());return a;}
 static JsonObject headJson(Head h){var o=new JsonObject();o.addProperty("owner",h.owner);o.addProperty("world",h.world);o.addProperty("revision",h.revision);o.add("last_event",h.lastEvent.isEmpty()?JsonNull.INSTANCE:new JsonPrimitive(h.lastEvent));o.add("xp",xpJson(h.xp));o.add("wear",wearJson(h.wear));return o;}
 static byte[] canonical(JsonElement e){return new GsonBuilder().serializeNulls().disableHtmlEscaping().create().toJson(FinalGatherXpWire.sorted(e)).getBytes(StandardCharsets.UTF_8);}
 static String digest(Head h){if(!valid(h))return null;var prefix="origins/stage33-gather-wear-head/1\0".getBytes(StandardCharsets.US_ASCII);var body=canonical(headJson(h));byte[] bytes=Arrays.copyOf(prefix,prefix.length+body.length);System.arraycopy(body,0,bytes,prefix.length,body.length);return FinalPhysicalStageScope.digest(bytes);}
 static boolean service(Mark m,Service q){
  var b=m.before;var a=m.after;var i=m.identity;
  if(q==null||!i.owner.equals(q.owner)||!i.world.equals(q.world)||!i.session.equals(q.session)||!i.nonce.equals(q.nonce)||q.tick<0||q.tick>i.tick||!id(q.serial)||!sh(q.issuerSha)||q.selected<0||q.selected>8||q.outputSlot<0||q.outputSlot>40||q.key==null||!TOOL_TEXT.containsKey(q.key)||!realm(q.key).equals(q.realm)||!sh(q.inventoryBefore)||!sh(q.inventoryAfter)||q.inventoryBefore.equals(q.inventoryAfter)||!b.xp.equals(a.xp))return false;
  if("ISSUE_STARTER".equals(q.kind))return "TOOL_ISSUE".equals(i.lane)&&b.wear.isEmpty()&&q.outputSlot<36&&q.part==null&&q.grade==0&&!q.residual&&ISSUER.equals(q.source)&&a.wear.equals(List.of(new FinalGatherXpReceipt.Wear(q.key,q.owner,q.world,q.serial,toolDigest(q.key),q.issuerSha,12)));
  boolean first="FIRST_SERVICE".equals(q.kind);if(!first&&!"PAID_REPAIR".equals(q.kind)||!"FIELD_USE".equals(i.lane)||q.outputSlot!=40||!(first?STARTER:WORKSHOP).equals(q.source)||first&&q.residual)return false;
  boolean basic=first&&q.key.equals("owze_dur");
  if(basic?!(q.grade==0&&"stillwing_repair_kit".equals(q.part)):!(q.grade>=1&&q.grade<=3&&part(q.key).equals(q.part)))return false;
  var found=b.wear.stream().filter(v->v.key().equals(q.key)&&v.serial().equals(q.serial)&&v.issuerSha().equals(q.issuerSha)).toList();if(found.size()!=1)return false;var old=found.getFirst();int restored;
  if(q.key.equals("owze_dur")){if(q.residual)return false;restored=old.uses()+(first?9:2+2*q.grade);}
  else if(q.key.equals("owrh_uses2")){if(q.residual)return false;restored=old.uses()+6+2*q.grade;}
  else if(q.residual){if(q.grade<2||old.uses()<1||old.uses()>2)return false;restored=12;}else restored=old.uses()+(q.grade==1?10:12);
  if(restored>12)return false;
  return a.wear.equals(b.wear.stream().map(v->v.equals(old)?new FinalGatherXpReceipt.Wear(v.key(),v.owner(),v.world(),v.serial(),v.nativeUnitSha(),v.issuerSha(),restored):v).toList());
 }
 static boolean valid(Mark m){
  if(m==null||m.identity==null||!valid(m.before)||!valid(m.after)||m.gather==null||m.service==null||m.gather.isPresent()==m.service.isPresent())return false;var i=m.identity;var b=m.before;var a=m.after;
  if(!Arrays.asList(i.owner,i.world,i.deployment,i.session,i.nonce).stream().allMatch(Stage33GatherContinuityReceipt::id)||new HashSet<>(List.of(i.owner,i.world,i.deployment,i.session,i.nonce)).size()!=5||!sh(i.fencePlanSha)||!sh(i.intent)||i.tick<0||i.sharedRevision<1||!b.owner.equals(i.owner)||!a.owner.equals(i.owner)||!b.world.equals(i.world)||!a.world.equals(i.world)||b.revision==Long.MAX_VALUE||a.revision!=b.revision+1||!a.lastEvent.equals(i.nonce)||b.lastEvent.equals(i.nonce))return false;
  if(m.service.isPresent())return service(m,m.service.get());var g=m.gather.get();
  return "HARVEST".equals(i.lane)&&FinalGatherXpReceipt.valid(g)&&i.owner.equals(g.owner())&&i.world.equals(g.world())&&i.session.equals(g.session())&&i.nonce.equals(g.event())&&g.change().tick()<=i.tick&&b.xp.revision<Long.MAX_VALUE&&a.xp.revision==b.xp.revision+1&&g.revision()==a.xp.revision&&a.xp.lastEvent.equals(g.event())&&b.xp.xp.equals(g.xpBefore())&&a.xp.xp.equals(g.xpAfter())&&b.wear.equals(g.wearBefore())&&a.wear.equals(g.wearAfter());
 }
 static boolean previous(Mark old,Mark next){return valid(next)&&(old==null?next.before.revision==0&&next.before.wear.isEmpty()&&next.before.xp.revision==0&&next.before.xp.xp.equals(List.of(0,0,0)):valid(old)&&old.after.equals(next.before)&&old.identity.sharedRevision<next.identity.sharedRevision&&old.identity.tick<=next.identity.tick&&old.identity.deployment.equals(next.identity.deployment));}
 static final Codec<Xp> XP=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("owner").forGetter(Xp::owner),Codec.STRING.fieldOf("world").forGetter(Xp::world),Codec.LONG.fieldOf("revision").forGetter(Xp::revision),Codec.STRING.fieldOf("last_event").forGetter(Xp::lastEvent),Codec.INT.listOf().fieldOf("xp").forGetter(Xp::xp)).apply(x,Xp::new));
 static final Codec<Head> HEAD=RecordCodecBuilder.<Head>create(x->x.group(Codec.STRING.fieldOf("owner").forGetter(Head::owner),Codec.STRING.fieldOf("world").forGetter(Head::world),Codec.LONG.fieldOf("revision").forGetter(Head::revision),Codec.STRING.fieldOf("last_event").forGetter(Head::lastEvent),XP.fieldOf("xp").forGetter(Head::xp),FinalGatherXpReceipt.WEAR.listOf().fieldOf("wear").forGetter(Head::wear)).apply(x,Head::new)).validate(v->valid(v)?DataResult.success(v):DataResult.error(()->"invalid wear + gathering head"));
 static final Codec<Identity> IDENTITY=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("owner").forGetter(Identity::owner),Codec.STRING.fieldOf("world").forGetter(Identity::world),Codec.STRING.fieldOf("deployment").forGetter(Identity::deployment),Codec.STRING.fieldOf("session").forGetter(Identity::session),Codec.STRING.fieldOf("nonce").forGetter(Identity::nonce),Codec.STRING.fieldOf("lane").forGetter(Identity::lane),Codec.LONG.fieldOf("tick").forGetter(Identity::tick),Codec.LONG.fieldOf("shared_revision").forGetter(Identity::sharedRevision),Codec.STRING.fieldOf("fence_plan_sha").forGetter(Identity::fencePlanSha),Codec.STRING.fieldOf("intent").forGetter(Identity::intent)).apply(x,Identity::new));
 // Service codec uses a nested identity group to stay within Mojang RecordCodecBuilder arity.
 record ServiceScope(String nonce,String owner,String world,String session,String realm,long tick){}
 static final Codec<ServiceScope> SERVICE_SCOPE=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("nonce").forGetter(ServiceScope::nonce),Codec.STRING.fieldOf("owner").forGetter(ServiceScope::owner),Codec.STRING.fieldOf("world").forGetter(ServiceScope::world),Codec.STRING.fieldOf("session").forGetter(ServiceScope::session),Codec.STRING.fieldOf("realm").forGetter(ServiceScope::realm),Codec.LONG.fieldOf("tick").forGetter(ServiceScope::tick)).apply(x,ServiceScope::new));
 static final Codec<Service> SERVICE=RecordCodecBuilder.create(x->x.group(SERVICE_SCOPE.fieldOf("identity").forGetter(q->new ServiceScope(q.nonce,q.owner,q.world,q.session,q.realm,q.tick)),Codec.STRING.fieldOf("kind").forGetter(Service::kind),Codec.STRING.fieldOf("key").forGetter(Service::key),Codec.INT.fieldOf("selected").forGetter(Service::selected),Codec.INT.fieldOf("output_slot").forGetter(Service::outputSlot),Codec.STRING.fieldOf("serial").forGetter(Service::serial),Codec.STRING.fieldOf("issuer_sha").forGetter(Service::issuerSha),Codec.STRING.optionalFieldOf("part").forGetter(q->Optional.ofNullable(q.part)),Codec.INT.fieldOf("grade").forGetter(Service::grade),Codec.BOOL.fieldOf("residual").forGetter(Service::residual),Codec.STRING.fieldOf("inventory_before").forGetter(Service::inventoryBefore),Codec.STRING.fieldOf("inventory_after").forGetter(Service::inventoryAfter),Codec.STRING.fieldOf("source").forGetter(Service::source)).apply(x,(i,k,key,sel,slot,serial,issuer,part,grade,residual,before,after,source)->new Service(i.nonce,i.owner,i.world,i.session,i.realm,i.tick,k,key,sel,slot,serial,issuer,part.orElse(null),grade,residual,before,after,source)));
 static final Codec<Mark> CODEC=RecordCodecBuilder.<Mark>create(x->x.group(IDENTITY.fieldOf("identity").forGetter(Mark::identity),HEAD.fieldOf("before").forGetter(Mark::before),HEAD.fieldOf("after").forGetter(Mark::after),FinalGatherXpReceipt.CODEC.optionalFieldOf("gather").forGetter(Mark::gather),SERVICE.optionalFieldOf("service").forGetter(Mark::service)).apply(x,Mark::new)).validate(m->valid(m)?DataResult.success(m):DataResult.error(()->"invalid final gather wear continuity mark"));
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> t,class_7225.class_7874 r){
  if(root==null||r==null||!descriptor(t)||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,10))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var d=AttachmentSerializingImpl.deserializeAttachmentData(isolated,r);Object m=d==null?null:d.get(t);return m instanceof Mark v&&valid(v)?v:null;
 }
 static JsonObject serviceJson(Service q){
  var o=new JsonObject();o.addProperty("nonce",q.nonce);o.addProperty("owner",q.owner);o.addProperty("world",q.world);o.addProperty("session",q.session);o.addProperty("realm",q.realm);o.addProperty("tick",q.tick);o.addProperty("kind",q.kind);o.addProperty("key",q.key);o.addProperty("selected",q.selected);o.addProperty("output_slot",q.outputSlot);o.addProperty("serial",q.serial);o.addProperty("issuer_sha",q.issuerSha);o.add("part",q.part==null?JsonNull.INSTANCE:new JsonPrimitive(q.part));o.addProperty("grade",q.grade);o.addProperty("residual",q.residual);o.addProperty("inventory_before",q.inventoryBefore);o.addProperty("inventory_after",q.inventoryAfter);o.addProperty("source",q.source);return o;
 }
 static byte[] wire(Mark m,String file){
  if(!valid(m)||!sh(file))throw new IllegalArgumentException("exact current native wear proof");var i=m.identity;var o=new JsonObject();o.addProperty("schema",WIRE);o.addProperty("geometry",FinalPhysicalStageScope.GEOMETRY);o.addProperty("stage",FinalPhysicalStageScope.STAGE);o.addProperty("owner",i.owner);o.addProperty("world",i.world);o.addProperty("deployment",i.deployment);o.addProperty("session",i.session);o.addProperty("nonce",i.nonce);o.addProperty("sharedRevision",i.sharedRevision);o.addProperty("fencePlanSha",i.fencePlanSha);o.addProperty("intent",i.intent);o.addProperty("tick",i.tick);o.addProperty("wearRevision",m.after.revision);o.addProperty("priorEvent",m.before.lastEvent);o.addProperty("wearHeadBefore",digest(m.before));o.addProperty("wearHeadAfter",digest(m.after));o.add("beforeWear",wearJson(m.before.wear));o.add("afterWear",wearJson(m.after.wear));o.add("xpBefore",xpJson(m.before.xp));o.add("xpAfter",xpJson(m.after.xp));o.add("gather",m.gather.isPresent()?FinalGatherXpReceipt.CODEC.encodeStart(JsonOps.INSTANCE,m.gather.get()).getOrThrow():JsonNull.INSTANCE);o.add("service",m.service.isPresent()?serviceJson(m.service.get()):JsonNull.INSTANCE);o.addProperty("nativeFileSha",file);return canonical(o);
 }
 private Stage33GatherContinuityReceipt(){}
}
