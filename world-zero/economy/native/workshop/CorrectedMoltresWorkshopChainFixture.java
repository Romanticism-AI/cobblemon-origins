package origins.workshop;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.FutureTask;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Read-only actual paid Moltres Workshop history -> released native stack
 * projection and compressed Fabric receipt chain. Detached fixture only; no live auth. */
final class CorrectedMoltresWorkshopChainFixture {
 static void need(boolean b){if(!b)throw new AssertionError("actual corrected Workshop transport");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<CorrectedWorkshopPaidReceipt.Mark>create(class_2960.method_60654(CorrectedWorkshopPaidReceipt.ID),x->x.persistent(CorrectedWorkshopPaidReceipt.CODEC).copyOnDeath());
  var old=AttachmentRegistry.<WorkshopFabricReceipt.Mark>create(class_2960.method_60654(WorkshopFabricReceipt.ID),x->x.persistent(WorkshopFabricReceipt.CODEC).copyOnDeath());
  var previous=new HashMap<String,CorrectedWorkshopPaidReceipt.Mark>();
  for(String path:args){
   var doc=JsonParser.parseString(Files.readString(Path.of(path))).getAsJsonObject();var order=doc.getAsJsonObject("order");var projection=order.getAsJsonObject("projection");var mark=CorrectedProfessionNativeTransport.workshopMark(doc.getAsJsonObject("marker"),projection);var plan=CorrectedProfessionNativeTransport.workshopPlan(projection);
   var prior=previous.get(mark.identity().priorNonce());need(CorrectedWorkshopPaidReceipt.plan(mark,plan)&&CorrectedWorkshopPaidReceipt.previous(prior,mark)&&!CorrectedWorkshopPaidReceipt.previous(mark,mark));
   need(Set.of("blackglass_rivet","cistern_fitting").contains(mark.identity().recipe()));int realm=3;var inv=new class_1799[41];Arrays.fill(inv,class_1799.field_8037);var owner=plan.owner().toString();var serial=doc.has("toolSerial")?UUID.fromString(doc.get("toolSerial").getAsString()).toString():new UUID(0,43).toString();
   for(int i=0;i<41;i++){var c=plan.before().get(i);if(c==null)continue;
    String raw=c.key()==null?i==plan.selected()?CorrectedStarterToolReceipt.tool(realm,owner,serial):"{count:1,id:\"minecraft:stone\"}":WorkshopNativeProjection.OUTPUT.containsKey(c.key())?WorkshopNativeProjection.outputText(c.key(),c.grade()):CorrectedStarterHarvestReceipt.output(realm,c.grade());
    inv[i]=Stage33CookPaidReceipt.item(raw,reg);inv[i].method_7939(c.count());
   }
   need(plan.before().equals(WorkshopNativeProjection.read(inv,reg))&&WorkshopNativeProjection.prepare(plan,inv,reg)==null);
   var after=WorkshopNativeProjection.prepareStage33(plan,inv,reg);need(after!=null&&plan.after().equals(WorkshopNativeProjection.read(after,reg))&&WorkshopNativeProjection.prepareStage33(plan,after,reg)==null);
   var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",plan.owner());nbt.method_10569("SelectedItemSlot",plan.selected());var entries=new class_2499();var ops=reg.method_57093(class_2509.field_11560);
   for(int i=0;i<41;i++)if(!after[i].method_7960()){var c=(class_2487)class_1799.field_24671.encodeStart(ops,after[i]).getOrThrow();c.method_10567("Slot",(byte)(i<36?i:i<40?i+64:150));entries.add(c);}
   nbt.method_10566("Inventory",entries);var attached=new IdentityHashMap<AttachmentType<?>,Object>();attached.put(type,mark);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,attached);
   var tmp=Files.createTempDirectory("corrected-workshop-transport-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();var file=dir.resolve(owner+".dat");var ticket=new CorrectedWorkshopPaidWriter.Ticket(mark,plan,prior,dir,reg,Thread.currentThread());
   CorrectedWorkshopPaidWriter.Host host=new CorrectedWorkshopPaidWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(CorrectedWorkshopPaidWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t){}};
   try{
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}
    need(CorrectedWorkshopPaidWriter.readback(ticket,type,old,host)==null);
    var task=new FutureTask<>(()->CorrectedWorkshopPaidWriter.readback(ticket,type,old,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("w".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedWorkshopPaidReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var result=new JsonObject();result.addProperty("realm",realm);result.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));result.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_MOLTRES_WORKSHOP_CHAIN_GOLDEN "+result);previous.put(mark.identity().nonce(),mark);
    nbt.method_10566("Inventory",new class_2499());try(var o=Files.newOutputStream(file)){class_2507.method_10634(nbt,o);}var bad=new FutureTask<>(()->CorrectedWorkshopPaidWriter.readback(ticket,type,old,host));new Thread(bad).start();need(bad.get()==null);
   }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
  }
 }
}
