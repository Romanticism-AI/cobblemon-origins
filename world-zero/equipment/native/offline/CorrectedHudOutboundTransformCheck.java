import java.io.IOException;
import java.lang.reflect.Proxy;
import java.security.MessageDigest;
import java.util.*;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.FabricLauncher;
import net.fabricmc.loader.impl.launch.FabricLauncherBase;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.transformer.IMixinTransformer;
/** Actual released intermediary native common send transform, descriptor-only stub. */
public final class CorrectedHudOutboundTransformCheck{
 static byte[] bytes(ClassLoader l,String n)throws IOException{try(var in=l.getResourceAsStream(n.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}}
 static void check(boolean v,String reason){if(!v)throw new AssertionError(reason);}
 public static void main(String[] args)throws Exception{
  var l=CorrectedHudOutboundTransformCheck.class.getClassLoader();String cls="net.minecraft.class_8609";byte[] original=bytes(l,cls);
  check(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(original)).equals("2604ce7ee8db087ddc81d695ab6ecee55c3e34ded83dd4bbd38ecdfa83cef5bc"),"unexpected official common handler");
  var props=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);props.setAccessible(true);props.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());}));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);if(!args[0].equals("unmounted"))Mixins.addConfiguration("origins.corrected-hud-outbound.offline-test.mixins.json");
  var done=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");done.setAccessible(true);done.invoke(null);var t=(IMixinTransformer)env.getActiveTransformer();byte[] transformed=t.transformClass(env,cls,original);
  if(args[0].equals("unmounted")){check(Arrays.equals(original,transformed),"unmounted class changed");System.out.println("PASS unmounted HUD native common handler unchanged");return;}
  var node=new ClassNode();new ClassReader(transformed).accept(node,0);check(node.interfaces.stream().filter(x->x.equals("origins/equipment/CorrectedHudPacketArbiter$Mounted")).count()==1,"missing exact mount marker");
  var target=node.methods.stream().filter(m->m.name.equals("method_52391")&&m.desc.equals("(Lnet/minecraft/class_2596;Lnet/minecraft/class_7648;)V")).findFirst().orElseThrow();String handler=null;boolean first=true;
  for(var i:target.instructions)if(i instanceof MethodInsnNode call){if(call.owner.equals(node.name)&&call.name.endsWith("$origins$observeOutboundHud")){check(handler==null&&first,"duplicate or non-HEAD outbound callback");handler=call.name;}if(!call.owner.startsWith("org/spongepowered/asm/mixin/injection/callback/CallbackInfo"))first=false;}
  // Exact first instructions construct noncancelling Mixin CallbackInfo before hook.
  if(handler==null)throw new AssertionError("no native outbound hook");final String name=handler;var body=node.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();int count=0;
  for(var i:body.instructions)if(i instanceof MethodInsnNode call){if(call.owner.equals("origins/equipment/CorrectedHudPacketArbiter")&&call.name.equals("outbound")&&call.desc.equals("(Lnet/minecraft/class_8609;Lnet/minecraft/class_2596;)V"))count++;check(!call.name.equals("cancel")&&!call.name.equals("setReturnValue"),"stock packet modified");}
  check(count==1,"missing one original outbound observer");new Analyzer<>(new BasicVerifier()).analyze(node.name,target);new Analyzer<>(new BasicVerifier()).analyze(node.name,body);
  System.out.println("PASS native HUD outbound exact noncancelling common send HEAD, actual pinned transform; no client");
 }
}
