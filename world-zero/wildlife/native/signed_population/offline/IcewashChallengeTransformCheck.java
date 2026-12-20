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
final class IcewashChallengeTransformCheck {
    private static final String CLASS="com.cobblemon.mod.common.net.serverhandling.ChallengeHandler";
    private static final String RESULT="com/cobblemon/mod/common/battles/BattleStartResult";
    private static final String CALLBACK="(Lkotlin/jvm/functions/Function1;)L"+RESULT+";";
    private static final String HANDLE="(Lcom/cobblemon/mod/common/net/messages/server/BattleChallengePacket;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/class_3222;)V";
    private static final String BRIDGE="origins/population/signed/IcewashNaturalChallenge";
    private static final String CONFIG="origins.icewash-challenge.offline-test.mixins.json";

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
    private static MethodNode handle(ClassNode node){
        return node.methods.stream().filter(m->m.name.equals("handle")&&m.desc.equals(HANDLE))
            .reduce((a,b)->{throw new AssertionError("multiple typed challenge handles");}).orElseThrow();
    }
    private static boolean callback(MethodInsnNode call,String name){
        return call.owner.equals(RESULT)&&call.name.equals(name)&&call.desc.equals(CALLBACK);
    }
    private static String sha(byte[] b)throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    public static void main(String[] args)throws Exception {
        if(args.length!=2||(!args[0].equals("exact")&&!args[0].equals("missing")&&!args[0].equals("duplicate")))
            throw new IllegalArgumentException("exact|missing|duplicate and transformed file");
        var loader=IcewashChallengeTransformCheck.class.getClassLoader();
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
        if(original==null)throw new AssertionError("missing Cobblemon ChallengeHandler bytes");
        if(!args[0].equals("exact")){
            boolean missing=args[0].equals("missing");
            var mutated=read(original);
            var typed=handle(mutated);
            int changed=0;
            for(var insn:typed.instructions.toArray())if(insn instanceof MethodInsnNode call
                    &&callback(call,missing?"ifSuccessful":"ifErrored")){
                call.name=missing?"originsMissingSuccess":"ifSuccessful";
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
                        System.out.println("required Icewash redirect rejected "+args[0]+" Cobblemon target");
                        return;
                    }
                }
                throw denied;
            }
            throw new AssertionError("invalid site accepted: "+args[0]);
        }
        byte[] transformed=transformer.transformClass(environment,CLASS,original);
        var model=read(transformed);
        var exact=handle(model);
        int success=0,error=0,redirect=0,builder=0;
        String merged=null;
        for(var insn:exact.instructions){
            if(!(insn instanceof MethodInsnNode call))continue;
            if(callback(call,"ifSuccessful"))success++;
            if(callback(call,"ifErrored"))error++;
            if(call.owner.endsWith("/BattleBuilder")&&call.name.equals("pve$default"))builder++;
            if(call.owner.equals(model.name)&&call.name.startsWith("redirect$")
                    &&call.name.endsWith("$origins$observeExistingChallenge")){
                if(builder!=1||error!=0)throw new AssertionError("redirect moved outside native success site");
                redirect++;merged=call.name;
            }
        }
        if(success!=0||redirect!=1||builder!=1||error!=1)throw new AssertionError("not exact native success-only redirect");
        final String m=merged;
        MethodNode mergedBody=model.methods.stream().filter(fn->fn.name.equals(m)).findFirst().orElseThrow();
        int originalCalls=0,proofCalls=0;
        for(var insn:mergedBody.instructions)if(insn instanceof MethodInsnNode call){
            if(callback(call,"ifSuccessful")&&proofCalls==0)originalCalls++;
            else if(call.owner.equals(BRIDGE)&&call.name.equals("afterNativeSuccess")&&originalCalls==1)proofCalls++;
            else throw new AssertionError("unexpected call or order in merged redirect");
        }
        if(originalCalls!=1||proofCalls!=1)throw new AssertionError("native callback and passive proof must each run once");
        new Analyzer<>(new BasicVerifier()).analyze(model.name,exact);
        new Analyzer<>(new BasicVerifier()).analyze(model.name,mergedBody);
        Files.write(Path.of(args[1]),transformed);
        System.out.println("exact offline Cobblemon success redirect preserves builder and error paths; before="+sha(original)+" after="+sha(transformed));
    }
}
