package origins.equipment.mixin;
import java.util.Set;
import net.minecraft.*;
import origins.equipment.CorrectedPhysicalGearCustodyGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
@Mixin(value=class_1703.class,remap=false)
public abstract class CorrectedPhysicalGearScreenMixin implements CorrectedPhysicalGearCustodyGate.ScreenMounted{
 @Shadow private Set<class_1735> field_7757;
 @Shadow protected abstract void method_7605();
 @Inject(method="method_7593(IILnet/minecraft/class_1713;Lnet/minecraft/class_1657;)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyCustodyClick(int slot,int button,class_1713 action,class_1657 p,CallbackInfo ci){
  var handler=(class_1703)(Object)this;if(CorrectedPhysicalGearCustodyGate.denyClick(handler,slot,button,action,p,field_7757)){if(action==class_1713.field_7789)method_7605();handler.method_34252();ci.cancel();}
 }
 @Inject(method="method_7616(Lnet/minecraft/class_1799;IIZ)Z",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyCustodyInsert(class_1799 item,int first,int end,boolean reverse,CallbackInfoReturnable<Boolean> ci){
  if(CorrectedPhysicalGearCustodyGate.denyInsert((class_1703)(Object)this,item,first,end,reverse))ci.setReturnValue(false);
 }
}
