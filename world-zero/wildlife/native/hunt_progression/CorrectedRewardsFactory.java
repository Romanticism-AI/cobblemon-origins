package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.wilddrops.CorrectedDropHostTransport;
/** Explicit native reward assembly. Requires independently reviewed faction
 * membership and native DROP host; no substitute or implicit production arm. */
public final class CorrectedRewardsFactory {
 public static CorrectedRewardsCompositionUnit candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedOriginScope scope,UUID boot,CorrectedCharacterProfileFactory.Descriptors descriptors,CorrectedCharacterTalentUnit character,CorrectedOriginPrivateAdmission origin,CorrectedProgressionMailbox mailbox,CorrectedFactionRewardLane.Host faction,CorrectedDropHostTransport drop,AttachmentType<?> dropReceipt,byte[] rewardProfile,byte[] xpProfile,byte[] freshOrigin,byte[] rewardReceipt,byte[] xpReceipt,byte[] factionKey){
  try{var p=CorrectedProgressionProfileSource.candidate(explicit,s,w,f,code,character,origin,rewardProfile,xpProfile,freshOrigin,DungeonRewardCommitWire.sha(freshOrigin));return candidateWithSource(explicit,s,w,f,code,scope,boot,descriptors,character,origin,p,mailbox,faction,drop,dropReceipt,rewardProfile,xpProfile,freshOrigin,rewardReceipt,xpReceipt,factionKey);}catch(Exception|LinkageError denied){return null;}
 }
 /** DROP and REWARDS share exactly the same sealed native progression
  * source, rather than separate profile interpretations. */
 public static CorrectedRewardsCompositionUnit candidateWithSource(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,CorrectedOriginScope scope,UUID boot,CorrectedCharacterProfileFactory.Descriptors descriptors,CorrectedCharacterTalentUnit character,CorrectedOriginPrivateAdmission origin,CorrectedProgressionProfileSource source,CorrectedProgressionMailbox mailbox,CorrectedFactionRewardLane.Host faction,CorrectedDropHostTransport drop,AttachmentType<?> dropReceipt,byte[] rewardProfile,byte[] xpProfile,byte[] freshOrigin,byte[] rewardReceipt,byte[] xpReceipt,byte[] factionKey){
  try{
   if(!explicit||s==null||w==null||f==null||code==null||scope==null||!scope.exact()||boot==null||descriptors==null||descriptors.earnedType()==null||character==null||!character.boundTo(s,w,f)||origin==null||mailbox==null||!mailbox.exact(scope,boot)||faction==null||drop==null||!CorrectedDropHostTransport.validDescriptor(dropReceipt)||!s.method_18854()||s.method_3788()!=0||!f.accepts(s,f.scope())||!mailbox.distinctFrom(rewardProfile,xpProfile,freshOrigin,rewardReceipt,xpReceipt,factionKey)||!code.matchesActualClassOrigin(CorrectedRewardsFactory.class)||!code.matchesActualClassOrigin(CorrectedProgressionAdmission.class))return null;
   if(source==null||!source.boundTo(s,w,f,code,character,origin,rewardProfile,xpProfile,freshOrigin))return null;var host=new CorrectedProgressionAdmission(s,w,f,code,scope,boot,source,mailbox);
   return new CorrectedRewardsCompositionUnit(s,w,f,code,scope,descriptors.earnedType(),host,faction,rewardReceipt,DungeonRewardCommitWire.sha(rewardReceipt),factionKey,DungeonRewardCommitWire.sha(factionKey),xpReceipt,DungeonRewardCommitWire.sha(xpReceipt),drop,dropReceipt);
  }catch(Exception|LinkageError refused){return null;}
 }
 private CorrectedRewardsFactory(){}
}
