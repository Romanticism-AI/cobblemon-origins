package origins.equipment;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedGearReconnectProjectionTest{
 static int n;static UUID u(int x){return new UUID(0,x);}static void need(boolean ok){n++;if(!ok)throw new AssertionError("reconnect custody "+n);}
 static CorrectedGearReconnectProjection.Signed sign(CorrectedGearReconnectProjection.Envelope e,SecretKeySpec k)throws Exception{var mac=Mac.getInstance("HmacSHA256");mac.init(k);mac.update((CorrectedGearReconnectProjection.DOMAIN+"\0").getBytes(java.nio.charset.StandardCharsets.US_ASCII));return new CorrectedGearReconnectProjection.Signed(e,mac.doFinal(CorrectedGearReconnectProjection.canonical(e)));}
 static class_2487 saved(Stage33GearSlotProjection.Snapshot s,CorrectedGearReceipt.Mark mark,class_7225.class_7874 reg){var root=Stage33GearSlotProjectionTest.saved(s,reg);var att=root.method_10562("fabric:attachments");var v=att.method_10580(Stage33GearSlotProjection.ATTACHMENT);att.method_10551(Stage33GearSlotProjection.ATTACHMENT);att.method_10566(CorrectedGearSavedProjection.VIRTUAL,v);if(mark!=null)att.method_10566(CorrectedGearReceipt.ID,CorrectedGearReceipt.CODEC.encodeStart(reg.method_57093(class_2509.field_11560),mark).getOrThrow());return root;}
 static void write(Path file,class_2487 root)throws Exception{try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var index=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[0])));var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");var rk=new SecretKeySpec("z".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
  UUID owner=u(1),session=u(2),world=u(3),deployment=u(4),weaponId=u(10),ringId=u(11);long tick=(1L<<33)+100;
  var weapon=CorrectedGearTitle.reconstructPlain(index,"origins_equipment:articuno/frostpine_runewood_staff",owner,weaponId,1,1,key);var ring=CorrectedGearTitle.reconstructPlain(index,"origins_equipment:articuno/frostpine_inset_band",owner,ringId,1,1,key);need(weapon!=null&&ring!=null);
  var cells=new class_1799[41];Arrays.fill(cells,class_1799.field_8037);cells[3]=weapon;var virtual=Map.of(Stage33GearSlotProjection.Slot.RING_1,ring);
  var snapshot=new Stage33GearSlotProjection.Snapshot(owner,7,cells,virtual);String wf=CorrectedGearSlotProjection.fingerprint(weapon,reg),rf=CorrectedGearSlotProjection.fingerprint(ring,reg);
  var scope=new CorrectedGearScope(owner,session,world,deployment,u(5),CorrectedGearScope.STAGE,CorrectedGearScope.GEOMETRY,CorrectedGearScope.PACKSET,"a".repeat(64),2,tick-1,tick+39);
  var detail=new Stage33GearOperationReceipt.Move("RING_1",12,3,true,ringId,1,2,tick-1,"b".repeat(64),"c".repeat(64));var mark=new CorrectedGearReceipt.Mark(scope,CorrectedGearReceipt.MOVE,CorrectedGearReceipt.TITLE_MOVE,CorrectedGearReceipt.NONE,rf,Optional.empty(),Optional.of(detail));need(CorrectedGearReceipt.valid(mark));
  Path d=Files.createTempDirectory("origins-reconnect-test-");Path dir=Files.createDirectory(d.resolve("playerdata")).toRealPath();Path file=dir.resolve(owner+".dat");
  try{write(file,saved(snapshot,mark,reg));var actual=CorrectedGearReconnectProjection.readPrimary(dir,owner,reg);need(actual!=null&&actual.observedTitles().size()==2&&actual.lastGearPlanSha().equals(CorrectedGearReceipt.planSha(mark)));
   var titles=List.of(new CorrectedGearReconnectProjection.Title(weaponId,1,wf,"d".repeat(64)),new CorrectedGearReconnectProjection.Title(ringId,1,rf,"e".repeat(64)));
   var binds=List.of(new CorrectedGearReconnectProjection.Binding("RING_1",-1,ringId,1,rf,"e".repeat(64),"f".repeat(64)),new CorrectedGearReconnectProjection.Binding("WEAPON",3,weaponId,1,wf,"d".repeat(64),"1".repeat(64)));
   var e=new CorrectedGearReconnectProjection.Envelope(owner,session,world,deployment,scope.stage(),scope.geometry(),scope.packset(),scope.runtime(),2,tick,actual.fileSha(),actual.inventoryDigest(),actual.lastGearPlanSha(),binds,titles);var signed=sign(e,rk);var fs=new CorrectedNativeOwnerFence.Scope(world,deployment,scope.stage(),scope.geometry(),scope.packset(),scope.runtime());
   need(CorrectedGearReconnectProjection.verify(actual,signed,owner,session,fs,2,tick,reg,rk));need(!CorrectedGearReconnectProjection.verify(actual,signed,owner,session,fs,2,tick+1,reg,rk));need(!CorrectedGearReconnectProjection.verify(actual,signed,owner,session,fs,3,tick,reg,rk));
   var wrong=cells.clone();wrong[4]=weapon;wrong[3]=class_1799.field_8037;var moved=new Stage33GearSlotProjection.Snapshot(owner,7,wrong,virtual);var movedEnvelope=new CorrectedGearReconnectProjection.Envelope(owner,session,world,deployment,scope.stage(),scope.geometry(),scope.packset(),scope.runtime(),2,tick,e.nativeFileSha(),CorrectedGearSavedProjection.digest(moved,reg),e.lastGearPlanSha(),binds,titles);need(!CorrectedGearReconnectProjection.reconcile(moved,movedEnvelope,reg));
   var scrolled=new Stage33GearSlotProjection.Snapshot(owner,5,cells,virtual);var scrolledEnvelope=new CorrectedGearReconnectProjection.Envelope(owner,session,world,deployment,scope.stage(),scope.geometry(),scope.packset(),scope.runtime(),2,tick,e.nativeFileSha(),CorrectedGearSavedProjection.digest(scrolled,reg),e.lastGearPlanSha(),binds,titles);need(CorrectedGearReconnectProjection.reconcile(scrolled,scrolledEnvelope,reg));
   var duplicate=cells.clone();duplicate[4]=weapon;need(CorrectedGearReconnectProjection.observed(new Stage33GearSlotProjection.Snapshot(owner,7,duplicate,virtual),reg)==null);
   write(file,saved(snapshot,null,reg));need(CorrectedGearReconnectProjection.readPrimary(dir,owner,reg)==null);
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(d);}
  System.out.println("PASS "+n+" native primary reconnect custody, original weapon index despite scroll, missing marker/duplicate/moved title refusal; no recovery mint");
 }
}
