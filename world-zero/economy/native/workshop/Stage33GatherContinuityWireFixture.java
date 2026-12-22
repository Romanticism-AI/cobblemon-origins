package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** Ten sequential detached real native item projections, exact named issuer,
 * four gathers/first service/two gathers/repair/one gather, typed continuity. */
final class Stage33GatherContinuityWireFixture{
 static void need(boolean v){if(!v)throw new AssertionError("stage33 gathering wear continuity");}
 static String str(JsonObject j,String k){return j.get(k).getAsString();}
 static String nullable(JsonObject j,String k){return j.get(k).isJsonNull()?null:str(j,k);}
 static long num(JsonObject j,String k){return j.get(k).getAsLong();}
 static int integer(JsonObject j,String k){return j.get(k).getAsInt();}
 static Stage33GatherContinuityReceipt.Head head(JsonObject j){
  var x=j.getAsJsonObject("xp");String e=nullable(j,"last_event"),xe=nullable(x,"last_event");var xp=new Stage33GatherContinuityReceipt.Xp(str(x,"owner"),str(x,"world"),num(x,"revision"),xe==null?"":xe,WorkshopVector(x,"xp"));
  var wear=new ArrayList<FinalGatherXpReceipt.Wear>();for(var v:j.getAsJsonArray("wear"))wear.add(FinalGatherXpReceipt.WEAR.parse(JsonOps.INSTANCE,v).getOrThrow());
  return new Stage33GatherContinuityReceipt.Head(str(j,"owner"),str(j,"world"),num(j,"revision"),e==null?"":e,xp,wear);
 }
 static List<Integer> WorkshopVector(JsonObject j,String k){var l=new ArrayList<Integer>();for(var v:j.getAsJsonArray(k))l.add(v.getAsInt());return l;}
 static Stage33GatherContinuityReceipt.Service service(JsonObject q){
  return new Stage33GatherContinuityReceipt.Service(str(q,"nonce"),str(q,"owner"),str(q,"world"),str(q,"session"),str(q,"realm"),num(q,"tick"),str(q,"kind"),str(q,"key"),integer(q,"selected"),integer(q,"output_slot"),str(q,"serial"),str(q,"issuer_sha"),nullable(q,"part"),integer(q,"grade"),q.get("residual").getAsBoolean(),str(q,"inventory_before"),str(q,"inventory_after"),str(q,"source"));
 }
 static class_1799[] items(JsonArray a,class_7225.class_7874 r)throws Exception{var out=new class_1799[41];for(int k=0;k<41;k++)out[k]=a.get(k).isJsonNull()?class_1799.field_8037:WorkshopNativeProjectionTest.stack(a.get(k).getAsString(),r);return out;}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var r=class_7887.method_46817();
  var root=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  var type=AttachmentRegistry.<Stage33GatherContinuityReceipt.Mark>create(class_2960.method_60654(Stage33GatherContinuityReceipt.ID),b->b.persistent(Stage33GatherContinuityReceipt.CODEC).copyOnDeath());
  var old=AttachmentRegistry.<FinalGatherXpReceipt.Mark>create(class_2960.method_60654(FinalGatherXpReceipt.ID),b->b.persistent(FinalGatherXpReceipt.CODEC).copyOnDeath());
  var starterType=AttachmentRegistry.<FinalStarterServiceReceipt.Mark>create(class_2960.method_60654(FinalStarterServiceReceipt.ID),b->b.persistent(FinalStarterServiceReceipt.CODEC).copyOnDeath());
  Stage33GatherContinuityReceipt.Mark prior=null;FinalStarterServiceReceipt.Mark priorStarter=null;
  for(var entry:root){
   var row=entry.getAsJsonObject();var p=row.getAsJsonObject("transition");var s=row.getAsJsonObject("scope");var b=head(p.getAsJsonObject("before"));var a=head(p.getAsJsonObject("after"));var i=new Stage33GatherContinuityReceipt.Identity(str(s,"owner"),str(s,"world"),str(s,"deployment"),str(s,"session"),str(s,"nonce"),str(s,"lane"),num(row,"tick"),num(s,"revision"),FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(s)),str(s,"intent"));
   var g=row.get("nativeGather").isJsonNull()?Optional.<FinalGatherXpReceipt.Mark>empty():Optional.of(FinalGatherXpReceipt.CODEC.parse(JsonOps.INSTANCE,row.get("nativeGather")).getOrThrow());
   var q=p.get("service").isJsonNull()?Optional.<Stage33GatherContinuityReceipt.Service>empty():Optional.of(service(p.getAsJsonObject("service")));
   var m=new Stage33GatherContinuityReceipt.Mark(i,b,a,g,q);need(Stage33GatherContinuityReceipt.valid(m)&&Stage33GatherContinuityReceipt.previous(prior,m)&&!Stage33GatherContinuityReceipt.previous(m,m));
   FinalStarterServiceReceipt.Mark first=null;
   if(q.isPresent()&&"FIRST_SERVICE".equals(q.get().kind())){
    var v=q.get();var service=FinalStarterServiceReceipt.REALMS.get("Zapdos");
    var fid=new FinalStarterServiceReceipt.Identity(i.owner(),i.world(),i.deployment(),i.session(),i.nonce(),FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,FinalStarterServiceReceipt.PACKSET,FinalStarterServiceReceipt.POLICY,i.tick(),4,"b".repeat(64));
    var ch=new FinalStarterServiceReceipt.Change("Zapdos",1,1,v.selected(),WorkshopNativeProjection.digest(FinalStarterServiceReceipt.partText("Zapdos",1)),v.serial(),Stage33GatherContinuityReceipt.toolDigest(v.key()),0,8,1,2,service.source());
    first=new FinalStarterServiceReceipt.Mark(fid,ch,new FinalStarterServiceReceipt.Profile(2,2,2,3,3,3,List.of(0,0,0,0)),v.inventoryBefore(),v.inventoryAfter(),b.wear(),a.wear());
    need(FinalStarterServiceReceipt.valid(first)&&Stage33GatherContinuityWriter.exactFirst(m,first));
   }
   var original=items(row.getAsJsonArray("initial"),r);var after=items(row.getAsJsonArray("after"),r);var bc=WorkshopNativeProjection.read(original,r);var ac=WorkshopNativeProjection.read(after,r);
   var projected=Stage33GatherContinuityWriter.project(m,first,original,r);need(projected!=null&&ac.equals(WorkshopNativeProjection.read(projected,r))&&bc.equals(WorkshopNativeProjection.read(original,r)));
   var encoded=Stage33GatherContinuityReceipt.CODEC.encodeStart(r.method_57093(class_2509.field_11560),m).getOrThrow();need(m.equals(Stage33GatherContinuityReceipt.CODEC.parse(r.method_57093(class_2509.field_11560),encoded).getOrThrow()));
   var nbt=new class_2487();nbt.method_10569("DataVersion",3955);nbt.method_25927("UUID",UUID.fromString(i.owner()));nbt.method_10569("SelectedItemSlot",Stage33GatherContinuityWriter.selected(m));var inv=new class_2499();
   for(int k=0;k<41;k++)if(!after[k].method_7960()){var n=(class_2487)class_1799.field_24671.encodeStart(r.method_57093(class_2509.field_11560),after[k]).getOrThrow();n.method_10567("Slot",(byte)(k<36?k:k<40?k+64:150));inv.add(n);}nbt.method_10566("Inventory",inv);
   var map=new IdentityHashMap<AttachmentType<?>,Object>();map.put(type,m);if(first!=null)map.put(starterType,first);else if(priorStarter!=null)map.put(starterType,priorStarter);AttachmentSerializingImpl.serializeAttachmentData(nbt,r,map);
   var ticket=new Stage33GatherContinuityWriter.Ticket(m,prior,first,priorStarter,bc,ac,null,r,Thread.currentThread());need(Stage33GatherContinuityWriter.sameRoot(nbt,ticket,type,old,starterType));
   var raw=Stage33GatherContinuityReceipt.wire(m,FinalPhysicalStageScope.digest(i.nonce().getBytes(StandardCharsets.US_ASCII)));var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec((g.isPresent()?"g":"s").repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((Stage33GatherContinuityReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));
   var o=new JsonObject();o.addProperty("fixtureOnly",true);o.addProperty("nativeGameSave",false);o.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));o.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("STAGE33_GATHER_CONTINUITY_GOLDEN "+o);
   if(a.revision()==root.size()){
    var tmp=Files.createTempDirectory("stage33-gather-wear-fixture-");var dir=Files.createDirectory(tmp.resolve("playerdata")).toRealPath();var file=dir.resolve(i.owner()+".dat");
    var t=new Stage33GatherContinuityWriter.Ticket(m,prior,first,priorStarter,bc,ac,dir,r,Thread.currentThread());
    Stage33GatherContinuityWriter.Host host=new Stage33GatherContinuityWriter.Host(){public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return null;}public boolean sealedSharedStarted(class_3218 w,class_3222 p,Stage33GatherContinuityWriter.Ticket q,String rt){return false;}public Path directory(class_3218 w){return dir;}public boolean stillFrozen(Stage33GatherContinuityWriter.Ticket q){return q==t;}public void quarantine(class_3218 w,class_3222 p,Stage33GatherContinuityWriter.Ticket q){}};
    try{
     try(var os=Files.newOutputStream(file)){class_2507.method_10634(nbt,os);}
     need(Stage33GatherContinuityWriter.readback(t,type,old,starterType,host)==null);
     var ok=new java.util.concurrent.FutureTask<>(()->Stage33GatherContinuityWriter.readback(t,type,old,starterType,host));new Thread(ok).start();need(ok.get()!=null);
     var hard=dir.resolve("hardlink.dat");Files.createLink(hard,file);var alias=new java.util.concurrent.FutureTask<>(()->Stage33GatherContinuityWriter.readback(t,type,old,starterType,host));new Thread(alias).start();need(alias.get()==null);Files.delete(hard);
     var foreign=nbt.method_10553();var attachments=foreign.method_10562("fabric:attachments");attachments.method_10551(FinalStarterServiceReceipt.ID);foreign.method_10566("fabric:attachments",attachments);try(var os=Files.newOutputStream(file)){class_2507.method_10634(foreign,os);}
     var bad=new java.util.concurrent.FutureTask<>(()->Stage33GatherContinuityWriter.readback(t,type,old,starterType,host));new Thread(bad).start();need(bad.get()==null);
     System.out.println("PASS actual detached forced continuity file; legacy first-service marker retained; hardlink and missing prior service refused");
    }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(tmp);}
   }
   prior=m;if(first!=null)priorStarter=first;
  }
  need(prior!=null&&prior.after().xp().xp().equals(List.of(0,35,0))&&prior.after().wear().getFirst().uses()==7);
  need(Stage33GatherContinuityWriter.explicitReview(false,null,null,null,null).commit(null,null,null)==null);try{Stage33GatherContinuityWriter.explicitReview(true,null,type,old,starterType);throw new AssertionError("unapproved runtime");}catch(IllegalStateException refused){}
 }
}
