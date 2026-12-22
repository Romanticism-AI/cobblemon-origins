import java.lang.reflect.Proxy;
import java.nio.file.*;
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
/** Exact optional native bytecode transform, never loads or runs transformed game target classes. */
final class Stage33OwnerFreezeTransformCheck {
    private static byte[] bytes(ClassLoader l,String dotted)throws Exception{
        try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
    }
    private record Method(String suffix,int calls,String bridge){}
    private record Target(String marker,List<Method> methods){}
    public static void main(String[] args)throws Exception{
        var loader=Stage33OwnerFreezeTransformCheck.class.getClassLoader();
        var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);properties.setAccessible(true);properties.invoke(null,new HashMap<>());
        FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(loader,new Class<?>[]{FabricLauncher.class},(self,method,p)->switch(method.getName()){
            case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->loader;case "isDevelopment","isClassLoaded"->false;
            case "getResourceAsStream"->loader.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(loader,(String)p[0]);default->throw new UnsupportedOperationException(method.getName());}));
        MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        Mixins.addConfiguration("origins.stage33-owner-freeze.offline-test.mixins.json");
        if(args.length==2&&args[1].equals("capture-combined"))Mixins.addConfiguration("origins.mode-capture-spawn.offline-test.mixins.json");
        var finish=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");finish.setAccessible(true);finish.invoke(null);
        var transform=(IMixinTransformer)env.getActiveTransformer();
        var targets=Map.of("net.minecraft.class_3244",new Target("PacketsMounted",List.of(new Method("denyInventoryPacket",7,"denyPacket"),
            new Method("denyUse",1,"denyUse"),new Method("denyBlockUse",1,"denyPacket"),new Method("denyAction",1,"denyPacket"))),
            "net.minecraft.class_1542",new Target("PickupMounted",List.of(new Method("denyPickup",1,"denyPickup"))),
            "net.minecraft.class_3222",new Target("DamageMounted",List.of(new Method("markDamage",1,"naturalDamage"))));
        for(var entry:targets.entrySet()){
            String dotted=entry.getKey();byte[] output=transform.transformClass(env,dotted,bytes(loader,dotted));
            var result=new ClassNode();new ClassReader(output).accept(result,0);
            if(!result.interfaces.contains("origins/qa/lifecycle/Stage33OwnerFreezeHooks$"+entry.getValue().marker))throw new AssertionError("missing transform marker "+dotted);
            for(var spec:entry.getValue().methods){
                var matches=result.methods.stream().filter(m->m.name.endsWith("$origins$"+spec.suffix)).toList();
                if(matches.size()!=1)throw new AssertionError("missing exact native hook "+spec.suffix);
                var merged=matches.getFirst();int bridge=0,hook=0;
                for(var insn:merged.instructions.toArray())if(insn instanceof MethodInsnNode call&&call.owner.equals("origins/qa/lifecycle/Stage33OwnerFreezeHooks")&&call.name.equals(spec.bridge))bridge++;
                if(bridge!=1)throw new AssertionError("missing exact owner bridge "+spec.suffix);
                for(var method:result.methods)for(var insn:method.instructions.toArray())if(insn instanceof MethodInsnNode call&&call.name.equals(merged.name)){
                    hook++;new Analyzer<>(new BasicVerifier()).analyze(result.name,method);
                }
                if(hook!=spec.calls)throw new AssertionError("wrong native call count "+spec.suffix+":"+hook);
                new Analyzer<>(new BasicVerifier()).analyze(result.name,merged);
            }
            var dest=Path.of(args[0]).resolve(result.name+".class");Files.createDirectories(dest.getParent());Files.write(dest,output);
            System.out.println("PASS exact owner freeze native transform "+dotted+" "+entry.getValue().marker);
        }
    }
}
