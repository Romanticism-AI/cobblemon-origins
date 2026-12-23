package origins.nativeproof;
import com.mojang.serialization.JsonOps;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
public final class CorrectedOriginProfileTest {
 static int count;static void check(boolean v){if(!v)throw new AssertionError("corrected origin case "+(count+1));count++;}
 static UUID u(int n){return new UUID(0,n);}static String d(char c){return String.valueOf(c).repeat(64);}
 static CorrectedOriginScope scope(String archive,String stage){return new CorrectedOriginScope(u(1),u(2),archive,stage,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);}
 public static void main(String[] a)throws Exception{
  var scope=scope(Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE);check(scope.exact());
  check(!scope(FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.STAGE).exact());check(!scope(d('a'),Woodland43NativeRoster.REVIEW_STAGE).exact());check(!scope(Woodland43NativeRoster.PINS.get("geometry"),d('b')).exact());
  var zero=List.of(0,0,0,0);var home=new CorrectedOriginMarker(u(3),u(4),scope,"HOME",1,0,0,1,0,zero,1,100,"none",d('1'));
  var role=new CorrectedOriginMarker(u(3),u(4),scope,"CLASS",1,6,0,1,0,zero,2,101,home.digest(),d('2'));
  var mouth=new CorrectedOriginMarker(u(3),u(4),scope,"MOUTH",1,6,1,2,1,zero,3,102,role.digest(),d('3'));
  var field=new CorrectedOriginMarker(u(3),u(4),scope,"FIELD",1,6,2,2,1,zero,4,103,mouth.digest(),d('4'));
  var paid=new CorrectedOriginMarker(u(3),u(4),scope,"PAID",1,6,3,3,2,zero,5,104,field.digest(),d('5'));
  check(home.follows(null)&&role.follows(home)&&mouth.follows(role)&&field.follows(mouth)&&paid.follows(field));check(!paid.follows(role)&&!role.follows(field));
  for(var m:List.of(home,role,mouth,field,paid))check(m.equals(CorrectedOriginMarker.CODEC.parse(JsonOps.INSTANCE,CorrectedOriginMarker.CODEC.encodeStart(JsonOps.INSTANCE,m).getOrThrow()).getOrThrow()));
  var broken=new CorrectedOriginMarker(u(3),u(4),scope,"CLASS",1,7,0,1,0,zero,2,101,home.digest(),d('2'));check(!broken.valid());
  var wrong=new CorrectedOriginMarker(u(3),u(4),scope,"PAID",1,5,3,3,2,zero,5,104,field.digest(),d('5'));check(!wrong.follows(field));
  var fields=new TreeMap<String,Object>(Map.ofEntries(Map.entry("scope",scope.fields()),Map.entry("actor",FiftyRegionalAdmission.hex(u(3))),Map.entry("session",FiftyRegionalAdmission.hex(u(4))),Map.entry("nonce",FiftyRegionalAdmission.hex(u(5))),Map.entry("priorRevision",4),Map.entry("priorDigest",field.digest()),Map.entry("receiptSha",d('5')),Map.entry("nativeFileSha",d('a')),Map.entry("inventoryBeforeSha",d('b')),Map.entry("inventoryAfterSha",d('c')),Map.entry("realm","articuno"),Map.entry("role",6),Map.entry("xpBefore",2),Map.entry("xpAfter",3),Map.entry("levelBefore",2),Map.entry("levelAfter",3),Map.entry("routeBefore",3),Map.entry("routeAfter",4),Map.entry("pointsBefore",1),Map.entry("pointsAfter",2),Map.entry("talents",zero),Map.entry("savedTick",104)));
  var k=new SecretKeySpec("01234567890123456789012345678901".getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");byte[] raw=FiftyRegionalAdmission.canonical(List.of(CorrectedPaidStarterProof.DOMAIN,fields)),tag=ModeCaptureSpawnProof.mac(k,raw);
  var p=CorrectedPaidStarterProof.verify(scope,raw,tag,k,105);check(p!=null&&p.matches(scope,field,u(3),u(4),105));check(!p.matches(scope,field,u(3),u(7),105));check(CorrectedPaidStarterProof.verify(scope,raw,tag,k,103)==null);
  var mutated=new byte[32];mutated[0]=1;check(CorrectedPaidStarterProof.verify(scope,raw,tag,new SecretKeySpec(mutated,"HmacSHA256"),105)==null);
  fields.put("inventoryAfterSha",d('b'));raw=FiftyRegionalAdmission.canonical(List.of(CorrectedPaidStarterProof.DOMAIN,fields));check(CorrectedPaidStarterProof.verify(scope,raw,ModeCaptureSpawnProof.mac(k,raw),k,105)==null);
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(3));root.method_10566("Inventory",new class_2499());root.method_10569("SelectedItemSlot",2);
  var inv=new class_2487();inv.method_10566("Inventory",new class_2499());inv.method_10569("SelectedItemSlot",2);check(CorrectedOriginNativeSave.exactSaved(root,paid,inv));inv.method_10569("SelectedItemSlot",3);check(!CorrectedOriginNativeSave.exactSaved(root,paid,inv));
  check(CorrectedOriginNativeObserver.protectedFunction("origins_canonical_class:input")&&CorrectedOriginNativeObserver.protectedFunction("origins_canonical_class:adopt/3")&&!CorrectedOriginNativeObserver.protectedFunction("origins_canonical_class:menu"));
  for(String realm:List.of("articuno","zapdos","moltres")){check(CorrectedOriginNativeObserver.protectedFunction("origins_canonical_contract:start/"+realm));check(CorrectedOriginNativeObserver.protectedFunction("origins_canonical_arrival:respawn/"+realm));for(int step=1;step<=3;step++)check(CorrectedOriginNativeObserver.protectedFunction("origins_canonical_contract:onboarding/"+realm+"/"+step));}
  check(!CorrectedOriginNativeObserver.protectedFunction("origins_canonical_contract:onboarding/ready/articuno/1"));
  var fscope=new origins.qa.lifecycle.CorrectedNativeOwnerFence.Scope(scope.world(),scope.deployment(),scope.stage(),scope.archive(),scope.packset(),d('a'));var gate=com.google.gson.JsonParser.parseString(new String(CorrectedOriginGateAuthority.payload(fscope,u(8),d('b'),d('c'),d('d'),d('e'),100,200),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();check(gate.getAsJsonObject("before").size()==6&&gate.getAsJsonObject("after").size()==6&&gate.getAsJsonObject("legacyStillOff").size()==19&&gate.getAsJsonObject("legacyStillOff").get("#talents/owtal_gate").getAsInt()==0);
  for(String r:List.of("Articuno","Zapdos","Moltres")){check(CorrectedCaptureActorGate.exactRealm(r,r,false)&&CorrectedCaptureActorGate.exactRealm(r,r.toLowerCase(Locale.ROOT),true)&&!CorrectedCaptureActorGate.exactRealm(r,r.toLowerCase(Locale.ROOT),false)&&!CorrectedCaptureActorGate.exactRealm(r,r,true)&&!CorrectedCaptureActorGate.exactRealm(r,r.toUpperCase(Locale.ROOT),false));}
  check(!CorrectedOriginGateAuthority.arm(false,null,null,null,null,null,null,null,null,null,null,null,null,0,0));
  check(CorrectedOriginNativeObserver.armWoodland(false,null,null,null,null,null,null,null)==null);check(CorrectedOriginNativeSave.registerWoodlandType(false,null,null)==null);
  System.out.println("PASS "+count+" corrected Woodland origin lineage, role6 shape, independently signed paid native boundary, actual NBT exact native inventory, OFF activation; detached only");
 }
}
