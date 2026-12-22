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
final class CaptureNurseryTransformCheck {
 private static final String MC="net.minecraft.class_3225",CROP="com.cobblemon.mod.common.block.ApricornBlock";
 private static byte[] bytes(ClassLoader l,String dotted)throws IOException{
  try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
 }
 private static ClassNode read(byte[] b){var node=new ClassNode();new ClassReader(b).accept(node,0);return node;}
 private static void check(ClassNode node,String method,String suffix)throws Exception{
  var target=node.methods.stream().filter(m->m.name.equals(method)).findFirst().orElseThrow();
  String handler=null;
  for(var i:target.instructions)if(i instanceof MethodInsnNode call&&call.owner.equals(node.name)&&call.name.startsWith("handler$")&&call.name.endsWith("$origins$"+suffix)){
   if(handler!=null)throw new AssertionError("duplicate nursery guard");handler=call.name;
  }
  if(handler==null)throw new AssertionError("missing nursery guard "+method);
  final String name=handler;var body=node.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();
  int deny=0,cancel=0;
  for(var i:body.instructions)if(i instanceof MethodInsnNode call){
   if(call.owner.equals("origins/workshop/NativeCaptureNurseryProtection")&&call.name.equals("denyOrdinary"))deny++;
   if(call.owner.startsWith("org/spongepowered/asm/mixin/injection/callback/CallbackInfo")&&Set.of("cancel","setReturnValue").contains(call.name))cancel++;
  }
  if(deny!=1||cancel!=1)throw new AssertionError("deny/cancel order missing");
  new Analyzer<>(new BasicVerifier()).analyze(node.name,target);new Analyzer<>(new BasicVerifier()).analyze(node.name,body);
 }
 public static void main(String[] args)throws Exception{
  var l=CaptureNurseryTransformCheck.class.getClassLoader();
  var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);properties.setAccessible(true);properties.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){
   case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;
   case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());
  }));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
  Mixins.addConfiguration("origins.capture-nursery.offline-test.mixins.json");
  var done=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");done.setAccessible(true);done.invoke(null);
  var t=(IMixinTransformer)env.getActiveTransformer();
  var mc=read(t.transformClass(env,MC,bytes(l,MC)));var crop=read(t.transformClass(env,CROP,bytes(l,CROP)));
  check(mc,"method_14266","denyNativeNurseryBreak");check(crop,"method_55766","denyUse");check(crop,"method_9606","denyAttack");
  check(crop,"attemptShear","denyShear");check(crop,"harvest","denyGenericHarvest");check(crop,"method_9514","denyRandomGrowth");check(crop,"method_9652","denyBonemealGrowth");
  System.out.println("PASS actual Mixin 0.8.7 transform of direct vanilla break and six native crop guards; ASM verifier; no mount or server");
 }
}
