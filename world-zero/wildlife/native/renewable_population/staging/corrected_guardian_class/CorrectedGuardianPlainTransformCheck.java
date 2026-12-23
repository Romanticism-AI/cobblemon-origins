package origins.nativeproof;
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
public final class CorrectedGuardianPlainTransformCheck{
    static final String CLASS="net.minecraft.class_3244", OWNER=CLASS.replace('.','/'), PACKET="net/minecraft/class_7472";
    static final String EXEC="method_44356", EXEC_DESC="(L"+PACKET+";)V", STOCK="method_58590", STOCK_DESC="(Ljava/lang/String;)V";
    static final String CONFIG="origins.corrected-guardian-class.private.mixins.json",BRIDGE="origins/nativeproof/CorrectedGuardianClassObserver",REQUEST="origins/nativeproof/CorrectedCaptureRequestObserver",MARKER=REQUEST+"$Mounted",COMBAT="origins/partybond/root/CorrectedCombatBondCompositionUnit",COMBAT_MARKER=COMBAT+"$Mounted",TALENT="origins/huntxp/CorrectedTalentCommandInput",TALENT_MARKER=TALENT+"$Mounted",FACTION="origins/nativeproof/CorrectedFactionMembershipNative",FACTION_MARKER=FACTION+"$CommandMounted",STOCK_SOURCE="origins/workshop/CorrectedCaptureProcurementCommand",STOCK_MARKER=STOCK_SOURCE+"$Mounted",PROFESSION_SOURCE="origins/workshop/CorrectedProfessionCommandIngress",PROFESSION_MARKER=PROFESSION_SOURCE+"$Mounted";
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
        String mode=args[0];var l=CorrectedGuardianPlainTransformCheck.class.getClassLoader();var original=bytes(l,CLASS);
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
        if(mode.equals("missing")||mode.equals("extra-return")){
            if(mode.equals("missing"))executor.name="originsMissingGuardianExecutor";else executor.instructions.add(new InsnNode(Opcodes.RETURN));
            var out=new ClassWriter(0);originalModel.accept(out);
            try{transformer.transformClass(env,CLASS,out.toByteArray());}
            catch(Error refused){for(Throwable x=refused;x!=null;x=x.getCause()){var n=x.getClass().getName();var m=String.valueOf(x.getMessage());if(n.startsWith("org.spongepowered.asm.mixin.injection.")&&(m.contains("could not find any targets")||m.contains("exceeded the maximum")||m.contains("2 succeeded")||m.contains("(2/1)"))){System.out.println("PASS exact corrected Guardian plain frame rejects "+mode);return;}}throw refused;}
            throw new AssertionError("unreviewed native executor accepted "+mode);}
        var transformed=transformer.transformClass(env,CLASS,original);if(mode.equals("unmounted")){check(java.util.Arrays.equals(original,transformed),"default unmounted class bytes changed");System.out.println("PASS unmounted play handler byte exact: "+sha(original));return;}
        var n=model(transformed);var applied=find(n,EXEC,EXEC_DESC);String head=null,tail=null;
        for(var m:n.methods){if(calls(m,BRIDGE,"head","(L"+OWNER+";L"+PACKET+";)V")==1){check(head==null&&m.name.contains("origins$guardianPlainHead"),"duplicate/wrong head");head=m.name;}
            if(calls(m,BRIDGE,"tail","(L"+OWNER+";L"+PACKET+";)V")==1){check(tail==null&&m.name.contains("origins$guardianPlainTail"),"duplicate/wrong tail");tail=m.name;}}
        check(head!=null&&tail!=null&&n.interfaces.stream().filter(MARKER::equals).count()==1&&n.interfaces.stream().filter(COMBAT_MARKER::equals).count()==1&&n.interfaces.stream().filter(TALENT_MARKER::equals).count()==1&&n.interfaces.stream().filter(FACTION_MARKER::equals).count()==1&&n.interfaces.stream().filter(STOCK_MARKER::equals).count()==1&&n.interfaces.stream().filter(PROFESSION_MARKER::equals).count()==1,"missing exact merged native hooks or request marker");
        String descriptor="(L"+OWNER+";L"+PACKET+";)V";int requestHead=0,requestTail=0,guardianHead=0,guardianTail=0,combatHead=0,combatTail=0,talentHead=0,talentTail=0,factionHead=0,factionTail=0,stockHead=0,stockTail=0,professionHead=0,professionTail=0;
        for(var m:n.methods){
          requestHead+=calls(m,REQUEST,"head",descriptor);requestTail+=calls(m,REQUEST,"tail",descriptor);guardianHead+=calls(m,BRIDGE,"head",descriptor);guardianTail+=calls(m,BRIDGE,"tail",descriptor);combatHead+=calls(m,COMBAT,"head",descriptor);combatTail+=calls(m,COMBAT,"tail",descriptor);talentHead+=calls(m,TALENT,"head",descriptor);talentTail+=calls(m,TALENT,"tail",descriptor);factionHead+=calls(m,FACTION,"head",descriptor);factionTail+=calls(m,FACTION,"tail",descriptor);stockHead+=calls(m,STOCK_SOURCE,"head",descriptor);stockTail+=calls(m,STOCK_SOURCE,"tail",descriptor);professionHead+=calls(m,PROFESSION_SOURCE,"head",descriptor);professionTail+=calls(m,PROFESSION_SOURCE,"tail",descriptor);
          if(m.name.equals(head)||m.name.equals(tail)){
            String hook=m.name.equals(head)?"head":"tail";var owners=new java.util.ArrayList<String>();
            for(var op:m.instructions)if(op instanceof MethodInsnNode c){check(c.name.equals(hook)&&c.desc.equals(descriptor)&&c.getOpcode()==Opcodes.INVOKESTATIC,"unexpected native hook side effect");owners.add(c.owner);}
            check(owners.equals(java.util.List.of(BRIDGE,REQUEST,COMBAT,TALENT,FACTION,STOCK_SOURCE,PROFESSION_SOURCE)),"wrong exact paired native command callback ordering");
            new Analyzer<>(new BasicVerifier()).analyze(OWNER,m);
          }
        }
        check(requestHead==1&&requestTail==1&&guardianHead==1&&guardianTail==1&&combatHead==1&&combatTail==1&&talentHead==1&&talentTail==1&&factionHead==1&&factionTail==1&&stockHead==1&&stockTail==1&&professionHead==1&&professionTail==1,"duplicate or missing distinct native command callbacks");
        int enter=-1,stock=-1,extract=-1,spam=-1,exit=-1,index=0;
        for(var op:applied.instructions){if(op instanceof MethodInsnNode c){
            if(c.owner.equals(OWNER)&&c.name.equals(head)){check(enter<0,"duplicate HEAD");enter=index;}
            if(c.owner.equals(OWNER)&&c.name.equals(tail)){check(exit<0,"duplicate RETURN");exit=index;}
            if(c.owner.equals(OWNER)&&c.name.equals(STOCK)){check(stock<0,"duplicate stock command");stock=index;}
            if(c.owner.equals(PACKET)&&c.name.equals("comp_808"))extract=index;
            if(c.owner.equals(OWNER)&&c.name.equals("method_43669"))spam=index;}index++;}
        check(enter>=0&&enter<extract&&extract<stock&&stock<spam&&spam<exit&&calls(applied,OWNER,STOCK,STOCK_DESC)==1&&opcode(applied,Opcodes.RETURN)==1,"exact stock command frame drift");
        check(calls(find(n,"method_43667",EXEC_DESC),OWNER,"method_44337","(Ljava/lang/String;Ljava/lang/Runnable;)V")==1,"native queued command changed");
        new Analyzer<>(new BasicVerifier()).analyze(OWNER,applied);
        int norm=0;for(var m:n.methods)for(var annotations:java.util.Arrays.asList(m.visibleAnnotations,m.invisibleAnnotations)){if(annotations==null)continue;for(var tag:annotations)if(tag.desc.equals("Lorg/spongepowered/asm/mixin/transformer/meta/MixinMerged;")&&tag.values!=null)for(int i=0;i+1<tag.values.size();i+=2)if(tag.values.get(i).equals("sessionId")){tag.values.set(i+1,"origins-private-transform-reviewed");norm++;}}
        check(norm==2,"unexpected merged runtime session count "+norm);var stable=new ClassWriter(0);n.accept(stable);var normalized=sha(stable.toByteArray());
        check(normalized.equals("34307d406c54389981b8e71c14fed27bf76f0174a7310ad4333fdf7a11915e8e"),"unreviewed normalized corrected Guardian/capture/combat/talent/faction/stock/profession command frame "+normalized);
        System.out.println("PASS exact noncanceling corrected Guardian/capture/combat/talent/faction/stock/profession plain ordered seven-way HEAD/RETURN around single stock native command; normalized SHA "+normalized);
    }
}
