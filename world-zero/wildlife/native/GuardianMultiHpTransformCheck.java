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

/** Test-only config and exact byte arrays; no game initialization. */
final class GuardianMultiHpTransformCheck {
    private static final String ROOT="com.cobblemon.mod.common.";
    private static byte[] bytes(ClassLoader l,String dotted)throws Exception{
        try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){
            return in==null?null:in.readAllBytes();
        }
    }
    public static void main(String[] args)throws Exception{
        var loader=GuardianMultiHpTransformCheck.class.getClassLoader();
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
        MixinBootstrap.init();
        var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        Mixins.addConfiguration("origins.guardian-multi-hp.offline-test.mixins.json");
        var finish=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");
        finish.setAccessible(true);finish.invoke(null);
        var transform=(IMixinTransformer)env.getActiveTransformer();
        for(var entry:Map.of(
            "battles.interpreter.instructions.DamageInstruction",List.of("lethal","nonlethal"),
            "battles.interpreter.instructions.HealInstruction",List.of("heal"),
            "battles.interpreter.instructions.FaintInstruction",List.of("faint"),
            "battles.dispatch.InstructionSet",List.of("invoke"),
            "pokemon.Pokemon",List.of("observe")).entrySet()){
            String dotted=ROOT+entry.getKey();
            ClassNode result=new ClassNode();new ClassReader(transform.transformClass(env,dotted,bytes(loader,dotted))).accept(result,0);
            String marker=switch(entry.getKey()){case "battles.interpreter.instructions.DamageInstruction"->"DamageMounted";case "battles.interpreter.instructions.HealInstruction"->"HealMounted";case "battles.interpreter.instructions.FaintInstruction"->"FaintMounted";case "battles.dispatch.InstructionSet"->"InstructionMounted";case "pokemon.Pokemon"->"SetterMounted";default->throw new AssertionError();};if(!result.interfaces.contains("origins/nativeproof/GuardianMultiHpBoundary$"+marker))throw new AssertionError("Missing actual guardian mounted marker "+marker);
            for(String suffix:entry.getValue()){
                String name="$origins$"+suffix;
                var methods=result.methods.stream().filter(m->m.name.endsWith(name)).toList();
                if(methods.size()!=1)throw new AssertionError("Missing exact injected method "+name);
                var merged=methods.getFirst();
                int bridge=0,hook=0;
                for(var insn:merged.instructions.toArray())if(insn instanceof MethodInsnNode call
                    &&call.owner.equals("origins/nativeproof/GuardianMultiHpBoundary"))bridge++;
                if(bridge!=1)throw new AssertionError("Missing single bridge "+name);
                for(var method:result.methods)for(var insn:method.instructions.toArray())
                    if(insn instanceof MethodInsnNode call&&call.owner.equals(result.name)&&call.name.equals(merged.name))hook++;
                if(hook!=1)throw new AssertionError("Expected exact one merged call "+name);
                new Analyzer<>(new BasicVerifier()).analyze(result.name,merged);
                for(var method:result.methods)if(method.instructions.iterator().hasNext()
                    &&Arrays.stream(method.instructions.toArray()).anyMatch(i->i instanceof MethodInsnNode call&&call.name.equals(merged.name)))
                    new Analyzer<>(new BasicVerifier()).analyze(result.name,method);
            }
            System.out.println("PASS exact offline Mixin transform "+dotted);
        }
    }
}
