package origins.workshop;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.FutureTask;
import javax.crypto.spec.SecretKeySpec;
import javax.crypto.Mac;
import com.google.gson.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Actual compressed native NBT/attachment projection fixture. No game writer mounted. */
final class CorrectedLockbankGradeIssuerWireTest{
 static void need(boolean v){if(!v)throw new AssertionError("exact detached native paid pick projection");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var q=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var mark=new CorrectedLockbankGradeIssuerReceipt.Mark(new String(FinalGatherXpWire.canonical(q.getAsJsonObject("fields")),StandardCharsets.US_ASCII));var cells=CorrectedStarterHarvestContinuationWireFixture.cells(q.getAsJsonArray("before"));var after=CorrectedStarterHarvestContinuationWireFixture.cells(q.getAsJsonArray("after"));need(CorrectedLockbankGradeIssuerReceipt.valid(mark));
  var orig=new class_1799[41];for(int i=0;i<41;i++){var c=cells.get(i);if(c==null){orig[i]=class_1799.field_8037;continue;}String text="stormfern_fiber".equals(c.key())?CorrectedStarterHarvestReceipt.output(2,c.grade()):"stormfern_wrap".equals(c.key())?WorkshopNativeProjection.outputText(c.key(),c.grade()):i==7?CorrectedStarterToolReceipt.tool(2,mark.body().getAsJsonObject("plan").get("owner").getAsString(),q.get("starterSerial").getAsString()):"{count:1,id:\"minecraft:stone\"}";orig[i]=Stage33CookPaidReceipt.item(text,reg);orig[i].method_7939(c.count());}
  var next=CorrectedLockbankGradeIssuerReceipt.prepare(mark,cells,orig,reg);need(next!=null&&after.equals(WorkshopNativeProjection.read(next,reg)));var type=AttachmentRegistry.<CorrectedLockbankGradeIssuerReceipt.Mark>create(class_2960.method_60654(CorrectedLockbankGradeIssuerReceipt.ID),x->x.persistent(CorrectedLockbankGradeIssuerReceipt.CODEC).copyOnDeath());var root=new class_2487();root.method_10569("DataVersion",3955);var owner=UUID.fromString(mark.body().getAsJsonObject("plan").get("owner").getAsString());root.method_25927("UUID",owner);root.method_10569("SelectedItemSlot",mark.body().get("selected").getAsInt());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);
  for(int i=0;i<41;i++)if(!next[i].method_7960()){var c=(class_2487)class_1799.field_24671.encodeStart(ops,next[i]).getOrThrow();c.method_10567("Slot",(byte)(i<36?i:i<40?i+64:150));inv.add(c);}root.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,mark);AttachmentSerializingImpl.serializeAttachmentData(root,reg,map);
  Path tmp=Files.createTempDirectory("origins-paid-lockbank-issuer-fixture-");Path dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();var ticket=new CorrectedLockbankGradeIssuerWriter.Ticket(mark,cells,null,dir,reg,Thread.currentThread());var file=dir.resolve(owner+".dat");
  var host=new CorrectedLockbankGradeIssuerWriter.Host(){public boolean exactPaidDiscoveryAndMaterials(class_3218 w,class_3222 p,CorrectedLockbankGradeIssuerWriter.Ticket t){return false;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedLockbankGradeIssuerWriter.Ticket t){return false;}public boolean stillFrozen(CorrectedLockbankGradeIssuerWriter.Ticket t){return t==ticket;}public Path directory(class_3218 w){return dir;}public void quarantine(class_3218 w,class_3222 p,CorrectedLockbankGradeIssuerWriter.Ticket t){}};
  try{try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}need(CorrectedLockbankGradeIssuerWriter.sameRoot(root,ticket,type)&&CorrectedLockbankGradeIssuerWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedLockbankGradeIssuerWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("W".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedLockbankGradeIssuerReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));System.out.println("CORRECTED_LOCKBANK_GRADE_ISSUER_GOLDEN "+HexFormat.of().formatHex(raw)+":"+HexFormat.of().formatHex(mac.doFinal(raw)));root.method_10566("Inventory",new class_2499());try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}var bad=new FutureTask<>(()->CorrectedLockbankGradeIssuerWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);}finally{Files.deleteIfExists(file);Files.delete(dir);Files.delete(tmp);}
 }
}
