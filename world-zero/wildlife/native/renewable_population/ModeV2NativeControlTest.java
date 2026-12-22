package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
public final class ModeV2NativeControlTest{
 private static UUID u(int x){return new UUID(0,x);}
 private static SecretKeySpec k(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] a)throws Exception{
  var s=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
  String slot="needlewind-tarns-sneasel/bed-01";
  var old=new HashMap<String,Object>(Map.of("slot",slot,"generation",1L,"entity","e","pokemon","p","terminal_serial","t","terminal_tick",10L,"reason","NATIVE_PVW_DEFEAT","boot","b","saved_tick",11L));
  var newer=new HashMap<>(old);newer.put("saved_tick",12L);
  yes(ModeV2ReceiptWorker.supersedesPersistenceFields(newer,old,false)&&!ModeV2ReceiptWorker.supersedesPersistenceFields(old,newer,false));
  newer.put("generation",2L);yes(!ModeV2ReceiptWorker.supersedesPersistenceFields(newer,old,false));
  var party=new HashMap<String,Object>();for(String n:List.of("scope","slot","generation","entity","pokemon","actor","session","terminalSerial","terminalTick","store","queuedTick"))party.put(n,n.equals("queuedTick")?11L:n);
  var pc=new HashMap<>(party);pc.put("store","PC");pc.put("queuedTick",12L);yes(!ModeV2ReceiptWorker.supersedesPersistenceFields(pc,party,true));
  pc.put("store",party.get("store"));yes(ModeV2ReceiptWorker.supersedesPersistenceFields(pc,party,true));
  var v=new ModeV2NativeRuntime.SlotView(s,slot,1,"ORDINARY_PVW","NEXT",null,null,null,100,120,null);
  var signed=new ModeV2NativeRuntime.SlotView(s,slot,1,"ORDINARY_PVW","NEXT",null,null,null,100,120,ModeCaptureSpawnProof.mac(k('d'),v.payload()));
  yes(signed.exact(s,slot,"ORDINARY_PVW","NEXT",100,k('d'))&&!signed.exact(s,slot,"CAPTURE_ONLY","NEXT",100,k('d'))&&!signed.exact(s,slot,"ORDINARY_PVW","NEXT",121,k('d')));
  var paid=new ModeCaptureSpawnProof.Paid(s,slot,1,u(20),u(21),u(22),"cobblemon:poke_ball","b".repeat(64),"c".repeat(64),99,130);
  var st=new ModeV2NativeRuntime.StockSelection(paid,2,"RESERVED",100,120,null);
  var seal=new ModeV2NativeRuntime.StockSelection(paid,2,"RESERVED",100,120,ModeCaptureSpawnProof.mac(k('k'),st.payload()));
  yes(seal.exact(paid,2,100,k('k'))&&!seal.exact(paid,3,100,k('k'))&&!seal.exact(paid,2,121,k('k'))&&!seal.exact(paid,2,100,k('d')));
  yes(ModeV2NativeRuntime.armPrivate(false,null,null,null,null,null,null,null,null,null,null)==null);
  var boot=u(3);var epoch=new ModeV2ControlCache.Epoch(s,boot,1,100,120,null);
  var signedEpoch=new ModeV2ControlCache.Epoch(s,boot,1,100,120,ModeCaptureSpawnProof.mac(k('e'),epoch.payload()));
  var review=new FiftyRegionalAdmission.StageReview(s,"a".repeat(64),"1","2",List.of("vanilla"),90,120);
  var stage=new ModeV2ControlCache.Stage(review,new byte[32]);
  var frame=new ModeV2ControlCache.Frame(signedEpoch,stage,Map.of(),Map.of(new ModeV2ControlCache.SlotKey(slot,"ORDINARY_PVW","NEXT"),signed),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),List.of(),List.of());
  var cache=new ModeV2ControlCache(s,boot,k('e'));yes(cache.slot(slot,"ORDINARY_PVW","NEXT",100)==null&&cache.install(frame));
  yes(cache.slot(slot,"ORDINARY_PVW","NEXT",100)==signed&&cache.slot(slot,"ORDINARY_PVW","NEXT",121)==null&&!cache.install(frame));
  var forged=new ModeV2ControlCache.Epoch(s,boot,2,100,120,new byte[32]);var bad=new ModeV2ControlCache.Frame(forged,stage,Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),Map.of(),List.of(),List.of());
  yes(!cache.install(bad)&&cache.slot(slot,"ORDINARY_PVW","NEXT",100)==signed);
  System.out.println("epoch="+HexFormat.of().formatHex(epoch.payload()));System.out.println("epochTag="+HexFormat.of().formatHex(signedEpoch.tag()));

  System.out.println("slot="+HexFormat.of().formatHex(v.payload()));System.out.println("slotTag="+HexFormat.of().formatHex(signed.tag()));System.out.println("selection="+HexFormat.of().formatHex(st.payload()));System.out.println("selectionTag="+HexFormat.of().formatHex(seal.tag()));
  System.out.println("PASS exact native control slot/stock proof and OFF gate; detached only");
 }
}
