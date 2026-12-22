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
/** Native production bytecode-only test, no game class load or runtime mount. */
final class CaptureStockProductionTransformCheck{
 static byte[] bytes(ClassLoader l,String dotted)throws IOException{
  try(var in=l.getResourceAsStream(dotted.replace('.','/')+".class")){return in==null?null:in.readAllBytes();}
 }
 static ClassNode read(byte[] b){var node=new ClassNode();new ClassReader(b).accept(node,0);return node;}
 static void check(ClassNode node,String method,String suffix,String originalOwner,String originalCall,String guard)throws Exception{
  var target=node.methods.stream().filter(m->m.name.equals(method)).findFirst().orElseThrow();
  String handler=null;
  for(var i:target.instructions)if(i instanceof MethodInsnNode call){
   if(call.owner.equals(originalOwner)&&call.name.equals(originalCall))throw new AssertionError("original unfiltered output path");
   if(call.owner.equals(node.name)&&call.name.startsWith("redirect$")&&call.name.endsWith("$origins$"+suffix)){
    if(handler!=null)throw new AssertionError("duplicate stock production redirects");handler=call.name;
   }
  }
  if(handler==null)throw new AssertionError("missing stock guard "+method);
  final String name=handler;var body=node.methods.stream().filter(m->m.name.equals(name)).findFirst().orElseThrow();
  int original=0,filtered=0;
  for(var i:body.instructions)if(i instanceof MethodInsnNode call){
   if(call.owner.equals(originalOwner)&&call.name.equals(originalCall)&&filtered==0)original++;
   if(call.owner.equals("origins/workshop/NativeCaptureStockProductionGuard")&&call.name.equals(guard)&&original==1)filtered++;
  }
  if(original!=1||filtered!=1)throw new AssertionError("original recipe once then exact filter required");
  new Analyzer<>(new BasicVerifier()).analyze(node.name,target);new Analyzer<>(new BasicVerifier()).analyze(node.name,body);
 }
 public static void main(String[] args)throws Exception{
  var l=CaptureStockProductionTransformCheck.class.getClassLoader();
  var properties=FabricLauncherBase.class.getDeclaredMethod("setProperties",Map.class);properties.setAccessible(true);properties.invoke(null,new HashMap<>());
  FabricLauncherBase.setLauncher((FabricLauncher)Proxy.newProxyInstance(l,new Class<?>[]{FabricLauncher.class},(self,m,p)->switch(m.getName()){
   case "getEnvironmentType"->EnvType.SERVER;case "getTargetClassLoader"->l;case "isDevelopment","isClassLoaded"->false;
   case "getResourceAsStream"->l.getResourceAsStream((String)p[0]);case "getClassByteArray"->bytes(l,(String)p[0]);default->throw new UnsupportedOperationException(m.getName());
  }));
  MixinBootstrap.init();var env=MixinEnvironment.getDefaultEnvironment().setSide(MixinEnvironment.Side.SERVER);
  Mixins.addConfiguration("origins.capture-stock-production.offline-test.mixins.json");
  var done=FabricLauncherBase.class.getDeclaredMethod("finishMixinBootstrapping");done.setAccessible(true);done.invoke(null);
  var t=(IMixinTransformer)env.getActiveTransformer();
  for(String cls:List.of("net.minecraft.class_1714","net.minecraft.class_8886","net.minecraft.class_2609")){
   var node=read(t.transformClass(env,cls,bytes(l,cls)));
   if(cls.endsWith("1714"))check(node,"method_17399","filterStockCraft","net/minecraft/class_3955","method_8116","craft");
   if(cls.endsWith("8886"))check(node,"method_54478","filterStockCrafter","net/minecraft/class_3955","method_8116","craft");
   if(cls.endsWith("2609"))check(node,"method_31651","filterStockFurnace","net/minecraft/class_1863$class_7266","method_42303","furnace");
  }
  System.out.println("PASS actual Mixin 0.8.7 transform three exact ordinary output paths: crafting table/player, redstone Crafter, furnace recipe lookup; ASM verifier, no mount");
 }
}
