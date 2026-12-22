package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.ZipFile;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
final class CorrectedSignatureCraftReceiptTest{
 static int n;static void need(boolean ok){n++;if(!ok)throw new AssertionError("corrected signature "+n);}static UUID u(int n){return new UUID(0,n);}
 static class_2487 saved(Stage33GearSlotProjection.Snapshot s,CorrectedSignatureCraftReceipt.Mark mark,class_7225.class_7874 reg){var root=Stage33GearSlotProjectionTest.saved(s,reg);var att=root.method_10562("fabric:attachments");var v=att.method_10580(Stage33GearSlotProjection.ATTACHMENT);att.method_10551(Stage33GearSlotProjection.ATTACHMENT);att.method_10566(CorrectedGearSavedProjection.VIRTUAL,v);att.method_10566(CorrectedSignatureCraftReceipt.ID,CorrectedSignatureCraftReceipt.CODEC.encodeStart(reg.method_57093(class_2509.field_11560),mark).getOrThrow());return root;}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var stock=class_7887.method_46817();byte[] sig=Files.readAllBytes(Path.of(args[0])),basic=Files.readAllBytes(Path.of(args[1])),resource=Files.readAllBytes(Path.of(args[2])),data=Files.readAllBytes(Path.of(args[3])),pilot=Files.readAllBytes(Path.of(args[4]));
  var oldIndex=new Stage33SignatureNativeFactory.Index(sig);var fullIndex=JsonParser.parseString(new String(basic,StandardCharsets.UTF_8)).getAsJsonObject();try(var z=new ZipFile(args[3])){for(var e:Collections.list(z.entries()))if(e.getName().startsWith("data/origins_signature_wear/trim_pattern/")){var p=JsonParser.parseString(new String(z.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();fullIndex.getAsJsonObject("patterns").add(p.get("asset_id").getAsString(),p);}}
  var reg=Stage33BasicVisualStackFactoryTest.registry(stock,fullIndex,Path.of(args[5]));var factory=new Stage33CompleteSignatureVisualFactory(sig,basic,resource,data,pilot);var owner=u(1);var session=u(2);var kp=KeyPairGenerator.getInstance("Ed25519");var keys=new KeyPair[]{kp.generateKeyPair(),kp.generateKeyPair(),kp.generateKeyPair()};var pub=new Stage33CompleteVisualAuthority.Keys(keys[0].getPublic(),keys[1].getPublic(),keys[2].getPublic());
  Stage33CompleteVisualAuthority.Proof proof=(o,s,serial,id,g,ep)->Stage33CompleteVisualAuthorityTest.signed(keys,Stage33CompleteSignatureVisualFactoryTest.witness(o,s,serial,id,ep,reg,Stage33CompleteSignatureVisualFactory.PROFILE,true),g);
  var seat=factory.open(owner,session,9,reg,proof,pub);need(seat!=null);int count=0;var key=new SecretKeySpec("p".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
  for(String recipe:new TreeSet<>(CorrectedSignaturePilotPolicy.recipes())){
   var r=CorrectedSignaturePilotPolicy.rule(recipe);var serial=u(100+count);var cells=Stage33BasicVisualStackFactoryTest.empty();int at=0;
   for(var charge:r.debits()){var stack=NativePilotSignatureDebits.definition(charge.definition(),reg);stack.method_7939(charge.units());cells[at++]=stack;}
   var reserve=NativePilotSignatureDebits.definition(r.reserveDefinitions().getFirst(),reg);reserve.method_7939(r.reserveCount());int reserveSlot=at;cells[at]=reserve;cells[40]=NativePilotSignatureDebits.definition(r.debits().getFirst().definition(),reg);
   var before=new Stage33GearSlotProjection.Snapshot(owner,0,cells,Map.of());var req=new CorrectedSignatureCraftProjection.Request(owner,serial,recipe,35);var p=CorrectedSignatureCraftProjection.project(req,before,seat,session,reg);need(p!=null&&CorrectedSignatureTitle.valid(p.title())&&!CorrectedGearTitle.correctedOrdinary(p.title())&&CorrectedGearTitle.correctedAny(p.title())&&CorrectedSignatureTitle.exact(seat,p.title()));
   need(class_1799.method_7973(before.stack(40),p.expected().stack(40)));need(!CorrectedSignatureTitle.valid(Stage33SignatureNativeFactory.detached(oldIndex,r.item(),owner,serial,r.grade(),1))&&!CorrectedSignatureTitle.valid(factory.detached(seat,r.item(),owner,serial,r.grade(),1)));
   long t=(1L<<33)+100+count*3;var s=new CorrectedGearScope(owner,session,u(3),u(4),u(200+count),CorrectedGearScope.STAGE,CorrectedGearScope.GEOMETRY,CorrectedGearScope.PACKSET,"a".repeat(64),count+1,t,t+40);
   var d=new CorrectedSignatureCraftReceipt.Detail(recipe,35,serial,u(300+count),"c".repeat(64),7,r.level(),r.rank(),r.paidPractice(),CorrectedGearSavedProjection.digest(before,reg),CorrectedGearSavedProjection.digest(p.expected(),reg),p.debits().stream().sorted(Comparator.comparingInt(CorrectedSignatureCraftProjection.Debit::slot)).toList());
   var m=new CorrectedSignatureCraftReceipt.Mark(s,"b".repeat(64),CorrectedGearSlotProjection.fingerprint(p.title(),reg),d);need(CorrectedSignatureCraftReceipt.valid(m)&&CorrectedSignatureCraftReceipt.project(m,before,seat,reg)!=null);
   var root=saved(p.expected(),m,reg);need(m.equals(CorrectedSignatureCraftReceipt.read(root,reg))&&CorrectedSignatureCraftReceipt.readback(m,root,p,reg));
   var wrong=Stage33BasicVisualStackFactoryTest.empty();for(int i=0;i<41;i++)wrong[i]=before.stack(i);wrong[reserveSlot]=class_1799.field_8037;need(CorrectedSignatureCraftProjection.project(req,new Stage33GearSlotProjection.Snapshot(owner,0,wrong,Map.of()),seat,session,reg)==null);
   wrong[reserveSlot]=before.stack(reserveSlot);wrong[35]=p.title();need(CorrectedSignatureCraftProjection.project(req,new Stage33GearSlotProjection.Snapshot(owner,0,wrong,Map.of()),seat,session,reg)==null);
   wrong[35]=class_1799.field_8037;wrong[30]=p.title();need(CorrectedSignatureCraftProjection.project(req,new Stage33GearSlotProjection.Snapshot(owner,0,wrong,Map.of()),seat,session,reg)==null);
   var fields=new TreeMap<String,Object>();fields.put("schema",CorrectedSignaturePaymentProof.DOMAIN);fields.put("intent",CorrectedSignatureCraftReceipt.planSha(m));fields.put("owner",owner.toString());fields.put("session",session.toString());fields.put("nonce",s.nonce().toString());fields.put("revision",s.revision());fields.put("observed",t);fields.put("expires",t+40);fields.put("profileSha",d.profileSha());fields.put("profileRevision",d.profileRevision());fields.put("specimen",d.specimen().toString());fields.put("professionXp",r.rank()==3?272:0);fields.put("professionLevel",r.rank()==3?7:1);fields.put("rank",r.rank());fields.put("paidPractice",r.paidPractice());fields.put("creditEvidenceSha","d".repeat(64));fields.put("practiceEvidenceSha","e".repeat(64));byte[] payload=new Gson().toJson(fields).getBytes(StandardCharsets.US_ASCII);var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((CorrectedSignaturePaymentProof.DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));var signed=new CorrectedSignaturePaymentProof.Signed(payload,mac.doFinal(payload));need(CorrectedSignaturePaymentProof.verify(signed,m,key,t)!=null&&CorrectedSignaturePaymentProof.verify(signed,m,key,t+41)==null);
   if(args.length>6&&count==0){Path out=Path.of(args[6]);Files.createDirectories(out);Files.write(out.resolve("signature-plan.json"),CorrectedSignatureCraftReceipt.canonical(m,null,-1));Files.write(out.resolve("signature-receipt.json"),CorrectedSignatureCraftReceipt.canonical(m,"f".repeat(64),t+4));Files.write(out.resolve("signature-payment.json"),payload);}
   count++;
  }
  need(count==4&&CorrectedSignaturePilotPolicy.rule(NativePilotSignatureDebits.F033_COMMON)==null&&CorrectedSignaturePilotPolicy.rule(NativePilotSignatureDebits.F033_RARE)==null&&CorrectedSignatureNativeWriter.candidate(false,null,null,null,null,null,null,null,null)==null);
  for(String id:oldIndex.identities())if(oldIndex.eligible(id)&&!id.equals(CorrectedSignaturePilotPolicy.TRACK)&&!id.equals(CorrectedSignaturePilotPolicy.HORN)){var legacy=factory.detached(seat,id,owner,u(800),2,1);need(legacy!=null&&CorrectedSignatureTitle.markNew(legacy)==null);}
  System.out.println("PASS "+n+" corrected signature native four pilot exact debit/output, paid source HMAC, title marker/readback, reserves/legacy/other77 eligible previews refused; detached only");
 }
}
