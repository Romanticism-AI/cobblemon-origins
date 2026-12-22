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
final class CorrectedStarterToolWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Corrected Cook detached fixture");}
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static int num(JsonObject o,String k){return o.get(k).getAsInt();}
 static long lng(JsonObject o,String k){return o.get(k).getAsLong();}
 static List<Integer> ints(JsonObject o,String k){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(k))a.add(x.getAsInt());return a;}
 static List<WorkshopNativeProjection.Cell> cells(JsonObject o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o.getAsJsonArray("cells")){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(str(v,"digest"),num(v,"count"),v.get("key").isJsonNull()?null:str(v,"key"),v.get("grade").isJsonNull()?null:num(v,"grade")));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var type=AttachmentRegistry.<CorrectedStarterToolReceipt.Mark>create(class_2960.method_60654(CorrectedStarterToolReceipt.ID),x->x.persistent(CorrectedStarterToolReceipt.CODEC).copyOnDeath());
  var tmp=Files.createTempDirectory("stage33-cook-detached-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();Path file=null;
  try{
   for(var row:rows){
    var e=row.getAsJsonObject();var f=e.getAsJsonObject("fields");var b=e.getAsJsonObject("before");var a=e.getAsJsonObject("after");
    var i=new CorrectedStarterToolReceipt.Identity(str(f,"owner"),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),str(f,"serial"),lng(f,"requestTick"),lng(f,"tick"),lng(f,"sharedRevision"),str(f,"fencePlanSha"),str(f,"intent"));
    var scope=new CorrectedStarterToolReceipt.Scope(str(f,"stage"),str(f,"geometry"),str(f,"packset"),str(f,"source"));
    var ev=new CorrectedStarterToolReceipt.Evidence(num(f,"realm"),num(f,"role"),num(f,"selected"),num(f,"slot"),str(f,"originClassProof"),str(f,"issuerWitness"),str(f,"toolUnitSHA"),str(f,"inventoryBefore"),str(f,"inventoryAfter"));var m=new CorrectedStarterToolReceipt.Mark(scope,i,ev);need(CorrectedStarterToolReceipt.valid(m));
    var original=new class_1799[41];for(int k=0;k<41;k++)original[k]=Stage33CookPaidReceipt.item("{count:1,id:\"minecraft:stone\"}",reg);original[17]=class_1799.field_8037;
    var before=cells(b);need(before.equals(WorkshopNativeProjection.read(original,reg)));var next=CorrectedStarterToolReceipt.prepare(m,before,original,reg);need(next!=null&&cells(a).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(original,reg)));
    var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",m.evidence().selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++){var c=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;c.method_10567("Slot",(byte)slot);inv.add(c);}nbt.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(CorrectedStarterToolReceipt.exactSameRoot(nbt,m,before,type,reg));var foreign=new CorrectedStarterToolReceipt.Mark(new CorrectedStarterToolReceipt.Scope(scope.stage(),scope.geometry(),"0".repeat(64),scope.source()),i,ev);need(!CorrectedStarterToolReceipt.valid(foreign));
    file=dir.resolve(i.owner()+".dat");var ticket=new CorrectedStarterToolWriter.Ticket(m,before,dir,reg,Thread.currentThread());CorrectedStarterToolWriter.Host host=new CorrectedStarterToolWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedStarterToolWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(CorrectedStarterToolWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,CorrectedStarterToolWriter.Ticket t){}};
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}need(CorrectedStarterToolWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedStarterToolWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("n".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedStarterToolReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_STARTER_TOOL_GOLDEN "+out);
    var changed=nbt.method_10553();changed.method_10566("Inventory",new class_2499());try(var stream=Files.newOutputStream(file)){class_2507.method_10634(changed,stream);}var bad=new FutureTask<>(()->CorrectedStarterToolWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);
   }
   need(CorrectedStarterToolWriter.explicitReview(false,null,null).commit(null,null,null)==null);try{CorrectedStarterToolWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{try(var files=Files.list(dir)){for(Path f:files.toList())Files.deleteIfExists(f);}Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
