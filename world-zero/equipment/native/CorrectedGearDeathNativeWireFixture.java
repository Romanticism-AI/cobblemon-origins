package origins.equipment;

import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Actual released native stack+compressed save fixtures for dead pre-drop
 * prior, signed death hold and alive replacement. No authenticated actor. */
final class CorrectedGearDeathNativeWireFixture{
 static void need(boolean q){if(!q)throw new AssertionError("native death fixture");}
 static UUID u(int n){return CorrectedOrdinaryGearWireFixture.u(n);}
 static byte[] r(Path d,String n)throws Exception{return Files.readAllBytes(d.resolve(n));}
 static String sha(byte[] r)throws Exception{return CorrectedOrdinaryGearWireFixture.sha(r);}
 static void health(class_2487 root,float hp,double x){root.method_10548("Health",hp);var pos=new class_2499();for(double v:new double[]{x,70,12})pos.add(class_2489.method_23241(v));root.method_10566("Pos",pos);}
 static class_1799[] cells(Stage33GearSlotProjection.Snapshot s){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=s.stack(i);return a;}
 static CorrectedGearReconnectProjection.Actual actual(byte[] raw,class_7225.class_7874 reg)throws Exception{var root=CorrectedOrdinaryGearWireFixture.decode(raw);var snap=CorrectedGearSavedProjection.read(root,u(1),reg);need(snap!=null);return new CorrectedGearReconnectProjection.Actual(u(1),sha(raw),CorrectedGearSavedProjection.digest(snap,reg),CorrectedGearReconnectProjection.latestPlan(root,u(1),reg),snap,CorrectedGearReconnectProjection.observed(snap,reg));}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var idx=new Stage33BasicNativeGear.Index(r(Path.of(args[0]).getParent(),Path.of(args[0]).getFileName().toString()));var recipes=new Stage33BasicCraftProjection.Index(Files.readAllBytes(Path.of(args[1])),reg);Path d=Path.of(args[2]);String mode=args[3];long t=CorrectedOrdinaryGearWireFixture.T;
  var virtual=AttachmentRegistry.<Map<String,class_1799>>create(class_2960.method_60654(CorrectedGearSavedProjection.VIRTUAL),b->b.persistent(Stage33GearSlotProjection.VIRTUAL_CODEC).copyOnDeath());
  var receipt=AttachmentRegistry.<CorrectedGearReceipt.Mark>create(class_2960.method_60654(CorrectedGearReceipt.ID),b->b.persistent(CorrectedGearReceipt.CODEC).copyOnDeath());
  if(mode.equals("craft2")){
   var prior=actual(r(d,"equip.dat"),reg);String item="origins_equipment:articuno/frostpine_fur_hood";var recipe=recipes.recipe(item);var req=new Stage33BasicCraftProjection.Request(u(1),u(1127),item,recipe.realm(),recipe.profession(),1,1);var material=CorrectedGearReceiptTest.craftBefore(recipes,req);var before=new Stage33GearSlotProjection.Snapshot(u(1),0,cells(material),prior.snapshot().virtual());var scope=CorrectedGearReceiptTest.scope(u(1),u(2),12,3,t+12);var plan=CorrectedGearPlanProjection.craft(scope,before,recipes,idx,req,reg,CorrectedOrdinaryGearWireFixture.key('q'),null,"none");need(plan!=null);
   CorrectedOrdinaryGearWireFixture.save(d,"craft2",plan.mark(),plan.projected(),reg,virtual,receipt);var debit=CorrectedGearFrameDebit.project(plan.mark(),recipes,before,plan.projected().expected(),reg);need(debit!=null);var frame=CorrectedGearFrameDebit.sign(debit,plan.mark(),sha(r(d,"craft2.dat")),t+15,r(d,"craft2.receipt"),CorrectedOrdinaryGearWireFixture.key('R'));Files.write(d.resolve("craft2.frame"),frame.payload());Files.write(d.resolve("craft2.frametag"),frame.tag());Files.write(d.resolve("craft2.reqtag"),CorrectedGearReadControl.tag(CorrectedOrdinaryGearWireFixture.key('W'),"origins/corrected-ordinary-gear-native-request/1",r(d,"craft2.plan")));return;
  }
  if(mode.equals("prior")){
   var root=CorrectedOrdinaryGearWireFixture.decode(r(d,"craft2.dat"));health(root,0,8);var dead=CorrectedOrdinaryGearWireFixture.encode(root);Files.write(d.resolve("dead.dat"),dead);var actual=actual(dead,reg);need(actual.observedTitles().size()==2&&!actual.snapshot().virtual().isEmpty());var titles=actual.observedTitles().stream().map(x->Map.<String,Object>of("serial",x.serial().toString(),"epoch",x.epoch(),"fingerprint",x.fingerprint())).toList();Files.write(d.resolve("death-observation.json"),CorrectedGearReadControl.canonical(Map.of("owner",u(1).toString(),"session",u(2).toString(),"observed",t+16,"revision",3,"file",actual.fileSha(),"inventory",actual.inventoryDigest(),"lastPlan",actual.lastGearPlanSha(),"titles",titles,"nativeDead",true)));return;
  }
  var prior=actual(r(d,"dead.dat"),reg);var s=CorrectedGearReceiptTest.scope(u(1),u(2),12,3,t+12);var proof=CorrectedGearReconnectProjection.decodeSigned(r(d,"death-prior.raw"),r(d,"death-prior.tag"),CorrectedOrdinaryGearWireFixture.key('C'));need(CorrectedGearReconnectProjection.verify(prior,proof,u(1),u(2),new CorrectedNativeOwnerFence.Scope(u(3),u(4),s.stage(),s.geometry(),s.packset(),s.runtime()),3,t+16,reg,CorrectedOrdinaryGearWireFixture.key('C')));var plan=CorrectedGearDeathProjection.plan(prior.snapshot(),proof.envelope(),reg);need(plan!=null&&plan.physical().size()==1&&plan.retained().virtual().size()==1&&CorrectedGearReconnectProjection.observed(plan.retained(),reg).size()==2);
  var start=CorrectedGearDeathRetention.signStartExact(plan,prior,u(30),reg,CorrectedOrdinaryGearWireFixture.key('D'));Files.write(d.resolve("death-hold.raw"),start.payload());Files.write(d.resolve("death-hold.tag"),start.tag());if(mode.equals("hold"))return;
  var empty=new class_1799[41];Arrays.fill(empty,class_1799.field_8037);var replacement=CorrectedGearDeathProjection.replacement(plan,plan.retained(),new Stage33GearSlotProjection.Snapshot(u(1),0,empty,Map.of()),false,reg);need(replacement!=null&&CorrectedGearSavedProjection.same(replacement,plan.retained()));var marker=CorrectedGearReceipt.read(CorrectedOrdinaryGearWireFixture.decode(r(d,"craft2.dat")),reg);var root=CorrectedGearReceiptTest.saved(replacement,marker,reg,virtual,receipt);health(root,20,24);var restored=CorrectedOrdinaryGearWireFixture.encode(root);Files.write(d.resolve("replacement.dat"),restored);var after=actual(restored,reg);need(CorrectedGearSavedProjection.same(replacement,after.snapshot())&&after.observedTitles().equals(prior.observedTitles()));var signed=CorrectedGearDeathRetention.signReceiptExact(plan,prior,u(30),sha(start.payload()),t+20,after.fileSha(),after.snapshot(),false,reg,CorrectedOrdinaryGearWireFixture.key('D'));Files.write(d.resolve("death-receipt.raw"),signed.payload());Files.write(d.resolve("death-receipt.tag"),signed.tag());System.out.println("PASS actual native dead primary and replacement compressed codecs preserve one physical + one virtual title, drop mundane, exact signed hold/receipt");
 }
}
