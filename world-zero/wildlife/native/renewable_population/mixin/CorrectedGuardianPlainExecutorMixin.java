package origins.nativeproof.mixin;
import net.minecraft.class_3244;
import net.minecraft.class_7472;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import origins.nativeproof.CorrectedGuardianClassObserver;
import origins.nativeproof.CorrectedCaptureRequestObserver;
import origins.partybond.root.CorrectedCombatBondCompositionUnit;
import origins.huntxp.CorrectedTalentCommandInput;
import origins.nativeproof.CorrectedFactionMembershipNative;
import origins.workshop.CorrectedCaptureProcurementCommand;
import origins.workshop.CorrectedProfessionCommandIngress;
@Mixin(value=class_3244.class,remap=false)
abstract class CorrectedGuardianPlainExecutorMixin implements CorrectedCaptureRequestObserver.Mounted,CorrectedCombatBondCompositionUnit.Mounted,CorrectedTalentCommandInput.Mounted,CorrectedFactionMembershipNative.CommandMounted,CorrectedCaptureProcurementCommand.Mounted,CorrectedProfessionCommandIngress.Mounted{
 @Inject(method="method_44356(Lnet/minecraft/class_7472;)V",at=@At(value="HEAD",remap=false),remap=false,require=1,expect=1,allow=1)
 private void origins$guardianPlainHead(class_7472 packet,CallbackInfo ci){CorrectedGuardianClassObserver.head((class_3244)(Object)this,packet);CorrectedCaptureRequestObserver.head((class_3244)(Object)this,packet);CorrectedCombatBondCompositionUnit.head((class_3244)(Object)this,packet);CorrectedTalentCommandInput.head((class_3244)(Object)this,packet);CorrectedFactionMembershipNative.head((class_3244)(Object)this,packet);CorrectedCaptureProcurementCommand.head((class_3244)(Object)this,packet);CorrectedProfessionCommandIngress.head((class_3244)(Object)this,packet);}
 @Inject(method="method_44356(Lnet/minecraft/class_7472;)V",at=@At(value="RETURN",remap=false),remap=false,require=1,expect=1,allow=1)
 private void origins$guardianPlainTail(class_7472 packet,CallbackInfo ci){CorrectedGuardianClassObserver.tail((class_3244)(Object)this,packet);CorrectedCaptureRequestObserver.tail((class_3244)(Object)this,packet);CorrectedCombatBondCompositionUnit.tail((class_3244)(Object)this,packet);CorrectedTalentCommandInput.tail((class_3244)(Object)this,packet);CorrectedFactionMembershipNative.tail((class_3244)(Object)this,packet);CorrectedCaptureProcurementCommand.tail((class_3244)(Object)this,packet);CorrectedProfessionCommandIngress.tail((class_3244)(Object)this,packet);}
}
