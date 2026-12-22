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
final class CorrectedGearDeathTransformCheck{
 record Target(String cls,String marker,Map<String,Set<String>> methods){}
 static byte[] bytes(ClassLoader l,String dotted)throws IOException{try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}}
 public static void main(String[] args)throws Exception{
  var l=CorrectedGearDeathTransformCheck.class.getClassLoader();var props=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);props.setAccessible(true);props.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());}));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);Mixins.addConfiguration("origins.corrected-gear-death.offline-test.mixins.json");
  var done=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");done.setAccessible(true);done.invoke(null);var transformer=(IMixinTransformer)env.getActiveTransformer();
  var targets=List.of(new Target("class_1661","DeathInventoryMounted",Map.of("method_7388()V",Set.of("dropHead","retainDrop","retainClear","dropReturn"))),
   new Target("class_1657","DeathActorMounted",Map.of("method_16078()V",Set.of("deathHead","deathReturn"))),
   new Target("class_3222","DeathCopyMounted",Map.of("method_14203(Lnet/minecraft/class_3222;Z)V",Set.of("copyReturn"))),
   new Target("class_3244","DeathRespawnMounted",Map.of("method_12068(Lnet/minecraft/class_2799;)V",Set.of("denyRespawn"))),
   new Target("class_3324","DeathManagerMounted",Map.of("method_14556(Lnet/minecraft/class_3222;ZLnet/minecraft/class_1297$class_5529;)Lnet/minecraft/class_3222;",Set.of("denyRespawn","managerReturn"),"method_14577(Lnet/minecraft/class_3222;)V",Set.of("denySave"))));
  int checked=0;
  for(var target:targets){String cls="net.minecraft."+target.cls;var node=new ClassNode();new ClassReader(transformer.transformClass(env,cls,bytes(l,cls))).accept(node,0);
   if(!node.interfaces.contains("origins/equipment/CorrectedGearDeathRetention$"+target.marker))throw new AssertionError("missing transformed "+target.marker);
   for(var entry:target.methods.entrySet()){var method=node.methods.stream().filter(m->(m.name+m.desc).equals(entry.getKey())).findFirst().orElseThrow();var calls=new HashMap<String,Integer>();boolean thread=false;
    for(var i:method.instructions)if(i instanceof MethodInsnNode c){if(c.owner.equals("net/minecraft/class_2600")&&c.name.equals("method_11073"))thread=true;if(!c.owner.equals(node.name)||!(c.name.startsWith("handler$")||c.name.startsWith("redirect$")))continue;
      var body=node.methods.stream().filter(m->m.name.equals(c.name)&&m.desc.equals(c.desc)).findFirst().orElseThrow();for(var j:body.instructions)if(j instanceof MethodInsnNode h&&h.owner.equals("origins/equipment/CorrectedGearDeathRetention")){calls.merge(h.name,1,Integer::sum);if(target.cls.equals("class_3244")&&!thread)throw new AssertionError("respawn before thread force");}
      new Analyzer<>(new BasicVerifier()).analyze(node.name,body);
    }
    if(!calls.keySet().equals(entry.getValue())||calls.values().stream().anyMatch(v->v!=1))throw new AssertionError("wrong native death hook "+target.cls+" "+calls);checked+=calls.size();new Analyzer<>(new BasicVerifier()).analyze(node.name,method);
   }
  }
  System.out.println("PASS "+checked+" actual exact Mixin death hooks (5 target classes), drop+clear paired, native respawn after thread and save guard; offline only");
 }
}
