package origins.partybond.root.mixin;

import net.minecraft.class_2168;
import net.minecraft.class_266;
import net.minecraft.class_3153;
import net.minecraft.class_3222;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import origins.partybond.root.PrivateWarriorGuardTrigger;

/** Isolated optional mount only; calls on normal returns, never changes the vanilla result or exception. */
@Mixin(value=class_3153.class,remap=false)
abstract class WarriorGuardTriggerMixin {
    @Inject(method="method_13813(Lcom/mojang/brigadier/CommandDispatcher;)V",at=@At(value="RETURN",remap=false),
            remap=false,require=1,expect=1,allow=1)
    private static void origins$observeRegistration(CallbackInfo ci){
        try{PrivateWarriorGuardTrigger.observedVanillaCommandRegistration();}catch(RuntimeException|LinkageError denied){}
    }

    @Inject(method="method_13820(Lnet/minecraft/class_2168;Lnet/minecraft/class_3222;Lnet/minecraft/class_266;I)I",
            at=@At(value="RETURN",remap=false),remap=false,require=1,expect=1,allow=1)
    private static void origins$observeSet(class_2168 context,class_3222 player,class_266 objective,int requested,
                                          CallbackInfoReturnable<Integer> ci){
        try{PrivateWarriorGuardTrigger.observedVanillaSet(context,player,objective,requested,ci.getReturnValueI());}
        catch(RuntimeException|LinkageError denied){}
    }
}
