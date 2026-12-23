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
import origins.iceglass.CorrectedCommercialProjection;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Actual detached native commercial item stacks + writer file proof. */
final class CorrectedFrostironCommercialWireFixture{
 static void need(boolean b){if(!b)throw new AssertionError("actual native commercial fixture");}
 static String s(JsonObject o,String k){return o.get(k).getAsString();}
 static int n(JsonObject o,String k){return o.get(k).getAsInt();}
 static long l(JsonObject o,String k){return o.get(k).getAsLong();}
 static UUID id(JsonObject o,String k){return UUID.fromString(s(o,k));}
 static CorrectedOwnerPermit.Plan plan(JsonObject p){return new CorrectedOwnerPermit.Plan(s(p,"stage"),s(p,"geometry"),s(p,"packset"),id(p,"world"),id(p,"deployment"),id(p,"owner"),id(p,"session"),id(p,"nonce"),s(p,"lane"),l(p,"revision"),l(p,"observed"),l(p,"expires"),s(p,"intent"));}
 static CorrectedCommercialProjection.Snapshot snapshot(JsonObject s){
  var cells=new ArrayList<CorrectedCommercialProjection.Cell>();for(var x:s.getAsJsonArray("cells")){if(x.isJsonNull()){cells.add(null);continue;}var c=x.getAsJsonObject();var t=c.get("commercial_tool").isJsonNull()?null:c.getAsJsonObject("commercial_tool");cells.add(new CorrectedCommercialProjection.Cell(s(c,"unit_digest"),n(c,"count"),c.get("material").isJsonNull()?null:n(c,"material"),t==null?null:id(t,"owner"),t==null?null:id(t,"serial"),t==null?null:n(t,"uses"),t==null?null:s(t,"hand")));}return new CorrectedCommercialProjection.Snapshot(id(s,"owner"),id(s,"session"),id(s,"world"),l(s,"revision"),n(s,"selected"),cells);
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();var type=AttachmentRegistry.<CorrectedFrostironCommercialReceipt.Mark>create(class_2960.method_60654(CorrectedFrostironCommercialReceipt.ID),x->x.persistent(CorrectedFrostironCommercialReceipt.CODEC).copyOnDeath());CorrectedFrostironCommercialReceipt.Mark prior=null;
  var temp=Files.createTempDirectory("origins-commercial-detached-");var dir=Files.createDirectory(temp.resolve("playerdata")).toRealPath();
  try{for(var x:rows){var e=x.getAsJsonObject();var mark=new CorrectedFrostironCommercialReceipt.Mark(new String(CorrectedFrostironCommercialReceipt.canonical(e.getAsJsonObject("fields")),StandardCharsets.US_ASCII));var plan=plan(e.getAsJsonObject("plan"));var before=snapshot(e.getAsJsonObject("before"));var after=snapshot(e.getAsJsonObject("after"));need(CorrectedFrostironCommercialReceipt.valid(mark)&&CorrectedFrostironCommercialReceipt.previous(prior,mark)&&after.equals(CorrectedFrostironCommercialReceipt.expected(mark,plan,before)));
   var orig=new class_1799[41];Arrays.fill(orig,class_1799.field_8037);for(int i=0;i<41;i++){var c=before.cells().get(i);if(c==null)continue;String text=c.material()!=null?CorrectedCommercialProjection.materialText(c.material()):c.pickOwner()!=null?CorrectedCommercialProjection.pickText(c.pickOwner(),c.serial(),c.uses()):"{count:1,id:\"minecraft:stone\"}";orig[i]=Stage33CookPaidReceipt.item(text,reg);orig[i].method_7939(c.count());}
   var next=CorrectedCommercialProjection.prepare(CorrectedFrostironCommercialReceipt.order(mark),before,orig,reg);need(next!=null&&after.cells().equals(CorrectedCommercialProjection.read(next,before.selected(),reg)));
   var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",plan.owner());root.method_10569("SelectedItemSlot",before.selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++){if(next[k].method_7960())continue;var tag=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();tag.method_10567("Slot",(byte)(k<36?k:k<40?k+64:150));inv.add(tag);}root.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,mark);AttachmentSerializingImpl.serializeAttachmentData(root,reg,map);var ticket=new CorrectedFrostironCommercialWriter.Ticket(mark,plan,before,prior,dir,reg,Thread.currentThread());var file=dir.resolve(plan.owner()+".dat");try(var o=Files.newOutputStream(file)){class_2507.method_10634(root,o);}
   var host=new CorrectedFrostironCommercialWriter.Host(){public boolean exactNativeCommercialQualificationAndSource(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){return false;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){return false;}public boolean stillFrozen(CorrectedFrostironCommercialWriter.Ticket t){return t==ticket;}public Path directory(class_3218 w){return dir;}public void quarantine(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){}};
   need(CorrectedFrostironCommercialWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedFrostironCommercialWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);byte[] raw=proof.canonical();var mac=javax.crypto.Mac.getInstance("HmacSHA256");mac.init(new javax.crypto.spec.SecretKeySpec((args.length==2&&"transport".equals(args[1])?"Q":"b").repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedFrostironCommercialReceipt.DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));var wire=new JsonObject();wire.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));wire.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));wire.addProperty("fixtureOnly",true);System.out.println("CORRECTED_COMMERCIAL_GOLDEN "+wire);
   var changed=root.method_10553();changed.method_10566("Inventory",new class_2499());try(var o=Files.newOutputStream(file)){class_2507.method_10634(changed,o);}var bad=new FutureTask<>(()->CorrectedFrostironCommercialWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);prior=mark;
  }}finally{try(var f=Files.list(dir)){for(Path p:f.toList())Files.deleteIfExists(p);}Files.deleteIfExists(dir);Files.deleteIfExists(temp);}
  System.out.println("PASS actual detached commercial projections and forced same-file proof");
 }
}
