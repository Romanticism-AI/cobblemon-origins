package origins.huntxp;
import origins.nativeproof.FiftyOriginNativeSave;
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
