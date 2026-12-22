package origins.huntxp;

import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Exact same-file native dungeon reward receipt. No new profile attachment,
 * independent host, key, signup, item delivery, or faction buff installed. */
final class DungeonRewardCommitWire {
    private static final Gson JSON=new Gson();
    record Wire(byte[] raw,String mac){Wire{raw=raw.clone();}@Override public byte[] raw(){return raw.clone();}}
    static String sha(byte[] raw)throws java.security.GeneralSecurityException{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
    static byte[] canonical(Object value){return JSON.toJson(value).getBytes(StandardCharsets.US_ASCII);}
    static String hex(UUID value){return value.toString().replace("-","");}
    static Map<String,Object> scope(FiftyHuntXpPersistentProfile p){
        var m=new TreeMap<String,Object>();m.put("deployment",hex(p.deployment()));m.put("world",hex(p.world()));m.put("archive",p.geometry());m.put("policy",p.policy());m.put("stage",p.stage());m.put("packset",p.packset());if(p.selected()){m.put("geometryBasis",FiftyHuntXpPersistentProfile.GEOMETRY);m.put("pairSelection",FiftyHuntXpPersistentProfile.SELECTED_PAIR);m.put("soloSelection",FiftyHuntXpPersistentProfile.SELECTED_SOLO);}return m;
    }
    static String profileSha(FiftyHuntXpPersistentProfile p)throws java.security.GeneralSecurityException{
        var m=new TreeMap<String,Object>(scope(p));m.put("owner",hex(p.owner()));m.put("session",hex(p.session()));m.put("claim",p.claim());m.put("terminal",p.terminal());m.put("slot",p.slot());m.put("generation",p.generation());m.put("realm",p.realm());m.put("role",p.role());m.put("xp",p.xp());m.put("level",p.level());m.put("points",p.points());m.put("talents",p.talents());m.put("milestones",p.milestones());m.put("revision",p.revision());m.put("previousXp",p.previousXp());m.put("previousLevel",p.previousLevel());m.put("previousPoints",p.previousPoints());m.put("outcome",p.outcome());return sha(canonical(m));
    }
    static Map<String,Object> marker(FiftyHuntXpPersistentProfile before,FiftyHuntXpPersistentProfile after,String beforeFile)throws java.security.GeneralSecurityException{
        if(before==null||after==null||!before.valid()||!after.dungeonReward()||!FiftyHuntXpNativeSave.next(before,after)||!before.talents().equals(after.talents())||before.points()!=after.previousPoints()||!FiftyHuntXpPersistentProfile.hex(beforeFile))return null;
        var m=new TreeMap<String,Object>();m.put("claim",after.claim());m.put("terminal",after.terminal());m.put("site",after.slot().substring("dungeon/".length()));m.put("actor",hex(after.owner()));m.put("session",hex(after.session()));m.put("beforeProfileSha",profileSha(before));m.put("beforeFileSha",beforeFile);m.put("beforeRevision",before.revision());m.put("beforeXp",before.xp());m.put("beforeLevel",before.level());m.put("beforePoints",before.points());m.put("realm",List.of("articuno","zapdos","moltres").get(after.realm()-1));m.put("afterRevision",after.revision());m.put("xp",after.xp());m.put("level",after.level());m.put("points",after.points());m.put("role",after.role());m.put("milestones",after.milestones());m.put("talents",after.talents());m.put("eggAttunement",FiftyHuntXpPersistentProfile.DUNGEONS.get(after.slot())%100==10);return m;
    }
    static Map<String,Object> firstMarker(FiftyHuntXpNativeSave.FirstService before,FiftyHuntXpPersistentProfile a){
        if(before==null||!before.exact(a))return null;
        var m=new TreeMap<String,Object>();m.put("originRevision",before.originRevision());if(before.originBridgeSha()!=null)m.put("originBridgeSha",before.originBridgeSha());if(before.originFreshSha()!=null)m.put("originFreshSha",before.originFreshSha());m.put("claim",a.claim());m.put("terminal",a.terminal());m.put("site",a.slot().substring("dungeon/".length()));m.put("actor",hex(a.owner()));m.put("session",hex(a.session()));m.put("beforeProfileSha",before.profileSha());m.put("beforeFileSha",before.fileSha());m.put("beforeRevision",0);m.put("beforeXp",3);m.put("beforeLevel",3);m.put("beforePoints",before.points());m.put("realm",List.of("articuno","zapdos","moltres").get(a.realm()-1));m.put("afterRevision",a.revision());m.put("xp",a.xp());m.put("level",a.level());m.put("points",a.points());m.put("role",a.role());m.put("milestones",a.milestones());m.put("talents",a.talents());m.put("eggAttunement",false);return m;
    }
    static Wire savedFirstService(FiftyHuntXpNativeSave.FirstService before,FiftyHuntXpNativeSave.DurableProof after,byte[] exactMarker,UUID nonce,long savedTick,byte[] independentReceiptKey)throws java.security.GeneralSecurityException{
        if(before==null||after==null||!before.validAt(savedTick)||!after.exactOrigin(before)||nonce==null||nonce.equals(new UUID(0,0))||savedTick<0||exactMarker==null||exactMarker.length>8192)return null;
        var a=after.mark();if(nonce.equals(a.owner())||nonce.equals(a.session())||nonce.equals(a.world())||nonce.equals(a.deployment())||before.fileSha().equals(after.playerFileSha()))return null;
        var marker=firstMarker(before,a);if(marker==null||!Arrays.equals(exactMarker,canonical(marker)))return null;
        var v=new TreeMap<String,Object>();v.put("scope",scope(a));v.put("claim",a.claim());v.put("nonce",nonce.toString());v.put("actor",hex(a.owner()));v.put("session",hex(a.session()));v.put("markerSha",sha(exactMarker));v.put("nativeFileSha",after.playerFileSha());v.put("afterProfileSha",profileSha(a));v.put("after",after(marker));v.put("observed",savedTick);
        return signed("ORIGINS-STAGE33-DUNGEON-REWARD-SAVED-V1",v,independentReceiptKey);
    }
    private static Map<String,Object> after(Map<String,Object> m){
        var a=new TreeMap<String,Object>();for(String k:List.of("afterRevision","xp","level","points","role","milestones","talents","eggAttunement"))a.put(k,m.get(k));return a;
    }
    static Wire saved(FiftyHuntXpNativeSave.DurableProof before,FiftyHuntXpNativeSave.DurableProof after,byte[] exactMarker,UUID nonce,long savedTick,byte[] independentReceiptKey)throws java.security.GeneralSecurityException{
        if(before==null||after==null||nonce==null||nonce.equals(new UUID(0,0))||savedTick<0||exactMarker==null||exactMarker.length>8192||independentReceiptKey==null||independentReceiptKey.length!=32||Arrays.equals(independentReceiptKey,new byte[32]))return null;
        var a=after.mark();var b=before.mark();if(nonce.equals(a.owner())||nonce.equals(a.session())||nonce.equals(a.world())||nonce.equals(a.deployment())||before.playerFileSha().equals(after.playerFileSha()))return null;
        var marker=marker(b,a,before.playerFileSha());if(marker==null||!Arrays.equals(exactMarker,canonical(marker)))return null;
        var v=new TreeMap<String,Object>();v.put("scope",scope(a));v.put("claim",a.claim());v.put("nonce",nonce.toString());v.put("actor",hex(a.owner()));v.put("session",hex(a.session()));v.put("markerSha",sha(exactMarker));v.put("nativeFileSha",after.playerFileSha());v.put("afterProfileSha",profileSha(a));v.put("after",after(marker));v.put("observed",savedTick);
        return signed("ORIGINS-STAGE33-DUNGEON-REWARD-SAVED-V1",v,independentReceiptKey);
    }
    static Wire signed(String domain,Map<String,Object> v,byte[] key)throws java.security.GeneralSecurityException{
        if(key==null||key.length!=32||Arrays.equals(key,new byte[32]))return null;
        var raw=canonical(List.of(domain,v));var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));return new Wire(raw,HexFormat.of().formatHex(mac.doFinal(raw)));
    }
}
