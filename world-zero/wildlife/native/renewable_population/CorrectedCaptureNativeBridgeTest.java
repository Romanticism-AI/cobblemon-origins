package origins.nativeproof;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.JsonParser;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Detached corrected scope/source wire and native storage NBT checks only. */
public final class CorrectedCaptureNativeBridgeTest{
 static int cases;static void check(boolean b){if(!b)throw new AssertionError("corrected capture case "+cases);cases++;}
 static UUID u(int x){return new UUID(0,x);}static String h(char c){return String.valueOf(c).repeat(64);}static SecretKeySpec k(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");}
 static CorrectedOriginScope scope(){return new CorrectedOriginScope(u(1),u(2),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);}
 static CorrectedCaptureNativeObserver.Seat seat(CorrectedOriginScope s,String slot,UUID actor,UUID session,UUID entity,UUID mon,UUID ball){return new CorrectedCaptureNativeObserver.Seat(s,slot,1,actor,session,entity,mon,ball,h('a'),h('b'),"cobblemon:poke_ball",h('c'));}
 public static void main(String[] args)throws Exception{
  var s=scope();var q=seat(s,"test-bed/bed-01",u(3),u(4),u(5),u(6),u(7));check(q.valid());
  check(!seat(s,"test-bed/bed-01",u(3),u(4),u(5),u(5),u(7)).valid());check(!seat(s,"foreign/bed-02",u(3),u(4),u(5),u(6),u(7)).valid());
  var old=new CorrectedOriginScope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);check(!seat(old,"test-bed/bed-01",u(3),u(4),u(5),u(6),u(7)).valid());
  var other=seat(s,"other-bed/bed-01",u(8),u(9),u(10),u(11),u(12));check(CorrectedCaptureNativeObserver.distinct(q,other)&&!CorrectedCaptureNativeObserver.distinct(q,seat(s,"other-bed/bed-01",u(8),u(9),u(10),u(6),u(12))));
  byte[] witness=ModeCaptureSpawnProof.mac(k('a'),FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CORRECTED-CAPTURE-WITNESS-V1",q.fields())));check(CorrectedCaptureNativeObserver.witness(q,witness,k('a'))&&!CorrectedCaptureNativeObserver.witness(q,witness,k('b')));
  var first=new CorrectedCaptureSpawnHost.PaidReservation(s,q.slot(),q.generation(),q.actor(),q.session(),q.ballReservation(),q.paidBallProofSha(),q.unitFingerprint(),q.ballItem(),100,140,null);
  var p=new CorrectedCaptureSpawnHost.PaidReservation(s,q.slot(),q.generation(),q.actor(),q.session(),q.ballReservation(),q.paidBallProofSha(),q.unitFingerprint(),q.ballItem(),100,140,ModeCaptureSpawnProof.mac(k('c'),first.payload()));
  check(p.exact(s,q.slot(),1,q.actor(),q.session(),120,k('c'))&&!p.exact(s,q.slot(),1,q.actor(),q.session(),141,k('c'))&&!p.exact(s,q.slot(),1,q.actor(),u(9),120,k('c')));
  var plan=new CorrectedOwnerPermit.Plan(s.stage(),s.archive(),s.packset(),s.world(),s.deployment(),q.actor(),q.session(),q.ballReservation(),"CAPTURE_STOCK",1,100,140,q.paidBallProofSha());
  check(CorrectedCaptureEconomyBridge.joins(q,plan,false,120));check(!CorrectedCaptureEconomyBridge.joins(q,plan,true,120));check(!CorrectedCaptureEconomyBridge.joins(q,plan,false,141));
  var wrong=new CorrectedOwnerPermit.Plan(s.stage(),s.archive(),s.packset(),s.world(),s.deployment(),q.actor(),q.session(),q.ballReservation(),"CAPTURE_STOCK",1,100,140,h('1'));check(!CorrectedCaptureEconomyBridge.joins(q,wrong,false,120));
  var returned=new CorrectedOwnerPermit.Plan(s.stage(),s.archive(),s.packset(),s.world(),s.deployment(),q.actor(),q.session(),u(99),"CAPTURE_STOCK",2,140,180,h('2'));check(CorrectedCaptureEconomyBridge.joins(q,returned,true,150));check(!CorrectedCaptureEconomyBridge.joins(other,returned,true,150));
  var alias=new CorrectedOwnerPermit.Plan(s.stage(),s.archive(),s.packset(),s.world(),s.deployment(),q.actor(),q.session(),q.pokemon(),"CAPTURE_STOCK",2,140,180,h('2'));check(!CorrectedCaptureEconomyBridge.joins(q,alias,true,150));
  var markerData=new class_2487();var marker=CorrectedCaptureCustodyMarker.fields(q,h('d'));markerData.method_10566(CorrectedCaptureCustodyMarker.KEY,CorrectedCaptureCustodyMarker.nbt(marker));check(CorrectedCaptureCustodyMarker.exact(markerData,marker));markerData.method_10562(CorrectedCaptureCustodyMarker.KEY).method_10582("actor","foreign");check(!CorrectedCaptureCustodyMarker.exact(markerData,marker));
  var clearFirst=new CorrectedCaptureCustodyClear.Permit(q,h('d'),h('e'),h('f'),u(88),u(89),"cobblemon:bulbasaur",3,120,140,false,null);
  byte[] clearRaw=clearFirst.payload();byte[] clearTag=ModeCaptureSpawnProof.mac(k('a'),clearRaw);check(CorrectedCaptureCustodyClear.verifyPermit(s,clearRaw,clearTag,k('a'),130)!=null);check(CorrectedCaptureCustodyClear.verifyPermit(s,clearRaw,clearTag,k('a'),141)==null);check(CorrectedCaptureCustodyClear.verifyPermit(s,clearRaw,clearTag,k('b'),130)==null);
  var ack=new CorrectedCaptureCustodyClear.Ack(s,q.slot(),q.generation(),q.actor(),q.pokemon(),u(89),ModeCaptureSpawnProof.serial(clearRaw),h('a'),150,170,null);var ackRaw=ack.payload();var ackTag=ModeCaptureSpawnProof.mac(k('b'),ackRaw);check(CorrectedCaptureCustodyClear.verifyAck(s,ackRaw,ackTag,k('b'),155)!=null);check(CorrectedCaptureCustodyClear.verifyAck(s,ackRaw,ackTag,k('b'),171)==null);
  check(CorrectedCaptureBallFingerprint.digest(JsonParser.parseString("{\"id\":\"cobblemon:poke_ball\",\"count\":1}")).equals("000b351d1d7b0acd3c4f4159873bcbf2039cc572b4fcd9cf0de4bf3de79ec567"));
  check(new CorrectedCaptureNativeSaveBoundary.Pending(q.slot(),1,q.entity(),q.pokemon(),q.actor(),q.session(),q.ballReservation(),h('d'),100,"NATIVE_CAPTURE_FAILED").exact());
  check(!new CorrectedCaptureNativeSaveBoundary.Pending(q.slot(),1,q.entity(),q.pokemon(),q.actor(),q.session(),q.ballReservation(),h('d'),100,"ORDINARY_DEFEAT").exact());
  var site=new CorrectedOrdinarySiteCatalog.Site(q.slot(),"F001","cobblemon:bulbasaur","Articuno",3,h('e'),h('f'),h('1'),h('2'),0,0,0,1,1,1,1,1,100,200,"any",0,List.of(new CorrectedOrdinarySiteCatalog.Cell(0,-1,0,"minecraft:andesite")),List.of(new CorrectedOrdinarySiteCatalog.Cell(0,0,0,"minecraft:air")));
  var party=new class_2487();party.method_10569("SlotCount",6);var mon=new class_2487();mon.method_25927("UUID",q.pokemon());mon.method_10582("Species",site.species());mon.method_10582("FormId","normal");mon.method_10569("Level",3);mon.method_10582("CaughtBall","cobblemon:poke_ball");mon.method_10582("PokemonOriginalTrainerType","PLAYER");mon.method_10582("PokemonOriginalTrainer",q.actor().toString());party.method_10566("Slot0",mon);
  check("PRESENT".equals(CorrectedCaptureOnlineStoreWitness.presence(party,"PARTY",q,site,"PARTY")));check(CorrectedCaptureOnlineStoreWitness.presence(party,"PARTY",q,site,"PC")==null);mon.method_10582("PokemonOriginalTrainer",u(99).toString());check(CorrectedCaptureOnlineStoreWitness.presence(party,"PARTY",q,site,"PARTY")==null);mon.method_10582("PokemonOriginalTrainer",q.actor().toString());party.method_10566("Slot1",mon.method_10553());check(CorrectedCaptureOnlineStoreWitness.presence(party,"PARTY",q,site,"PARTY")==null);
  System.out.println("PASS "+cases+" corrected native capture scope, actual distinct ball unit/paid witness and detached Party exact owned NBT; no native gameplay");
 }
}
