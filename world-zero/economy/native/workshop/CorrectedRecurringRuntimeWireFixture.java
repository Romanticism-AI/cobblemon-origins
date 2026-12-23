package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.FutureTask;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Worker-produced exact paid repair -> actual detached native same-file
 * projection/readback. First service fixture is deliberately unprivileged. */
final class CorrectedRecurringRuntimeWireFixture{
 static void need(boolean x){if(!x)throw new AssertionError("exact signed recurring native projection");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var kit=AttachmentRegistry.<CorrectedRecurringToolReceipt.Mark>create(class_2960.method_60654(CorrectedRecurringToolReceipt.CRAFT_ID),b->b.persistent(CorrectedRecurringToolReceipt.CODEC).copyOnDeath());
  var repair=AttachmentRegistry.<CorrectedRecurringToolReceipt.Mark>create(class_2960.method_60654(CorrectedRecurringToolReceipt.REPAIR_ID),b->b.persistent(CorrectedRecurringToolReceipt.CODEC).copyOnDeath());
  var issueType=AttachmentRegistry.<CorrectedStarterToolReceipt.Mark>create(class_2960.method_60654(CorrectedStarterToolReceipt.ID),b->b.persistent(CorrectedStarterToolReceipt.CODEC).copyOnDeath());
  var continuationType=AttachmentRegistry.<CorrectedStarterHarvestContinuationReceipt.Mark>create(class_2960.method_60654(CorrectedStarterHarvestContinuationReceipt.ID),b->b.persistent(CorrectedStarterHarvestContinuationReceipt.CODEC).copyOnDeath());
  var priorKits=new HashMap<String,CorrectedRecurringToolReceipt.Mark>();
  for(String path:args){var e=JsonParser.parseString(Files.readString(Path.of(path))).getAsJsonObject();var m=e.getAsJsonObject("fields");var mark=new CorrectedRecurringToolReceipt.Mark(new String(FinalGatherXpWire.canonical(m),StandardCharsets.US_ASCII));need(CorrectedRecurringToolReceipt.valid(mark));var plan=m.getAsJsonObject("plan");int realm=CorrectedRecurringToolReceipt.n(m,"realm"),grade=CorrectedRecurringToolReceipt.n(m,"grade");boolean craft=CorrectedRecurringToolReceipt.s(m,"kind").equals("craft");var key=new SecretKeySpec((craft?"c":"d").repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
   var owner=CorrectedRecurringToolReceipt.s(plan,"owner");var serial=CorrectedRecurringToolReceipt.s(m,"serial");var before=CorrectedStarterHarvestContinuationWireFixture.cells(e.getAsJsonArray("before"));var original=new class_1799[41];Arrays.fill(original,class_1799.field_8037);
   for(int i=0;i<41;i++){var c=before.get(i);if(c==null)continue;String raw=c.digest().equals(CorrectedRecurringToolReceipt.s(m,"toolSha"))?CorrectedStarterToolReceipt.tool(realm,owner,serial):c.digest().equals(CorrectedRecurringToolReceipt.s(m,"partSha"))?CorrectedRecurringToolReceipt.part(realm,grade):c.key()==null?"{count:1,id:\"minecraft:stone\"}":WorkshopNativeProjection.OUTPUT.containsKey(c.key())?WorkshopNativeProjection.outputText(c.key(),c.grade()):CorrectedStarterHarvestReceipt.output(realm,c.grade());original[i]=Stage33CookPaidReceipt.item(raw,reg);original[i].method_7939(c.count());}
   need(before.equals(WorkshopNativeProjection.read(original,reg)));var after=CorrectedRecurringToolReceipt.prepare(mark,before,original,reg);need(after!=null&&CorrectedStarterHarvestContinuationWireFixture.cells(e.getAsJsonArray("after")).equals(WorkshopNativeProjection.read(after,reg)));
   var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",UUID.fromString(owner));root.method_10569("SelectedItemSlot",CorrectedRecurringToolReceipt.n(m,"selected"));var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);
   for(int i=0;i<41;i++){if(after[i].method_7960())continue;var item=(class_2487)class_1799.field_24671.encodeStart(ops,after[i]).getOrThrow();item.method_10567("Slot",(byte)(i<36?i:i<40?i+64:150));inv.add(item);}root.method_10566("Inventory",inv);
   var issue=CorrectedProfessionNativeTransport.issueMark(e.getAsJsonObject("issue"));var continuation=CorrectedProfessionNativeTransport.firstMark(e.getAsJsonObject("continuation"));var attached=new IdentityHashMap<AttachmentType<?>,Object>();attached.put(issueType,issue);attached.put(continuationType,continuation);var prior=priorKits.get(owner);if(craft)attached.put(kit,mark);else {if(prior!=null)attached.put(kit,prior);attached.put(repair,mark);}AttachmentSerializingImpl.serializeAttachmentData(root,reg,attached);
   root.method_10562("fabric:attachments").method_10582(origins.nativeproof.CorrectedStarterServiceWriter.ID,new String(FinalGatherXpWire.canonical(e.getAsJsonObject("service")),StandardCharsets.US_ASCII));
   need(CorrectedRecurringToolWriter.exactCustodyRoot(root,mark));var temp=Files.createTempDirectory("recurring-native-fixture-");var dir=Files.createDirectory(temp.resolve("playerdata"));var file=dir.resolve(owner+".dat");var ticket=new CorrectedRecurringToolWriter.Ticket(mark,before,prior,null,dir,reg,Thread.currentThread());
   CorrectedRecurringToolWriter.Host host=new CorrectedRecurringToolWriter.Host(){public boolean exactPaidSourceAndPriorWear(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){return false;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){return false;}public boolean stillFrozen(CorrectedRecurringToolWriter.Ticket t){return t==ticket;}public Path directory(class_3218 w){return dir;}public void quarantine(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){}};
   try{try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}need(CorrectedRecurringToolWriter.readback(ticket,kit,repair,host)==null);
    var task=new FutureTask<>(()->CorrectedRecurringToolWriter.readback(ticket,kit,repair,host));new Thread(task).start();var proof=task.get();need(proof!=null);byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update(((craft?CorrectedRecurringToolReceipt.CRAFT:CorrectedRecurringToolReceipt.REPAIR)+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("realm",realm);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_RECURRING_RUNTIME_GOLDEN "+out);if(craft)priorKits.put(owner,mark);
    root.method_10566("Inventory",new class_2499());try(var o=Files.newOutputStream(file)){class_2507.method_10634(root,o);}var bad=new FutureTask<>(()->CorrectedRecurringToolWriter.readback(ticket,kit,repair,host));new Thread(bad).start();need(bad.get()==null);
   }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(temp);}
  }
 }
}
