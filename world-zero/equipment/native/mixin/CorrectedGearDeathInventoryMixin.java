package origins.equipment.mixin;
import net.minecraft.*;
import origins.equipment.CorrectedGearDeathRetention;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(value=class_1661.class,remap=false)
public abstract class CorrectedGearDeathInventoryMixin implements CorrectedGearDeathRetention.DeathInventoryMounted{
 @Inject(method="method_7388()V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$head(CallbackInfo ci){if(CorrectedGearDeathRetention.dropHead((class_1661)(Object)this))ci.cancel();}
 @Redirect(method="method_7388()V",at=@At(value="INVOKE",target="Lnet/minecraft/class_1657;method_7329(Lnet/minecraft/class_1799;ZZ)Lnet/minecraft/class_1542;",remap=false),require=1,expect=1,allow=1,remap=false)
 private class_1542 origins$retainDrop(class_1657 p,class_1799 item,boolean scatter,boolean ownership){return CorrectedGearDeathRetention.retainDrop((class_1661)(Object)this,p,item)?null:p.method_7329(item,scatter,ownership);}
 @Redirect(method="method_7388()V",at=@At(value="INVOKE",target="Ljava/util/List;set(ILjava/lang/Object;)Ljava/lang/Object;",remap=false),require=1,expect=1,allow=1,remap=false)
 private Object origins$retainClear(java.util.List<Object> list,int slot,Object value){Object previous=list.get(slot);return CorrectedGearDeathRetention.retainClear((class_1661)(Object)this,previous)?previous:list.set(slot,value);}
 @Inject(method="method_7388()V",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$return(CallbackInfo ci){CorrectedGearDeathRetention.dropReturn((class_1661)(Object)this);}
}
