package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokeball.EmptyPokeBallEntity;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.pokeball.catching.CaptureContext;
import com.cobblemon.mod.common.api.scheduling.ScheduledTask;
import origins.nativeproof.ModeCaptureNativeObserver;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import kotlin.Unit;
@Mixin(value=EmptyPokeBallEntity.class,remap=false)
public abstract class ModeCaptureFailureMixin implements origins.nativeproof.ModeCaptureSpawnHost.FailureMounted {
 @Inject(method="shakeBall(Lcom/cobblemon/mod/common/api/scheduling/ScheduledTask;ILcom/cobblemon/mod/common/api/pokeball/catching/CaptureContext;)V",at=@At(value="INVOKE",target="Lcom/cobblemon/mod/common/entity/pokeball/EmptyPokeBallEntity;breakFree()V",ordinal=1,remap=false),require=1,expect=1,allow=1,remap=false)
 private void origins$failedRoll(ScheduledTask task,int shakes,CaptureContext context,CallbackInfo ci){if(shakes<=0)try{ModeCaptureNativeObserver.failedRoll((EmptyPokeBallEntity)(Object)this,context);}catch(RuntimeException|LinkageError ignored){}}
 @Inject(method="breakFree$lambda$5(Lcom/cobblemon/mod/common/entity/pokemon/PokemonEntity;Lcom/cobblemon/mod/common/entity/pokeball/EmptyPokeBallEntity;)Lkotlin/Unit;",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private static void origins$released(PokemonEntity target,EmptyPokeBallEntity ball,CallbackInfoReturnable<Unit> ci){try{ModeCaptureNativeObserver.released(target,ball);}catch(RuntimeException|LinkageError ignored){}}
}
