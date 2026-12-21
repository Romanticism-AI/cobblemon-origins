package origins.nativeproof;
import java.util.*;
public final class FiftyNativeBattleBridgeTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 static UUID id(long n){return new UUID(0,n);}
 public static void main(String[] a)throws Exception{
   var h=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");
   var s=new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
   need(h!=null&&h.family().equals("F022")&&h.species().equals("cobblemon:sneasel")&&h.level()==7);
   need(FiftyNativeBattleBridge.Started.class.getConstructors().length==0);
   need(FiftyNativeBattleBridge.Terminal.class.getConstructors().length==0);
   need(FiftyNativeBattleBridge.Survived.class.getConstructors().length==0);
   need(!FiftyNativeBattleBridge.timelyTerminal(113,1314)&&FiftyNativeBattleBridge.timelyTerminal(113,1313));
   need(!FiftyNativeBattleBridge.timelySurvival(113,154)&&FiftyNativeBattleBridge.timelySurvival(113,153));
   need(FiftyNativeBattleBridge.survivalKind(true,false,false,false,true,true).equals("NATIVE_BATTLE_ENDED_SURVIVED"));
   need(FiftyNativeBattleBridge.survivalKind(true,false,false,false,false,true)==null);
   try{FiftyNativeBattleBridge.openPrivate(false,null,null,null,null,null);throw new AssertionError("unreviewed native bridge");}catch(IllegalStateException expected){n++;}
   var f=new TreeMap<String,Object>();f.put("slot",h.slot());f.put("generation",1L);f.put("entity",RenewableBattleReceiptSeal.hex(id(10)));f.put("pokemon",RenewableBattleReceiptSeal.hex(id(11)));f.put("now",112L);
   f.put("family",h.family());f.put("species",h.species());f.put("realm",h.realm());f.put("level",h.level());f.put("region",h.region());f.put("witness",h.witness());f.put("actor",RenewableBattleReceiptSeal.hex(id(20)));f.put("session",RenewableBattleReceiptSeal.hex(id(21)));f.put("battle",RenewableBattleReceiptSeal.hex(id(22)));f.put("event_tick",112L);
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(Arrays.asList("ORIGINS-FIFTY-NATIVE-RECEIPT-V1","ACTUAL_NATIVE_BATTLE_ACCEPTED",s.fields(),f,null))).equals("caf0386586d8b105bb4b50e22e2f8d6628b5ece770b1174f1436825f3d475b37"));
   f.put("now",113L);f.put("event_tick",113L);f.put("reason","NATIVE_PVW_DEFEAT");
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(Arrays.asList("ORIGINS-FIFTY-NATIVE-RECEIPT-V1","EXACT_NATIVE_TERMINAL",s.fields(),f,null))).equals("9873fdec21c6b019f2c10e22cb9190d8fd173c604fb399abe65c8e9bbb25f6b6"));
   System.out.println(n+" exact typed fifty battle scope, callback and cross-language wire fixture cases passed");
 }
}
