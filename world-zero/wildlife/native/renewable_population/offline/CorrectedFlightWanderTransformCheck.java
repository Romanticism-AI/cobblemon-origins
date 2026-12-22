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
/** Actual released native flight task redirect, no game class loading/boot. */
final class CorrectedFlightWanderTransformCheck{
 static byte[] bytes(ClassLoader l,String name)throws Exception{try(var in=l.getResourceAsStream(name.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}}
 public static void main(String[] args)throws Exception{
  var loader=CorrectedFlightWanderTransformCheck.class.getClassLoader();var prop=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);prop.setAccessible(true);prop.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(loader,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->loader;case "isDevelopment","isClassLoaded"->false;case "getResourceAsStream"->loader.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(loader,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());}));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);Mixins.addConfiguration("origins.corrected-flight.offline-test.mixins.json");var finish=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");finish.setAccessible(true);finish.invoke(null);
  var t=(IMixinTransformer)env.getActiveTransformer();String name="com.cobblemon.mod.common.entity.pokemon.ai.tasks.ChooseFlightWanderTargetTask";var n=new ClassNode();new ClassReader(t.transformClass(env,name,bytes(loader,name))).accept(n,0);
  if(!n.interfaces.contains("origins/nativeproof/CorrectedFlightCorridorGate$Mounted"))throw new AssertionError("actual flight target marker missing");
  var hooks=n.methods.stream().filter(m->m.name.endsWith("$origins$boundedFlightTarget")).toList();if(hooks.size()!=1)throw new AssertionError("exact redirected hook missing");
  var hook=hooks.getFirst();int bridge=0,call=0;for(var i:hook.instructions.toArray())if(i instanceof MethodInsnNode m&&m.owner.equals("origins/nativeproof/CorrectedFlightCorridorGate")&&m.name.equals("choose"))bridge++;
  new Analyzer<>(new BasicVerifier()).analyze(n.name,hook);
  for(var m:n.methods)for(var i:m.instructions.toArray())if(i instanceof MethodInsnNode c&&c.name.equals(hook.name)){call++;new Analyzer<>(new BasicVerifier()).analyze(n.name,m);}
  if(bridge!=1||call!=1)throw new AssertionError("wrong exact bridge or stock target invocation");
  System.out.println("PASS released Mixin0.8.7 actual flight-wander target: one native redirect plus ASM BasicVerifier; no mount");
 }
}
