package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import net.minecraft.class_1542;
import net.minecraft.class_1935;
import origins.nativeproof.ModeCaptureNativeObserver;
import origins.nativeproof.ModeCaptureSpawnHost;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
/** Unmounted exact stock returned item object after native projectile discard. */
@Mixin(value=EmptyPokeBallEntity.class,remap=false)
public abstract class ModeCaptureMissMixin implements ModeCaptureSpawnHost.MissMounted {
    @Redirect(method="drop()V",at=@At(value="INVOKE",
        target="Lcom/cobblemon/mod/common/entity/pokeball/EmptyPokeBallEntity;method_5706(Lnet/minecraft/class_1935;)Lnet/minecraft/class_1542;",remap=false),
        require=1,expect=1,allow=1,remap=false)
    private class_1542 origins$missDrop(EmptyPokeBallEntity ball,class_1935 item){
        class_1542 result=ball.method_5706(item);
        try{ModeCaptureNativeObserver.missedDrop(ball,result);}catch(RuntimeException|LinkageError ignored){}
        return result;
    }
}
