package origins.equipment;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.function.IntFunction;
import java.util.zip.ZipFile;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7225;
import net.minecraft.class_7887;

final class Stage33CompletePilotVisualDeliveryTest {
 static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("complete paid signature delivery "+n);}static UUID u(int n){return new UUID(0,n);}
 static class_2499 serialize(class_1799[] slots,class_7225.class_7874 registry){var out=new class_2499();var ops=registry.method_57093(class_2509.field_11560);for(int i=0;i<41;i++)if(!slots[i].method_7960()){var x=(class_2487)class_1799.field_24671.encodeStart(ops,slots[i]).getOrThrow();x.method_10567("Slot",(byte)(i<36?i:i==40?150:i+64));out.add(x);}return out;}
 static final class Mock implements Stage33CompletePilotVisualDelivery.Host{
  NativeSignatureDebitEvidence.PaidScope scope;NativeSignatureDebitEvidence.PrimaryDebit paid;class_2499 before,after;NativePilotSignatureDebits.Practice practice;
  Stage33CompletePilotVisualDelivery.Dispatch dispatch;NativeGearGenesisEvidence.Intent intent;NativeGearGenesisEvidence.Commit commit;class_1799 reference;class_1799[] actual;
  public NativeSignatureDebitEvidence.PaidScope sealedOrder(UUID w,UUID s){return scope;}
  public NativeSignatureDebitEvidence.PrimaryDebit durablePrimary(UUID w,UUID s){return paid;}
  public class_2499 copySealedBefore(NativeSignatureDebitEvidence.PaidScope s){return before;}
  public class_2499 copyPrimaryAfter(NativeSignatureDebitEvidence.PrimaryDebit p){return after;}
  public NativePilotSignatureDebits.Practice paidPractice(NativeSignatureDebitEvidence.PaidScope s){return practice;}
  public Stage33CompletePilotVisualDelivery.Dispatch durableDispatchedPlan(UUID w,UUID s){return dispatch;}
  public NativeGearGenesisEvidence.Intent durablePaidIntent(UUID w,UUID s){return intent;}
  public NativeGearGenesisEvidence.Commit durablePrimaryCommit(UUID w,UUID s){return commit;}
  public IntFunction<class_1799> copyPrimarySlots(NativeGearGenesisEvidence.Commit c){return actual==null?null:i->actual[i];}
  public class_1799 copyTrustedIssuanceReference(NativeGearGenesisEvidence.Intent i){return reference;}
 }
 static String journalScope(Stage33CompletePilotVisualDelivery.Plan p)throws Exception{
  var i=p.intent();var item=new JsonObject();String family=p.item().contains("f028")?"F028":"F075";item.addProperty("family",family);item.addProperty("grade",p.grade());item.addProperty("identity_evidence",i.expectedFingerprint());item.addProperty("instance",i.serial().toString().replace("-",""));item.addProperty("item_key",p.item());item.addProperty("owner",i.owner().toString().replace("-",""));item.addProperty("slot_kind",family.equals("F028")?"feet":"relic");item.addProperty("species",family.equals("F028")?"cobblemon:swinub":"cobblemon:houndour");var j=new JsonObject();j.add("item",item);j.addProperty("payment",i.payment().toString().replace("-",""));j.addProperty("pre_record_digest",i.preRecordDigest());j.addProperty("pre_record_generation",i.preRecordGeneration());j.addProperty("session",i.session().toString().replace("-",""));j.addProperty("slot",i.slot());j.addProperty("world",i.world().toString().replace("-",""));return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(j.toString().getBytes(StandardCharsets.UTF_8)));
 }
 static Mock payment(String recipe,UUID world,UUID owner,UUID session,UUID serial,class_7225.class_7874 registry)throws Exception{
  var h=new Mock();h.scope=new NativeSignatureDebitEvidence.PaidScope(recipe,world,owner,session,serial,u(5),u(6),7,18,"1".repeat(64));h.paid=new NativeSignatureDebitEvidence.PrimaryDebit(h.scope,19,"2".repeat(64));var a=Stage33BasicVisualStackFactoryTest.empty();var b=Stage33BasicVisualStackFactoryTest.empty();
  if(recipe.contains("f028")){
   boolean rare=recipe.equals(NativePilotSignatureDebits.F028_RARE);a[0]=NativeSignatureDebitEvidence.definition(0,registry).method_46651(rare?5:12);if(rare)a[1]=NativePilotSignatureDebits.definition(5,registry);a[2]=NativeSignatureDebitEvidence.definition(1,registry).method_46651(4);a[3]=NativeSignatureDebitEvidence.definition(2,registry);b[2]=a[2].method_46651(2);
  }else if(recipe.contains("f075")){
   boolean rare=recipe.equals(NativePilotSignatureDebits.F075_RARE);a[0]=NativePilotSignatureDebits.definition(6,registry).method_46651(rare?4:11);if(rare)a[1]=NativePilotSignatureDebits.definition(7,registry);a[2]=NativePilotSignatureDebits.definition(8,registry);a[3]=NativePilotSignatureDebits.definition(9,registry);a[4]=NativePilotSignatureDebits.definition(10,registry);b[4]=a[4].method_7972();h.practice=new NativePilotSignatureDebits.Practice(owner,world,session,"Moltres","Artisan",18,"1".repeat(64),3);
  }
  // unrelated slot preserved before and after; exactly the projected title slot is empty.
  a[10]=NativeSignatureDebitEvidence.definition(3,registry).method_46651(2);b[10]=a[10].method_7972();h.before=serialize(a,registry);h.after=serialize(b,registry);return h;
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var stock=class_7887.method_46817();byte[] sig=Files.readAllBytes(Path.of(args[0])),basic=Files.readAllBytes(Path.of(args[1])),resource=Files.readAllBytes(Path.of(args[2])),data=Files.readAllBytes(Path.of(args[3])),pilot=Files.readAllBytes(Path.of(args[4]));
  var oldIndex=new Stage33SignatureNativeFactory.Index(sig);var fullIndex=JsonParser.parseString(new String(basic,StandardCharsets.UTF_8)).getAsJsonObject();try(var z=new ZipFile(args[3])){for(var e:Collections.list(z.entries()))if(e.getName().startsWith("data/origins_signature_wear/trim_pattern/")){var p=JsonParser.parseString(new String(z.getInputStream(e).readAllBytes(),StandardCharsets.UTF_8)).getAsJsonObject();fullIndex.getAsJsonObject("patterns").add(p.get("asset_id").getAsString(),p);}}
  var lookup=Stage33BasicVisualStackFactoryTest.registry(stock,fullIndex,Path.of(args[5]));var f=new Stage33CompleteSignatureVisualFactory(sig,basic,resource,data,pilot);var world=u(1);var owner=u(2);var session=u(3);var kp=KeyPairGenerator.getInstance("Ed25519");var keys=new KeyPair[]{kp.generateKeyPair(),kp.generateKeyPair(),kp.generateKeyPair()};var pub=new Stage33CompleteVisualAuthority.Keys(keys[0].getPublic(),keys[1].getPublic(),keys[2].getPublic());
  Stage33CompleteVisualAuthority.Proof proof=(o,s,ss,id,g,ep)->Stage33CompleteVisualAuthorityTest.signed(keys,Stage33CompleteSignatureVisualFactoryTest.witness(o,s,ss,id,ep,lookup,Stage33CompleteSignatureVisualFactory.PROFILE,true),g);var seat=f.open(owner,session,9,lookup,proof,pub);need(seat!=null);int serial=4;int checks=0;
  for(String path:List.of(NativeSignatureDebitEvidence.SCOPE,NativePilotSignatureDebits.F028_RARE,NativePilotSignatureDebits.F075_COMMON,NativePilotSignatureDebits.F075_RARE)){
   UUID ss=u(serial++);var host=payment(path,world,owner,session,ss,lookup);byte[] original=NativePilotDebitWire.inspect(host,world,ss,lookup);need(original!=null);var p=Stage33CompletePilotVisualDelivery.prepare(host,world,ss,lookup,f,seat);need(p!=null&&p.before()[7].method_7960()&&!p.after()[7].method_7960()&&p.plan().intent().preRecordGeneration()==19);need(Arrays.equals(original,NativePilotDebitWire.inspect(host,world,ss,lookup)));need(NativeSignatureDebitEvidence.equal(p.before(),NativeSignatureDebitEvidence.inventory(host.after,lookup)));need(Stage33CompletePilotVisualDelivery.authorizedProjection(host,world,ss,lookup,f,seat)==null);
   for(int i=0;i<41;i++)if(i!=7)need(class_1799.method_7973(p.before()[i],p.after()[i]));
   host.intent=p.plan().intent();host.dispatch=new Stage33CompletePilotVisualDelivery.Dispatch(p.plan(),journalScope(p.plan()));need(Stage33CompletePilotVisualDelivery.authorizedProjection(host,world,ss,lookup,f,seat)!=null);need(Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup)==null);
   host.reference=p.output();host.actual=p.after();host.commit=new NativeGearGenesisEvidence.Commit(host.intent,20,"3".repeat(64),host.intent.expectedFingerprint(),7,1);var observed=Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup);need(observed!=null&&observed.primary().item().evidence().inventoryIndex()==7&&observed.primary().item().evidence().grade()==p.plan().grade()&&observed.receiptSHA().length()==64);String wire=new String(observed.receipt(),StandardCharsets.US_ASCII);if(args.length>6&&checks==0){Path output=Path.of(args[6]);Files.createDirectories(output);Files.write(output.resolve("paid-debit.bin"),original);Files.write(output.resolve("visual-plan.bin"),Stage33CompletePilotVisualDelivery.plannedWire(p));Files.write(output.resolve("visual-genesis.bin"),observed.receipt());}need(wire.startsWith("origins/stage33-complete-pilot-visual-genesis/1\t"+path+"\t")&&wire.contains(p.plan().debitWireSHA())&&wire.endsWith(Stage33BasicVisualStackFactory.COMPLETE_DATA+"\n"));
   // unrelated primary slot, old historical title, duplicate offhand, missing dispatch, stale commit all refuse.
   var keep=host.actual[10];host.actual[10]=keep.method_46651(1);need(Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup)==null);host.actual[10]=keep;
   var old=Stage33SignatureNativeFactory.detached(oldIndex,p.plan().item(),owner,ss,p.plan().grade(),1);host.actual[7]=old;need(Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup)==null);host.actual[7]=p.output();host.actual[40]=p.output();need(Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup)==null);host.actual[40]=class_1799.field_8037;
   var c=host.commit;host.commit=new NativeGearGenesisEvidence.Commit(host.intent,19,"3".repeat(64),host.intent.expectedFingerprint(),7,1);need(Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup)==null);host.commit=c;
   var d=host.dispatch;host.dispatch=null;need(Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup)==null);host.dispatch=d;need(Stage33CompletePilotVisualDelivery.inspectCommitted(host,world,ss,lookup)!=null);checks++;
  }
  var blocked=payment(NativePilotSignatureDebits.F033_COMMON,world,owner,session,u(99),lookup);need(Stage33CompletePilotVisualDelivery.prepare(blocked,world,u(99),lookup,f,seat)==null);
  need(checks==4);System.out.println("PASS "+n+" exact combined paid pilot delivery projection/committed custody checks across F028 common/rare and F075 common/rare; F033 blocked, legacy debit wire unchanged, no write/dispatch/retry");
 }
}
