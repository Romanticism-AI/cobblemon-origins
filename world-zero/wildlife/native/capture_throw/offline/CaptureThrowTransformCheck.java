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
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.InsnNode;
import org.objectweb.asm.tree.VarInsnNode;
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
final class CaptureThrowTransformCheck {
    private static final String CLASS="com.cobblemon.mod.common.item.PokeBallItem";
    private static final String BRIDGE="origins/nativeproof/capturethrow/CaptureThrowWitness";
    private static final String CONFIG="origins.capture-throw.offline-test.mixins.json";
    private record Site(String method,String desc,String owner,String call,String callDesc,String suffix,String observer){}
    private static final Site LAUNCH=new Site("throwPokeBall","(Lnet/minecraft/class_1937;Lnet/minecraft/class_3222;)V",
        "net/minecraft/class_1937","method_8649","(Lnet/minecraft/class_1297;)Z","witnessLaunch","launched");
    private static final Site DEBIT=new Site("method_7836",
        "(Lnet/minecraft/class_1937;Lnet/minecraft/class_1657;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1271;",
        "net/minecraft/class_1799","method_57008","(ILnet/minecraft/class_1309;)V","witnessDebit","debited");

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
    private static MethodNode method(ClassNode node,Site site){
        return node.methods.stream().filter(m->m.name.equals(site.method)&&m.desc.equals(site.desc))
            .reduce((a,b)->{throw new AssertionError("multiple capture methods");}).orElseThrow();
    }
    private static boolean nativeCall(MethodInsnNode call,Site site){
        return call.owner.equals(site.owner)&&call.name.equals(site.call)&&call.desc.equals(site.callDesc);
    }
    private static String sha(byte[] b)throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    public static void main(String[] args)throws Exception {
        if(args.length!=2||!java.util.Set.of("exact","missing-launch","missing-debit","duplicate-launch","duplicate-debit").contains(args[0]))
            throw new IllegalArgumentException("exact or missing/duplicate launch/debit, and transformed file");
        var loader=CaptureThrowTransformCheck.class.getClassLoader();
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
        if(original==null)throw new AssertionError("missing Cobblemon PokeBallItem bytes");
        if(!args[0].equals("exact")){
            boolean missing=args[0].startsWith("missing");
            Site site=args[0].endsWith("launch")?LAUNCH:DEBIT;
            var mutated=read(original);
            var typed=method(mutated,site);
            int changed=0;
            for(var insn:typed.instructions.toArray())if(insn instanceof MethodInsnNode call&&nativeCall(call,site)){
                if(missing)call.name="originsMissingNative";
                else{
                    var duplication=new InsnList();
                    if(site==LAUNCH)duplication.add(new InsnNode(Opcodes.DUP2));
                    else{
                        duplication.add(new VarInsnNode(Opcodes.ALOAD,4));
                        duplication.add(new InsnNode(Opcodes.ICONST_1));
                        duplication.add(new VarInsnNode(Opcodes.ALOAD,2));
                    }
                    duplication.add(new MethodInsnNode(call.getOpcode(),call.owner,call.name,call.desc,call.itf));
                    if(site==LAUNCH)duplication.add(new InsnNode(Opcodes.POP));
                    typed.instructions.insertBefore(call,duplication);
                }
                changed++;
            }
            if(changed!=1)throw new AssertionError("not one deliberately mutated native site");
            var writer=new ClassWriter(ClassWriter.COMPUTE_MAXS);
            mutated.accept(writer);
            try{
                transformer.transformClass(environment,CLASS,writer.toByteArray());
            }catch(Error denied){
                for(Throwable p=denied;p!=null;p=p.getCause()){
                    if(p.getClass().getName().equals("org.spongepowered.asm.mixin.injection.throwables.InjectionError")
                        &&(missing?p.getMessage().contains("(0/1) succeeded"):
                            p.getMessage().contains("(2/1) succeeded")||p.getMessage().contains("2 succeeded of 1 allowed"))){
                        System.out.println("required capture throw Mixin refused "+args[0]);
                        return;
                    }
                }
                throw denied;
            }
            throw new AssertionError("invalid site accepted: "+args[0]);
        }
        byte[] transformed=transformer.transformClass(environment,CLASS,original);
        var model=read(transformed);
        for(var site:new Site[]{LAUNCH,DEBIT}){
            var exact=method(model,site);
            String merged=null;
            for(var insn:exact.instructions)if(insn instanceof MethodInsnNode call){
                if(nativeCall(call,site))throw new AssertionError("native call was not redirected");
                if(call.owner.equals(model.name)&&call.name.startsWith("redirect$")
                    &&call.name.endsWith("$origins$"+site.suffix)){
                    if(merged!=null)throw new AssertionError("duplicate redirects");
                    merged=call.name;
                }
            }
            final String name=merged;
            MethodNode body=model.methods.stream().filter(fn->fn.name.equals(name)).findFirst().orElseThrow();
            int calls=0,observers=0;
            for(var insn:body.instructions)if(insn instanceof MethodInsnNode call){
                if(nativeCall(call,site)&&observers==0)calls++;
                if(call.owner.equals(BRIDGE)&&call.name.equals(site.observer)&&calls==1)observers++;
            }
            if(calls!=1||observers!=1)throw new AssertionError("native stock action must precede a single passive witness");
            new Analyzer<>(new BasicVerifier()).analyze(model.name,exact);
            new Analyzer<>(new BasicVerifier()).analyze(model.name,body);
        }
        Files.write(Path.of(args[1]),transformed);
        System.out.println("exact capture throw Mixin preserved original spawn and debit once before observation; before="+
            sha(original)+" after="+sha(transformed));
    }
}
