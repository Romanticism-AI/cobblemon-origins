package origins.huntxp;
import origins.nativeproof.FiftyOriginNativeSave;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import java.util.*;
/** Cross-module origin-to-sole-earned-profile migration adapter.
 * Receives only the opaque actual native origin save/current proof, never caller-made profile fields.
 * Common owner fence and independent frozen host remain required. */
final class DungeonRewardFirstServiceProof {
    static FiftyHuntXpNativeSave.FirstService current(FiftyOriginNativeSave origin,class_3218 world,class_3222 actor,FiftyOriginNativeSave.DurableProof saved){
        if(origin==null||world==null||actor==null||saved==null)return null;
        try{
            var p=saved.marker();if(!p.valid()||!p.phase().equals("PAID")||p.revision()!=5||p.xp()!=3||p.level()!=3)return null;
            var current=origin.currentRead(world,actor,saved);if(current==null)return null;
            var fields=current.fields();if(!fields.get("nativeProfileSha").equals(p.digest())||!fields.get("playerFileSha").equals(saved.fileSha())||!fields.get("actor").equals(p.owner().toString().replace("-",""))||!fields.get("phase").equals("PAID"))return null;
            String session=(String)fields.get("session");if(session==null||!session.matches("[0-9a-f]{32}"))return null;
            var id=UUID.fromString(session.substring(0,8)+"-"+session.substring(8,12)+"-"+session.substring(12,16)+"-"+session.substring(16,20)+"-"+session.substring(20));
            var proof=new FiftyHuntXpNativeSave.FirstService(p.owner(),p.world(),p.deployment(),id,p.realm(),p.role(),p.points(),p.talents(),p.digest(),saved.fileSha(),p.revision(),saved.originWitness());
            return current.fields().equals(Objects.requireNonNull(origin.currentRead(world,actor,saved)).fields())?proof:null;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
}
