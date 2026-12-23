package origins.nativeproof;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.fabric.api.event.player.UseItemCallback;

/** Distinct private first-service explicit input: sneak + main-hand air-use on
 * the actual reviewed repair-court stance, with exact owned worn tool and paid
 * offhand part. Writer independently verifies the whole inventory/projection.
 * Not a generic score trigger, inventory use shortcut, or auto-service. */
public final class CorrectedStarterServiceInput {
 private record Bound(class_3218 world,CorrectedOriginPrivateAdmission host,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token token){}
 private static final Map<MinecraftServer,Bound> ACTIVE=new IdentityHashMap<>();
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 private static boolean registered;
 private CorrectedStarterServiceInput(){}
 static boolean actualPath(){
  return WALK.walk(stream->{var frames=stream.limit(48).toList();for(int i=0;i<frames.size()-1;i++){var a=frames.get(i);if(a.getDeclaringClass()==class_3225.class&&a.getMethodName().equals("method_14256")&&a.getDescriptor().equals("(Lnet/minecraft/class_3222;Lnet/minecraft/class_1937;Lnet/minecraft/class_1799;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1269;")){var b=frames.get(i+1);return b.getDeclaringClass()==class_3244.class&&b.getMethodName().equals("method_12065")&&b.getDescriptor().equals("(Lnet/minecraft/class_2886;)V");}}return false;});
 }
 static synchronized boolean bind(MinecraftServer s,class_3218 w,CorrectedOriginPrivateAdmission host,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token token,Full43RuntimeCodeWitness.Witness code){
  if(s==null||!s.method_18854()||s.method_3788()!=0||w==null||host==null||origin==null||starter==null||token==null||!token.active()||code==null||!code.matchesActualClassOrigin(CorrectedStarterServiceInput.class)||ACTIVE.containsKey(s))return false;
  if(!registered){UseItemCallback.EVENT.register(CorrectedStarterServiceInput::use);registered=true;}ACTIVE.put(s,new Bound(w,host,origin,starter,token));return true;
 }
 static synchronized void unbind(MinecraftServer s,CorrectedOriginPrivateAdmission host){var b=ACTIVE.get(s);if(b!=null&&b.host==host)ACTIVE.remove(s);}
 private static synchronized Bound get(MinecraftServer s){return ACTIVE.get(s);}
 private static class_1271<class_1799> use(class_1657 p,class_1937 w,class_1268 hand){
  var stack=p.method_5998(hand);if(!(p instanceof class_3222 a)||!(w instanceof class_3218 world)||hand!=class_1268.field_5808||!p.method_5715()||!actualPath())return class_1271.method_22430(stack);
  var s=world.method_8503();var b=get(s);if(b==null||w!=b.world||!s.method_18854())return class_1271.method_22430(stack);
  try{var preview=b.host.requestService(a,b.origin,b.starter,b.token);if(preview==null)return class_1271.method_22430(stack);a.method_7353(class_2561.method_43470("Hold position while the repair service is recorded."),true);return class_1271.method_22431(stack);}catch(Exception|LinkageError denied){return class_1271.method_22431(stack);}
 }
}
