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
/** Native bytecode-only terrain protection fixture, no loaded game world. */
final class CaptureNurseryTerrainTransformCheck{
 static byte[] bytes(ClassLoader l,String dotted)throws IOException{
  try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
 }
 static ClassNode read(byte[] b){var n=new ClassNode();new ClassReader(b).accept(n,0);return n;}
 static void check(ClassNode node,String method,String suffix,String bridge,String api,boolean cancel)throws Exception{
  var target=node.methods.stream().filter(m->m.name.equals(method)).findFirst().orElseThrow();String handler=null;
  for(var i:target.instructions)if(i instanceof MethodInsnNode call&&call.owner.equals(node.name)&&call.name.startsWith("handler$")&&call.name.endsWith("$origins$"+suffix)){
   if(handler!=null)throw new AssertionError("duplicate terrain injector");handler=call.name;
  }
  if(handler==null)throw new AssertionError("missing terrain hook "+method);
  final String name=handler;var body=node.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();
  int guarded=0,canceled=0;
  for(var i:body.instructions)if(i instanceof MethodInsnNode call){
   if(call.owner.equals("origins/workshop/"+bridge)&&call.name.equals(api))guarded++;
   if(call.owner.startsWith("org/spongepowered/asm/mixin/injection/callback/CallbackInfo")&&call.name.equals("setReturnValue"))canceled++;
  }
  if(guarded!=1||canceled!=(cancel?1:0))throw new AssertionError("unexpected native terrain bridge");
  new Analyzer<>(new BasicVerifier()).analyze(node.name,target);new Analyzer<>(new BasicVerifier()).analyze(node.name,body);
 }
 public static void main(String[] args)throws Exception{
  var l=CaptureNurseryTerrainTransformCheck.class.getClassLoader();var props=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);props.setAccessible(true);props.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){
   case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;
   case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());
  }));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);Mixins.addConfiguration("origins.capture-nursery-terrain.offline-test.mixins.json");
  var done=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");done.setAccessible(true);done.invoke(null);
  var t=(IMixinTransformer)env.getActiveTransformer();
  for(String cls:List.of("net.minecraft.class_1927","net.minecraft.class_2665","net.minecraft.class_1937")){
   var n=read(t.transformClass(env,cls,bytes(l,cls)));
   if(cls.endsWith("1927"))check(n,"method_8350","restrictNurseryExplosion","NativeCaptureNurseryTerrainGuard","restrictExplosion",false);
   if(cls.endsWith("2665"))check(n,"method_11481","denyNurseryPiston","NativeCaptureNurseryTerrainGuard","denyPiston",true);
   if(cls.endsWith("1937")){
    check(n,"method_30092","denyNurseryState","NativeCaptureNurseryTerrainGuard","denyStateWrite",true);
    check(n,"method_30093","denyNurseryWorldBreak","NativeCaptureNurseryProtection","denyOrdinary",true);
   }
  }
  System.out.println("PASS actual Mixin 0.8.7 native explosion/piston/world-set/world-break terrain hooks; ASM verifier; no mount");
 }
}
