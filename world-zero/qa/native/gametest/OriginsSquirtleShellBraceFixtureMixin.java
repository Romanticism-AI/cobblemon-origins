package origins.partybond.root.fixture;
import net.minecraft.class_1282;
import net.minecraft.class_1657;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.Slice;
import origins.partybond.root.OriginsSquirtleShellBraceGameTest;
@Mixin(value=class_1657.class,remap=false)
abstract class OriginsSquirtleShellBraceFixtureMixin{
 @ModifyVariable(method="method_6074(Lnet/minecraft/class_1282;F)V",at=@At(value="STORE",ordinal=0,remap=false),index=2,argsOnly=true,slice=@Slice(from=@At(value="INVOKE",target="Lnet/minecraft/class_1657;method_6036(Lnet/minecraft/class_1282;F)F",remap=false),to=@At(value="INVOKE",target="Lnet/minecraft/class_1657;method_6067()F",ordinal=0,remap=false)),remap=false,require=1,expect=1,allow=1)
 private float origins$fixtureSquirtle(float stock,class_1282 source,float received){return OriginsSquirtleShellBraceGameTest.fixture((class_1657)(Object)this,source,stock);}
}
