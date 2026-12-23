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
/** Nine exact native edible outputs and detached durable Fabric receipt. */
final class CorrectedFoodHarvestWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Stage33 Food detached fixture");}
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static int num(JsonObject o,String k){return o.get(k).getAsInt();}
 static long lng(JsonObject o,String k){return o.get(k).getAsLong();}
 static List<Integer> ints(JsonObject o,String k){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(k))a.add(x.getAsInt());return a;}
 static List<WorkshopNativeProjection.Cell> cells(JsonArray o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(str(v,"digest"),num(v,"count"),v.get("key").isJsonNull()?null:str(v,"key"),v.get("grade").isJsonNull()?null:num(v,"grade")));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var type=AttachmentRegistry.<CorrectedFoodHarvestReceipt.Mark>create(class_2960.method_60654(CorrectedFoodHarvestReceipt.ID),x->x.persistent(CorrectedFoodHarvestReceipt.CODEC).copyOnDeath());CorrectedFoodHarvestReceipt.Mark prior=null;
  var tmp=Files.createTempDirectory("stage33-cook-detached-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();Path file=null;
  try{
   for(var row:rows){
    var e=row.getAsJsonObject();var f=e.getAsJsonObject("fields");var b=e.getAsJsonArray("before");var a=e.getAsJsonArray("after");
    var i=new CorrectedFoodHarvestReceipt.Identity(str(f,"owner"),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),str(f,"marker"),str(f,"priorEvent"),lng(f,"priorSharedRevision"),lng(f,"sharedRevision"),str(f,"fencePlanSha"),str(f,"intent"),lng(f,"tick"),lng(f,"hitTick"));var evidence=new CorrectedFoodHarvestReceipt.Evidence(str(f,"site"),num(f,"grade"),num(f,"slot"),num(f,"selected"),str(f,"nativeHit"),lng(f,"priorDue"),lng(f,"nextDue"),str(f,"inventoryBefore"),str(f,"inventoryAfter"));var scope=new CorrectedFoodHarvestReceipt.Scope(str(f,"stage"),str(f,"geometry"),str(f,"packset"),str(f,"correctedSource"),str(f,"markerProof"));var m=new CorrectedFoodHarvestReceipt.Mark(scope,i,evidence);
    if(i.priorSharedRevision()==0)prior=null;need(CorrectedFoodHarvestReceipt.previous(prior,m)&&!CorrectedFoodHarvestReceipt.previous(m,m));var original=new class_1799[41];Arrays.fill(original,class_1799.field_8037);
    var before=cells(b);for(int k=0;k<41;k++){var c=before.get(k);if(c==null)continue;var stone=Stage33CookPaidReceipt.item("{count:1,id:\"minecraft:stone\"}",reg);if(WorkshopNativeProjection.cell(stone,reg).digest().equals(c.digest()))original[k]=stone;else for(var recipe:Stage33CookPaidReceipt.RECIPES.values()){var candidate=Stage33CookPaidReceipt.item(recipe.raw(),reg);if(WorkshopNativeProjection.cell(candidate,reg).digest().equals(c.digest())){original[k]=candidate;break;}}need(!original[k].method_7960());original[k].method_7939(c.count());}need(before.equals(WorkshopNativeProjection.read(original,reg)));var next=CorrectedFoodHarvestReceipt.prepare(m,before,original,reg);need(next!=null&&cells(a).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(original,reg)));
    var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",m.evidence().selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++){if(next[k].method_7960())continue;var c=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;c.method_10567("Slot",(byte)slot);inv.add(c);}nbt.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(CorrectedFoodHarvestReceipt.exactSameRoot(nbt,m,before,type,reg));
    file=dir.resolve(i.owner()+".dat");var ticket=new CorrectedFoodHarvestWriter.Ticket(m,before,prior,null,dir,reg,Thread.currentThread());CorrectedFoodHarvestWriter.Host host=new CorrectedFoodHarvestWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(CorrectedFoodHarvestWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t){}};
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}need(CorrectedFoodHarvestWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedFoodHarvestWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec((args.length==2&&args[1].equals("runtime")?"F":"n").repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedFoodHarvestReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_FOOD_GOLDEN "+out);
    var changed=nbt.method_10553();changed.method_10566("Inventory",new class_2499());try(var stream=Files.newOutputStream(file)){class_2507.method_10634(changed,stream);}var bad=new FutureTask<>(()->CorrectedFoodHarvestWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);prior=m;
   }
   need(CorrectedFoodHarvestWriter.explicitReview(false,null,null).commit(null,null,null)==null);try{CorrectedFoodHarvestWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{if(file!=null)Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
