package origins.huntxp;
import origins.nativeproof.FiftyOriginNativeSave;
import origins.nativeproof.CorrectedOriginNativeSave;
import origins.nativeproof.CorrectedOriginMarker;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import java.util.*;
/** Cross-module origin-to-sole-earned-profile migration adapter.
 * Receives only the opaque actual native origin save/current proof, never caller-made profile fields.
 * Common owner fence and independent frozen host remain required. */
final class DungeonRewardFirstServiceProof {
    /** Bind actual current durable origin to distinct independently signed selected scope. */
    private static FiftyHuntXpNativeSave.FirstService firstService(FiftyOriginNativeSave.DurableProof saved,FiftyOriginNativeSave.CurrentProof current,SelectedScopeMigration.Permit p,long now){
        try{
            if(saved==null||current==null||p==null||!p.first()||now<p.issued()||now>=p.expires())return null;
            var m=saved.marker();var f=current.fields();
            if(!m.valid()||!"PAID".equals(m.phase())||m.revision()!=5||m.xp()!=3||m.level()!=3||!p.prior().equals(f.get("scope"))||!p.actor().equals(m.owner())||!p.actor().equals(SelectedScopeMigration.id((String)f.get("actor")))||!p.session().equals(SelectedScopeMigration.id((String)f.get("session")))||!p.profileSha().equals(m.digest())||!p.profileSha().equals(f.get("nativeProfileSha"))||!p.fileSha().equals(saved.fileSha())||!p.fileSha().equals(f.get("playerFileSha"))||!Objects.equals(f.get("observed"),now))return null;
            return new FiftyHuntXpNativeSave.FirstService(m.owner(),SelectedScopeMigration.id((String)p.next().get("world")),SelectedScopeMigration.id((String)p.next().get("deployment")),p.session(),m.realm(),m.role(),m.points(),m.talents(),p.profileSha(),p.fileSha(),m.revision(),saved.originWitness(),p.next(),p.permitSha(),p.issued(),p.expires());
        }catch(RuntimeException denied){return null;}
    }
    static FiftyHuntXpNativeSave.FirstService currentSelected(FiftyOriginNativeSave origin,class_3218 world,class_3222 actor,FiftyOriginNativeSave.DurableProof saved,byte[] raw,String tag,byte[] independentPermitKey, String independentPin){
        if(origin==null||world==null||actor==null||saved==null||independentPermitKey==null)return null;
        try{
            if(!DungeonRewardCommitWire.sha(independentPermitKey).equals(independentPin))return null;
            long now=world.method_8510();var permit=SelectedScopeMigration.verifyFirstService(raw,tag,independentPermitKey,now);
            var current=origin.currentFirstService(world,actor,saved);var first=firstService(saved,current,permit,now);
            return first!=null&&world.method_8510()==now&&current.fields().equals(Objects.requireNonNull(origin.currentFirstService(world,actor,saved)).fields())?first:null;
        }catch(java.security.GeneralSecurityException|RuntimeException|LinkageError denied){return null;}
    }
    static DungeonRewardCommitWire.Wire selectedProfile(FiftyOriginNativeSave origin,class_3218 world,class_3222 actor,FiftyOriginNativeSave.DurableProof saved,byte[] raw,String tag,byte[] independentPermitKey,String independentPin,byte[] profileKey)throws java.security.GeneralSecurityException{
        if(profileKey==null||Arrays.equals(profileKey,independentPermitKey))return null;
        var p=currentSelected(origin,world,actor,saved,raw,tag,independentPermitKey,independentPin);if(p==null)return null;
        long now=world.method_8510();var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(p.selectedScope()));v.put("actor",DungeonRewardCommitWire.hex(p.owner()));v.put("session",DungeonRewardCommitWire.hex(p.session()));v.put("role",p.role());v.put("xp",3);v.put("observed",now);v.put("nativeProfileSha",p.profileSha());v.put("realm",List.of("articuno","zapdos","moltres").get(p.realm()-1));v.put("level",3);v.put("points",p.points());v.put("talents",p.talents());v.put("milestones",0);v.put("revision",0);v.put("originRevision",5);v.put("nativeFileSha",p.fileSha());v.put("originBridgeSha",p.originBridgeSha());
        var current=currentSelected(origin,world,actor,saved,raw,tag,independentPermitKey,independentPin);
        return current!=null&&current.equals(p)&&world.method_8510()==now?DungeonRewardCommitWire.signed("ORIGINS-STAGE33-DUNGEON-REWARD-PROFILE-V1",v,profileKey):null;
    }
    static final String FRESH="ORIGINS-STAGE33-CORRECTED-FRESH-FIRST-SERVICE-V1";
    record FreshWires(byte[] origin,String originMac,DungeonRewardCommitWire.Wire reward){FreshWires{origin=origin.clone();}@Override public byte[] origin(){return origin.clone();}}
    private static FiftyHuntXpNativeSave.FirstService fresh(CorrectedOriginNativeSave.DurableProof saved,CorrectedOriginNativeSave.FreshFirstServiceProof actual,long now)throws java.security.GeneralSecurityException{
        if(saved==null||actual==null||now<0||now>Long.MAX_VALUE-41)return null;
        var m=saved.marker();var f=actual.fields();var scope=new TreeMap<String,Object>(m.scope().fields());var canonical=new TreeMap<>(f);canonical.put("scope",scope);
        if(!m.valid()||!m.phase().equals("PAID")||m.revision()!=5||m.xp()!=3||m.level()!=3||!SelectedScopeMigration.corrected(scope)||
            !f.keySet().equals(Set.of("scope","actor","session","realm","role","level","xp","points","talents","originRevision","phase","observed","markerSavedTick","nativeProfileSha","nativeFileSha","originAttachment","paidReceiptSha"))||
            !scope.equals(f.get("scope"))||!DungeonRewardCommitWire.hex(m.owner()).equals(f.get("actor"))||!m.realmName().equals(f.get("realm"))||!Objects.equals(m.role(),f.get("role"))||!Objects.equals(3,f.get("xp"))||!Objects.equals(3,f.get("level"))||!Objects.equals(m.points(),f.get("points"))||!m.talents().equals(f.get("talents"))||!Objects.equals(5,f.get("originRevision"))||!"PAID".equals(f.get("phase"))||!Objects.equals(now,f.get("observed"))||!Objects.equals(m.savedTick(),f.get("markerSavedTick"))||!m.digest().equals(f.get("nativeProfileSha"))||!saved.fileSha().equals(f.get("nativeFileSha"))||!CorrectedOriginMarker.ID.equals(f.get("originAttachment"))||!m.proof().equals(f.get("paidReceiptSha"))||!actual.proofSha().equals(DungeonRewardCommitWire.sha(actual.payload()))||!Arrays.equals(actual.payload(),DungeonRewardCommitWire.canonical(List.of(FRESH,canonical))))return null;
        return new FiftyHuntXpNativeSave.FirstService(m.owner(),m.scope().world(),m.scope().deployment(),SelectedScopeMigration.id((String)f.get("session")),m.realm(),m.role(),m.points(),m.talents(),m.digest(),saved.fileSha(),5,saved.originWitness(),scope,null,now,now+41,actual.proofSha(),CorrectedOriginMarker.ID);
    }
    static FiftyHuntXpNativeSave.FirstService currentFresh(CorrectedOriginNativeSave origin,class_3218 world,class_3222 actor,CorrectedOriginNativeSave.DurableProof saved){
        if(origin==null||world==null||actor==null||saved==null)return null;
        try{
            long now=world.method_8510();var proof=origin.freshFirstService(world,actor,saved);var first=fresh(saved,proof,now);var again=origin.freshFirstService(world,actor,saved);
            return first!=null&&again!=null&&world.method_8510()==now&&proof.proofSha().equals(again.proofSha())?first:null;
        }catch(java.security.GeneralSecurityException|RuntimeException|LinkageError denied){return null;}
    }
    static FreshWires freshProfile(CorrectedOriginNativeSave origin,class_3218 world,class_3222 actor,CorrectedOriginNativeSave.DurableProof saved,byte[] freshKey,String independentPin,byte[] rewardKey)throws java.security.GeneralSecurityException{
        if(origin==null||world==null||actor==null||saved==null||freshKey==null||freshKey.length!=32||Arrays.equals(freshKey,new byte[32])||!DungeonRewardCommitWire.sha(freshKey).equals(independentPin)||rewardKey==null||rewardKey.length!=32||Arrays.equals(rewardKey,new byte[32])||Arrays.equals(freshKey,rewardKey))return null;
        long now=world.method_8510();var proof=origin.freshFirstService(world,actor,saved);var p=fresh(saved,proof,now);if(p==null)return null;
        var v=new TreeMap<String,Object>();for(String k:List.of("scope","actor","session","realm","role","level","xp","points","talents","originRevision","observed","nativeProfileSha","nativeFileSha"))v.put(k,proof.fields().get(k));
        v.put("scope",new TreeMap<>(p.selectedScope()));v.put("revision",0);v.put("milestones",0);v.put("originFreshSha",proof.proofSha());
        var again=currentFresh(origin,world,actor,saved);if(again==null||!again.equals(p)||world.method_8510()!=now)return null;
        var reward=DungeonRewardCommitWire.signed("ORIGINS-STAGE33-DUNGEON-REWARD-PROFILE-V1",v,rewardKey);
        return reward==null?null:new FreshWires(proof.payload(),HexFormat.of().formatHex(proof.seal(new SecretKeySpec(freshKey,"HmacSHA256"))),reward);
    }
    static FiftyHuntXpNativeSave.FirstService current(FiftyOriginNativeSave origin,class_3218 world,class_3222 actor,FiftyOriginNativeSave.DurableProof saved){
        if(origin==null||world==null||actor==null||saved==null)return null;
        try{
            var p=saved.marker();if(!p.valid()||!p.phase().equals("PAID")||p.revision()!=5||p.xp()!=3||p.level()!=3)return null;
            var current=origin.currentFirstService(world,actor,saved);if(current==null)return null;
            var fields=current.fields();if(!fields.get("nativeProfileSha").equals(p.digest())||!fields.get("playerFileSha").equals(saved.fileSha())||!fields.get("actor").equals(p.owner().toString().replace("-",""))||!fields.get("phase").equals("PAID"))return null;
            String session=(String)fields.get("session");if(session==null||!session.matches("[0-9a-f]{32}"))return null;
            var id=UUID.fromString(session.substring(0,8)+"-"+session.substring(8,12)+"-"+session.substring(12,16)+"-"+session.substring(16,20)+"-"+session.substring(20));
            var proof=new FiftyHuntXpNativeSave.FirstService(p.owner(),p.world(),p.deployment(),id,p.realm(),p.role(),p.points(),p.talents(),p.digest(),saved.fileSha(),p.revision(),saved.originWitness());
            return current.fields().equals(Objects.requireNonNull(origin.currentFirstService(world,actor,saved)).fields())?proof:null;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
}
