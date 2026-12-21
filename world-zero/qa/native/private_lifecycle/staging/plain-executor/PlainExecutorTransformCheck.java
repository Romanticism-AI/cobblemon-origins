package origins.qa.lifecycle;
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

/** Actual pinned Mixin 0.8.7 offline transform; descriptor-only inert bridge stub, no client/player/server launch. */
public final class PlainExecutorTransformCheck{
    static final String CLASS="net.minecraft.class_3244", OWNER=CLASS.replace('.','/'), PACKET="net/minecraft/class_7472";
    static final String EXEC="method_44356", EXEC_DESC="(L"+PACKET+";)V", STOCK="method_58590", STOCK_DESC="(Ljava/lang/String;)V";
    static final String CONFIG="origins.plain-executor.private.mixins.json",BRIDGE="origins/qa/lifecycle/NativePlainExecutorWitness";
    static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
    static byte[] bytes(ClassLoader l,String n)throws IOException{
        try(var in=l.getResourceAsStream(n.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}}
    static ClassNode model(byte[] bytes){var n=new ClassNode();new ClassReader(bytes).accept(n,0);return n;}
    static MethodNode find(ClassNode n,String name,String desc){
        return n.methods.stream().filter(m->m.name.equals(name)&&m.desc.equals(desc)).reduce((a,b)->{throw new AssertionError("duplicate "+name);}).orElseThrow();}
    static long opcode(MethodNode n,int opcode){return java.util.Arrays.stream(n.instructions.toArray()).filter(i->i.getOpcode()==opcode).count();}
    static int calls(MethodNode m,String owner,String name,String desc){int count=0;for(var n:m.instructions)if(n instanceof MethodInsnNode i&&i.owner.equals(owner)&&i.name.equals(name)&&i.desc.equals(desc))count++;return count;}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    public static void main(String[] args)throws Exception{
        String mode=args[0];var l=PlainExecutorTransformCheck.class.getClassLoader();var original=bytes(l,CLASS);
        check(original!=null&&sha(original).equals("3d8dabb602b892fd340e8d31b9adcc66831cfac7e51100aa2f23f191bb9b8ed3"),"unreviewed play handler");
        var originalModel=model(original);var executor=find(originalModel,EXEC,EXEC_DESC);
        check((executor.access&Opcodes.ACC_PRIVATE)!=0&&calls(executor,OWNER,STOCK,STOCK_DESC)==1&&calls(executor,PACKET,"comp_808","()Ljava/lang/String;")==1
            &&calls(executor,OWNER,"method_43669","()V")==1&&opcode(executor,Opcodes.RETURN)==1,"stock executor shape drift");
        var network=find(originalModel,"method_43667",EXEC_DESC);int exactLambda=0;
        for(var n:network.instructions)if(n instanceof InvokeDynamicInsnNode d)for(var arg:d.bsmArgs)if(arg instanceof Handle h&&h.getOwner().equals(OWNER)&&h.getName().equals(EXEC)&&h.getDesc().equals(EXEC_DESC))exactLambda++;
        check(exactLambda==1&&calls(network,OWNER,"method_44337","(Ljava/lang/String;Ljava/lang/Runnable;)V")==1,"stock packet native queued lambda drift");
        var queued=find(originalModel,"method_44337","(Ljava/lang/String;Ljava/lang/Runnable;)V");
        check(calls(queued,OWNER,"method_43508","(Ljava/lang/String;)Z")==1&&calls(queued,"net/minecraft/server/MinecraftServer","execute","(Ljava/lang/Runnable;)V")==1
            &&calls(queued,OWNER,"method_52396","(Lnet/minecraft/class_2561;)V")==1,"stock illegal-char gate or server queue drift");
        var props=FabricLauncherBase.class.getDeclaredMethod("setProperties",java.util.Map.class);props.setAccessible(true);props.invoke(null,new HashMap<>());
        FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){
            case "getEnvironmentType"->EnvType.SERVER;
            case "getTargetClassLoader"->l;
            case "isDevelopment","isClassLoaded"->false;
            case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);
            case "getClassByteArray"->bytes(l,(String)p[0]);
            default->throw new UnsupportedOperationException(m.getName());
        }));
        MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        if(!mode.equals("unmounted"))Mixins.addConfiguration(CONFIG);
        var boot=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");boot.setAccessible(true);boot.invoke(null);
        var transformer=(IMixinTransformer)env.getActiveTransformer();check(transformer!=null,"missing actual transformer");
        if(mode.equals("missing")||mode.equals("duplicate")){
            MethodInsnNode stock=null;for(var n:executor.instructions)if(n instanceof MethodInsnNode m&&m.owner.equals(OWNER)&&m.name.equals(STOCK)&&m.desc.equals(STOCK_DESC))stock=m;
            check(stock!=null,"missing fixture target");
            if(mode.equals("missing"))stock.name="originsMissingPlainCommand";
            else{
                var extra=new InsnList();extra.add(new VarInsnNode(Opcodes.ALOAD,0));extra.add(new VarInsnNode(Opcodes.ALOAD,1));
                extra.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL,PACKET,"comp_808","()Ljava/lang/String;",false));
                extra.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL,OWNER,STOCK,STOCK_DESC,false));executor.instructions.insertBefore(stock,extra);
            }
            var out=new ClassWriter(0);originalModel.accept(out);
            try{transformer.transformClass(env,CLASS,out.toByteArray());}
            catch(Error refused){
                for(Throwable x=refused;x!=null;x=x.getCause()){
                    var n=x.getClass().getName();var m=String.valueOf(x.getMessage());
                    if(n.startsWith("org.spongepowered.asm.mixin.injection.")&&(m.contains("0 succeeded")||m.contains("could not find any targets")||m.contains("exceeded the maximum")||m.contains("2 succeeded")||m.contains("(0/1)")||m.contains("(2/1)"))){
                        System.out.println("PASS required exact single native plain invocation refused "+mode);return;}}
                throw refused;}
            throw new AssertionError("unreviewed command invocation accepted "+mode);}
        var transformed=transformer.transformClass(env,CLASS,original);
        if(mode.equals("unmounted")){
            check(java.util.Arrays.equals(original,transformed),"default unmounted class bytes changed");
            System.out.println("PASS unmounted play handler byte exact: "+sha(original));return;}
        var n=model(transformed);var applied=find(n,EXEC,EXEC_DESC);String merged=null;
        for(var m:n.methods)if(calls(m,BRIDGE,"observe","(L"+OWNER+";L"+PACKET+";)V")==1){
            check(merged==null&&m.name.contains("origins$plainExecutorWitness"),"duplicate or wrong merged observer");merged=m.name;
            check(calls(m,"org/spongepowered/asm/mixin/injection/callback/CallbackInfo","cancel","()V")==0&&calls(m,OWNER,STOCK,STOCK_DESC)==0,"observer cancels or executes stock command");}
        check(merged!=null,"missing exact merged observer");
        int hook=-1,stock=-1,entry=-1,spam=-1,index=0;
        for(var op:applied.instructions){
            if(op instanceof MethodInsnNode c){
                if(c.owner.equals(OWNER)&&c.name.equals(merged)){check(hook<0,"duplicate native observer call");hook=index;}
                if(c.owner.equals(OWNER)&&c.name.equals(STOCK)){check(stock<0,"duplicate stock command");stock=index;}
                if(c.owner.equals(PACKET)&&c.name.equals("comp_808"))entry=index;
                if(c.owner.equals(OWNER)&&c.name.equals("method_43669"))spam=index;
            }index++;}
        check(entry>=0&&entry<hook&&hook<stock&&stock<spam&&calls(applied,OWNER,STOCK,STOCK_DESC)==1&&opcode(applied,Opcodes.RETURN)==1,
            "actual stock command shape/order drift");
        check(calls(find(n,"method_43667",EXEC_DESC),OWNER,"method_44337","(Ljava/lang/String;Ljava/lang/Runnable;)V")==1,"native queue changed");
        new Analyzer<>(new BasicVerifier()).analyze(OWNER,applied);
        int norm=0;for(var m:n.methods)for(var annotations:java.util.Arrays.asList(m.visibleAnnotations,m.invisibleAnnotations)){
            if(annotations==null)continue;
            for(var tag:annotations)if(tag.desc.equals("Lorg/spongepowered/asm/mixin/transformer/meta/MixinMerged;")&&tag.values!=null)
                for(int i=0;i+1<tag.values.size();i+=2)if(tag.values.get(i).equals("sessionId")){tag.values.set(i+1,"origins-private-transform-reviewed");norm++;}}
        check(norm==1,"unexpected merged runtime session count "+norm);var stable=new ClassWriter(0);n.accept(stable);
        var normalized=sha(stable.toByteArray());
        check(normalized.equals("f0653ef8abe64afea2ec30ef951cf9ad99ef2ef45e5c51e11e110a4214df33eb"),"unreviewed normalized plain executor transform");
        System.out.println("PASS exactly one noncanceling native observer before stock command, validated original queued lambda, stock spam bookkeeping retained; normalized SHA "+normalized);
    }
}
