package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.ZipFile;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_2509;
import net.minecraft.class_7225;
import origins.qa.lifecycle.CorrectedOwnerPermit;

final class CorrectedGearReceiptTest {
 static int n;static void need(boolean b){n++;if(!b)throw new AssertionError("corrected gear receipt "+n);}static UUID u(int n){return new UUID(0,n);}
 static CorrectedGearScope scope(UUID owner,UUID session,int nonce,long revision,long tick){return new CorrectedGearScope(owner,session,u(3),u(4),u(nonce),CorrectedGearScope.STAGE,CorrectedGearScope.GEOMETRY,CorrectedGearScope.PACKSET,"a".repeat(64),revision,tick,tick+40);}
 static CorrectedGearAdmissionProof.Signed sign(JsonObject o,String kind,SecretKey k)throws Exception{byte[] raw=CorrectedGearAdmissionProof.canonical(o);var mac=Mac.getInstance("HmacSHA256");mac.init(k);mac.update((CorrectedGearAdmissionProof.SCHEMA+"\0"+kind+"\0").getBytes(StandardCharsets.US_ASCII));return new CorrectedGearAdmissionProof.Signed(raw,mac.doFinal(raw));}
 static JsonObject admission(CorrectedGearReceipt.Mark m,String kind){
  var o=new Gson().toJsonTree(m.scope().fields()).getAsJsonObject();o.addProperty("schema",CorrectedGearAdmissionProof.SCHEMA);o.addProperty("kind",kind);o.addProperty("intent",CorrectedGearReceipt.planSha(m));o.addProperty("titleFingerprint",m.titleFingerprint());o.addProperty("sourceSha","c".repeat(64));return o;
 }
 static class_2487 saved(Stage33GearSlotProjection.Snapshot snapshot,CorrectedGearReceipt.Mark mark,class_7225.class_7874 reg,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt){
  var root=Stage33GearSlotProjectionTest.saved(snapshot,reg);var v=new TreeMap<String,class_1799>();snapshot.virtual().forEach((k,s)->v.put(k.name(),s));var store=new IdentityHashMap<AttachmentType<?>,Object>();store.put(virtual,v);store.put(receipt,mark);var encoded=new class_2487();AttachmentSerializingImpl.serializeAttachmentData(encoded,reg,store);root.method_10566("fabric:attachments",encoded.method_10580("fabric:attachments"));return root;
 }
 static Stage33GearSlotProjection.Snapshot craftBefore(Stage33BasicCraftProjection.Index recipes,Stage33BasicCraftProjection.Request request){
  var r=recipes.recipe(request.id());var cells=Stage33BasicVisualStackFactoryTest.empty();cells[0]=recipes.common(r.common());cells[0].method_7939(r.commonCount()+3);cells[1]=recipes.template(r.frame(),r.tier());cells[1].method_7939(r.frameCount()+2);int n=3;
  for(var e:r.reserves().entrySet()){var t=recipes.template(e.getKey().replace("_q1",""),1);t.method_7939(e.getValue());cells[n++]=t;}cells[40]=recipes.common(r.common());cells[40].method_7939(1);return new Stage33GearSlotProjection.Snapshot(request.owner(),0,cells,Map.of());
 }
 static CorrectedGearReceipt.Mark craftMark(CorrectedGearScope s,Stage33BasicCraftProjection.Request q,Stage33GearSlotProjection.Snapshot before,Stage33BasicCraftProjection.Result result,class_7225.class_7874 reg,String appearance,String loaded){
  var output=CorrectedGearTitle.markOrdinary(result.output(),appearance);need(output!=null);var cells=result.inventory().clone();cells[result.outputSlot()]=output;var after=new Stage33GearSlotProjection.Snapshot(before.owner(),before.selected(),cells,before.virtual());String fp=Stage33GearOperationReceipt.itemDigest(output,reg);
  var d=new Stage33BasicCraftReceipt.Detail(q.id(),q.realm(),q.profession(),q.rank(),q.requestedGrade(),result.grade(),result.outputSlot(),q.instance(),s.observed(),s.revision(),CorrectedGearSavedProjection.digest(before,reg),CorrectedGearSavedProjection.digest(after,reg),Stage33BasicCraftProjection.INDEX,fp);
  return new CorrectedGearReceipt.Mark(s,CorrectedGearReceipt.CRAFT,appearance,loaded,fp,Optional.of(d),Optional.empty());
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var stock=class_7887.method_46817();byte[] basicRaw=Files.readAllBytes(Path.of(args[0])),visualRaw=Files.readAllBytes(Path.of(args[1])),resource=Files.readAllBytes(Path.of(args[2])),data=Files.readAllBytes(Path.of(args[3]));var gear=new Stage33BasicNativeGear.Index(basicRaw);var oldIndex=JsonParser.parseString(new String(visualRaw,StandardCharsets.UTF_8)).getAsJsonObject();var fullIndex=oldIndex.deepCopy();
  try(var z=new ZipFile(args[3])){for(var e:Collections.list(z.entries()))if(e.getName().startsWith("data/origins_signature_wear/trim_pattern/")){var p=JsonParser.parseString(new String(z.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();fullIndex.getAsJsonObject("patterns").add(p.get("asset_id").getAsString(),p);}}
  var reg=Stage33BasicVisualStackFactoryTest.registry(stock,fullIndex,Path.of(args[4]));var recipes=new Stage33BasicCraftProjection.Index(Files.readAllBytes(Path.of(args[5])),reg);var qkey=new SecretKeySpec("q".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");var rankKey=new SecretKeySpec("r".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
  var owner=u(1);var session=u(2);var f=Stage33BasicVisualStackFactory.combined(visualRaw,gear,resource,data);var kp=KeyPairGenerator.getInstance("Ed25519");var keys=new KeyPair[]{kp.generateKeyPair(),kp.generateKeyPair(),kp.generateKeyPair()};var pub=new Stage33CompleteVisualAuthority.Keys(keys[0].getPublic(),keys[1].getPublic(),keys[2].getPublic());
  Stage33CompleteVisualAuthority.Proof proof=(o,s,ss,id,g,ep)->Stage33CompleteVisualAuthorityTest.signed(keys,Stage33CompleteVisualAuthorityTest.witness(o,s,ss,id,ep,reg,Stage33BasicVisualStackFactory.COMPLETE_PROFILE,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_DATA,true),g);var seat=f.openCombined(owner,session,9,reg,proof,pub);need(seat!=null);
  var virtual=AttachmentRegistry.<Map<String,class_1799>>create(class_2960.method_60654(CorrectedGearSavedProjection.VIRTUAL),b->b.persistent(Stage33GearSlotProjection.VIRTUAL_CODEC).copyOnDeath());
  var receipt=AttachmentRegistry.<CorrectedGearReceipt.Mark>create(class_2960.method_60654(CorrectedGearReceipt.ID),b->b.persistent(CorrectedGearReceipt.CODEC).copyOnDeath());need(CorrectedGearNativeWriter.virtualDescriptor(virtual)&&CorrectedGearNativeWriter.receiptDescriptor(receipt));
  long tick=(1L<<33)+30,revision=5;int serial=1000,nonce=2000,universal=0,hand=0;CorrectedGearReceipt.Mark first=null;String loaded="b".repeat(64);
  for(String id:recipes.ids()){
   var r=recipes.recipe(id);var q=new Stage33BasicCraftProjection.Request(owner,u(serial++),id,r.realm(),r.profession(),r.tier(),r.tier());var before=craftBefore(recipes,q);var p=Stage33BasicCraftProjection.project(recipes,gear,q,before,qkey);need(p!=null&&p.outputSlot()!=0&&p.inventory()[0].method_7947()==3&&CorrectedGearNativeWriter.changedStack(before.stack(0),p.inventory()[0]));
   var s=scope(owner,session,nonce++,revision+=3,tick+=3);var m=craftMark(s,q,before,p,reg,CorrectedGearTitle.PLAIN,CorrectedGearReceipt.NONE);need(CorrectedGearReceipt.valid(m));var projected=CorrectedGearReceipt.project(m,before,recipes,gear,null,reg,qkey,null);need(projected!=null&&CorrectedGearTitle.correctedOrdinary(projected.title())&&!class_1799.method_31577(p.output(),projected.title())&&!CorrectedGearTitle.correctedOrdinary(p.output()));
   var debit=CorrectedGearFrameDebit.project(m,recipes,before,projected.expected(),reg);need(debit!=null&&debit.frameCount()==r.frameCount()&&debit.commonCount()==r.commonCount()&&debit.q1()+debit.q2()+debit.q3()==r.frameCount());
   var built=CorrectedGearPlanProjection.craft(s,before,recipes,gear,q,reg,qkey,null,CorrectedGearReceipt.NONE);need(built!=null&&built.mark().equals(m)&&s.matches(built.common(),m.lane(),CorrectedGearReceipt.planSha(m))&&CorrectedGearSavedProjection.same(built.projected().expected(),projected.expected()));
   if(CorrectedGearTitle.universalGuardianCandidate(projected.title()))universal++;if(CorrectedGearTitle.historicalWarriorHandCandidate(projected.title()))hand++;
   need(!Stage33GearOperationReceipt.digest(before,reg).equals(CorrectedGearSavedProjection.digest(before,reg)));need(Stage33GearSlotProjection.identity(p.output()).equals(Stage33GearSlotProjection.identity(projected.title())));
   var mv=Stage33BasicCraftProjection.projectVisual(recipes,gear,q,before,qkey,seat);need(mv!=null);var vm=craftMark(s,q,before,mv,reg,CorrectedGearTitle.VISUAL,loaded);var vp=CorrectedGearReceipt.project(vm,before,recipes,gear,null,reg,qkey,seat);need(vp!=null&&CorrectedGearTitle.VISUAL.equals(CorrectedGearTitle.appearance(vp.title()))&&!class_1799.method_31577(vp.title(),projected.title())&&!class_1799.method_31577(vp.title(),mv.output()));
   var builtVisual=CorrectedGearPlanProjection.craft(s,before,recipes,gear,q,reg,qkey,seat,loaded);need(builtVisual!=null&&builtVisual.mark().equals(vm)&&CorrectedGearSavedProjection.same(builtVisual.projected().expected(),vp.expected()));need(CorrectedGearPlanProjection.craft(s,before,recipes,gear,q,reg,qkey,seat,CorrectedGearScope.PACKSET)==null&&CorrectedGearPlanProjection.craft(s,before,recipes,gear,q,reg,qkey,null,loaded)==null);
   for(int i=0;i<41;i++)if(i!=p.outputSlot())need(class_1799.method_7973(projected.expected().stack(i),vp.expected().stack(i)));
   need(CorrectedGearReceipt.project(vm,before,recipes,gear,null,reg,qkey,null)==null&&CorrectedGearReceipt.project(m,before,recipes,gear,null,reg,qkey,seat)==null);
   var root=saved(vp.expected(),vm,reg,virtual,receipt);need(vm.equals(CorrectedGearReceipt.read(root,reg))&&CorrectedGearReceipt.readback(vm,root,vp,reg));
   var stale=new class_1799[41];for(int i=0;i<41;i++)stale[i]=vp.expected().stack(i);stale[0]=before.stack(0);var staleSnapshot=new Stage33GearSlotProjection.Snapshot(owner,0,stale,vp.expected().virtual());need(!CorrectedGearSavedProjection.same(staleSnapshot,vp.expected())&&!CorrectedGearReceipt.readback(vm,saved(staleSnapshot,vm,reg,virtual,receipt),vp,reg));
   var rank=admission(m,CorrectedGearAdmissionProof.RANK);int level=r.tier()==1?1:r.tier()==2?4:7;rank.addProperty("profession",r.profession());rank.addProperty("professionXp",level==1?0:level==4?80:272);rank.addProperty("professionLevel",level);rank.addProperty("rank",r.tier());
   need(CorrectedGearAdmissionProof.verify(sign(rank,CorrectedGearAdmissionProof.RANK,rankKey),m,CorrectedGearAdmissionProof.RANK,s.observed(),rankKey,false,null)!=null);
   var preview=rank.deepCopy();preview.addProperty("kind",CorrectedGearAdmissionProof.PREVIEW_RANK);preview.addProperty("expires",s.observed()+5);var sp=sign(preview,CorrectedGearAdmissionProof.PREVIEW_RANK,rankKey);need(CorrectedGearAdmissionProof.verify(sp,m,CorrectedGearAdmissionProof.PREVIEW_RANK,s.observed(),rankKey,false,null)!=null&&CorrectedGearAdmissionProof.verify(sp,m,CorrectedGearAdmissionProof.RANK,s.observed(),rankKey,false,null)==null&&CorrectedGearAdmissionProof.verify(sp,m,CorrectedGearAdmissionProof.PREVIEW_RANK,s.observed()+1,rankKey,false,null)==null);
   if(first==null){first=m;var wrong=root.method_10553();wrong.method_10562("fabric:attachments").method_10566(Stage33GearSlotProjection.ATTACHMENT,new class_2487());need(CorrectedGearReceipt.read(wrong,reg)==null&&CorrectedGearSavedProjection.read(wrong,owner,reg)==null);wrong=root.method_10553();wrong.method_10562("fabric:attachments").method_10562(CorrectedGearReceipt.ID).method_10562("scope").method_10569("revision",1);need(CorrectedGearReceipt.read(wrong,reg)==null);
    var visual=admission(vm,CorrectedGearAdmissionProof.VISUAL);visual.addProperty("loadedProfileSha",loaded);visual.addProperty("resourceSha",Stage33BasicVisualStackFactory.COMPLETE_RESOURCE);visual.addProperty("dataSha",Stage33BasicVisualStackFactory.COMPLETE_DATA);visual.addProperty("registrySnapshotSha","d".repeat(64));visual.addProperty("loadedProfileReviewed",true);var signed=sign(visual,CorrectedGearAdmissionProof.VISUAL,rankKey);
    need(CorrectedGearAdmissionProof.verify(signed,vm,CorrectedGearAdmissionProof.VISUAL,s.observed(),rankKey,false,loaded)!=null&&CorrectedGearAdmissionProof.verify(signed,vm,CorrectedGearAdmissionProof.VISUAL,s.observed(),rankKey,false,CorrectedGearScope.PACKSET)==null&&CorrectedGearAdmissionProof.verify(signed,vm,CorrectedGearAdmissionProof.VISUAL,s.observed(),rankKey,false,null)==null);
    var permit=new CorrectedOwnerPermit.Plan(s.stage(),s.geometry(),s.packset(),s.world(),s.deployment(),s.owner(),s.session(),s.nonce(),CorrectedGearReceipt.CRAFT,s.revision(),s.observed(),s.expires(),CorrectedGearReceipt.planSha(m));need(s.matches(permit,CorrectedGearReceipt.CRAFT,CorrectedGearReceipt.planSha(m))&&!s.matches(permit,CorrectedGearReceipt.MOVE,CorrectedGearReceipt.planSha(m))&&!s.matches(permit,CorrectedGearReceipt.CRAFT,"f".repeat(64)));
   }
  }
  need(universal==72&&hand==18);
  // Real exact native Q2+Q3 debit, with retained Q1 reserve and independent offhand stock.
  {String mixed="origins_equipment:articuno/frostpine_quilted_vest";var r=recipes.recipe(mixed);var cells=Stage33BasicVisualStackFactoryTest.empty();
   cells[0]=recipes.common(r.common());cells[0].method_7939(r.commonCount()+2);
   cells[1]=recipes.template(r.frame(),2);cells[2]=recipes.template(r.frame(),3);cells[3]=recipes.template(r.frame(),1);cells[3].method_7939(2);
   cells[40]=recipes.template(r.frame(),2);
   var oldB=new Stage33GearSlotProjection.Snapshot(owner,0,cells,Map.of());var q=new Stage33BasicCraftProjection.Request(owner,u(6610),mixed,r.realm(),r.profession(),2,2);
   var p=Stage33BasicCraftProjection.project(recipes,gear,q,oldB,qkey);need(p!=null&&p.grade()==2);
   var ss=scope(owner,session,6611,700,(1L<<33)+600);var mm=craftMark(ss,q,oldB,p,reg,CorrectedGearTitle.PLAIN,CorrectedGearReceipt.NONE);var pp=CorrectedGearReceipt.project(mm,oldB,recipes,gear,null,reg,qkey,null);need(pp!=null);
   var material=CorrectedGearFrameDebit.project(mm,recipes,oldB,pp.expected(),reg);need(material!=null&&material.q1()==0&&material.q2()==1&&material.q3()==1&&material.frameCount()==2);
   need(CorrectedGearFrameDebit.project(mm,recipes,oldB,oldB,reg)==null);
   // Same total and same rank-capped grade, different genuine frame distribution.
   var wrongCells=Stage33BasicVisualStackFactoryTest.empty();for(int c=0;c<41;c++)wrongCells[c]=oldB.stack(c);
   wrongCells[1]=recipes.template(r.frame(),2);wrongCells[1].method_7939(2);wrongCells[2]=class_1799.field_8037;
   var wrongBefore=new Stage33GearSlotProjection.Snapshot(owner,0,wrongCells,Map.of());
   need(CorrectedGearFrameDebit.project(mm,recipes,wrongBefore,pp.expected(),reg)==null);

   var file="e".repeat(64);byte[] primary=CorrectedGearReceipt.canonical(mm,file,ss.observed()+7);var witness=CorrectedGearFrameDebit.sign(material,mm,file,ss.observed()+7,primary,qkey);
   var body=JsonParser.parseString(new String(witness.payload(),StandardCharsets.US_ASCII)).getAsJsonObject();need(body.get("q2").getAsInt()==1&&body.get("q3").getAsInt()==1&&body.get("gearReceiptSha").getAsString().equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(primary))));
   var mac=Mac.getInstance("HmacSHA256");mac.init(qkey);mac.update((CorrectedGearFrameDebit.SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));need(MessageDigest.isEqual(witness.tag(),mac.doFinal(witness.payload())));
   var forgedScope=scope(owner,session,6612,701,ss.observed()+10);var otherMark=craftMark(forgedScope,q,oldB,p,reg,CorrectedGearTitle.PLAIN,CorrectedGearReceipt.NONE);
   try{CorrectedGearFrameDebit.sign(material,otherMark,file,forgedScope.observed()+7,CorrectedGearReceipt.canonical(otherMark,file,forgedScope.observed()+7),qkey);throw new AssertionError("wrong-plan companion signed");}catch(IllegalArgumentException expected){n++;}

  }

  String ring="origins_equipment:articuno/frostpine_inset_band";var old=Stage33BasicNativeGear.detached(gear,ring,owner,u(serial++),2,1,qkey);var corrected=CorrectedGearTitle.markOrdinary(old,CorrectedGearTitle.PLAIN);var id=Stage33GearSlotProjection.identity(corrected);
  Stage33GearSlotProjection.Authority titles=(o,se)->new Stage33GearSlotProjection.Title(id,corrected,"a".repeat(64),CorrectedGearScope.STAGE);Stage33GearSlotProjection.Authority oldTitle=(o,se)->new Stage33GearSlotProjection.Title(id,corrected,"a".repeat(64),Stage33GearSlotProjection.STAGE);
  var inv=Stage33BasicVisualStackFactoryTest.empty();inv[10]=corrected;var before=new Stage33GearSlotProjection.Snapshot(owner,0,inv,Map.of());var next=CorrectedGearSlotProjection.move(before,Stage33GearSlotProjection.Slot.RING_1,10,true,titles);need(next!=null&&CorrectedGearSlotProjection.move(before,Stage33GearSlotProjection.Slot.RING_1,10,true,oldTitle)==null);
  var s=scope(owner,session,nonce++,revision+10,tick+10);var d=new Stage33GearOperationReceipt.Move("RING_1",10,0,true,id.instance(),1,s.revision(),s.observed(),CorrectedGearSavedProjection.digest(before,reg),CorrectedGearSavedProjection.digest(next,reg));var m=new CorrectedGearReceipt.Mark(s,CorrectedGearReceipt.MOVE,CorrectedGearReceipt.TITLE_MOVE,CorrectedGearReceipt.NONE,Stage33GearOperationReceipt.itemDigest(corrected,reg),Optional.empty(),Optional.of(d));need(CorrectedGearReceipt.valid(m)&&CorrectedGearReceipt.previous(first,m)&&!CorrectedGearReceipt.previous(m,first));
  var plannedMove=CorrectedGearPlanProjection.move(s,before,Stage33GearSlotProjection.Slot.RING_1,10,true,titles,reg,CorrectedGearReceipt.NONE);need(plannedMove!=null&&plannedMove.mark().equals(m)&&s.matches(plannedMove.common(),m.lane(),CorrectedGearReceipt.planSha(m)));need(CorrectedGearPlanProjection.move(s,before,Stage33GearSlotProjection.Slot.RING_1,10,true,titles,reg,loaded)==null&&CorrectedGearPlanProjection.move(s,before,Stage33GearSlotProjection.Slot.RING_1,10,true,oldTitle,reg,CorrectedGearReceipt.NONE)==null);
  var pr=CorrectedGearReceipt.project(m,before,recipes,gear,titles,reg,qkey,null);need(pr!=null&&!pr.legacyTitle()&&CorrectedGearReceipt.project(m,before,recipes,gear,oldTitle,reg,qkey,null)==null);var root=saved(pr.expected(),m,reg,virtual,receipt);need(CorrectedGearReceipt.readback(m,root,pr,reg));
  var title=admission(m,CorrectedGearAdmissionProof.TITLE);title.addProperty("instance",id.instance().toString());title.addProperty("epoch",1);title.addProperty("correctedTitleBound",true);title.addProperty("legacyTitleAdmission",false);var signed=sign(title,CorrectedGearAdmissionProof.TITLE,rankKey);need(CorrectedGearAdmissionProof.verify(signed,m,CorrectedGearAdmissionProof.TITLE,s.observed(),rankKey,false,null)!=null&&CorrectedGearAdmissionProof.verify(signed,m,CorrectedGearAdmissionProof.TITLE,s.observed(),rankKey,true,null)==null);
  need(CorrectedGearNativeWriter.candidate(false,null,null,null,null,null,null,null,null,null,null,null,null)==null);try{CorrectedGearNativeWriter.candidate(true,null,null,null,virtual,receipt,recipes,gear,qkey,qkey,qkey,qkey,null);throw new AssertionError("unreviewed writer enabled");}catch(IllegalStateException expected){n++;}
  if(args.length>6){Path output=Path.of(args[6]);Files.createDirectories(output);Files.write(output.resolve("corrected-gear-plan.json"),CorrectedGearReceipt.canonical(m,null,-1));Files.write(output.resolve("corrected-gear-receipt.json"),CorrectedGearReceipt.canonical(m,"e".repeat(64),s.observed()+7));}
  System.out.println("PASS "+n+" corrected Woodland gear receipt/projection checks: all126 plain+complete visual craft, 72 universal and 18 mask1 structural candidates, corrected title marker and strict stage authority, Fabric same-file codec, global interleaved revision, old metadata refusal, 64-bit clock; native writer not mounted");
 }
}
