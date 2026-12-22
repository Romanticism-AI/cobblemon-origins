package origins.nativeproof;
import java.util.List;
import java.util.Set;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;
/** Optional staged runtime Mixin gate. The offline transform config never
 * uses this plugin. No independently signed permit means zero applied hooks. */
public final class ModeV2DeploymentMixinPlugin implements IMixinConfigPlugin {
 private static boolean reviewed;
 private static ModeV2DeploymentPermit.Approved approved;
 static synchronized ModeV2DeploymentPermit.Approved permit(){
  if(!reviewed){reviewed=true;try{approved=ModeV2DeploymentPermit.fromProperties();
   // No signed deployment for some other binary may transform these classes.
   if(approved!=null){var origin=ModeV2DeploymentMixinPlugin.class.getProtectionDomain().getCodeSource();if(origin==null||!ModeV2DeploymentPermit.matchesJar(java.nio.file.Path.of(origin.getLocation().toURI()),approved.runtimeJarSha()))approved=null;}}catch(Exception|LinkageError denied){approved=null;}}
  return approved!=null&&approved.current()?approved:null;
 }
 @Override public void onLoad(String pkg){permit();}
 @Override public String getRefMapperConfig(){return null;}
 @Override public boolean shouldApplyMixin(String target,String mixin){return permit()!=null;}
 @Override public void acceptTargets(Set<String> ours,Set<String> others){}
 @Override public List<String> getMixins(){return null;}
 @Override public void preApply(String target,ClassNode node,String mixin,IMixinInfo info){}
 @Override public void postApply(String target,ClassNode node,String mixin,IMixinInfo info){}
}
