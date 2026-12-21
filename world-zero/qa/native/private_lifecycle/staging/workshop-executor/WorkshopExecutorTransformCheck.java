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

/** Actual isolated 32 Mixin composition transform, inert descriptor stubs, no player/command execution. */
public final class WorkshopExecutorTransformCheck{
    static final String PLAY="net.minecraft.class_3244",TRIGGER="net.minecraft.class_3153", P=PLAY.replace('.','/'),T=TRIGGER.replace('.','/'),PACKET="net/minecraft/class_7472";
    static final String EXEC="method_44356",EXEC_DESC="(L"+PACKET+";)V",STOCK="method_58590",STOCK_DESC="(Ljava/lang/String;)V";
    static final String SET="method_13820",SET_DESC="(Lnet/minecraft/class_2168;Lnet/minecraft/class_3222;Lnet/minecraft/class_266;I)I";
    static final String CONFIG="origins.workshop-executor.private.mixins.json", WITNESS="origins/qa/lifecycle/NativeWorkshopPlainWitness",PLAIN="origins/qa/lifecycle/NativePlainExecutorWitness";
    static void ok(boolean b,String why){if(!b)throw new AssertionError(why);}
    static byte[] bytes(ClassLoader l,String n)throws IOException{try(var in=l.getResourceAsStream(n.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}}
    static ClassNode model(byte[] b){var n=new ClassNode();new ClassReader(b).accept(n,0);return n;}
    static MethodNode find(ClassNode n,String name,String desc){return n.methods.stream().filter(m->m.name.equals(name)&&m.desc.equals(desc)).reduce((a,b)->{throw new AssertionError("duplicate method");}).orElseThrow();}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static int calls(MethodNode m,String o,String n,String d){int count=0;for(var x:m.instructions)if(x instanceof MethodInsnNode c&&c.owner.equals(o)&&c.name.equals(n)&&c.desc.equals(d))count++;return count;}
    static long opcode(MethodNode m,int o){return java.util.Arrays.stream(m.instructions.toArray()).filter(x->x.getOpcode()==o).count();}
    static int at(MethodNode m,String owner,String name){int i=0,found=-1;for(var x:m.instructions){if(x instanceof MethodInsnNode c&&c.owner.equals(owner)&&c.name.equals(name)){ok(found<0,"duplicate "+name);found=i;}i++;}return found;}
    static String merged(ClassNode n,String bridge,String name,String descriptor,String expected){
        String found=null;for(var m:n.methods)if(calls(m,bridge,name,descriptor)==1){ok(found==null&&m.name.contains(expected),"wrong/duplicate "+name);found=m.name;
            ok(calls(m,"org/spongepowered/asm/mixin/injection/callback/CallbackInfo","cancel","()V")==0&&calls(m,"org/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable","setReturnValue","(Ljava/lang/Object;)V")==0,"mutating observer");}
        ok(found!=null,"missing "+name);return found;}
    static String normalize(ClassNode n,int expected)throws Exception{
        int count=0;for(var m:n.methods)for(var annotations:java.util.Arrays.asList(m.visibleAnnotations,m.invisibleAnnotations)){
            if(annotations==null)continue;for(var tag:annotations)if(tag.desc.equals("Lorg/spongepowered/asm/mixin/transformer/meta/MixinMerged;")&&tag.values!=null)
                for(int i=0;i+1<tag.values.size();i+=2)if(tag.values.get(i).equals("sessionId")){tag.values.set(i+1,"origins-private-transform-reviewed");count++;}}
        ok(count==expected,"merged metadata count "+count);var stable=new ClassWriter(0);n.accept(stable);return sha(stable.toByteArray());}
    public static void main(String[] args)throws Exception{
        String mode=args[0];boolean play=mode.startsWith("play");String target=play?PLAY:TRIGGER;var l=WorkshopExecutorTransformCheck.class.getClassLoader();var original=bytes(l,target);
        ok(original!=null&&sha(original).equals(play?"3d8dabb602b892fd340e8d31b9adcc66831cfac7e51100aa2f23f191bb9b8ed3":"d20f1535bb5442fcc8b736b93097d1f6cf127f38287b4d6725ab54934bed54a5"),"unreviewed stock class");
        var source=model(original);var method=find(source,play?EXEC:SET,play?EXEC_DESC:SET_DESC);
        if(play){
            ok(calls(method,P,STOCK,STOCK_DESC)==1&&calls(method,PACKET,"comp_808","()Ljava/lang/String;")==1&&calls(method,P,"method_43669","()V")==1&&opcode(method,Opcodes.RETURN)==1,"original play shape");
        }else{
            ok(calls(method,"net/minecraft/class_9014","method_55410","(I)V")==1&&opcode(method,Opcodes.IRETURN)==1,"original SET writes/returns");
            var lock=find(source,"method_13821","(Lnet/minecraft/class_269;Lnet/minecraft/class_9015;Lnet/minecraft/class_266;)Lnet/minecraft/class_9014;");
            ok(calls(lock,"net/minecraft/class_266","method_1116","()Lnet/minecraft/class_274;")==1&&calls(lock,"net/minecraft/class_9013","method_1131","()Z")==1
                &&calls(lock,"net/minecraft/class_9014","method_55418","()V")==1,"stock trigger criterion/unlocked guard and lock changed");}
        var props=FabricLauncherBase.class.getDeclaredMethod("setProperties",java.util.Map.class);props.setAccessible(true);props.invoke(null,new HashMap<>());
        FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){
            case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;
            case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());}));
        MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
        if(!mode.endsWith("unmounted"))Mixins.addConfiguration(CONFIG);
        var boot=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");boot.setAccessible(true);boot.invoke(null);
        var transformer=(IMixinTransformer)env.getActiveTransformer();ok(transformer!=null,"missing transformer");
        if(mode.endsWith("missing")||mode.endsWith("duplicate")){
            if(play){MethodInsnNode stock=null;for(var x:method.instructions)if(x instanceof MethodInsnNode c&&c.owner.equals(P)&&c.name.equals(STOCK)&&c.desc.equals(STOCK_DESC))stock=c;
                ok(stock!=null,"fixture target missing");if(mode.endsWith("missing"))stock.name="originsMissingWorkshopStock";
                else{var extra=new InsnList();extra.add(new VarInsnNode(Opcodes.ALOAD,0));extra.add(new VarInsnNode(Opcodes.ALOAD,1));extra.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL,PACKET,"comp_808","()Ljava/lang/String;",false));extra.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL,P,STOCK,STOCK_DESC,false));method.instructions.insertBefore(stock,extra);}}
            else if(mode.endsWith("missing"))method.name="originsMissingWorkshopSet";
            else{method.instructions.add(new InsnNode(Opcodes.ICONST_0));method.instructions.add(new InsnNode(Opcodes.IRETURN));}
            var out=new ClassWriter(0);source.accept(out);
            try{transformer.transformClass(env,target,out.toByteArray());}
            catch(Error refused){for(Throwable x=refused;x!=null;x=x.getCause()){
                var n=x.getClass().getName();var m=String.valueOf(x.getMessage());
                if(n.startsWith("org.spongepowered.asm.mixin.injection.")&&(m.contains("0 succeeded")||m.contains("could not find any targets")||m.contains("exceeded the maximum")||m.contains("2 succeeded")||m.contains("(0/1)")||m.contains("(2/1)"))){
                    System.out.println("PASS required 32 exact callback refused "+mode);return;}}throw refused;}
            throw new AssertionError("unsafe transform accepted "+mode);}
        var transformed=transformer.transformClass(env,target,original);
        if(mode.endsWith("unmounted")){ok(java.util.Arrays.equals(original,transformed),"unmounted bytes changed");System.out.println("PASS unmounted "+target+" byte exact "+sha(original));return;}
        var n=model(transformed);var applied=find(n,play?EXEC:SET,play?EXEC_DESC:SET_DESC);
        if(play){
            String descriptor="(L"+P+";L"+PACKET+";)V";
            String pre=merged(n,WITNESS,"before",descriptor,"origins$plainExecutorWitness32"),post=merged(n,WITNESS,"after",descriptor,"origins$workshopAfter32");
            ok(pre.equals(merged(n,PLAIN,"observe",descriptor,"origins$plainExecutorWitness32")),"32 arrival observer not same pre callback");
            int text=at(applied,PACKET,"comp_808"),before=at(applied,P,pre),stock=at(applied,P,STOCK),after=at(applied,P,post),spam=at(applied,P,"method_43669");
            ok(text>=0&&text<before&&before<stock&&stock<after&&after<spam&&opcode(applied,Opcodes.RETURN)==1,"32 original executor stock order drift");
        }else{
            String d="(Lnet/minecraft/class_2168;Lnet/minecraft/class_3222;Lnet/minecraft/class_266;II)V";
            String accepted=merged(n,WITNESS,"accepted",d,"origins$workshopSet32");
            int stock=at(applied,"net/minecraft/class_9014","method_55410"),after=at(applied,T,accepted);
            ok(stock>=0&&stock<after&&opcode(applied,Opcodes.IRETURN)==1,"32 observer not after exact stock SET writer");
        }
        new Analyzer<>(new BasicVerifier()).analyze(play?P:T,applied);
        String normalized=normalize(n,play?2:1);
        ok(normalized.equals(play?"cbf99751115fd587d987f87752263652e1d4becd9b7922653347bfd90a18e73e":"bf9bd8f508e9c315e4dbbbcfbea1d33aa198c4724b6c13d7f46c43f68c144225"),"unreviewed normalized 32 transform");
        System.out.println("PASS exact 32 "+(play?"pre/stock/post and arrival observer, no cancellation":"normal exact trigger SET receipt, no extra write")+", normalized SHA "+normalized);
    }
}
