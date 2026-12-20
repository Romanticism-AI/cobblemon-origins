import java.io.IOException;
import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HashMap;
import java.util.HexFormat;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.FabricLauncher;
import net.fabricmc.loader.impl.launch.FabricLauncherBase;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.transformer.IMixinTransformer;

/** Byte arrays only: no Knot.init/game provider/bootstrap, game-class loading or server. */
final class HunterPrimaryTransformCheck {
    private static final String CLASS="net.minecraft.class_1657";
    private static final String ENTITY="net/minecraft/class_1297";
    private static final String LIVING="net/minecraft/class_1309";
    private static final String DAMAGE="(Lnet/minecraft/class_1282;F)Z";
    private static final String ATTACK="(Lnet/minecraft/class_1297;)V";
    private static final String REDIRECT="(Lnet/minecraft/class_1297;Lnet/minecraft/class_1282;F)Z";
    private static final String BRIDGE="origins/partybond/root/HunterVanillaPrimaryBridge";
    private static final String CONFIG="origins.hunter-primary.private.mixins.json";

    private static byte[] bytes(ClassLoader loader,String dotted)throws IOException {
        try(var in=loader.getResourceAsStream(dotted.replace('.','/')+".class")){
            return in==null?null:in.readAllBytes();
        }
    }
    private static ClassNode read(byte[] bytes){
        var node=new ClassNode();
        new ClassReader(bytes).accept(node,0);
        return node;
    }
    private static MethodNode attack(ClassNode node){
        return node.methods.stream().filter(m->m.name.equals("method_7324")&&m.desc.equals(ATTACK))
            .reduce((a,b)->{throw new AssertionError("multiple attack methods");}).orElseThrow();
    }
    private static boolean damage(MethodInsnNode call,String owner){
        return call.owner.equals(owner)&&call.name.equals("method_5643")&&call.desc.equals(DAMAGE);
    }
    private static String sha(byte[] b)throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    public static void main(String[] args)throws Exception {
        if(args.length!=2||(!args[0].equals("exact")&&!args[0].equals("missing")&&!args[0].equals("duplicate")))
            throw new IllegalArgumentException("exact|missing|duplicate and transformed file");
        var loader=HunterPrimaryTransformCheck.class.getClassLoader();
        // Supply immutable resources and bytecode; game classes may never be loaded through this facade.
        var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",java.util.Map.class);
        properties.setAccessible(true);
        properties.invoke(null,new HashMap<>());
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
        var environment=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        Mixins.addConfiguration(CONFIG);
        var finish=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");
        finish.setAccessible(true);
        finish.invoke(null);
        var transformer=(IMixinTransformer)environment.getActiveTransformer();
        if(transformer==null)throw new AssertionError("missing exact Mixin transformer");
        byte[] original=bytes(loader,CLASS);
        if(original==null)throw new AssertionError("missing Vanilla bytes");
        if(!args[0].equals("exact")){
            boolean missing=args[0].equals("missing");
            var mutated=read(original);
            int changed=0;
            for(var insn:attack(mutated).instructions)if(insn instanceof MethodInsnNode call&&damage(call,missing?ENTITY:LIVING)){
                if(missing)call.name="originsMissingPrimary";
                else call.owner=ENTITY;
                changed++;
            }
            if(changed!=1)throw new AssertionError("not one deliberately mutated instruction");
            var writer=new ClassWriter(0);
            mutated.accept(writer);
            try{
                transformer.transformClass(environment,CLASS,writer.toByteArray());
            }catch(Error denied){
                for(Throwable p=denied;p!=null;p=p.getCause()){
                    if(p.getClass().getName().equals("org.spongepowered.asm.mixin.injection.throwables.InjectionError")
                        &&(missing?p.getMessage().contains("(0/1) succeeded"):
                            p.getMessage().contains("(2/1) succeeded")||p.getMessage().contains("2 succeeded of 1 allowed"))){
                        System.out.println("required primary redirect rejected "+args[0]+" Vanilla target");
                        return;
                    }
                }
                throw denied;
            }
            throw new AssertionError("invalid site accepted: "+args[0]);
        }
        byte[] transformed=transformer.transformClass(environment,CLASS,original);
        var model=read(transformed);
        var exact=attack(model);
        int primary=0,sweep=0,redirect=0,point=0,sweepPoint=0;
        String merged=null;
        for(var insn:exact.instructions){
            point++;
            if(!(insn instanceof MethodInsnNode call))continue;
            if(damage(call,ENTITY))primary++;
            if(damage(call,LIVING)){sweep++;sweepPoint=point;}
            if(call.owner.equals(model.name)&&call.desc.equals(REDIRECT)&&call.name.startsWith("redirect$")
                    &&call.name.endsWith("$origins$witnessPrimaryHunt")){
                if(sweepPoint!=0)throw new AssertionError("Primary redirect occurs after sweep");
                redirect++;merged=call.name;
            }
        }
        if(primary!=0||sweep!=1||redirect!=1)throw new AssertionError("not one primary redirect and untouched sweep");
        final String m=merged;
        MethodNode mergedBody=model.methods.stream().filter(fn->fn.name.equals(m)&&fn.desc.equals(REDIRECT)).findFirst().orElseThrow();
        int calls=0;
        for(var insn:mergedBody.instructions)if(insn instanceof MethodInsnNode call){
            if(!call.owner.equals(BRIDGE)||!call.name.equals("originalDamage")
                ||!call.desc.equals("(Lnet/minecraft/class_1657;Lnet/minecraft/class_1297;Lnet/minecraft/class_1282;F)Z"))
                throw new AssertionError("unexpected call in merged redirect");
            calls++;
        }
        if(calls!=1)throw new AssertionError("one exact public bridge invocation required");
        new Analyzer<>(new BasicVerifier()).analyze(model.name,exact);
        new Analyzer<>(new BasicVerifier()).analyze(model.name,mergedBody);
        Files.write(Path.of(args[1]),transformed);
        System.out.println("exact offline redirect "+m+" before untouched sweep; before="+sha(original)+" after="+sha(transformed));
    }
}
