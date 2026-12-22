package origins.huntxp;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import javax.crypto.*;
import javax.crypto.spec.SecretKeySpec;
import java.util.*;
/** Independent explicitly reviewed scope migration of the existing single native
 * earned profile. Preserves exact XP/role/talents/points; no automatic old clear
 * projection. Corrected selected milestone lineage must be independently current. */
final class SelectedScopeMigration {
    static final String DOMAIN="ORIGINS-STAGE33-SELECTED-PROFILE-MIGRATION-V1";
    static final String FIRST="ORIGINS-STAGE33-SELECTED-FIRST-SERVICE-REWARD-BRIDGE-V1";
    static final class Permit{
        private final Map<String,Object> prior,next;private final UUID actor,session,nonce;private final String profileSha,fileSha,milestoneSha,permitSha;private final long issued,expires;private final int milestones;private final boolean first;
        private Permit(Map<String,Object> p,Map<String,Object> n,UUID a,UUID s,UUID nonce,String profile,String file,String milestone,String sha,int count,long i,long e,boolean first){prior=Map.copyOf(p);next=Map.copyOf(n);actor=a;session=s;this.nonce=nonce;profileSha=profile;fileSha=file;milestoneSha=milestone;permitSha=sha;milestones=count;issued=i;expires=e;this.first=first;}
        boolean first(){return first;}Map<String,Object> prior(){return prior;}Map<String,Object> next(){return next;}UUID actor(){return actor;}UUID session(){return session;}String profileSha(){return profileSha;}String fileSha(){return fileSha;}long issued(){return issued;}long expires(){return expires;}
        String permitSha(){return permitSha;}String milestoneSha(){return milestoneSha;}UUID nonce(){return nonce;}
    }
    static UUID id(String s){
        if(s==null||!s.matches("[0-9a-f]{32}")||s.equals("0".repeat(32)))throw new IllegalArgumentException();
        return UUID.fromString(s.substring(0,8)+"-"+s.substring(8,12)+"-"+s.substring(12,16)+"-"+s.substring(16,20)+"-"+s.substring(20));
    }
    private static Map<String,Object> strings(JsonObject v){var map=new TreeMap<String,Object>();v.entrySet().forEach(x->{if(!x.getValue().isJsonPrimitive()||!x.getValue().getAsJsonPrimitive().isString())throw new IllegalArgumentException();map.put(x.getKey(),x.getValue().getAsString());});return map;}
    static boolean corrected(Map<String,Object> v){
        try{return v.keySet().equals(Set.of("deployment","world","archive","stage","packset","policy","geometryBasis","pairSelection","soloSelection"))&&
            !id((String)v.get("deployment")).equals(id((String)v.get("world")))&&FiftyHuntXpPersistentProfile.hex((String)v.get("archive"))&&FiftyHuntXpPersistentProfile.hex((String)v.get("stage"))&&FiftyHuntXpPersistentProfile.SELECTED_PACKSET.equals(v.get("packset"))&&FiftyHuntXpPersistentProfile.POLICY.equals(v.get("policy"))&&FiftyHuntXpPersistentProfile.GEOMETRY.equals(v.get("geometryBasis"))&&FiftyHuntXpPersistentProfile.SELECTED_PAIR.equals(v.get("pairSelection"))&&FiftyHuntXpPersistentProfile.SELECTED_SOLO.equals(v.get("soloSelection"));}
        catch(RuntimeException denied){return false;}
    }
    static Permit verify(byte[] raw,String tag,byte[] independentKey,long now){return verifyDomain(raw,tag,independentKey,now,false);}
    static Permit verifyFirstService(byte[] raw,String tag,byte[] independentKey,long now){return verifyDomain(raw,tag,independentKey,now,true);}
    private static Permit verifyDomain(byte[] raw,String tag,byte[] independentKey,long now,boolean first){
        try{
            if(raw==null||raw.length>8192||tag==null||!tag.matches("[0-9a-f]{64}")||independentKey==null||independentKey.length!=32||Arrays.equals(independentKey,new byte[32]))return null;
            var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(independentKey,"HmacSHA256"));if(!MessageDigest.isEqual(HexFormat.of().parseHex(tag),mac.doFinal(raw)))return null;
            var doc=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(doc.size()!=2||!(first?FIRST:DOMAIN).equals(doc.get(0).getAsString()))return null;var v=doc.get(1).getAsJsonObject();
            if(!v.keySet().equals(Set.of("prior","next","actor","session","nonce","oldProfileSha","oldFileSha","selectedMilestoneSha","milestones","issued","expires")))return null;
            var prior=strings(v.getAsJsonObject("prior"));var next=strings(v.getAsJsonObject("next"));
            if(!prior.keySet().equals(Set.of("deployment","world","archive","stage","packset","policy"))||!FiftyHuntXpPersistentProfile.GEOMETRY.equals(prior.get("archive"))||!FiftyHuntXpPersistentProfile.STAGE.equals(prior.get("stage"))||!FiftyHuntXpPersistentProfile.PACKSET.equals(prior.get("packset"))||!FiftyHuntXpPersistentProfile.POLICY.equals(prior.get("policy"))||!corrected(next)||prior.get("deployment").equals(next.get("deployment")))return null;
            var a=id(v.get("actor").getAsString());var s=id(v.get("session").getAsString());var nonce=id(v.get("nonce").getAsString());
            if(new HashSet<>(List.of(a,s,nonce,id((String)prior.get("deployment")),id((String)next.get("deployment")))).size()!=5)return null;
            String profile=v.get("oldProfileSha").getAsString(),file=v.get("oldFileSha").getAsString(),milestone=v.get("selectedMilestoneSha").getAsString();
            if(!FiftyHuntXpPersistentProfile.hex(profile)||!FiftyHuntXpPersistentProfile.hex(file)||!FiftyHuntXpPersistentProfile.hex(milestone)||new HashSet<>(List.of(profile,file,milestone)).size()!=3)return null;
            long issued=v.get("issued").getAsLong(),expires=v.get("expires").getAsLong();int count=v.get("milestones").getAsInt();if(issued<0||issued>now||expires<=now||expires-issued>80||count<0||count>3||first&&count!=1)return null;
            var canonical=new TreeMap<String,Object>();canonical.put("prior",prior);canonical.put("next",next);canonical.put("actor",DungeonRewardCommitWire.hex(a));canonical.put("session",DungeonRewardCommitWire.hex(s));canonical.put("nonce",DungeonRewardCommitWire.hex(nonce));canonical.put("oldProfileSha",profile);canonical.put("oldFileSha",file);canonical.put("selectedMilestoneSha",milestone);canonical.put("milestones",count);canonical.put("issued",issued);canonical.put("expires",expires);
            if(!Arrays.equals(raw,DungeonRewardCommitWire.canonical(List.of(first?FIRST:DOMAIN,canonical))))return null;
            return new Permit(prior,next,a,s,nonce,profile,file,milestone,DungeonRewardCommitWire.sha(raw),count,issued,expires,first);
        }catch(RuntimeException|GeneralSecurityException denied){return null;}
    }
    static DungeonRewardCommitWire.Wire savedReceipt(FiftyHuntXpNativeSave.DurableProof previous,FiftyHuntXpNativeSave.DurableProof saved,Permit p,long tick,byte[] independentReceiptKey)throws GeneralSecurityException{
        if(saved==null||!exact(previous,saved.mark(),p,tick)||previous.playerFileSha().equals(saved.playerFileSha()))return null;
        var a=saved.mark();var v=new TreeMap<String,Object>();v.put("scope",DungeonRewardCommitWire.scope(a));v.put("actor",DungeonRewardCommitWire.hex(a.owner()));v.put("session",DungeonRewardCommitWire.hex(a.session()));v.put("nonce",p.nonce.toString());v.put("permitSha",p.permitSha);v.put("oldProfileSha",p.profileSha);v.put("nativeFileSha",saved.playerFileSha());v.put("afterProfileSha",DungeonRewardCommitWire.profileSha(a));v.put("xp",a.xp());v.put("level",a.level());v.put("role",a.role());v.put("profileRevision",a.revision());v.put("milestones",a.milestones());v.put("observed",tick);
        return DungeonRewardCommitWire.signed("ORIGINS-STAGE33-SELECTED-PROFILE-MIGRATION-SAVED-V1",v,independentReceiptKey);
    }
    static boolean exact(FiftyHuntXpNativeSave.DurableProof previous,FiftyHuntXpPersistentProfile after,Permit p,long now){
        try{
            if(previous==null||after==null||p==null||p.first||now<p.issued||now>=p.expires||!after.valid()||!after.migration()||!after.selected())return false;
            var before=previous.mark();
            return before.valid()&&before.historic()&&p.prior.equals(DungeonRewardCommitWire.scope(before))&&p.next.equals(DungeonRewardCommitWire.scope(after))&&p.actor.equals(before.owner())&&p.actor.equals(after.owner())&&p.session.equals(after.session())&&p.profileSha.equals(DungeonRewardCommitWire.profileSha(before))&&p.fileSha.equals(previous.playerFileSha())&&after.claim().equals(p.permitSha)&&after.terminal().equals(p.profileSha)&&before.realm()==after.realm()&&before.role()==after.role()&&before.xp()==after.xp()&&before.level()==after.level()&&before.points()==after.points()&&after.previousXp()==before.xp()&&after.previousLevel()==before.level()&&after.previousPoints()==before.points()&&before.talents().equals(after.talents())&&after.revision()==before.revision()+1&&after.milestones()==p.milestones;
        }catch(RuntimeException|GeneralSecurityException denied){return false;}
    }
}
