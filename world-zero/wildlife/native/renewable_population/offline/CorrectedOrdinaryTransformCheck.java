import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.Path;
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
/** Test-only exact released Mixin transform. No target class loading or server. */
final class CorrectedOrdinaryTransformCheck {
    private static final String ROOT="com.cobblemon.mod.common.";
    private static byte[] bytes(ClassLoader l,String dotted)throws Exception{
        try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
    }
    public static void main(String[] args)throws Exception{
        var loader=CorrectedOrdinaryTransformCheck.class.getClassLoader();
        var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);
        properties.setAccessible(true);properties.invoke(null,new HashMap<>());
        FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(loader,new Class<?>[]{FabricLauncher.class},
            (self,method,p)->switch(method.getName()){
                case "getEnvironmentType" -> EnvType.SERVER;
                case "getTargetClassLoader" -> loader;
                case "isDevelopment","isClassLoaded" -> false;
                case "getResourceAsStream" -> loader.getResourceAsStream((String)p[0]);
                case "getClassByteArray" -> bytes(loader,(String)p[0]);
                default -> throw new UnsupportedOperationException(method.getName());
            }));
        MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        Mixins.addConfiguration("origins.corrected-ordinary.offline-test.mixins.json");
        var finish=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");finish.setAccessible(true);finish.invoke(null);
        var transform=(IMixinTransformer)env.getActiveTransformer();
        for(var entry:Map.of("com.cobblemon.mod.common.net.serverhandling.ChallengeHandler",List.of("correctedFirst","correctedReject"),"net.minecraft.class_3218",List.of("correctedFlush")).entrySet()){
          String name=entry.getKey();var out=transform.transformClass(env,name,bytes(loader,name));var result=new ClassNode();new ClassReader(out).accept(result,0);
          String marker=name.equals("net.minecraft.class_3218")?"origins/nativeproof/CorrectedOrdinarySaveBoundary$SaveMounted":"origins/nativeproof/CorrectedOrdinaryFirstEngagementHost$GateMounted";
          if(!result.interfaces.contains(marker))throw new AssertionError("missing "+marker);
          for(var suffix:entry.getValue()){
            var found=result.methods.stream().filter(m->m.name.endsWith("$origins$"+suffix)).toList();if(found.size()!=1)throw new AssertionError("missing "+suffix);
            var hook=found.getFirst();int bridges=0;for(var insn:hook.instructions.toArray())if(insn instanceof MethodInsnNode c&&(c.owner.equals("origins/nativeproof/CorrectedOrdinaryFirstEngagementHost")||c.owner.equals("origins/nativeproof/CorrectedOrdinarySaveBoundary")))bridges++;
            if(bridges!=1)throw new AssertionError("bridge "+suffix);new Analyzer<>(new BasicVerifier()).analyze(result.name,hook);
            int nativeCalls=0;for(var m:result.methods)for(var insn:m.instructions.toArray())if(insn instanceof MethodInsnNode c&&c.name.equals(hook.name)){nativeCalls++;new Analyzer<>(new BasicVerifier()).analyze(result.name,m);}
            if(nativeCalls<1||nativeCalls>2)throw new AssertionError("native calls "+suffix+" "+nativeCalls);
          }
          if(args.length==1){var path=Path.of(args[0]).resolve(result.name+".class");Files.createDirectories(path.getParent());Files.write(path,out);}
          System.out.println("PASS actual offline corrected ordinary transform "+name+" "+entry.getValue());
        }
    }
}
