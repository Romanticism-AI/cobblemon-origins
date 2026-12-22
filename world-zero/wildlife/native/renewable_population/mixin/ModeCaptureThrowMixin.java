package origins.nativeproof.mixin;

import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.item.PokeBallItem;
import net.minecraft.class_1268;
import net.minecraft.class_1297;
import net.minecraft.class_1309;
import net.minecraft.class_1657;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_3222;
import origins.nativeproof.ModeCaptureNativeObserver;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(value=PokeBallItem.class,remap=false)
public abstract class ModeCaptureThrowMixin implements origins.nativeproof.ModeCaptureSpawnHost.ThrowMounted {
    @Redirect(method="throwPokeBall(Lnet/minecraft/class_1937;Lnet/minecraft/class_3222;)V",
        at=@At(value="INVOKE",target="Lnet/minecraft/class_1937;method_8649(Lnet/minecraft/class_1297;)Z",remap=false),
        require=1,expect=1,allow=1,remap=false)
    private boolean origins$witnessLaunch(class_1937 originalWorld,class_1297 originalProjectile,
                    class_1937 w,class_3222 actor){
        boolean originalResult=originalWorld.method_8649(originalProjectile);
        if(w==originalWorld&&originalProjectile instanceof EmptyPokeBallEntity ball)
            try{ModeCaptureNativeObserver.launched(originalResult,w,actor,ball);}catch(RuntimeException|LinkageError ignored){}
        return originalResult;
    }
    @Redirect(method="method_7836(Lnet/minecraft/class_1937;Lnet/minecraft/class_1657;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1271;",
        at=@At(value="INVOKE",target="Lnet/minecraft/class_1799;method_57008(ILnet/minecraft/class_1309;)V",remap=false),
        require=1,expect=1,allow=1,remap=false)
    private void origins$witnessDebit(class_1799 stack,int count,class_1309 originalActor,
                    class_1937 w,class_1657 actor,class_1268 hand){
        int before=stack.method_7947();
        stack.method_57008(count,originalActor);
        if(originalActor==actor)
            try{ModeCaptureNativeObserver.debited(w,actor,hand,stack,before,count);}catch(RuntimeException|LinkageError ignored){}
    }
}
