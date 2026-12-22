package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.FutureTask;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Detached actual ItemStack+Fabric receipt+forced file readback, no server/client. */
final class CorrectedFrostironBraceWireFixture{
 static void need(boolean b){if(!b)throw new AssertionError("actual native Brace fixture");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();var type=AttachmentRegistry.<CorrectedFrostironBraceReceipt.Mark>create(class_2960.method_60654(CorrectedFrostironBraceReceipt.ID),x->x.persistent(CorrectedFrostironBraceReceipt.CODEC).copyOnDeath());CorrectedFrostironBraceReceipt.Mark prior=null;
  var temp=Files.createTempDirectory("origins-brace-detached-");var dir=Files.createDirectory(temp.resolve("playerdata")).toRealPath();
  try{for(var x:rows){var e=x.getAsJsonObject();var m=e.getAsJsonObject("fields");var mark=new CorrectedFrostironBraceReceipt.Mark(new String(FinalGatherXpWire.canonical(m),StandardCharsets.US_ASCII));need(CorrectedFrostironBraceReceipt.valid(mark)&&CorrectedFrostironBraceReceipt.previous(prior,mark)&&!CorrectedFrostironBraceReceipt.previous(mark,mark));int grade=CorrectedFrostironBraceReceipt.n(m,"grade");var p=m.getAsJsonObject("plan");
   var orig=new class_1799[41];Arrays.fill(orig,class_1799.field_8037);orig[1]=Stage33CookPaidReceipt.item(CorrectedStarterHarvestReceipt.output(1,grade),reg);orig[1].method_7939(2);orig[2]=Stage33CookPaidReceipt.item(WorkshopNativeProjection.commercialIngot(grade),reg);
   var before=CorrectedStarterHarvestContinuationWireFixture.cells(e.getAsJsonArray("before"));need(before.equals(WorkshopNativeProjection.read(orig,reg)));var next=CorrectedFrostironBraceReceipt.prepare(mark,before,orig,reg);need(next!=null&&CorrectedStarterHarvestContinuationWireFixture.cells(e.getAsJsonArray("after")).equals(WorkshopNativeProjection.read(next,reg)));
   var root=new class_2487();root.method_10569("DataVersion",3955);String owner=CorrectedFrostironBraceReceipt.s(p,"owner");root.method_25927("UUID",UUID.fromString(owner));root.method_10569("SelectedItemSlot",CorrectedFrostironBraceReceipt.n(m,"selected"));var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++){if(next[k].method_7960())continue;var tag=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();tag.method_10567("Slot",(byte)(k<36?k:k<40?k+64:150));inv.add(tag);}root.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,mark);AttachmentSerializingImpl.serializeAttachmentData(root,reg,map);var ticket=new CorrectedFrostironBraceWriter.Ticket(mark,before,prior,dir,reg,Thread.currentThread());var file=dir.resolve(owner+".dat");try(var o=Files.newOutputStream(file)){class_2507.method_10634(root,o);}
   var host=new CorrectedFrostironBraceWriter.Host(){public boolean exactPaidCommercialAndTimber(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){return false;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){return false;}public boolean stillFrozen(CorrectedFrostironBraceWriter.Ticket t){return t==ticket;}public Path directory(class_3218 w){return dir;}public void quarantine(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){}};
   need(CorrectedFrostironBraceWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedFrostironBraceWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);byte[] canonical=proof.canonical();var mac=javax.crypto.Mac.getInstance("HmacSHA256");mac.init(new javax.crypto.spec.SecretKeySpec("b".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedFrostironBraceReceipt.DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));var wire=new JsonObject();wire.addProperty("raw",new String(canonical,StandardCharsets.US_ASCII));wire.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(canonical)));wire.addProperty("fixtureOnly",true);System.out.println("CORRECTED_BRACE_GOLDEN "+wire);var changed=root.method_10553();changed.method_10566("Inventory",new class_2499());try(var o=Files.newOutputStream(file)){class_2507.method_10634(changed,o);}var bad=new FutureTask<>(()->CorrectedFrostironBraceWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);prior=mark;
  }}finally{try(var f=Files.list(dir)){for(Path p:f.toList())Files.deleteIfExists(p);}Files.deleteIfExists(dir);Files.deleteIfExists(temp);}
  System.out.println("PASS four actual native detached Brace projections and forced same-file proof; no runtime");
 }
}
