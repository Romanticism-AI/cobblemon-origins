package origins.equipment;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.io.*;
import java.util.*;
import java.util.zip.ZipFile;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
/** Test-only read from the actual independently funded detached signature
 * primary. No production title mint, no mounted command/native actor. */
final class CorrectedFundedSignatureMoveWireFixture {
 static void need(boolean b){if(!b)throw new AssertionError("funded native title move");}
 static byte[] read(Path root,String name)throws Exception{return Files.readAllBytes(root.resolve(name));}
 static class_2487 decode(byte[] raw)throws Exception{return class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));}
 static byte[] encode(class_2487 root)throws Exception{var bytes=new ByteArrayOutputStream();class_2507.method_10634(root,bytes);return bytes.toByteArray();}
 static SecretKeySpec key(String value){return new SecretKeySpec(HexFormat.of().parseHex(value),"HmacSHA256");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var stock=class_7887.method_46817();var idx=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();
  try(var z=new ZipFile(args[1])){for(var e:Collections.list(z.entries()))if(e.getName().startsWith("data/origins_signature_wear/trim_pattern/")){var p=JsonParser.parseString(new String(z.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();idx.getAsJsonObject("patterns").add(p.get("asset_id").getAsString(),p);}}
  var reg=Stage33BasicVisualStackFactoryTest.registry(stock,idx,Path.of(args[2]));Path root=Path.of(args[3]);byte[] primary=read(root,"player.dat");var nbt=decode(primary);var genesis=CorrectedSignatureCraftReceipt.read(nbt,reg);need(genesis!=null);
  var data=JsonParser.parseString(Files.readString(root.resolve("funded.json"))).getAsJsonObject();
  var receipt=read(root,"receipt.raw");var receiptTag=read(root,"receipt.tag");var rc=JsonParser.parseString(new String(receipt,StandardCharsets.US_ASCII)).getAsJsonObject();long committed=rc.get("committedTick").getAsLong();
  byte[] expected=CorrectedSignatureCraftReceipt.canonical(genesis,CorrectedGearCombatView.sha(primary),committed);need(Arrays.equals(receipt,expected)&&Arrays.equals(receiptTag,CorrectedGearReadControl.tag(key(data.get("receiptKey").getAsString()),CorrectedSignatureCraftReceipt.SCHEMA,receipt))&&Arrays.equals(read(root,"request.raw"),CorrectedSignatureCraftReceipt.canonical(genesis,null,-1)));
  var prior=genesis.scope();var before=CorrectedGearSavedProjection.read(nbt,prior.owner(),reg);need(before!=null&&CorrectedGearSavedProjection.digest(before,reg).equals(genesis.craft().after()));var original=before.stack(genesis.craft().outputSlot());var identity=Stage33GearSlotProjection.identity(original);need(identity!=null&&identity.instance().equals(genesis.craft().serial())&&CorrectedSignatureTitle.valid(original)&&CorrectedGearSlotProjection.fingerprint(original,reg).equals(genesis.titleFingerprint()));
  Stage33GearSlotProjection.Authority titles=(owner,serial)->owner.equals(prior.owner())&&serial.equals(genesis.craft().serial())?new Stage33GearSlotProjection.Title(identity,original,CorrectedGearCombatView.sha(receipt),prior.stage()):null;
  var rule=CorrectedSignaturePilotPolicy.rule(genesis.craft().recipe());var slot=rule.family().equals("F028")?Stage33GearSlotProjection.Slot.FEET:Stage33GearSlotProjection.Slot.RELIC;
  var snapshot=before;
  for(int i=0;i<2;i++){
   boolean equip=i==0;long t=committed+6+i*10;var moveScope=new CorrectedGearScope(prior.owner(),prior.session(),prior.world(),prior.deployment(),UUID.fromString(args[4+i]),prior.stage(),prior.geometry(),prior.packset(),prior.runtime(),prior.revision()+1+i,t,t+40);var prop=CorrectedGearPlanProjection.move(moveScope,snapshot,slot,genesis.craft().outputSlot(),equip,titles,reg,genesis.loadedVisualProfile());need(prop!=null&&prop.mark().titleFingerprint().equals(genesis.titleFingerprint()));
   var wanted=prop.projected().expected();need(CorrectedGearReconnectProjection.observed(wanted,reg).size()==1&&class_1799.method_7973(equip?wanted.slot(slot):wanted.stack(genesis.craft().outputSlot()),original));
   var saved=CorrectedSignatureCraftReceiptTest.saved(wanted,genesis,reg);saved.method_10562("fabric:attachments").method_10566(CorrectedGearReceipt.ID,CorrectedGearReceipt.CODEC.encodeStart(reg.method_57093(class_2509.field_11560),prop.mark()).getOrThrow());byte[] bytes=encode(saved);var decoded=decode(bytes);need(CorrectedGearReceipt.readback(prop.mark(),decoded,prop.projected(),reg)&&genesis.equals(CorrectedSignatureCraftReceipt.read(decoded,reg)));
   String stem=equip?"funded-equip":"funded-unequip";byte[] nativeReceipt=CorrectedGearReceipt.canonical(prop.mark(),CorrectedGearCombatView.sha(bytes),t+3);Files.write(root.resolve(stem+".dat"),bytes);Files.write(root.resolve(stem+".plan"),CorrectedGearReceipt.canonical(prop.mark(),null,-1));Files.write(root.resolve(stem+".receipt"),nativeReceipt);Files.write(root.resolve(stem+".tag"),CorrectedGearReadControl.tag(key(args[6]),CorrectedGearReceipt.SCHEMA,nativeReceipt));snapshot=wanted;
  }
  need(CorrectedGearSavedProjection.same(before,snapshot));System.out.println("PASS actual funded signature primary -> released native equip/unequip and both same-file proof markers, one original serial (detached)");
 }
}
