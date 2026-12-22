package origins.huntxp;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
/** Distinct stable Woodland corrected native ordinary XP wire.
 * Historical wire is never used or repinned. Actual saved original+new profiles,
 * absolute native mirror and independent corrected host remain required. */
final class SelectedHuntXpCommitWire {
    static final String ARCHIVE="60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba",STAGE="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65";
    static final String POLICY="ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-XP-POLICY-V1";
    static final String PROFILE="ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-PROFILE-V1",SAVED="ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-XP-SAVED-V1";
    static boolean exact(FiftyHuntXpPersistentProfile p){return p!=null&&p.valid()&&p.selected()&&ARCHIVE.equals(p.geometry())&&STAGE.equals(p.stage());}
    static DungeonRewardCommitWire.Wire profile(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof proof,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> type,FiftyCurrentHuntProfileProof.Host host,byte[] key)throws java.security.GeneralSecurityException{
        if(proof==null||!exact(proof.mark()))return null;var current=FiftyCurrentHuntProfileProof.observe(w,a,proof,mirror,type,host);if(current==null)return null;
        var m=proof.mark();var f=current.fields();var v=new TreeMap<String,Object>();
        for(String k:List.of("scope","actor","session","role","xp","observed","nativeProfileSha"))v.put(k,f.get(k));
        v.put("scope",DungeonRewardCommitWire.scope(m));v.put("realm",List.of("articuno","zapdos","moltres").get(m.realm()-1));v.put("level",m.level());v.put("points",m.points());v.put("talents",m.talents());v.put("milestones",m.milestones());v.put("revision",m.revision());v.put("nativeFileSha",proof.playerFileSha());
        return DungeonRewardCommitWire.signed(PROFILE,v,key);
    }
    static Map<String,Object> marker(FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile after,String beforeFile)throws java.security.GeneralSecurityException{
        if(!exact(before)||!exact(after)||after.dungeonReward()||after.migration()||!FiftyHuntXpNativeSave.next(before,after)||before.points()!=after.previousPoints()||!before.talents().equals(after.talents())||before.milestones()!=after.milestones()||!FiftyHuntXpPersistentProfile.hex(beforeFile))return null;
        if(!after.claim().equals(DungeonRewardCommitWire.sha(DungeonRewardCommitWire.canonical(List.of(POLICY,DungeonRewardCommitWire.scope(after),after.terminal())))))return null;
        var m=new TreeMap<String,Object>();m.put("scope",DungeonRewardCommitWire.scope(after));m.put("claim",after.claim());m.put("terminal",after.terminal());m.put("slot",after.slot());m.put("generation",after.generation());m.put("actor",DungeonRewardCommitWire.hex(after.owner()));m.put("session",DungeonRewardCommitWire.hex(after.session()));m.put("realm",List.of("articuno","zapdos","moltres").get(after.realm()-1));m.put("role",after.role());m.put("beforeProfileSha",DungeonRewardCommitWire.profileSha(before));m.put("beforeFileSha",beforeFile);m.put("beforeRevision",before.revision());m.put("beforeXp",before.xp());m.put("beforeLevel",before.level());m.put("beforePoints",before.points());m.put("afterRevision",after.revision());m.put("xp",after.xp());m.put("level",after.level());m.put("points",after.points());m.put("talents",after.talents());m.put("milestones",after.milestones());m.put("outcome",after.outcome());return m;
    }
    static Map<String,Object> savedBody(FiftyHuntXpNativeSave.DurableProof before,FiftyHuntXpNativeSave.DurableProof after,byte[] exactMarker,UUID nonce,long savedTick)throws java.security.GeneralSecurityException{
        if(before==null||after==null||before.playerFileSha().equals(after.playerFileSha())||nonce==null||nonce.equals(new UUID(0,0))||savedTick<0||exactMarker==null||exactMarker.length>8192)return null;
        var a=after.mark();if(nonce.equals(a.owner())||nonce.equals(a.session())||nonce.equals(a.world())||nonce.equals(a.deployment()))return null;
        var m=marker(before.mark(),a,before.playerFileSha());if(m==null||!Arrays.equals(exactMarker,DungeonRewardCommitWire.canonical(m)))return null;
        var v=new TreeMap<String,Object>();v.put("scope",DungeonRewardCommitWire.scope(a));v.put("claim",a.claim());v.put("terminal",a.terminal());v.put("nonce",nonce.toString());v.put("actor",DungeonRewardCommitWire.hex(a.owner()));v.put("session",DungeonRewardCommitWire.hex(a.session()));v.put("markerSha",DungeonRewardCommitWire.sha(exactMarker));v.put("nativeFileSha",after.playerFileSha());v.put("afterProfileSha",DungeonRewardCommitWire.profileSha(a));v.put("observed",savedTick);
        var values=new TreeMap<String,Object>();for(String k:List.of("afterRevision","xp","level","points","role","milestones","talents","outcome"))values.put(k,m.get(k));v.put("after",values);return v;
    }
    static DungeonRewardCommitWire.Wire saved(FiftyHuntXpNativeSave.DurableProof before,FiftyHuntXpNativeSave.DurableProof after,FiftyHuntXpScoreMirror.MirrorProof mirror,byte[] exactMarker,UUID nonce,long savedTick,byte[] receiptKey)throws java.security.GeneralSecurityException{
        if(mirror==null||!mirror.exact(after))return null;var v=savedBody(before,after,exactMarker,nonce,savedTick);return v==null?null:DungeonRewardCommitWire.signed(SAVED,v,receiptKey);
    }
}
