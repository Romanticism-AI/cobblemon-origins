package origins.nativeproof.mixin;
import net.minecraft.class_1542;
import net.minecraft.class_1657;
import net.minecraft.class_1799;
import origins.nativeproof.ModeCaptureNativeObserver;
import origins.nativeproof.ModeCaptureSpawnHost;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Unmounted stock pickup witness; no inventory mutation. */
@Mixin(value=class_1542.class,remap=false)
public abstract class ModeCaptureReturnPickupMixin implements ModeCaptureSpawnHost.PickupMounted {
    @Inject(method="method_18006(Lnet/minecraft/class_1542;Lnet/minecraft/class_1799;Lnet/minecraft/class_1542;Lnet/minecraft/class_1799;)V",
        at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
    private static void origins$missMerge(class_1542 target,class_1799 a,class_1542 source,class_1799 b,CallbackInfo ci){
        try{ModeCaptureNativeObserver.contaminateMissReturn(target,source,true);}catch(RuntimeException|LinkageError ignored){}
    }
    @Inject(method="method_6979(Lnet/minecraft/class_1799;)V",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
    private void origins$missReplacement(class_1799 stack,CallbackInfo ci){
        try{ModeCaptureNativeObserver.contaminateMissReturn((class_1542)(Object)this,null,false);}catch(RuntimeException|LinkageError ignored){}
    }
    @Inject(method="method_5694(Lnet/minecraft/class_1657;)V",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
    private void origins$beforeMissPickup(class_1657 player,CallbackInfo ci){
        try{ModeCaptureNativeObserver.beforeMissPickup((class_1542)(Object)this,player);}catch(RuntimeException|LinkageError ignored){}
    }
    @Inject(method="method_5694(Lnet/minecraft/class_1657;)V",at=@At("RETURN"),require=2,expect=2,allow=2,remap=false)
    private void origins$afterMissPickup(class_1657 player,CallbackInfo ci){
        try{ModeCaptureNativeObserver.afterMissPickup((class_1542)(Object)this,player);}catch(RuntimeException|LinkageError ignored){}
    }
}
