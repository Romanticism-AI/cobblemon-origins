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
public final class TaillowIncomingTransformCheck{
    static final String CLASS="net.minecraft.class_1657";
    static final String VARS="(Lnet/minecraft/class_1282;F)V", OWNER=CLASS.replace('.','/');
    static final String CONFIG="origins.taillow-incoming.private.mixins.json",BRIDGE="origins/partybond/root/PrivateTaillowIncomingHook";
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
        String mode=args[0];var l=TaillowIncomingTransformCheck.class.getClassLoader();var original=bytes(l,CLASS);
        check(original!=null&&sha(original).equals("375e7691940b1b0d39539caa0b6379f5493aeb347dcd803f3048433bd90047e1"),"unreviewed original player bytes");
        var originalModel=model(original);
        var method=find(originalModel,"method_6074",VARS);
        check(opcode(method,Opcodes.RETURN)==3,"unexpected stock exits");
        check(calls(method,OWNER,"method_6132","(Lnet/minecraft/class_1282;F)F")==1
            &&calls(method,OWNER,"method_6036","(Lnet/minecraft/class_1282;F)F")==1
            &&calls(method,OWNER,"method_6067","()F")==2&&calls(method,OWNER,"method_6033","(F)V")==1,"stock damage shape changed");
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
        if(mode.equals("missing")||mode.equals("extra-return")){
            if(mode.equals("missing"))method.name="originsMissingDamage";
            else method.instructions.add(new InsnNode(Opcodes.RETURN));
            var out=new ClassWriter(0);originalModel.accept(out);
            try{transformer.transformClass(env,CLASS,out.toByteArray());}
            catch(Error rejected){
                for(Throwable x=rejected;x!=null;x=x.getCause()){
                    var n=x.getClass().getName();var m=String.valueOf(x.getMessage());
                    if(n.startsWith("org.spongepowered.asm.mixin.injection.")&&(m.contains("could not find any targets")
                        ||m.contains("exceeded the maximum")||m.contains("4 succeeded")||m.contains("(4/3)"))){
                        System.out.println("PASS missing or extra raw damage callback rejected: "+mode);return;
                    }
                }
                throw rejected;
            }
            throw new AssertionError("accepted unreviewed damage target "+mode);
        }
        var transformed=transformer.transformClass(env,CLASS,original);
        if(mode.equals("unmounted")){
            check(java.util.Arrays.equals(original,transformed),"base mount changed default player class");
            System.out.println("PASS unmounted PlayerEntity byte exact: "+sha(original));return;
        }
        var n=model(transformed);var applied=find(n,"method_6074",VARS);
        int enter=-1,firstAbsorption=-1,effects=-1,armor=-1,health=-1,finishes=0,index=0;
        String enterName=null,finishName=null;
        for(var m:n.methods){
            if(calls(m,BRIDGE,"head","(Lnet/minecraft/class_1657;Lnet/minecraft/class_1282;F)V")==1)enterName=m.name;
            if(calls(m,BRIDGE,"finish","(Lnet/minecraft/class_1657;Lnet/minecraft/class_1282;)V")==1)finishName=m.name;
        }
        check(enterName!=null&&finishName!=null,"missing exact observer bridge implementations");
        for(var op:applied.instructions){
            if(op instanceof MethodInsnNode call&&call.owner.equals(OWNER)){
                if(call.name.equals(enterName)){check(enter<0,"duplicated entry");enter=index;}
                if(call.name.equals(finishName))finishes++;
                if(call.name.equals("method_6132"))armor=index;
                if(call.name.equals("method_6036"))effects=index;
                if(call.name.equals("method_6067")&&firstAbsorption<0)firstAbsorption=index;
                if(call.name.equals("method_6033"))health=index;
            }
            if(op.getOpcode()==Opcodes.RETURN){var cursor=op.getPrevious();while(cursor!=null&&cursor.getOpcode()<0)cursor=cursor.getPrevious();
                check(cursor instanceof MethodInsnNode call&&call.owner.equals(OWNER)&&call.name.equals(finishName),"original return missing last exact observer call");}
            index++;
        }
        check(enter>=0&&enter<armor&&armor<effects&&effects<firstAbsorption&&firstAbsorption<health&&finishes==3&&opcode(applied,Opcodes.RETURN)==3
            &&calls(applied,OWNER,"method_6132",VARS.replace(")V",")F"))==1&&calls(applied,OWNER,"method_6036",VARS.replace(")V",")F"))==1
            &&calls(applied,OWNER,"method_6067","()F")==2&&calls(applied,OWNER,"method_6033","(F)V")==1,"stock native damage operation order/count changed");
        // No added write to any original local, field, return, or cancel callback.
        check(opcode(applied,Opcodes.FSTORE)==opcode(method,Opcodes.FSTORE)&&opcode(applied,Opcodes.PUTFIELD)==opcode(method,Opcodes.PUTFIELD),"observer changed original write instructions");
        for(var m:n.methods)if(m.name.equals(enterName)||m.name.equals(finishName))
            for(var op:m.instructions)if(op instanceof MethodInsnNode call)check(call.owner.equals(BRIDGE),"observer helper contains additional non-witness call");
        new Analyzer<>(new BasicVerifier()).analyze(OWNER,applied);
                int normalized=0;
        for(var m:n.methods)for(var ann:java.util.Arrays.asList(m.visibleAnnotations,m.invisibleAnnotations)){
            if(ann==null)continue;
            for(var tag:ann)if(tag.desc.equals("Lorg/spongepowered/asm/mixin/transformer/meta/MixinMerged;")&&tag.values!=null)
                for(int a=0;a+1<tag.values.size();a+=2)if(tag.values.get(a).equals("sessionId")){
                    tag.values.set(a+1,"origins-private-transform-reviewed");normalized++;
                }
        }
        check(normalized>=2,"required Mixin runtime session metadata unavailable");
        var stable=new ClassWriter(0);n.accept(stable);
        String normalizedSha=sha(stable.toByteArray());
        check(normalizedSha.equals("b414c5a39e4ef7668ea0a41a3a663925614c3933de7ebd19b1a1952d151bb6f9"),"unreviewed normalized observer transform");

        System.out.println("PASS exact noncanceling HEAD + all 3 original RETURN observer calls: "+sha(original)
            +" -> "+sha(transformed)+" (raw); normalized runtime session SHA "+normalizedSha);
    }
}
