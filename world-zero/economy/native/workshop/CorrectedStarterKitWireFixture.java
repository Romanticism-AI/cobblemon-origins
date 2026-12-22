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
final class CorrectedStarterKitWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Stage33 Lockbank detached fixture");}
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static int num(JsonObject o,String k){return o.get(k).getAsInt();}
 static long lng(JsonObject o,String k){return o.get(k).getAsLong();}
 static List<Integer> ints(JsonObject o,String k){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(k))a.add(x.getAsInt());return a;}
 static List<WorkshopNativeProjection.Cell> cells(JsonArray o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(str(v,"digest"),num(v,"count"),v.get("key").isJsonNull()?null:str(v,"key"),v.get("grade").isJsonNull()?null:num(v,"grade")));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var issueType=AttachmentRegistry.<CorrectedStarterToolReceipt.Mark>create(class_2960.method_60654(CorrectedStarterToolReceipt.ID),x->x.persistent(CorrectedStarterToolReceipt.CODEC).copyOnDeath());var harvestType=AttachmentRegistry.<CorrectedStarterHarvestReceipt.Mark>create(class_2960.method_60654(CorrectedStarterHarvestReceipt.ID),x->x.persistent(CorrectedStarterHarvestReceipt.CODEC).copyOnDeath());var type=AttachmentRegistry.<CorrectedStarterKitReceipt.Mark>create(class_2960.method_60654(CorrectedStarterKitReceipt.ID),x->x.persistent(CorrectedStarterKitReceipt.CODEC).copyOnDeath());
  var tmp=Files.createTempDirectory("stage33-cook-detached-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();Path file=null;
  try{
   for(var row:rows){
    var e=row.getAsJsonObject();var f=e.getAsJsonObject("fields");var b=e.getAsJsonArray("before");var a=e.getAsJsonArray("after");
    var hf=e.getAsJsonObject("harvest");
    var hi=new CorrectedStarterHarvestReceipt.Identity(str(hf,"owner"),str(hf,"world"),str(hf,"deployment"),str(hf,"session"),str(hf,"nonce"),str(hf,"serial"),str(hf,"marker"),lng(hf,"hitTick"),lng(hf,"tick"),lng(hf,"revision"),lng(hf,"sharedRevision"),str(hf,"fencePlanSha"),str(hf,"intent"),str(hf,"priorNonce"));
    var hc=new CorrectedStarterHarvestReceipt.Evidence(str(hf,"site"),num(hf,"realm"),num(hf,"selected"),num(hf,"slot"),num(hf,"grade"),str(hf,"toolSha"),str(hf,"issueSha"),str(hf,"hitSha"),lng(hf,"priorDue"),lng(hf,"nextDue"),str(hf,"inventoryBefore"),str(hf,"inventoryAfter"));
    var hs=new CorrectedStarterHarvestReceipt.Scope(str(hf,"stage"),str(hf,"geometry"),str(hf,"packset"),str(hf,"source"),str(hf,"markerProof"));var harvest=new CorrectedStarterHarvestReceipt.Mark(hs,hi,hc,new CorrectedStarterHarvestReceipt.Progress(num(hf,"usesBefore"),num(hf,"usesAfter"),num(hf,"xpBefore"),num(hf,"xpAfter"),ints(hf,"stockBefore"),ints(hf,"stockAfter")));
    var i=new CorrectedStarterKitReceipt.Identity(str(f,"owner"),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),str(f,"serial"),lng(f,"requestTick"),lng(f,"tick"),lng(f,"sharedRevision"),str(f,"fencePlanSha"),str(f,"intent"));
    var scope=new CorrectedStarterKitReceipt.Scope(str(f,"stage"),str(f,"geometry"),str(f,"packset"),str(f,"source"));var dd=new ArrayList<CorrectedStarterKitReceipt.Debit>();for(var x:f.getAsJsonArray("debits")){var a0=x.getAsJsonArray();dd.add(new CorrectedStarterKitReceipt.Debit(a0.get(0).getAsInt(),a0.get(1).getAsInt(),a0.get(2).getAsInt()));}
    var c=new CorrectedStarterKitReceipt.Evidence(num(f,"selected"),num(f,"slot"),num(f,"wear"),str(f,"fieldProof"),str(f,"toolSha"),str(f,"issueSha"),str(f,"partSha"),str(f,"inventoryBefore"),str(f,"inventoryAfter"),ints(f,"stockBefore"),ints(f,"stockAfter"),dd);var m=new CorrectedStarterKitReceipt.Mark(scope,i,c);need(CorrectedStarterKitReceipt.valid(m)&&CorrectedStarterHarvestReceipt.valid(harvest));
    var original=new class_1799[41];for(int k=0;k<41;k++){if(b.get(k).isJsonNull()){original[k]=class_1799.field_8037;continue;}var v=b.get(k).getAsJsonObject();if(k==c.selected())original[k]=Stage33CookPaidReceipt.item(CorrectedStarterToolReceipt.tool(1,i.owner(),i.serial()),reg);else if(!v.get("key").isJsonNull())original[k]=Stage33CookPaidReceipt.item(CorrectedStarterHarvestReceipt.output(1,num(v,"grade")),reg);else original[k]=Stage33CookPaidReceipt.item("{count:1,id:\"minecraft:stone\"}",reg);original[k].method_7939(num(v,"count"));}
    var ix=e.getAsJsonObject("issue");
    var issue=new CorrectedStarterToolReceipt.Mark(new CorrectedStarterToolReceipt.Scope(str(ix,"stage"),str(ix,"geometry"),str(ix,"packset"),str(ix,"source")),new CorrectedStarterToolReceipt.Identity(str(ix,"owner"),str(ix,"world"),str(ix,"deployment"),str(ix,"session"),str(ix,"nonce"),str(ix,"serial"),lng(ix,"requestTick"),lng(ix,"tick"),lng(ix,"sharedRevision"),str(ix,"fencePlanSha"),str(ix,"intent")),new CorrectedStarterToolReceipt.Evidence(num(ix,"realm"),num(ix,"role"),num(ix,"selected"),num(ix,"slot"),str(ix,"originClassProof"),str(ix,"issuerWitness"),str(ix,"toolUnitSHA"),str(ix,"inventoryBefore"),str(ix,"inventoryAfter")));need(CorrectedStarterToolReceipt.valid(issue));
    var before=cells(b);need(before.equals(WorkshopNativeProjection.read(original,reg)));var next=CorrectedStarterKitReceipt.prepare(m,before,original,reg);need(next!=null&&cells(a).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(original,reg)));
    var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",m.evidence().selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++){if(next[k].method_7960())continue;var tag=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;tag.method_10567("Slot",(byte)slot);inv.add(tag);}nbt.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);map.put(issueType,issue);map.put(harvestType,harvest);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(CorrectedStarterKitReceipt.exactSameRoot(nbt,m,before,type,reg));
    file=dir.resolve(i.owner()+".dat");var ticket=new CorrectedStarterKitWriter.Ticket(m,before,dir,reg,Thread.currentThread());CorrectedStarterKitWriter.Host host=new CorrectedStarterKitWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(CorrectedStarterKitWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t){}};
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}need(CorrectedStarterKitWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedStarterKitWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("n".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedStarterKitReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_STARTER_KIT_GOLDEN "+out);
    var changed=nbt.method_10553();changed.method_10566("Inventory",new class_2499());try(var stream=Files.newOutputStream(file)){class_2507.method_10634(changed,stream);}var bad=new FutureTask<>(()->CorrectedStarterKitWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);
   }
   need(CorrectedStarterKitWriter.explicitReview(false,null,null).commit(null,null,null)==null);try{CorrectedStarterKitWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{try(var files=Files.list(dir)){for(Path f:files.toList())Files.deleteIfExists(f);}Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
