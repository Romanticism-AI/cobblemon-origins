package origins.nativeproof;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.fabric.net.FabricPacketInfo;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
public final class RenewableNativeBattleBridgeTest {
    static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static UUID id(long n){return new UUID(0,n);}
    public static void main(String[]args)throws Exception{
        var sub=new RenewableBattleStartIngress.Frame(ObservableSubscription.class,"handle","(Ljava/lang/Object;)V");
        var emit=new RenewableBattleStartIngress.Frame(SimpleObservable.class,"emit","([Ljava/lang/Object;)V");
        var start=new RenewableBattleStartIngress.Frame(BattleRegistry.class,"startBattle","(Lcom/cobblemon/mod/common/battles/BattleFormat;Lcom/cobblemon/mod/common/battles/BattleSide;Lcom/cobblemon/mod/common/battles/BattleSide;Z)Lcom/cobblemon/mod/common/battles/BattleStartResult;");
        var handle=new RenewableBattleStartIngress.Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
        var bridge=new RenewableBattleStartIngress.Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
        var fabric=new RenewableBattleStartIngress.Frame(FabricPacketInfo.class,"registerServerHandler$lambda$0","(Lcom/cobblemon/mod/fabric/net/FabricPacketInfo;Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/fabricmc/fabric/api/networking/v1/ServerPlayNetworking$Context;)V");
        var inner=new RenewableBattleStartIngress.Frame(RenewableNativeBattleBridgeTest.class,"intermediate","()V");
        need(RenewableBattleStartIngress.path(List.of(sub,emit,start,inner,handle,bridge,fabric)));
        need(!RenewableBattleStartIngress.path(List.of(sub,emit,start,handle,bridge)));
        need(!RenewableBattleStartIngress.path(List.of(sub,emit,inner,sub,emit,start,handle,bridge,fabric)));
        need(!RenewableBattleStartIngress.path(List.of(start,sub,emit,start,handle,bridge,fabric)));
        need(!RenewableBattleStartIngress.path(List.of(sub,emit,start,handle,inner,bridge,fabric)));
        need(!RenewableBattleStartIngress.nativeStack());
        need(RenewableCohort.SLOTS.size()==14&&RenewableCohort.exact("moraine-starly/bed-01")==null);
        var scope=new RenewableNativeBattleBridge.Scope(id(1),id(2),RenewableCohort.ARCHIVE,RenewableCohort.POLICY);
        need(scope.exact());need(!new RenewableNativeBattleBridge.Scope(id(1),id(1),RenewableCohort.ARCHIVE,RenewableCohort.POLICY).exact());
        var p=RenewableCohort.exact("leegrass-moss-seam/bed-01");need(p!=null);
        var f=new HashMap<String,Object>();
        f.put("slot",p.slot());f.put("generation",1L);f.put("entity",RenewableBattleReceiptSeal.hex(id(10)));f.put("pokemon",RenewableBattleReceiptSeal.hex(id(11)));
        f.put("now",112L);f.put("family",p.family());f.put("species",p.species());f.put("realm",p.realm());f.put("level",p.level());f.put("region",p.region());f.put("witness",p.witness());
        f.put("actor",RenewableBattleReceiptSeal.hex(id(20)));f.put("session",RenewableBattleReceiptSeal.hex(id(21)));f.put("battle",RenewableBattleReceiptSeal.hex(id(22)));f.put("event_tick",112L);
        need(RenewableBattleReceiptSeal.context("ACTUAL_NATIVE_BATTLE_ACCEPTED",scope.fields(),f).equals("79576390a34d02bdbce13c9791499439aa9951997a15804e6ff73dacaabaaae0"));
        f.put("now",113L);f.put("event_tick",113L);f.put("reason","NATIVE_PVW_DEFEAT");
        need(RenewableBattleReceiptSeal.context("EXACT_NATIVE_TERMINAL",scope.fields(),f).equals("35a923418c3c5686e073d743afa3cd6bfc5e3c7523010aac549642bac2259038"));
        need(RenewableBattleReceiptSeal.sha(RenewableBattleReceiptSeal.DOMAIN+"\u0000EXACT_NATIVE_TERMINAL\u0000"+RenewableBattleReceiptSeal.context("EXACT_NATIVE_TERMINAL",scope.fields(),f)).equals("c4aeb32c2d03a794092f62607c3099fa7039a14a447da464018d659c64e58095"));
        need(RenewableNativeBattleBridge.Started.class.getConstructors().length==0);
        need(RenewableNativeBattleBridge.Terminal.class.getConstructors().length==0);
        var key=new SecretKeySpec(new byte[32],"HmacSHA256");
        try{RenewableBattleReceiptSeal.sealStart(null,key);throw new AssertionError("fabricated start");}catch(IllegalStateException expected){n++;}
        try{RenewableBattleReceiptSeal.sealTerminal(null,key);throw new AssertionError("fabricated terminal");}catch(IllegalStateException expected){n++;}
        try{RenewableNativeBattleBridge.openPrivate(true,null,null,null);throw new AssertionError("unreviewed host");}catch(IllegalStateException expected){n++;}
        need(RenewableNativeBattleBridge.survivalKind(true,false,false,false,true,true).equals("NATIVE_BATTLE_ENDED_SURVIVED"));
        need(RenewableNativeBattleBridge.survivalKind(false,true,false,false,false,true).equals("NATIVE_BATTLE_ABORT_SURVIVED"));
        need(RenewableNativeBattleBridge.survivalKind(false,false,true,false,false,true).equals("NATIVE_BATTLE_ABORT_SURVIVED"));
        need(RenewableNativeBattleBridge.survivalKind(false,false,false,true,false,true).equals("NATIVE_BATTLE_ABORT_SURVIVED"));
        need(RenewableNativeBattleBridge.survivalKind(true,false,false,false,false,true)==null);
        need(RenewableNativeBattleBridge.survivalKind(false,true,true,false,false,true)==null);
        need(RenewableNativeBattleBridge.survivalKind(false,true,false,false,false,false)==null);
        need(!RenewableNativeBattleBridge.timelySurvival(113,113)&&RenewableNativeBattleBridge.timelySurvival(113,114)
            &&RenewableNativeBattleBridge.timelySurvival(113,153)&&!RenewableNativeBattleBridge.timelySurvival(113,154));
        need(RenewableNativeBattleBridge.Survived.class.getConstructors().length==0);
        f.put("now",115L);f.put("event_tick",113L);f.put("reason","NATIVE_BATTLE_ABORT_SURVIVED");
        need(RenewableBattleReceiptSeal.context("NATIVE_ORIGINAL_STILL_ALIVE_IDLE",scope.fields(),f).equals("ff8ed232fb91a60b9c9d16050e10b08a466da2e637713f22ecb11f25a101455a"));
        try{RenewableBattleReceiptSeal.sealSurvived(null,key);throw new AssertionError("fabricated surviving readback");}catch(IllegalStateException expected){n++;}
        need(RenewableNativeBattleBridge.timelyTerminal(113,113));
        need(RenewableNativeBattleBridge.timelyTerminal(113,1313));
        need(!RenewableNativeBattleBridge.timelyTerminal(113,1314));
        need(!RenewableNativeBattleBridge.timelyTerminal(113,112));
        need(!RenewableNativeBattleBridge.timelyTerminal(-1,113));
        System.out.println(n+" renewable start ingress, exact context cross-language golden and opaque terminal refusal checks passed");
    }
}
