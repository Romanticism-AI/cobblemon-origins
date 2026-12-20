package origins.partybond.root;

import net.minecraft.class_1282;
import net.minecraft.class_1297;
import net.minecraft.class_1657;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Public only because the reviewed mixin handler is merged into Vanilla's package. */
public final class HunterVanillaPrimaryBridge {
    private HunterVanillaPrimaryBridge(){}
    private static final StackWalker CALLERS=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);

    public static boolean originalDamage(class_1657 player,class_1297 target,class_1282 source,float amount){
        boolean witnessed=false;
        if(player instanceof class_3222 actor&&actor.method_37908() instanceof class_3218 world
                &&world.method_8503().method_18854()){
            try{
                witnessed=CALLERS.walk(frames->{
                    var two=frames.skip(1).limit(2).toList();
                    return two.size()==2&&exactCaller(two.get(0),two.get(1));
                });
            }catch(RuntimeException|LinkageError unavailable){/* Vanilla damage must still run. */}
        }
        // No catch around Vanilla: preserve the original amount, result and exceptions.
        if(!witnessed)return target.method_5643(source,amount);
        return HunterPrimaryDamage.call(player,target,source,()->target.method_5643(source,amount));
    }

    private static boolean exactCaller(StackWalker.StackFrame redirect,StackWalker.StackFrame primary){
        return redirect.getDeclaringClass()==class_1657.class&&primary.getDeclaringClass()==class_1657.class
            &&redirect.getMethodName().startsWith("redirect$")
            &&redirect.getMethodName().endsWith("$origins$witnessPrimaryHunt")
            &&redirect.getDescriptor().equals("(Lnet/minecraft/class_1297;Lnet/minecraft/class_1282;F)Z")
            &&primary.getMethodName().equals("method_7324")
            &&primary.getDescriptor().equals("(Lnet/minecraft/class_1297;)V");
    }
}
