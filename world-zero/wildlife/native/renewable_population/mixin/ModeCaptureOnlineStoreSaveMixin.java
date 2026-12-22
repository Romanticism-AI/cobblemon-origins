package origins.nativeproof.mixin;
import java.util.UUID;
import com.cobblemon.mod.common.api.storage.adapter.flatfile.OneToOneFileStoreAdapter;
import origins.nativeproof.ModeCaptureOnlineStoreWitness;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
/** Released native copy/delete completion, not a save writer. OFF config. */
@Mixin(value=OneToOneFileStoreAdapter.class,remap=false)
public abstract class ModeCaptureOnlineStoreSaveMixin implements ModeCaptureOnlineStoreWitness.Mounted{
 @Inject(method="save(Ljava/lang/Class;Ljava/util/UUID;Ljava/lang/Object;)V",at=@At("RETURN"),require=1,expect=1,allow=1,remap=false)
 private void origins$observeOnlineStore(Class<?> store,UUID owner,Object serialized,CallbackInfo ci){ModeCaptureOnlineStoreWitness.completed(this,store,owner,serialized);}
}
