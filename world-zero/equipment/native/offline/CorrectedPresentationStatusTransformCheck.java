import java.io.IOException;
import java.lang.reflect.Proxy;
import java.util.*;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.FabricLauncher;
import net.fabricmc.loader.impl.launch.FabricLauncherBase;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.transformer.IMixinTransformer;
final class CorrectedPresentationStatusTransformCheck{
 static byte[] bytes(ClassLoader l,String dotted)throws IOException{try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}}
 public static void main(String[] args)throws Exception{
  var l=CorrectedPresentationStatusTransformCheck.class.getClassLoader();var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);properties.setAccessible(true);properties.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());}));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);Mixins.addConfiguration("origins.corrected-presentation-status.offline-test.mixins.json");
  var done=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");done.setAccessible(true);done.invoke(null);var t=(IMixinTransformer)env.getActiveTransformer();String cls="net.minecraft.class_8609";
  var node=new ClassNode();new ClassReader(t.transformClass(env,cls,bytes(l,cls))).accept(node,0);if(!node.interfaces.contains("origins/equipment/CorrectedPresentationCompositionUnit$StatusMounted"))throw new AssertionError("missing actual status marker");
  var target=node.methods.stream().filter(m->m.name.equals("method_52395")&&m.desc.equals("(Lnet/minecraft/class_2856;)V")).findFirst().orElseThrow();String handler=null;boolean forced=false;
  for(var i:target.instructions)if(i instanceof MethodInsnNode call){if(call.owner.equals("net/minecraft/class_2600")&&call.name.equals("method_11074"))forced=true;if(call.owner.equals(node.name)&&call.name.startsWith("handler$")&&call.name.endsWith("$origins$observeResourceStatus")){if(handler!=null||!forced)throw new AssertionError("status callback duplicated/before thread");handler=call.name;}}
  if(handler==null)throw new AssertionError("no exact native status hook");final String name=handler;var body=node.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();int observe=0;
  for(var i:body.instructions)if(i instanceof MethodInsnNode call){if(call.owner.equals("origins/equipment/CorrectedPresentationCompositionUnit")&&call.name.equals("observe"))observe++;if(call.owner.startsWith("org/spongepowered/asm/mixin/injection/callback/CallbackInfo")&&Set.of("cancel","setReturnValue").contains(call.name))throw new AssertionError("stock pack status cancelled");}
  if(observe!=1)throw new AssertionError("native observer invocation missing");new Analyzer<>(new BasicVerifier()).analyze(node.name,target);new Analyzer<>(new BasicVerifier()).analyze(node.name,body);System.out.println("PASS exact actual Mixin native common pack status after thread dispatch; no cancellation, no server/client opened");
 }
}
