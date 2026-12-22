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

/** Actual Mixin 0.8.7 offline transform; inert bridge only, no player/server boot. */
public final class WhiteSealApplicationTransformCheck{
    static final String CLASS="net.minecraft.class_1309";
    static final String VARS="(Lnet/minecraft/class_1293;Lnet/minecraft/class_1297;)Z", OWNER=CLASS.replace('.','/');
    static final String CONFIG="origins.white-seal.private.mixins.json",BRIDGE="origins/partybond/root/PrivateWhiteSealHook";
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
        String mode=args[0];var l=WhiteSealApplicationTransformCheck.class.getClassLoader();var original=bytes(l,CLASS);
        check(original!=null&&sha(original).equals("6e3113246f93c0a2110c81257c8ecae8f03c11dbfc54719d54b5f5b0161ca533"),"unreviewed original LivingEntity bytes");
        var originalModel=model(original);
        var method=find(originalModel,"method_37222",VARS);
        check(opcode(method,Opcodes.IRETURN)==2,"unexpected stock exits");
        check(calls(method,OWNER,"method_6049","(Lnet/minecraft/class_1293;)Z")==1
            &&calls(method,"net/minecraft/class_1293","method_5590","(Lnet/minecraft/class_1293;)Z")==1
            &&calls(method,"java/util/Map","put","(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;")==1,"stock effect application shape changed");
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
        if(mode.equals("missing")){
            method.name="originsMissingApplication";var out=new ClassWriter(0);originalModel.accept(out);
            try{transformer.transformClass(env,CLASS,out.toByteArray());}
            catch(Error rejected){for(Throwable x=rejected;x!=null;x=x.getCause()){
                var name=x.getClass().getName();var msg=String.valueOf(x.getMessage());
                if(name.startsWith("org.spongepowered.asm.mixin.injection.")&&msg.contains("could not find any targets")){
                    System.out.println("PASS missing exact Slowness application target rejected");return;}}
                throw rejected;}
            throw new AssertionError("accepted missing exact application target");}
        var transformed=transformer.transformClass(env,CLASS,original);
        if(mode.equals("unmounted")){check(java.util.Arrays.equals(original,transformed),"base mount changed original LivingEntity class");System.out.println("PASS unmounted LivingEntity byte exact: "+sha(original));return;}
        var n=model(transformed);var applied=find(n,"method_37222",VARS);String helper=null;
        String callback="org/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable";
        for(var m:n.methods)if(calls(m,BRIDGE,"block","(Lnet/minecraft/class_1309;Lnet/minecraft/class_1293;Lnet/minecraft/class_1297;)Z")==1){
            check(helper==null,"duplicate White Seal helper");helper=m.name;
            check(calls(m,callback,"setReturnValue","(Ljava/lang/Object;)V")==1
                &&calls(m,"java/lang/Boolean","valueOf","(Z)Ljava/lang/Boolean;")==1,"nonexact cancellation result");
            for(var op:m.instructions)if(op instanceof MethodInsnNode call)check(call.owner.equals(BRIDGE)||call.owner.equals(callback)||call.owner.equals("java/lang/Boolean"),"unexpected helper call");}
        check(helper!=null,"missing actual White Seal native hook");
        int enter=-1,cancelCheck=-1,earlyReturn=-1,stockCheck=-1,stockApply=-1,stockPut=-1,count=0,index=0;
        for(var op:applied.instructions){
            if(op instanceof MethodInsnNode c){if(c.owner.equals(OWNER)&&c.name.equals(helper)){check(enter<0,"duplicate application hook");enter=index;count++;}
                if(c.name.equals("isCancelled"))cancelCheck=index;if(c.name.equals("getReturnValueZ"))earlyReturn=index;
                if(c.name.equals("method_6049"))stockCheck=index;if(c.name.equals("method_5590"))stockApply=index;if(c.owner.equals("java/util/Map")&&c.name.equals("put"))stockPut=index;}
            index++;}
        check(count==1&&enter>=0&&enter<cancelCheck&&cancelCheck<earlyReturn&&earlyReturn<stockCheck&&stockCheck<stockPut&&stockPut<stockApply&&opcode(applied,Opcodes.IRETURN)==3,"exact cancellation before original stock application drift");
        check(calls(applied,OWNER,"method_6049","(Lnet/minecraft/class_1293;)Z")==1
            &&calls(applied,"net/minecraft/class_1293","method_5590","(Lnet/minecraft/class_1293;)Z")==1
            &&calls(applied,"java/util/Map","put","(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;")==1,"original stock effect path changed");
        check(opcode(applied,Opcodes.PUTFIELD)==opcode(method,Opcodes.PUTFIELD),"unexpected added native field write");
        new Analyzer<>(new BasicVerifier()).analyze(OWNER,applied);
        int normalized=0;
        for(var m:n.methods)for(var ann:java.util.Arrays.asList(m.visibleAnnotations,m.invisibleAnnotations)){
            if(ann==null)continue;for(var tag:ann)if(tag.desc.equals("Lorg/spongepowered/asm/mixin/transformer/meta/MixinMerged;")&&tag.values!=null)
                for(int a=0;a+1<tag.values.size();a+=2)if(tag.values.get(a).equals("sessionId")){tag.values.set(a+1,"origins-private-transform-reviewed");normalized++;}}
        check(normalized>=1,"required actual Mixin metadata unavailable");var stable=new ClassWriter(0);n.accept(stable);
        String normalizedSha=sha(stable.toByteArray());
        check(normalizedSha.equals("632d1621cbb32073901bf15b190cfed32ff65ea851d70bcf314c0a03cc912c97"),"unreviewed normalized White Seal transform");
        System.out.println("PASS exact cancellable HEAD before stock Slowness application, ASM verifier: "+sha(original)+" -> "+sha(transformed)+" (raw); normalized "+normalizedSha);
    }
}
