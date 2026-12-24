package origins.nativeproof.mixin;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.class_1297;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(value=PokemonEntity.class,remap=false,priority=1100)
public abstract class OriginsPopulationTemperamentLifecycleMixin {
 @Inject(method="method_6121(Lnet/minecraft/class_1297;)Z",at=@At("HEAD"),require=1,expect=1,allow=1,remap=false)
 private void origins$trace(class_1297 target,CallbackInfoReturnable<Boolean> ci){
  var e=(PokemonEntity)(Object)this;
  if(e.method_5752().contains("origins_corrected_ordinary_v1")){
   System.out.println("ORIGINS_POPULATION_TEMPERAMENT_TRACE target="+target.getClass().getName()+" dist="+e.method_5858(target)+" frames="+StackWalker.getInstance().walk(s->s.limit(8).map(f->f.getClassName()+"#"+f.getMethodName()).toList()));
  }
 }
}
