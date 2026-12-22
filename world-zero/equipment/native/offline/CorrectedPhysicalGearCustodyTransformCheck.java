import java.io.IOException;
import java.lang.reflect.Proxy;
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

/** Offline byte arrays only; no actual game-class loading or server boot. */
final class CorrectedPhysicalGearCustodyTransformCheck {
 private static final String SCREEN="net.minecraft.class_1703",PACKET="net.minecraft.class_3244";
 private static byte[] bytes(ClassLoader l,String dotted)throws IOException{
  try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
 }
 private static ClassNode read(byte[] b){var node=new ClassNode();new ClassReader(b).accept(node,0);return node;}
 private static void check(ClassNode node,String method,String suffix)throws Exception{
  var target=node.methods.stream().filter(m->m.name.equals(method)).findFirst().orElseThrow();
  String handler=null;
  for(var i:target.instructions)if(i instanceof MethodInsnNode call&&call.owner.equals(node.name)&&call.name.startsWith("handler$")&&call.name.endsWith("$origins$"+suffix)){
   if(handler!=null)throw new AssertionError("duplicate carrier gate hook");handler=call.name;
  }
  if(handler==null)throw new AssertionError("missing carrier gate hook "+method);
  final String name=handler;var body=node.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();
  int deny=0,cancel=0;
  for(var i:body.instructions)if(i instanceof MethodInsnNode call){
   if(call.owner.equals("origins/equipment/CorrectedPhysicalGearCustodyGate")&&Set.of("denyClick","denyInsert","denyAction").contains(call.name))deny++;
   if(call.owner.startsWith("org/spongepowered/asm/mixin/injection/callback/CallbackInfo")&&Set.of("cancel","setReturnValue").contains(call.name))cancel++;
  }
  if(deny!=1||cancel!=1)throw new AssertionError("deny/cancel order missing");
  new Analyzer<>(new BasicVerifier()).analyze(node.name,target);new Analyzer<>(new BasicVerifier()).analyze(node.name,body);
 }
 public static void main(String[] args)throws Exception{
  var l=CorrectedPhysicalGearCustodyTransformCheck.class.getClassLoader();
  var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);properties.setAccessible(true);properties.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){
   case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;
   case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());
  }));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
  Mixins.addConfiguration("origins.corrected-physical-gear-custody.offline-test.mixins.json");
  var done=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");done.setAccessible(true);done.invoke(null);
  var t=(IMixinTransformer)env.getActiveTransformer();
  var screen=read(t.transformClass(env,SCREEN,bytes(l,SCREEN)));var packet=read(t.transformClass(env,PACKET,bytes(l,PACKET)));
  check(screen,"method_7593","denyCustodyClick");check(screen,"method_7616","denyCustodyInsert");check(packet,"method_12066","denyCustodyAction");
  System.out.println("PASS actual Mixin 0.8.7 transform of three physical custody-specific native hooks; ASM verifier; no mount or server");
 }
}
