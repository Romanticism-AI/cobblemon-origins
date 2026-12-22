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
/** Six exact native food components and detached durable Fabric receipt. */
final class Stage33CookPaidWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Stage33 Cook detached fixture");}
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static int num(JsonObject o,String k){return o.get(k).getAsInt();}
 static long lng(JsonObject o,String k){return o.get(k).getAsLong();}
 static List<Integer> ints(JsonObject o,String k){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(k))a.add(x.getAsInt());return a;}
 static Stage33CookPaidReceipt.Progress progress(JsonObject o){return new Stage33CookPaidReceipt.Progress(num(o,"xp"),ints(o,"first"),ints(o,"practice"));}
 static List<WorkshopNativeProjection.Cell> cells(JsonObject o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o.getAsJsonArray("cells")){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(str(v,"digest"),num(v,"count"),v.get("key").isJsonNull()?null:str(v,"key"),v.get("grade").isJsonNull()?null:num(v,"grade")));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var type=AttachmentRegistry.<Stage33CookPaidReceipt.Mark>create(class_2960.method_60654(Stage33CookPaidReceipt.ID),x->x.persistent(Stage33CookPaidReceipt.CODEC).copyOnDeath());Stage33CookPaidReceipt.Mark prior=null;
  var tmp=Files.createTempDirectory("stage33-cook-detached-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();Path file=null;
  try{
   for(var row:rows){
    var e=row.getAsJsonObject();var f=e.getAsJsonObject("fields");var b=e.getAsJsonObject("before");var a=e.getAsJsonObject("after");
    var i=new Stage33CookPaidReceipt.Identity(str(f,"owner"),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),lng(f,"tick"),lng(f,"revision"),lng(f,"sharedRevision"),str(f,"fencePlanSha"),str(f,"intent"),num(f,"realm"),num(f,"quality"),str(f,"priorNonce"));var m=new Stage33CookPaidReceipt.Mark(i,num(f,"selected"),num(f,"slot"),str(f,"gateSha"),str(f,"beforeSha"),str(f,"afterSha"),progress(f.getAsJsonObject("beforeProgress")),progress(f.getAsJsonObject("afterProgress")),num(f,"award"));
    need(Stage33CookPaidReceipt.previous(prior,m)&&!Stage33CookPaidReceipt.previous(m,m));var recipe=Stage33CookPaidReceipt.recipe(i);var original=new class_1799[41];for(int k=0;k<41;k++)original[k]=Stage33CookPaidReceipt.item("{count:1,id:\"minecraft:stone\"}",reg);for(int k:new int[]{17,25,40}){var raw=Stage33CookPaidReceipt.item(recipe.raw(),reg);raw.method_7939(recipe.cost());original[k]=raw;}
    var before=cells(b);need(before.equals(WorkshopNativeProjection.read(original,reg)));var next=Stage33CookPaidReceipt.prepare(m,before,original,reg);need(next!=null&&cells(a).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(original,reg)));
    var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",m.selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++){var c=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;c.method_10567("Slot",(byte)slot);inv.add(c);}nbt.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(Stage33CookPaidReceipt.exactSameRoot(nbt,m,before,type,reg));
    file=dir.resolve(i.owner()+".dat");var ticket=new Stage33CookPaidWriter.Ticket(m,before,prior,dir,reg,Thread.currentThread());Stage33CookPaidWriter.Host host=new Stage33CookPaidWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,Stage33CookPaidWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(Stage33CookPaidWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,Stage33CookPaidWriter.Ticket t){}};
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}need(Stage33CookPaidWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->Stage33CookPaidWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("n".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((Stage33CookPaidReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("STAGE33_COOK_GOLDEN "+out);
    var changed=nbt.method_10553();changed.method_10566("Inventory",new class_2499());try(var stream=Files.newOutputStream(file)){class_2507.method_10634(changed,stream);}var bad=new FutureTask<>(()->Stage33CookPaidWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);prior=m;
   }
   need(Stage33CookPaidWriter.explicitReview(false,null,null).commit(null,null,null)==null);try{Stage33CookPaidWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{if(file!=null)Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
