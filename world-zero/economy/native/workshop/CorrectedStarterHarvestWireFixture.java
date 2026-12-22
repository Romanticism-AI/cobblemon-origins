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
/** Four exact native clay and wear outputs and detached durable Fabric receipt. */
final class CorrectedStarterHarvestWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Stage33 Lockbank detached fixture");}
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static int num(JsonObject o,String k){return o.get(k).getAsInt();}
 static long lng(JsonObject o,String k){return o.get(k).getAsLong();}
 static List<Integer> ints(JsonObject o,String k){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(k))a.add(x.getAsInt());return a;}
 static List<WorkshopNativeProjection.Cell> cells(JsonArray o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(str(v,"digest"),num(v,"count"),v.get("key").isJsonNull()?null:str(v,"key"),v.get("grade").isJsonNull()?null:num(v,"grade")));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var issueType=AttachmentRegistry.<CorrectedStarterToolReceipt.Mark>create(class_2960.method_60654(CorrectedStarterToolReceipt.ID),x->x.persistent(CorrectedStarterToolReceipt.CODEC).copyOnDeath());var type=AttachmentRegistry.<CorrectedStarterHarvestReceipt.Mark>create(class_2960.method_60654(CorrectedStarterHarvestReceipt.ID),x->x.persistent(CorrectedStarterHarvestReceipt.CODEC).copyOnDeath());CorrectedStarterHarvestReceipt.Mark prior=null;
  var tmp=Files.createTempDirectory("stage33-cook-detached-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();Path file=null;
  try{
   for(var row:rows){
    var e=row.getAsJsonObject();var f=e.getAsJsonObject("fields");var b=e.getAsJsonArray("before");var a=e.getAsJsonArray("after");
    var i=new CorrectedStarterHarvestReceipt.Identity(str(f,"owner"),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),str(f,"serial"),str(f,"marker"),lng(f,"hitTick"),lng(f,"tick"),lng(f,"revision"),lng(f,"sharedRevision"),str(f,"fencePlanSha"),str(f,"intent"),str(f,"priorNonce"));
    var c=new CorrectedStarterHarvestReceipt.Evidence(str(f,"site"),num(f,"realm"),num(f,"selected"),num(f,"slot"),num(f,"grade"),str(f,"toolSha"),str(f,"issueSha"),str(f,"hitSha"),lng(f,"priorDue"),lng(f,"nextDue"),str(f,"inventoryBefore"),str(f,"inventoryAfter"));
    var scope=new CorrectedStarterHarvestReceipt.Scope(str(f,"stage"),str(f,"geometry"),str(f,"packset"),str(f,"source"),str(f,"markerProof"));var m=new CorrectedStarterHarvestReceipt.Mark(scope,i,c,new CorrectedStarterHarvestReceipt.Progress(num(f,"usesBefore"),num(f,"usesAfter"),num(f,"xpBefore"),num(f,"xpAfter"),ints(f,"stockBefore"),ints(f,"stockAfter")));
    if(i.revision()==1)prior=null;need(CorrectedStarterHarvestReceipt.previous(prior,m)&&!CorrectedStarterHarvestReceipt.previous(m,m));
    var original=new class_1799[41];for(int k=0;k<41;k++){if(b.get(k).isJsonNull()){original[k]=class_1799.field_8037;continue;}var v=b.get(k).getAsJsonObject();if(k==c.selected())original[k]=Stage33CookPaidReceipt.item(CorrectedStarterToolReceipt.tool(c.realm(),i.owner(),i.serial()),reg);else if(!v.get("key").isJsonNull())original[k]=Stage33CookPaidReceipt.item(CorrectedStarterHarvestReceipt.output(c.realm(),num(v,"grade")),reg);else original[k]=Stage33CookPaidReceipt.item("{count:1,id:\"minecraft:stone\"}",reg);original[k].method_7939(num(v,"count"));}
    var ix=e.getAsJsonObject("issue");
    var issue=new CorrectedStarterToolReceipt.Mark(new CorrectedStarterToolReceipt.Scope(str(ix,"stage"),str(ix,"geometry"),str(ix,"packset"),str(ix,"source")),new CorrectedStarterToolReceipt.Identity(str(ix,"owner"),str(ix,"world"),str(ix,"deployment"),str(ix,"session"),str(ix,"nonce"),str(ix,"serial"),lng(ix,"requestTick"),lng(ix,"tick"),lng(ix,"sharedRevision"),str(ix,"fencePlanSha"),str(ix,"intent")),new CorrectedStarterToolReceipt.Evidence(num(ix,"realm"),num(ix,"role"),num(ix,"selected"),num(ix,"slot"),str(ix,"originClassProof"),str(ix,"issuerWitness"),str(ix,"toolUnitSHA"),str(ix,"inventoryBefore"),str(ix,"inventoryAfter")));need(CorrectedStarterToolReceipt.valid(issue));
    var before=cells(b);need(before.equals(WorkshopNativeProjection.read(original,reg)));var next=CorrectedStarterHarvestReceipt.prepare(m,before,original,reg);need(next!=null&&cells(a).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(original,reg)));
    var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",m.evidence().selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++){if(next[k].method_7960())continue;var tag=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;tag.method_10567("Slot",(byte)slot);inv.add(tag);}nbt.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);map.put(issueType,issue);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(CorrectedStarterHarvestReceipt.exactSameRoot(nbt,m,before,type,reg));
    file=dir.resolve(i.owner()+".dat");var ticket=new CorrectedStarterHarvestWriter.Ticket(m,before,prior,null,dir,reg,Thread.currentThread());CorrectedStarterHarvestWriter.Host host=new CorrectedStarterHarvestWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedStarterHarvestWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(CorrectedStarterHarvestWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,CorrectedStarterHarvestWriter.Ticket t){}};
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}need(CorrectedStarterHarvestWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedStarterHarvestWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("n".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedStarterHarvestReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_STARTER_HARVEST_GOLDEN "+out);
    var changed=nbt.method_10553();changed.method_10566("Inventory",new class_2499());try(var stream=Files.newOutputStream(file)){class_2507.method_10634(changed,stream);}var bad=new FutureTask<>(()->CorrectedStarterHarvestWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);prior=m;
   }
   need(CorrectedStarterHarvestWriter.explicitReview(false,null,null).commit(null,null,null)==null);try{CorrectedStarterHarvestWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{try(var files=Files.list(dir)){for(Path f:files.toList())Files.deleteIfExists(f);}Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
