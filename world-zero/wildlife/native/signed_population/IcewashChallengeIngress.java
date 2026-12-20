package origins.population.signed;

import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.fabric.net.FabricPacketInfo;
import java.lang.StackWalker.StackFrame;
import java.util.List;

/** Native ingress witness; mere event, packet-shaped object, or a direct handler call is insufficient. */
final class IcewashChallengeIngress {
    private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    record Frame(Class<?> owner,String method,String descriptor){}
    private static final String HANDLE="(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V";
    private static final String BRIDGE="(Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V";
    private static final String FABRIC="(Lcom/cobblemon/mod/fabric/net/FabricPacketInfo;Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/fabricmc/fabric/api/networking/v1/ServerPlayNetworking$Context;)V";
    static boolean path(List<Frame> frames){
        for(int i=0;i+2<frames.size();i++){
            if(frames.get(i).equals(new Frame(ChallengeHandler.class,"handle",HANDLE))){
                return frames.get(i+1).equals(new Frame(ChallengeHandler.class,"handle",BRIDGE))
                    &&frames.get(i+2).equals(new Frame(FabricPacketInfo.class,"registerServerHandler$lambda$0",FABRIC));
            }
        }
        return false;
    }
    static boolean nativeStack(){
        return WALK.walk(s->path(s.limit(12).map(IcewashChallengeIngress::frame).toList()));
    }
    private static Frame frame(StackFrame f){return new Frame(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor());}
}
