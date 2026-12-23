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
/** Four exact native reserve-preserving exchanges and detached durable Fabric receipt. */
final class CorrectedAlchemyPaidWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Stage33 Alchemy detached fixture");}
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static int num(JsonObject o,String k){return o.get(k).getAsInt();}
 static long lng(JsonObject o,String k){return o.get(k).getAsLong();}
 static List<Integer> ints(JsonObject o,String k){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(k))a.add(x.getAsInt());return a;}
 static CorrectedAlchemyPaidReceipt.Progress progress(JsonObject o){return new CorrectedAlchemyPaidReceipt.Progress(num(o,"xp"),ints(o,"first"),ints(o,"practice"),num(o,"q1paid"));}
 static List<WorkshopNativeProjection.Cell> cells(JsonObject o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o.getAsJsonArray("cells")){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(str(v,"digest"),num(v,"count"),v.get("key").isJsonNull()?null:str(v,"key"),v.get("grade").isJsonNull()?null:num(v,"grade")));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var type=AttachmentRegistry.<CorrectedAlchemyPaidReceipt.Mark>create(class_2960.method_60654(CorrectedAlchemyPaidReceipt.ID),x->x.persistent(CorrectedAlchemyPaidReceipt.CODEC).copyOnDeath());CorrectedAlchemyPaidReceipt.Mark prior=null;
  var tmp=Files.createTempDirectory("stage33-cook-detached-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();Path file=null;
  try{
   for(var row:rows){
    var e=row.getAsJsonObject();var f=e.getAsJsonObject("fields");var b=e.getAsJsonObject("before");var a=e.getAsJsonObject("after");
    var i=new CorrectedAlchemyPaidReceipt.Identity(str(f,"owner"),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),lng(f,"tick"),lng(f,"revision"),lng(f,"sharedRevision"),str(f,"fencePlanSha"),str(f,"intent"),num(f,"realm"),num(f,"quality"),str(f,"priorNonce"));var debits=new ArrayList<CorrectedAlchemyPaidReceipt.Debit>();for(var x:f.getAsJsonArray("debits")){var pair=x.getAsJsonArray();debits.add(new CorrectedAlchemyPaidReceipt.Debit(pair.get(0).getAsInt(),pair.get(1).getAsInt()));}var scope=new CorrectedAlchemyPaidReceipt.Scope(str(f,"stage"),str(f,"geometry"),str(f,"packset"),str(f,"correctedSource"));var m=new CorrectedAlchemyPaidReceipt.Mark(scope,i,num(f,"selected"),num(f,"slot"),str(f,"gateSha"),str(f,"beforeSha"),str(f,"afterSha"),progress(f.getAsJsonObject("beforeProgress")),progress(f.getAsJsonObject("afterProgress")),num(f,"award"),debits);
    if(i.revision()==1)prior=null;need(CorrectedAlchemyPaidReceipt.previous(prior,m)&&!CorrectedAlchemyPaidReceipt.previous(m,m));var recipe=CorrectedAlchemyPaidReceipt.recipe(i);var original=new class_1799[41];for(int k=0;k<41;k++)original[k]=CorrectedAlchemyPaidReceipt.item("{count:1,id:\"minecraft:stone\"}",reg);original[17]=class_1799.field_8037;original[0]=CorrectedAlchemyPaidReceipt.item(recipe.raw(),reg);original[0].method_7939(recipe.cost()+recipe.rawReserve());original[1]=CorrectedAlchemyPaidReceipt.item(CorrectedAlchemyPaidReceipt.materialText(recipe,recipe.materialGrade()),reg);original[40]=CorrectedAlchemyPaidReceipt.item(CorrectedAlchemyPaidReceipt.materialText(recipe,3),reg);original[40].method_7939(recipe.materialReserve());
    var before=cells(b);
    if(args.length==2&&"actual-worker-fixture".equals(args[1])){for(int k=0;k<41;k++){var cell=before.get(k);if(cell==null){original[k]=class_1799.field_8037;continue;}String text=cell.key()!=null?CorrectedAlchemyPaidReceipt.materialText(recipe,cell.grade()):cell.digest().equals(WorkshopNativeProjection.digest(recipe.raw()))?recipe.raw():CorrectedStarterToolReceipt.tool(1,i.owner(),new UUID(0,5).toString());original[k]=CorrectedAlchemyPaidReceipt.item(text,reg);original[k].method_7939(cell.count());}}
    need(before.equals(WorkshopNativeProjection.read(original,reg)));var next=CorrectedAlchemyPaidReceipt.prepare(m,before,original,reg);need(next!=null&&cells(a).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(original,reg)));
    var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",m.selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++)if(!next[k].method_7960()){var c=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;c.method_10567("Slot",(byte)slot);inv.add(c);}nbt.method_10566("Inventory",inv);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(CorrectedAlchemyPaidReceipt.exactSameRoot(nbt,m,before,type,reg));
    file=dir.resolve(i.owner()+".dat");var ticket=new CorrectedAlchemyPaidWriter.Ticket(m,before,prior,dir,reg,Thread.currentThread());CorrectedAlchemyPaidWriter.Host host=new CorrectedAlchemyPaidWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedAlchemyPaidWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(CorrectedAlchemyPaidWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,CorrectedAlchemyPaidWriter.Ticket t){}};
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}need(CorrectedAlchemyPaidWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedAlchemyPaidWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec((args.length==2&&"actual-worker-fixture".equals(args[1])?"J":"n").repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedAlchemyPaidReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_ALCHEMY_GOLDEN "+out);
    var changed=nbt.method_10553();changed.method_10566("Inventory",new class_2499());try(var stream=Files.newOutputStream(file)){class_2507.method_10634(changed,stream);}var bad=new FutureTask<>(()->CorrectedAlchemyPaidWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);prior=m;
   }
   need(CorrectedAlchemyPaidWriter.explicitReview(false,null,null).commit(null,null,null)==null);try{CorrectedAlchemyPaidWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{if(file!=null)Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
