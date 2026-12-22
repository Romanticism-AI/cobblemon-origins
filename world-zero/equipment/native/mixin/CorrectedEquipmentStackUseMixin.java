package origins.equipment.mixin;

import net.minecraft.*;
import origins.equipment.CorrectedEquipmentInteractionGate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Cancels only the stock item method itself, after any separate MMO dispatch. */
@Mixin(value=class_1799.class,remap=false)
public abstract class CorrectedEquipmentStackUseMixin implements CorrectedEquipmentInteractionGate.StackMounted{
 @Inject(method="method_7913(Lnet/minecraft/class_1937;Lnet/minecraft/class_1657;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1271;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyStockUse(class_1937 w,class_1657 p,class_1268 hand,CallbackInfoReturnable<class_1271<class_1799>> ci){
  var stack=(class_1799)(Object)this;if(CorrectedEquipmentInteractionGate.deny(w,p,stack))ci.setReturnValue(class_1271.method_22431(stack));
 }
 @Inject(method="method_7981(Lnet/minecraft/class_1838;)Lnet/minecraft/class_1269;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyStockUseOnBlock(class_1838 context,CallbackInfoReturnable<class_1269> ci){
  if(context!=null&&CorrectedEquipmentInteractionGate.deny(context.method_8045(),context.method_8036(),(class_1799)(Object)this))ci.setReturnValue(class_1269.field_5814);
 }
 @Inject(method="method_7920(Lnet/minecraft/class_1657;Lnet/minecraft/class_1309;Lnet/minecraft/class_1268;)Lnet/minecraft/class_1269;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyStockUseOnEntity(class_1657 p,class_1309 target,class_1268 hand,CallbackInfoReturnable<class_1269> ci){
  if(p!=null&&CorrectedEquipmentInteractionGate.deny(p.method_37908(),p,(class_1799)(Object)this))ci.setReturnValue(class_1269.field_5814);
 }
 @Inject(method="method_7930(Lnet/minecraft/class_1937;Lnet/minecraft/class_1309;I)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyStockUseTick(class_1937 w,class_1309 p,int time,CallbackInfo ci){
  if(CorrectedEquipmentInteractionGate.deny(w,p,(class_1799)(Object)this))ci.cancel();
 }
 @Inject(method="method_7949(Lnet/minecraft/class_1937;Lnet/minecraft/class_1309;I)V",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyStockRelease(class_1937 w,class_1309 p,int time,CallbackInfo ci){
  if(CorrectedEquipmentInteractionGate.deny(w,p,(class_1799)(Object)this))ci.cancel();
 }
 @Inject(method="method_7910(Lnet/minecraft/class_1937;Lnet/minecraft/class_1309;)Lnet/minecraft/class_1799;",at=@At("HEAD"),cancellable=true,require=1,expect=1,allow=1,remap=false)
 private void origins$denyStockFinish(class_1937 w,class_1309 p,CallbackInfoReturnable<class_1799> ci){
  var stack=(class_1799)(Object)this;if(CorrectedEquipmentInteractionGate.deny(w,p,stack))ci.setReturnValue(stack);
 }
}
