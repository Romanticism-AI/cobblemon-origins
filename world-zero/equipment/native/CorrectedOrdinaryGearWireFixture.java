package origins.equipment;

import java.util.*;
import java.nio.file.*;
import java.io.*;
import java.security.MessageDigest;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Detached actual 1.21.1 stack/NBT codec; no client/auth or native writer invocation. */
final class CorrectedOrdinaryGearWireFixture {
 static UUID u(int i){return new UUID(0,i);}
 static long T=(1L<<33)+100;
 static SecretKey key(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");}
 static void need(boolean b){if(!b)throw new AssertionError("actual native gear wire fixture");}
 static CorrectedGearScope scope(int nonce,int rev,long tick){return CorrectedGearReceiptTest.scope(u(1),u(2),nonce,rev,tick);}
 static byte[] encode(class_2487 root)throws Exception{var out=new ByteArrayOutputStream();class_2507.method_10634(root,out);return out.toByteArray();}
 static class_2487 decode(byte[] raw)throws Exception{return class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));}
 static String sha(byte[] raw)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
 static void save(Path d,String prefix,CorrectedGearReceipt.Mark m,CorrectedGearReceipt.Projection p,class_7225.class_7874 reg,AttachmentType<Map<String,class_1799>> virtual,AttachmentType<CorrectedGearReceipt.Mark> receipt)throws Exception{
  var encoded=encode(CorrectedGearReceiptTest.saved(p.expected(),m,reg,virtual,receipt));need(CorrectedGearReceipt.readback(m,decode(encoded),p,reg));
  long committed=m.scope().observed()+3;var raw=CorrectedGearReceipt.canonical(m,sha(encoded),committed);Files.write(d.resolve(prefix+".dat"),encoded);Files.write(d.resolve(prefix+".plan"),CorrectedGearReceipt.canonical(m,null,-1));Files.write(d.resolve(prefix+".receipt"),raw);Files.write(d.resolve(prefix+".tag"),CorrectedGearReadControl.tag(key('R'),CorrectedGearReceipt.SCHEMA,raw));
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var gear=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[0])));var recipes=new Stage33BasicCraftProjection.Index(Files.readAllBytes(Path.of(args[1])),reg);Path d=Path.of(args[2]);Files.createDirectories(d);
  var virtual=AttachmentRegistry.<Map<String,class_1799>>create(class_2960.method_60654(CorrectedGearSavedProjection.VIRTUAL),b->b.persistent(Stage33GearSlotProjection.VIRTUAL_CODEC).copyOnDeath());
  var receipt=AttachmentRegistry.<CorrectedGearReceipt.Mark>create(class_2960.method_60654(CorrectedGearReceipt.ID),b->b.persistent(CorrectedGearReceipt.CODEC).copyOnDeath());
  var s=scope(10,1,T);String item="origins_equipment:articuno/frostpine_inset_band";var r=recipes.recipe(item);var req=new Stage33BasicCraftProjection.Request(u(1),u(1126),item,r.realm(),r.profession(),1,1);
  if(args[3].equals("craft")){
   var before=CorrectedGearReceiptTest.craftBefore(recipes,req);var plan=CorrectedGearPlanProjection.craft(s,before,recipes,gear,req,reg,key('q'),null,"none");need(plan!=null);save(d,"craft",plan.mark(),plan.projected(),reg,virtual,receipt);
   var material=CorrectedGearFrameDebit.project(plan.mark(),recipes,before,plan.projected().expected(),reg);need(material!=null);
   var f=CorrectedGearFrameDebit.sign(material,plan.mark(),sha(Files.readAllBytes(d.resolve("craft.dat"))),T+3,Files.readAllBytes(d.resolve("craft.receipt")),key('R'));Files.write(d.resolve("craft.frame"),f.payload());Files.write(d.resolve("craft.frametag"),f.tag());Files.write(d.resolve("craft.reqtag"),CorrectedGearReadControl.tag(key('W'),"origins/corrected-ordinary-gear-native-request/1",Files.readAllBytes(d.resolve("craft.plan"))));
   return;
  }
  if(args[3].startsWith("ack")){boolean craft=args[3].equals("ack-craft"),craft2=args[3].equals("ack-craft2");byte[] raw=CorrectedGearReadControl.canonical(Map.of("nonce",u(craft2?12:craft?10:11).toString(),"observed",craft2?T+13:craft?T+1:T+6,"phase","FROZEN","permit",HexFormat.of().formatHex(Files.readAllBytes(d.resolve("reserve.raw"))),"permitTag",HexFormat.of().formatHex(Files.readAllBytes(d.resolve("reserve.tag")))));Files.write(d.resolve("ack.raw"),raw);Files.write(d.resolve("ack.tag"),CorrectedGearReadControl.tag(key('W'),"origins/corrected-ordinary-gear-native-freeze/1",raw));return;}
  if(args[3].startsWith("mail-")){boolean request=args[3].contains("request");String phase=request?"REQUEST":"FROZEN",name=u(11)+"."+phase+".wire";Thread game=Thread.currentThread();var box=new CorrectedOrdinaryGearMailbox[1];var dummy=d.resolve("world");Files.createDirectories(dummy);var constructor=new Thread(()->{try{box[0]=new CorrectedOrdinaryGearMailbox(game,d.resolve("gear-requests").toAbsolutePath().normalize(),d.resolve("gear-responses").toAbsolutePath().normalize(),dummy.toAbsolutePath().normalize(),key('M'));}catch(Exception e){throw new IllegalStateException(e);}});constructor.start();constructor.join();need(box[0]!=null);var mailbox=box[0];need(mailbox.offer(u(11),phase,Files.readAllBytes(d.resolve(request?"equip.plan":"ack.raw")),Files.readAllBytes(d.resolve(request?"equip.reqtag":"ack.tag")),null));boolean expectReply=args[3].endsWith("-reply");long end=System.nanoTime()+java.util.concurrent.TimeUnit.SECONDS.toNanos(5);boolean done=false;while(System.nanoTime()<end){mailbox.pump();if(!expectReply&&Files.isRegularFile(d.resolve("gear-requests").resolve(name))){done=true;break;}var reply=mailbox.next();if(expectReply&&reply!=null){need(reply.nonce().equals(u(11))&&reply.phase().equals(phase)&&reply.admission()!=null&&reply.permit()!=null);done=true;break;}Thread.sleep(15);}mailbox.close();need(done);System.out.println("PASS actual offthread native gear mailbox "+phase+(expectReply?" signed response":" immutable request"));return;}
  if(args[3].startsWith("reconnect-")){var bytes=Files.readAllBytes(d.resolve("equip.dat"));var e=decode(bytes);var snap=CorrectedGearSavedProjection.read(e,u(1),reg);var observed=CorrectedGearReconnectProjection.observed(snap,reg);String digest=CorrectedGearSavedProjection.digest(snap,reg),last=CorrectedGearReconnectProjection.latestPlan(e,u(1),reg);var actual=new CorrectedGearReconnectProjection.Actual(u(1),sha(bytes),digest,last,snap,observed);
   if(args[3].equals("reconnect-observe")){var titles=observed.stream().map(x->Map.<String,Object>of("serial",x.serial().toString(),"epoch",x.epoch(),"fingerprint",x.fingerprint())).toList();Files.write(d.resolve("reconnect.obs"),CorrectedGearReadControl.canonical(Map.of("owner",u(1).toString(),"session",u(2).toString(),"observed",T+10,"revision",2,"file",sha(bytes),"inventory",digest,"lastPlan",last,"titles",titles)));return;}
   var proof=CorrectedGearReconnectProjection.decodeSigned(Files.readAllBytes(d.resolve("reconnect.raw")),Files.readAllBytes(d.resolve("reconnect.tag")),key('C'));need(CorrectedGearReconnectProjection.verify(actual,proof,u(1),u(2),new CorrectedNativeOwnerFence.Scope(u(3),u(4),s.stage(),s.geometry(),s.packset(),s.runtime()),2,T+10,reg,key('C')));need(!CorrectedGearReconnectProjection.verify(actual,proof,u(1),u(5),new CorrectedNativeOwnerFence.Scope(u(3),u(4),s.stage(),s.geometry(),s.packset(),s.runtime()),2,T+10,reg,key('C')));System.out.println("PASS actual native compressed reconnect file + exact SQLite signed title binding");return;
  }
  var control=new CorrectedGearReadControl(new CorrectedNativeOwnerFence.Scope(u(3),u(4),s.stage(),s.geometry(),s.packset(),s.runtime()),u(9),Thread.currentThread(),key('F'),key('P'),key('K'));
  long now=args[3].equals("equip")?T+5:T+9;byte[] packed=Files.readAllBytes(d.resolve(args[3]+".wire")),raw=Arrays.copyOfRange(packed,32,packed.length),tag=Arrays.copyOfRange(packed,0,32);
  need(!control.install(raw,tag,now));boolean[] results=new boolean[3];Thread worker=new Thread(()->{results[0]=control.install(raw,tag,now);results[1]=control.install(raw,tag,now);byte[] corrupt=tag.clone();corrupt[0]^=1;results[2]=control.install(raw,corrupt,now);});worker.start();worker.join();need(results[0]&&!results[1]&&!results[2]);
  var frame=control.current(u(1),u(2),now);need(frame!=null&&control.current(u(1),u(5),now)==null&&control.current(u(1),u(2),now+9)==null);
  var row=frame.rows().get(u(1126));need(row!=null&&row.physicalProofs().size()==9);
  var old=decode(Files.readAllBytes(d.resolve("craft.dat")));var before=CorrectedGearSavedProjection.read(old,u(1),reg);need(before!=null);var crafted=CorrectedGearReceipt.read(old,reg);if(Files.exists(d.resolve("rank.raw"))){var earned=new CorrectedGearAdmissionProof.Signed(Files.readAllBytes(d.resolve("rank.raw")),Files.readAllBytes(d.resolve("rank.tag")));need(CorrectedGearAdmissionProof.verify(earned,crafted,CorrectedGearAdmissionProof.RANK,T,key('A'),false,null)!=null);System.out.println("PASS exact Workshop source rank HMAC accepted by native gear admission");}int bag=crafted.craft().orElseThrow().outputSlot();var title=before.stack(bag);need(row.fingerprint().equals(Stage33GearOperationReceipt.itemDigest(title,reg)));
  if(args[3].equals("equip")){
   need(row.binding().equals("NONE")&&row.roleProofs().isEmpty()&&frame.ownerRevision()==1);
   var id=Stage33GearSlotProjection.identity(title);Stage33GearSlotProjection.Authority titles=(o,se)->new Stage33GearSlotProjection.Title(id,title,row.titleReceipt(),s.stage());
   var next=CorrectedGearPlanProjection.move(scope(11,2,now),before,Stage33GearSlotProjection.Slot.RING_1,bag,true,titles,reg,"none");need(next!=null&&control.retained(next.common(),now+1)!=null);save(d,"equip",next.mark(),next.projected(),reg,virtual,receipt);Files.write(d.resolve("equip.reqtag"),CorrectedGearReadControl.tag(key('W'),"origins/corrected-ordinary-gear-native-request/1",Files.readAllBytes(d.resolve("equip.plan"))));
  }else{
   need(row.binding().equals("RING_1")&&row.roleProofs().size()==9&&frame.ownerRevision()==2);
   var eq=decode(Files.readAllBytes(d.resolve("equip.dat")));var moved=CorrectedGearSavedProjection.read(eq,u(1),reg);need(moved!=null&&row.fingerprint().equals(Stage33GearOperationReceipt.itemDigest(moved.virtual().get(Stage33GearSlotProjection.Slot.RING_1),reg)));
   var proof=new CorrectedGearAdmissionProof.Signed(Files.readAllBytes(d.resolve("title.raw")),Files.readAllBytes(d.resolve("title.tag")));var mm=CorrectedGearReceipt.read(eq,reg);need(CorrectedGearAdmissionProof.verify(proof,mm,CorrectedGearAdmissionProof.TITLE,T+5,key('T'),false,null)!=null);
   System.out.println("PASS actual native craft and move compressed NBT + SQLite signed complete custody, 9 role proofs, wrong session/expiry/replay/tag refused");
  }
 }
}
