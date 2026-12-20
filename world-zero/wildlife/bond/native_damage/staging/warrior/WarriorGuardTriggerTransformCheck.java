package origins.partybond.root;
import java.io.IOException;
import java.lang.reflect.Proxy;
import java.security.MessageDigest;
import java.util.HashMap;
import java.util.HexFormat;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.FabricLauncher;
import net.fabricmc.loader.impl.launch.FabricLauncherBase;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.Analyzer;
import org.objectweb.asm.tree.analysis.BasicVerifier;
import org.spongepowered.asm.launch.MixinBootstrap;
import org.spongepowered.asm.mixin.MixinEnvironment;
import org.spongepowered.asm.mixin.Mixins;
import org.spongepowered.asm.mixin.transformer.IMixinTransformer;

/** Real offline Mixin application to official remapped bytes. Refuses changed target multiplicity; never defines game class. */
public final class WarriorGuardTriggerTransformCheck{
    static final String CLASS="net.minecraft.class_3153";
    static final String SET="(Lnet/minecraft/class_2168;Lnet/minecraft/class_3222;Lnet/minecraft/class_266;I)I";
    static final String REG="(Lcom/mojang/brigadier/CommandDispatcher;)V";
    static final String LOCK="(Lnet/minecraft/class_269;Lnet/minecraft/class_9015;Lnet/minecraft/class_266;)Lnet/minecraft/class_9014;";
    static final String BRIDGE="origins/partybond/root/PrivateWarriorGuardTrigger";
    static final String CONFIG="origins.warrior-guard-trigger.private.mixins.json";
    static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
    static byte[] bytes(ClassLoader l,String n)throws IOException{
        try(var in=l.getResourceAsStream(n.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
    }
    static ClassNode model(byte[] bytes){var n=new ClassNode();new ClassReader(bytes).accept(n,0);return n;}
    static MethodNode find(ClassNode n,String name,String desc){
        return n.methods.stream().filter(m->m.name.equals(name)&&m.desc.equals(desc)).reduce((a,b)->{
            throw new AssertionError("duplicate method "+name);}).orElseThrow();
    }
    static long opcode(MethodNode n,int opcode){
        return java.util.Arrays.stream(n.instructions.toArray()).filter(i->i.getOpcode()==opcode).count();
    }
    static int calls(MethodNode m,String owner,String name,String desc){
        int count=0;for(var n:m.instructions)if(n instanceof MethodInsnNode i&&i.owner.equals(owner)&&i.name.equals(name)&&i.desc.equals(desc))count++;
        return count;
    }
    static String sha(byte[] bytes)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));}

    public static void main(String[] args)throws Exception{
        if(args.length!=1||!java.util.Set.of("exact","missing","duplicate","unmounted").contains(args[0]))
            throw new IllegalArgumentException("exact|missing|duplicate|unmounted");
        String mode=args[0];var l=WarriorGuardTriggerTransformCheck.class.getClassLoader();var original=bytes(l,CLASS);
        check(original!=null,"missing original TriggerCommand");
        var originalModel=model(original);
        var set=find(originalModel,"method_13820",SET);
        var reg=find(originalModel,"method_13813",REG);
        var lock=find(originalModel,"method_13821",LOCK);
        check(opcode(set,Opcodes.IRETURN)==1&&opcode(reg,Opcodes.RETURN)==1,"original returns changed");
        check(calls(set,originalModel.name,"method_13821",LOCK)==1
            &&calls(set,"net/minecraft/class_9014","method_55410","(I)V")==1
            &&calls(lock,"net/minecraft/class_9013","method_1131","()Z")==1
            &&calls(lock,"net/minecraft/class_9014","method_55418","()V")==1,"native SET/token lock path changed");
        var props=FabricLauncherBase.class.getDeclaredMethod("setProperties",java.util.Map.class);
        props.setAccessible(true);props.invoke(null,new HashMap<>());
        FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},
            (self,m,p)->switch(m.getName()){
             case "getEnvironmentType" -> EnvType.SERVER;
             case "getTargetClassLoader" -> l;
             case "isDevelopment","isClassLoaded" -> false;
             case "getResourceAsStream" -> l.getResourceAsStream((String)p[0]);
             case "getClassByteArray" -> bytes(l,(String)p[0]);
             default -> throw new UnsupportedOperationException(m.getName());
            }));
        MixinBootstrap.init();
        var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        if(!mode.equals("unmounted"))Mixins.addConfiguration(CONFIG);
        var finish=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");
        finish.setAccessible(true);finish.invoke(null);
        var transformer=(IMixinTransformer)env.getActiveTransformer();
        check(transformer!=null,"missing official transformer");
        if(mode.equals("missing")||mode.equals("duplicate")){
            if(mode.equals("missing"))set.name="originsMissingTriggerSet";
            else{set.instructions.add(new InsnNode(Opcodes.ICONST_1));set.instructions.add(new InsnNode(Opcodes.IRETURN));}
            var writer=new ClassWriter(0);originalModel.accept(writer);
            try{
                transformer.transformClass(env,CLASS,writer.toByteArray());
            }catch(Error denied){
                for(Throwable p=denied;p!=null;p=p.getCause()){
                    String n=p.getClass().getName(),msg=String.valueOf(p.getMessage());
                    if(n.startsWith("org.spongepowered.asm.mixin.injection.")
                        &&(mode.equals("missing")?msg.contains("could not find any targets")||msg.contains("(0/1) succeeded"):
                            msg.contains("(2/1) succeeded")||msg.contains("2 succeeded of 1 allowed"))){
                        System.out.println("PASS required Vanilla /trigger SET mutation rejected: "+mode);return;
                    }
                }
                throw denied;
            }
            throw new AssertionError("invalid target accepted "+mode);
        }
        byte[] transformed=transformer.transformClass(env,CLASS,original);
        if(mode.equals("unmounted")){
            check(java.util.Arrays.equals(transformed,original),"unmounted changed class bytes");
            System.out.println("PASS unmounted Vanilla SET byte-exact: "+sha(original));return;
        }
        var n=model(transformed);var newSet=find(n,"method_13820",SET);var newReg=find(n,"method_13813",REG);
        MethodNode mergedSet=null,mergedReg=null;int ns=0,nr=0;
        for(var x:n.methods){
            if(calls(x,BRIDGE,"observedVanillaSet","(Lnet/minecraft/class_2168;Lnet/minecraft/class_3222;Lnet/minecraft/class_266;II)V")==1){
                mergedSet=x;ns++;
            }
            if(calls(x,BRIDGE,"observedVanillaCommandRegistration","()V")==1){mergedReg=x;nr++;}
            check(calls(x,"org/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable","setReturnValue","(Ljava/lang/Object;)V")==0,
                  "cancellable result rewrite");
        }
        check(ns==1&&nr==1,"private bridge target count changed");
        check(calls(newSet,n.name,mergedSet.name,mergedSet.desc)==1&&calls(newReg,n.name,mergedReg.name,mergedReg.desc)==1
              &&calls(newSet,n.name,"method_13821",LOCK)==1&&calls(newSet,"net/minecraft/class_9014","method_55410","(I)V")==1
              &&opcode(newSet,Opcodes.IRETURN)==1&&opcode(newReg,Opcodes.RETURN)==1,"Vanilla lock/write or appended observer changed");
        boolean written=false;
        for(var i:newSet.instructions)if(i instanceof MethodInsnNode c){
            if(c.name.equals("method_55410")&&c.owner.equals("net/minecraft/class_9014"))written=true;
            if(c.name.equals(mergedSet.name)&&c.owner.equals(n.name))check(written,"observer precedes vanilla SET");
        }
        new Analyzer<>(new BasicVerifier()).analyze(n.name,newSet);
        new Analyzer<>(new BasicVerifier()).analyze(n.name,newReg);
        new Analyzer<>(new BasicVerifier()).analyze(n.name,mergedSet);
        new Analyzer<>(new BasicVerifier()).analyze(n.name,mergedReg);
        System.out.printf("PASS real Mixin appends exactly one normal-return /trigger observer and registration witness: %s -> %s%n",
                          sha(original),sha(transformed));
    }
}
