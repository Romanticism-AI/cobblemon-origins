package origins.qa.lifecycle.mixin;
import net.minecraft.*;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value=class_3244.class,remap=false)
public abstract class Stage33OwnerPacketMixin implements Stage33OwnerFreezeHooks.PacketsMounted {
    @Shadow public class_3222 field_14140;
    @Shadow public abstract void method_41255(int sequence);
    private static final String THREAD="Lnet/minecraft/class_2600;method_11073(Lnet/minecraft/class_2596;Lnet/minecraft/class_2547;Lnet/minecraft/class_3218;)V";
    @Inject(method={"method_12076(Lnet/minecraft/class_2813;)V","method_12056(Lnet/minecraft/class_2868;)V",
        "method_12062(Lnet/minecraft/class_2824;)V","method_12070(Lnet/minecraft/class_2873;)V","method_12054(Lnet/minecraft/class_2815;)V",
        "method_12061(Lnet/minecraft/class_2840;)V","method_12068(Lnet/minecraft/class_2799;)V"},
        at=@At(value="INVOKE",target=THREAD,shift=At.Shift.AFTER,remap=false),cancellable=true,require=7,expect=7,allow=7,remap=false)
    private void origins$denyInventoryPacket(CallbackInfo ci){if(Stage33OwnerFreezeHooks.denyPacket(field_14140))ci.cancel();}
    @Inject(method="method_12065(Lnet/minecraft/class_2886;)V",at=@At(value="INVOKE",target=THREAD,shift=At.Shift.AFTER,remap=false),
        cancellable=true,require=1,expect=1,allow=1,remap=false)
    private void origins$denyUse(class_2886 packet,CallbackInfo ci){if(Stage33OwnerFreezeHooks.denyUse(field_14140,packet.method_12551())){method_41255(packet.method_42081());ci.cancel();}}
    @Inject(method="method_12046(Lnet/minecraft/class_2885;)V",at=@At(value="INVOKE",target=THREAD,shift=At.Shift.AFTER,remap=false),
        cancellable=true,require=1,expect=1,allow=1,remap=false)
    private void origins$denyBlockUse(class_2885 packet,CallbackInfo ci){if(Stage33OwnerFreezeHooks.denyPacket(field_14140)){
        method_41255(packet.method_42080());var hit=packet.method_12543();Stage33OwnerFreezeHooks.resyncBlock(field_14140,hit.method_17777());
        Stage33OwnerFreezeHooks.resyncBlock(field_14140,hit.method_17777().method_10093(hit.method_17780()));ci.cancel();}}
    @Inject(method="method_12066(Lnet/minecraft/class_2846;)V",at=@At(value="INVOKE",target=THREAD,shift=At.Shift.AFTER,remap=false),
        cancellable=true,require=1,expect=1,allow=1,remap=false)
    private void origins$denyAction(class_2846 packet,CallbackInfo ci){if(Stage33OwnerFreezeHooks.denyPacket(field_14140)){
        if(packet.method_42079()>=0)method_41255(packet.method_42079());Stage33OwnerFreezeHooks.resyncBlock(field_14140,packet.method_12362());ci.cancel();}}
}
