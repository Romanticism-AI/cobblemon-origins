package origins.nativeproof;
import net.minecraft.*;
import java.util.*;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.security.GeneralSecurityException;
/** Corrected selected faction lease; same transient ID and primitive as
 * historical lane, so no second independently stacking health multiplier. */
final class SelectedFactionHealthLease {
    static final String CORRECTED_PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390",PAIR="ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1",SOLO="cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09";
    static final String GEOMETRY_BASIS="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e",POLICY="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296";
    static String sha(byte[] bytes){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));}catch(GeneralSecurityException e){throw new IllegalStateException(e);}}
    static String mac(byte[] key,byte[] raw){try{var m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));return HexFormat.of().formatHex(m.doFinal(raw));}catch(GeneralSecurityException e){throw new IllegalStateException(e);}}
    static boolean exactScope(Map<String,String> s){
        try{return s!=null&&s.keySet().equals(Set.of("deployment","world","archive","stage","packset","policy","geometryBasis","pairSelection","soloSelection"))&&s.get("deployment").matches("[0-9a-f]{32}")&&!s.get("deployment").equals("0".repeat(32))&&s.get("world").matches("[0-9a-f]{32}")&&!s.get("world").equals("0".repeat(32))&&!s.get("deployment").equals(s.get("world"))&&FiftyRegionalAdmission.digest(s.get("archive"))&&FiftyRegionalAdmission.digest(s.get("stage"))&&CORRECTED_PACKSET.equals(s.get("packset"))&&POLICY.equals(s.get("policy"))&&GEOMETRY_BASIS.equals(s.get("geometryBasis"))&&PAIR.equals(s.get("pairSelection"))&&SOLO.equals(s.get("soloSelection"));}
        catch(RuntimeException denied){return false;}
    }
    record Claim(Map<String,String> scope,String realm,UUID faction,UUID actor,UUID session,int basis,long observed,long expires,String proof){
        Claim{scope=Map.copyOf(scope);}
        Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("scope",new TreeMap<>(scope));m.put("realm",realm);m.put("faction",FiftyRegionalAdmission.hex(faction));m.put("actor",FiftyRegionalAdmission.hex(actor));m.put("session",FiftyRegionalAdmission.hex(session));m.put("maxHealthBasisPoints",basis);m.put("observed",observed);m.put("expires",expires);m.put("credentialProofSha",proof);return m;}
        boolean valid(long now){return exactScope(scope)&&Set.of("articuno","zapdos","moltres").contains(realm)&&FiftyRegionalAdmission.real(faction)&&FiftyRegionalAdmission.real(actor)&&FiftyRegionalAdmission.real(session)&&new HashSet<>(List.of(faction,actor,session)).size()==3&&basis==200&&observed>=0&&observed<=now&&now<expires&&expires-observed<=80&&FiftyRegionalAdmission.digest(proof);}
    }
    static boolean verify(Claim c,String tag,long now,byte[] key){
        try{return c!=null&&c.valid(now)&&key!=null&&key.length==32&&!Arrays.equals(key,new byte[32])&&tag!=null&&tag.matches("[0-9a-f]{64}")&&MessageDigest.isEqual(tag.getBytes(StandardCharsets.US_ASCII),mac(key,FiftyRegionalAdmission.canonical(List.of(FactionHealthNativeLease.DOMAIN,c.fields()))).getBytes(StandardCharsets.US_ASCII));}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    interface Host{default boolean exactSelectedCurrent(class_3218 w,class_3222 a,Claim claim,long tick){return false;}}
    private record Active(class_3222 actor,Claim claim,FactionHealthNativeLease.Modifier modifier){}
    private final Host host;private final byte[] key;private final Map<UUID,Active> active=new HashMap<>();
    private SelectedFactionHealthLease(Host h,byte[] key){host=h;this.key=key.clone();}
    static SelectedFactionHealthLease candidate(boolean explicit,Host h,byte[] independentKey,String pin){return explicit&&h!=null&&independentKey!=null&&independentKey.length==32&&!Arrays.equals(independentKey,new byte[32])&&sha(independentKey).equals(pin)?new SelectedFactionHealthLease(h,independentKey):null;}
    private boolean current(class_3218 w,class_3222 a,Claim c,long now){
        try{if(c==null||!c.valid(now)||!FiftyRegionalAdmission.runtime(w.method_8503(),w)||a==null||!c.actor().equals(a.method_5667())||a.field_13987==null||a.method_45163()==null||!c.session().equals(a.method_45163().comp_1085()))return false;
            var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return false;
            return FiftyRegionalAdmission.actorIdentity(w.method_8503(),w,a,a.method_45163(),(class_2535)f.get(a.field_13987))&&host.exactSelectedCurrent(w,a,c,now)&&w.method_8510()==now;
        }catch(Exception|LinkageError denied){return false;}
    }
    FactionHealthNativeLease.Result reconcile(class_3218 w,class_3222 a,Claim c,String tag){
        if(w==null||a==null||!w.method_8503().method_18854())return FactionHealthNativeLease.Result.REFUSED;
        long now=w.method_8510();UUID id=a.method_5667();var old=active.get(id);boolean allowed=verify(c,tag,now,key)&&current(w,a,c,now);
        if(old!=null&&(!allowed||old.actor()!=a||!old.claim().scope().equals(c.scope())||!old.claim().faction().equals(c.faction())||!old.claim().session().equals(c.session())||!old.claim().proof().equals(c.proof()))){
            var r=FactionHealthNativeLease.remove(old.modifier());if(r!=FactionHealthNativeLease.Result.REMOVED)return r;active.remove(id);if(!allowed)return r;old=null;}
        if(!allowed)return FactionHealthNativeLease.Result.REFUSED;
        if(old!=null){if(!FactionHealthNativeLease.owns(old.modifier())||old.modifier().attribute()!=a.method_5996(class_5134.field_23716)||c.observed()<old.claim().observed())return FactionHealthNativeLease.Result.FOREIGN;active.put(id,new Active(a,c,old.modifier()));return FactionHealthNativeLease.Result.UNCHANGED;}
        float hp=a.method_6032();var applied=FactionHealthNativeLease.add(a.method_5996(class_5134.field_23716));if(applied.modifier()!=null)active.put(id,new Active(a,c,applied.modifier()));
        if(applied.result()==FactionHealthNativeLease.Result.APPLIED){boolean hpUnchanged=a.method_6032()==hp;if(!hpUnchanged||!current(w,a,c,now)){var r=FactionHealthNativeLease.remove(applied.modifier());if(r==FactionHealthNativeLease.Result.REMOVED){active.remove(id);if(hpUnchanged&&a.method_6032()==hp)return FactionHealthNativeLease.Result.REFUSED;}return FactionHealthNativeLease.Result.HELD;}}
        return applied.result();
    }
    int expire(class_3218 w){if(w==null||!w.method_8503().method_18854())return 0;int removed=0;long now=w.method_8510();
        for(var e:List.copyOf(active.entrySet())){var old=e.getValue();if(!current(w,old.actor(),old.claim(),now)&&FactionHealthNativeLease.remove(old.modifier())==FactionHealthNativeLease.Result.REMOVED){active.remove(e.getKey(),old);removed++;}}return removed;}
}
