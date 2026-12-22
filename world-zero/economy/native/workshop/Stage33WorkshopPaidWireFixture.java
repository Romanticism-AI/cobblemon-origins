package origins.workshop;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.FutureTask;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Detached exact native 41-slot Stage33 Workshop projection + real compressed
 * Fabric same-file fixture; no live Minecraft player or save writer. */
final class Stage33WorkshopPaidWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Stage33 paid native fixture");}
 static List<Integer> ints(JsonObject o,String key){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(key))a.add(x.getAsInt());return List.copyOf(a);}
 static WorkshopProgress progress(JsonObject o){return new WorkshopProgress(ints(o,"rank"),ints(o,"practice"),ints(o,"xp"),ints(o,"first_paid"));}
 static List<WorkshopNativeProjection.Cell> cells(JsonObject o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o.getAsJsonArray("cells")){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(v.get("native_unit_sha").getAsString(),v.get("count").getAsInt(),v.get("key").isJsonNull()?null:v.get("key").getAsString(),v.get("grade").isJsonNull()?null:v.get("grade").getAsInt()));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var root=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var p=root.getAsJsonObject("plan");var req=p.getAsJsonObject("request");var b=p.getAsJsonObject("before");var a=p.getAsJsonObject("after");var scope=root.getAsJsonObject("scope");var gate=root.getAsJsonObject("gate");var pb=progress(b.getAsJsonObject("progress"));var pa=progress(a.getAsJsonObject("progress"));
  var i=new Stage33WorkshopPaidReceipt.Identity(req.get("owner").getAsString(),req.get("world").getAsString(),scope.get("deployment").getAsString(),req.get("session").getAsString(),req.get("nonce").getAsString(),root.get("tick").getAsLong(),a.get("revision").getAsLong(),scope.get("revision").getAsLong(),FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(scope)),scope.get("intent").getAsString(),req.get("recipe").getAsString(),req.get("grade").getAsInt(),"");
  var m=new Stage33WorkshopPaidReceipt.Mark(i,p.get("before_sha").getAsString(),p.get("after_sha").getAsString(),pb,pa,p.get("award").getAsInt(),FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(gate)),root.get("xpSource").getAsString());
  var debits=new ArrayList<WorkshopNativeProjection.Debit>();for(var x:p.getAsJsonArray("debits")){var d=x.getAsJsonArray();debits.add(new WorkshopNativeProjection.Debit(d.get(0).getAsInt(),d.get(1).getAsString(),d.get(2).getAsInt(),d.get(3).getAsInt()));}
  var plan=new WorkshopNativeProjection.Plan(UUID.fromString(i.nonce()),UUID.fromString(i.owner()),UUID.fromString(i.world()),UUID.fromString(i.session()),i.revision()-1,b.get("selected").getAsInt(),i.recipe(),i.grade(),m.beforeSha(),m.afterSha(),pb.digest(),pa.digest(),cells(b),cells(a),debits,p.get("output_slot").getAsInt(),FinalPhysicalStageScope.GEOMETRY);
  need(Stage33WorkshopPaidReceipt.plan(m,plan)&&Stage33WorkshopPaidReceipt.previous(null,m)&&!Stage33WorkshopPaidReceipt.previous(m,m));
  var wrong=new Stage33WorkshopPaidReceipt.Identity(i.owner(),i.world(),i.deployment(),i.session(),i.nonce(),i.tick(),i.revision(),i.sharedRevision(),i.fencePlanSha(),i.intent(),i.recipe(),3,"");
  need(!Stage33WorkshopPaidReceipt.valid(new Stage33WorkshopPaidReceipt.Mark(wrong,m.beforeSha(),m.afterSha(),pb,pa,16,m.gateSha(),m.xpSource())));
  var original=new class_1799[41];Arrays.fill(original,class_1799.field_8037);
  original[0]=WorkshopNativeProjectionTest.stack("{components:{\"minecraft:custom_data\":{origins_realm_harvest:{gather:1b,quality:1,realm:2}},\"minecraft:custom_model_data\":423231,\"minecraft:custom_name\":'\"Stormfern Fiber Q1\"'},count:4,id:\"minecraft:string\"}",reg);
  need(plan.before().equals(WorkshopNativeProjection.read(original,reg))&&WorkshopNativeProjection.prepare(plan,original,reg)==null);
  var updated=WorkshopNativeProjection.prepareStage33(plan,original,reg);need(updated!=null&&plan.after().equals(WorkshopNativeProjection.read(updated,reg))&&plan.before().equals(WorkshopNativeProjection.read(original,reg)));
  var type=AttachmentRegistry.<Stage33WorkshopPaidReceipt.Mark>create(class_2960.method_60654(Stage33WorkshopPaidReceipt.ID),x->x.persistent(Stage33WorkshopPaidReceipt.CODEC).copyOnDeath());
  var old=AttachmentRegistry.<WorkshopFabricReceipt.Mark>create(class_2960.method_60654(WorkshopFabricReceipt.ID),x->x.persistent(WorkshopFabricReceipt.CODEC).copyOnDeath());
  var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",plan.owner());nbt.method_10569("SelectedItemSlot",plan.selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);
  for(int k=0;k<41;k++)if(!updated[k].method_7960()){var c=(class_2487)class_1799.field_24671.encodeStart(ops,updated[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;c.method_10567("Slot",(byte)slot);inv.add(c);}nbt.method_10566("Inventory",inv);
  var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(m.equals(Stage33WorkshopPaidReceipt.extract(nbt,type,reg)));
  var tmp=Files.createTempDirectory("stage33-workshop-paid-fixture-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();var file=dir.resolve(i.owner()+".dat");
  var ticket=new Stage33WorkshopPaidWriter.Ticket(m,plan,null,dir,reg,Thread.currentThread());
  Stage33WorkshopPaidWriter.Host host=new Stage33WorkshopPaidWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,Stage33WorkshopPaidWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(Stage33WorkshopPaidWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,Stage33WorkshopPaidWriter.Ticket t){}};
  try{
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}
   need(Stage33WorkshopPaidWriter.readback(ticket,type,old,host)==null);var task=new FutureTask<>(()->Stage33WorkshopPaidWriter.readback(ticket,type,old,host));new Thread(task).start();var proof=task.get();need(proof!=null);
   byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("n".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((Stage33WorkshopPaidReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("STAGE33_WORKSHOP_GOLDEN "+out);
   var changed=nbt.method_10553();changed.method_10566("Inventory",new class_2499());try(var o=Files.newOutputStream(file)){class_2507.method_10634(changed,o);}var bad=new FutureTask<>(()->Stage33WorkshopPaidWriter.readback(ticket,type,old,host));new Thread(bad).start();need(bad.get()==null);
   need(Stage33WorkshopPaidWriter.explicitReview(false,null,null,null).commit(null,null,null)==null);try{Stage33WorkshopPaidWriter.explicitReview(true,null,type,old);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
