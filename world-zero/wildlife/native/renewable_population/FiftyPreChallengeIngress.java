package origins.nativeproof;
import com.cobblemon.mod.common.net.serverhandling.ChallengeHandler;
import com.cobblemon.mod.fabric.net.FabricPacketInfo;
import java.lang.StackWalker.StackFrame;
import java.util.List;
final class FiftyPreChallengeIngress{
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 record Frame(Class<?> owner,String method,String descriptor){}
 static final Frame HANDLE=new Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
 static final Frame BRIDGE=new Frame(ChallengeHandler.class,"handle","(Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V");
 static final Frame FABRIC=new Frame(FabricPacketInfo.class,"registerServerHandler$lambda$0","(Lcom/cobblemon/mod/fabric/net/FabricPacketInfo;Lcom/cobblemon/mod/common/api/net/NetworkPacket;Lnet/fabricmc/fabric/api/networking/v1/ServerPlayNetworking$Context;)V");
 static boolean path(List<Frame> f){for(int i=0;i<f.size();i++){var x=f.get(i);if(x.owner()==HANDLE.owner()&&x.method().equals(HANDLE.method()))return x.equals(HANDLE)&&i+2<f.size()&&f.get(i+1).equals(BRIDGE)&&f.get(i+2).equals(FABRIC);}return false;}
 static boolean nativeStack(){return WALK.walk(s->path(s.limit(16).map(FiftyPreChallengeIngress::frame).toList()));}
 private static Frame frame(StackFrame f){return new Frame(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor());}
 private FiftyPreChallengeIngress(){}
}
