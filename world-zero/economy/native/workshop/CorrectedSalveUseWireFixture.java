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
/** Three exact native Alchemy field effects and detached durable Fabric receipt. */
final class CorrectedSalveUseWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("Stage33 Alchemy use detached fixture");}
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static int num(JsonObject o,String k){return o.get(k).getAsInt();}
 static long lng(JsonObject o,String k){return o.get(k).getAsLong();}
 static List<Integer> ints(JsonObject o,String k){var a=new ArrayList<Integer>();for(var x:o.getAsJsonArray(k))a.add(x.getAsInt());return a;}
 static CorrectedSalveUseReceipt.Progress progress(JsonObject o){return new CorrectedSalveUseReceipt.Progress(num(o,"salve_due_active"),lng(o,"chalk_due_world"),o.get("chalk_session").isJsonNull()?"":str(o,"chalk_session"),num(o,"chalk_leave"),num(o,"last_active"));}
 static List<CorrectedSalveUseReceipt.EffectCell> effectCells(JsonObject o){var out=new ArrayList<CorrectedSalveUseReceipt.EffectCell>();for(var x:o.getAsJsonArray("effects")){var e=x.getAsJsonObject();out.add(new CorrectedSalveUseReceipt.EffectCell(str(e,"id"),str(e,"snbt")));}return out;}
 static List<class_1293> parseEffects(List<CorrectedSalveUseReceipt.EffectCell> cells,class_7225.class_7874 reg)throws Exception{var out=new ArrayList<class_1293>();for(var e:cells)out.add(class_1293.field_48821.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(e.snbt())).getOrThrow());return out;}
 static List<WorkshopNativeProjection.Cell> cells(JsonObject o){var a=new ArrayList<WorkshopNativeProjection.Cell>();for(var x:o.getAsJsonArray("cells")){if(x.isJsonNull())a.add(null);else{var v=x.getAsJsonObject();a.add(new WorkshopNativeProjection.Cell(str(v,"digest"),num(v,"count"),v.get("key").isJsonNull()?null:str(v,"key"),v.get("grade").isJsonNull()?null:num(v,"grade")));}}return Collections.unmodifiableList(a);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var type=AttachmentRegistry.<CorrectedSalveUseReceipt.Mark>create(class_2960.method_60654(CorrectedSalveUseReceipt.ID),x->x.persistent(CorrectedSalveUseReceipt.CODEC).copyOnDeath());CorrectedSalveUseReceipt.Mark prior=null;
  var tmp=Files.createTempDirectory("stage33-cook-detached-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();Path file=null;
  try{
   for(var row:rows){
    var e=row.getAsJsonObject();var f=e.getAsJsonObject("fields");var b=e.getAsJsonObject("before");var a=e.getAsJsonObject("after");
    var i=new CorrectedSalveUseReceipt.Identity(str(f,"owner"),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),lng(f,"requestTick"),lng(f,"tick"),lng(f,"revision"),lng(f,"sharedRevision"),str(f,"fencePlanSha"),str(f,"intent"),str(f,"priorNonce"));var c=new CorrectedSalveUseReceipt.Context(num(f,"realm"),num(f,"quality"),str(f,"site"),num(f,"observedActive"),num(f,"activeTicks"),num(f,"leaveCount"),num(f,"selected"),num(f,"duration"));var m=new CorrectedSalveUseReceipt.Mark(new CorrectedSalveUseReceipt.Scope(str(f,"stage"),str(f,"geometry"),str(f,"packset"),str(f,"correctedSource")),i,c,progress(f.getAsJsonObject("beforeProgress")),progress(f.getAsJsonObject("afterProgress")),str(f,"beforeSha"),str(f,"afterSha"),str(f,"effectsBefore"),str(f,"effectsAfter"),str(f,"gateSha"));
    need(CorrectedSalveUseReceipt.previous(prior,m)&&!CorrectedSalveUseReceipt.previous(m,m));var original=new class_1799[41];for(int k=0;k<41;k++)original[k]=CorrectedCookPaidReceipt.item("{count:1,id:\"minecraft:stone\"}",reg);original[40]=CorrectedCookPaidReceipt.item(CorrectedSalveUseReceipt.recipe(c).food(),reg);var beforeEffect=effectCells(b);var afterEffect=CorrectedSalveUseReceipt.effectProjection(m,beforeEffect,reg);need(afterEffect!=null&&afterEffect.equals(effectCells(a))&&beforeEffect.equals(CorrectedSalveUseReceipt.effects(parseEffects(beforeEffect,reg),reg)));
    var before=cells(b);
    if(args.length==2&&"actual-worker-fixture".equals(args[1])){var recipe=CorrectedSalveUseReceipt.recipe(c);for(int k=0;k<41;k++){var cell=before.get(k);if(cell==null){original[k]=class_1799.field_8037;continue;}String text=cell.key()!=null?CorrectedAlchemyPaidReceipt.materialText(recipe,cell.grade()):k==40?recipe.food():cell.digest().equals(WorkshopNativeProjection.digest(recipe.raw()))?recipe.raw():CorrectedStarterToolReceipt.tool(1,i.owner(),new UUID(0,5).toString());original[k]=CorrectedAlchemyPaidReceipt.item(text,reg);original[k].method_7939(cell.count());}}
    need(before.equals(WorkshopNativeProjection.read(original,reg)));var next=CorrectedSalveUseReceipt.prepare(m,before,original,reg);need(next!=null&&cells(a).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(original,reg)));
    var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",m.context().selected());var inv=new class_2499();var ops=reg.method_57093(class_2509.field_11560);for(int k=0;k<41;k++)if(!next[k].method_7960()){var st=(class_2487)class_1799.field_24671.encodeStart(ops,next[k]).getOrThrow();int slot=k<36?k:k<40?k+64:150;st.method_10567("Slot",(byte)slot);inv.add(st);}nbt.method_10566("Inventory",inv);var eff=new class_2499();for(var status:parseEffects(afterEffect,reg))eff.add(class_1293.field_48821.encodeStart(ops,status).getOrThrow());nbt.method_10566("active_effects",eff);var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);AttachmentSerializingImpl.serializeAttachmentData(nbt,reg,map);need(CorrectedSalveUseReceipt.exactSameRoot(nbt,m,before,beforeEffect,type,reg));
    file=dir.resolve(i.owner()+".dat");var ticket=new CorrectedSalveUseWriter.Ticket(m,before,beforeEffect,prior,dir,reg,Thread.currentThread());CorrectedSalveUseWriter.Host host=new CorrectedSalveUseWriter.Host(){public boolean verifiedCorrectedReview(class_3218 w,String a,String b,String c,String d,String e,String f){return false;}public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String r){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(CorrectedSalveUseWriter.Ticket t){return t==ticket;}public void quarantine(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t){}};
    try(var out=Files.newOutputStream(file)){class_2507.method_10634(nbt,out);}need(CorrectedSalveUseWriter.readback(ticket,type,host)==null);var task=new FutureTask<>(()->CorrectedSalveUseWriter.readback(ticket,type,host));new Thread(task).start();var proof=task.get();need(proof!=null);
    byte[] raw=proof.canonical();var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec((args.length==2&&"actual-worker-fixture".equals(args[1])?"S":"n").repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((CorrectedSalveUseReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeGameSave",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_SALVE_USE_GOLDEN "+out);
    var changed=nbt.method_10553();changed.method_10566("active_effects",new class_2499());try(var stream=Files.newOutputStream(file)){class_2507.method_10634(changed,stream);}var bad=new FutureTask<>(()->CorrectedSalveUseWriter.readback(ticket,type,host));new Thread(bad).start();need(bad.get()==null);prior=m;
   }
   need(CorrectedSalveUseWriter.explicitReview(false,null,null).commit(null,null,null)==null);try{CorrectedSalveUseWriter.explicitReview(true,null,type);throw new AssertionError("unapproved writer");}catch(IllegalStateException denied){}
  }finally{if(file!=null)Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
 }
}
