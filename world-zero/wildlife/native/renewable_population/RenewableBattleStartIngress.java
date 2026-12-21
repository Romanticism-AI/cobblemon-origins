package origins.nativeproof;
import com.cobblemon.mod.common.battles.BattleRegistry;
import com.cobblemon.mod.common.api.reactive.ObservableSubscription;
import com.cobblemon.mod.common.api.reactive.SimpleObservable;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.fabric.net.FabricPacketInfo;
import java.lang.StackWalker.StackFrame;
import java.util.List;
/** Requires the nearest released POST emission and actual stock challenge network stack. */
final class RenewableBattleStartIngress {
    private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    record Frame(Class<?> owner,String method,String descriptor){}
    private static final Frame SUB=new Frame(ObservableSubscription.class,"handle","(Ljava/lang/Object;)V");
    private static final Frame EMIT=new Frame(SimpleObservable.class,"emit","([Ljava/lang/Object;)V");
    private static final Frame START=new Frame(BattleRegistry.class,"startBattle","(Lcom/cobblemon/mod/common/battles/BattleFormat;Lcom/cobblemon/mod/common/battles/BattleSide;Lcom/cobblemon/mod/common/battles/BattleSide;Z)Lcom/cobblemon/mod/common/battles/BattleStartResult;");
    private static final Frame HANDLE=new Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
    private static final Frame BRIDGE=new Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
    private static final Frame FABRIC=new Frame(FabricPacketInfo.class,"registerServerHandler$lambda$0","(Lcom/cobblemon/mod/fabric/net/FabricPacketInfo;Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/fabricmc/fabric/api/networking/v1/ServerPlayNetworking$Context;)V");
    static boolean path(List<Frame> f){
        int i=0;
        for(;i<f.size();i++){
            var v=f.get(i);
            if(v.owner()==SUB.owner()||v.owner()==EMIT.owner()){
                if(!v.equals(SUB)||i+2>=f.size()||!f.get(i+1).equals(EMIT)||!f.get(i+2).equals(START))return false;
                i+=3;break;
            }
            if(v.owner()==START.owner()&&v.method().equals("startBattle"))return false;
        }
        for(;i+2<f.size();i++)if(f.get(i).equals(HANDLE))return f.get(i+1).equals(BRIDGE)&&f.get(i+2).equals(FABRIC);
        return false;
    }
    static boolean nativeStack(){return WALK.walk(s->path(s.limit(32).map(RenewableBattleStartIngress::frame).toList()));}
    private static Frame frame(StackFrame f){return new Frame(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor());}
}
