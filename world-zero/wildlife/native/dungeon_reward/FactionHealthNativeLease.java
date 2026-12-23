package origins.nativeproof;
import net.minecraft.*;
import java.util.*;
import java.security.*;
import javax.crypto.*;
import javax.crypto.spec.SecretKeySpec;

/** Single transient, nonstacking +2% max-health faction entitlement.
 * Exact independently signed membership/first victory, current authenticated actor,
 * and automatic revocation on stale lease are required. No healing or registration. */
final class FactionHealthNativeLease {
    static final String DOMAIN="ORIGINS-STAGE33-FACTION-HEALTH-LEASE-V1";
    record Claim(FiftyRegionalAdmission.Scope scope,String realm,UUID faction,UUID actor,UUID session,int basis,long observed,long expires,String proof){
        Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("scope",scope.fields());m.put("realm",realm);m.put("faction",FiftyRegionalAdmission.hex(faction));m.put("actor",FiftyRegionalAdmission.hex(actor));m.put("session",FiftyRegionalAdmission.hex(session));m.put("maxHealthBasisPoints",basis);m.put("observed",observed);m.put("expires",expires);m.put("credentialProofSha",proof);return m;}
        boolean valid(long now){return scope!=null&&scope.exact()&&Set.of("articuno","zapdos","moltres").contains(realm)&&FiftyRegionalAdmission.real(faction)&&FiftyRegionalAdmission.real(actor)&&FiftyRegionalAdmission.real(session)&&new HashSet<>(List.of(faction,actor,session)).size()==3&&basis==200&&observed>=0&&observed<=now&&now<expires&&expires-observed>0&&expires-observed<=80&&FiftyRegionalAdmission.digest(proof);}
    }
    record Signed(Claim claim,byte[] tag){Signed{tag=tag.clone();}@Override public byte[] tag(){return tag.clone();}}
    enum Result{APPLIED,REMOVED,UNCHANGED,REFUSED,FOREIGN,HELD}
    record Modifier(class_1324 attribute,class_1322 exact){}
    record Applied(Result result,Modifier modifier){}
    static class_2960 id(){return FactionHealthModifierPrimitive.id();}
    static boolean valid(class_1324 a){return FactionHealthModifierPrimitive.valid(a);}
    private static FactionHealthModifierPrimitive.Modifier primitive(Modifier m){return m==null?null:new FactionHealthModifierPrimitive.Modifier(m.attribute(),m.exact());}
    static boolean owns(Modifier m){return FactionHealthModifierPrimitive.owns(primitive(m));}
    static boolean ratio(double a,double b){return FactionHealthModifierPrimitive.ratio(a,b);}
    static Applied add(class_1324 a){var p=FactionHealthModifierPrimitive.add(a);var m=p.modifier();return new Applied(Result.valueOf(p.result().name()),m==null?null:new Modifier(m.attribute(),m.exact()));}
    static Result remove(Modifier m){return Result.valueOf(FactionHealthModifierPrimitive.remove(primitive(m)).name());}
    static boolean verified(Signed s,long now,byte[] independentKey){
        try{if(s==null||s.claim()==null||!s.claim().valid(now)||independentKey==null||independentKey.length!=32||Arrays.equals(independentKey,new byte[32])||s.tag().length!=32)return false;
            var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(independentKey,"HmacSHA256"));return MessageDigest.isEqual(s.tag(),mac.doFinal(FiftyRegionalAdmission.canonical(List.of(DOMAIN,s.claim().fields()))));
        }catch(RuntimeException|GeneralSecurityException denied){return false;}
    }
    interface Host{
        /** Independent current saved realm/member/faction/first-clear lease and owner identity; default disabled. */
        default boolean exactCurrent(class_3218 w,class_3222 actor,Claim claim,long tick){return false;}
    }
    private record Active(class_3222 actor,Claim claim,Modifier marker){}
    private final Host host;private final byte[] key;private final Map<UUID,Active> active=new HashMap<>();
    private FactionHealthNativeLease(Host h,byte[] k){host=h;key=k.clone();}
    static FactionHealthNativeLease candidate(boolean explicit,Host h,byte[] key){return explicit&&h!=null&&key!=null&&key.length==32&&!Arrays.equals(key,new byte[32])?new FactionHealthNativeLease(h,key):null;}
    private static boolean actor(class_3218 w,class_3222 a,Claim c){
        try{
            if(!FiftyRegionalAdmission.runtime(w.method_8503(),w)||a==null||!c.actor().equals(a.method_5667())||a.field_13987==null||a.method_45163()==null||!c.session().equals(a.method_45163().comp_1085()))return false;
            var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return false;
            return FiftyRegionalAdmission.actor(w.method_8503(),w,a,a.method_45163(),(class_2535)f.get(a.field_13987));
        }catch(Exception|LinkageError denied){return false;}
    }
    Result reconcile(class_3218 w,class_3222 a,Signed incoming){
        if(w==null||a==null||!w.method_8503().method_18854())return Result.REFUSED;
        long now=w.method_8510();UUID id=a.method_5667();var old=active.get(id);Claim c=incoming==null?null:incoming.claim();
        boolean allowed=verified(incoming,now,key)&&actor(w,a,c)&&host.exactCurrent(w,a,c,now)&&w.method_8510()==now;
        if(old!=null&&(!allowed||old.actor()!=a||!old.claim().scope().equals(c.scope())||!old.claim().faction().equals(c.faction())||!old.claim().session().equals(c.session())||!old.claim().proof().equals(c.proof()))){
            var r=remove(old.marker());if(r!=Result.REMOVED)return r;active.remove(id);if(!allowed)return r;old=null;
        }
        if(!allowed)return Result.REFUSED;
        if(old!=null){
            if(!owns(old.marker())||old.marker().attribute()!=a.method_5996(class_5134.field_23716)||c.observed()<old.claim().observed())return Result.FOREIGN;
            active.put(id,new Active(a,c,old.marker()));return Result.UNCHANGED;
        }
        float currentHp=a.method_6032();var applied=add(a.method_5996(class_5134.field_23716));
        if(applied.modifier()!=null)active.put(id,new Active(a,c,applied.modifier()));
        if(applied.result()==Result.APPLIED&&(a.method_6032()!=currentHp||!host.exactCurrent(w,a,c,now))){var r=remove(applied.modifier());if(r==Result.REMOVED)active.remove(id);return Result.HELD;}
        return applied.result();
    }
    /** Future authenticated world tick callback must call this even without
     * an incoming lease, so disconnect, death, expiry or membership loss revokes. */
    int expire(class_3218 w){
        if(w==null||!w.method_8503().method_18854())return 0;
        long now=w.method_8510();int removed=0;
        for(var e:List.copyOf(active.entrySet())){
            var old=e.getValue();var c=old.claim();
            boolean valid=c.valid(now)&&actor(w,old.actor(),c)&&host.exactCurrent(w,old.actor(),c,now)&&owns(old.marker());
            if(!valid&&remove(old.marker())==Result.REMOVED){active.remove(e.getKey(),old);removed++;}
        }
        return removed;
    }
    Result revoke(class_3218 w,UUID owner){
        if(w==null||owner==null||!w.method_8503().method_18854())return Result.REFUSED;var old=active.get(owner);if(old==null)return Result.UNCHANGED;
        var r=remove(old.marker());if(r==Result.REMOVED)active.remove(owner);return r;
    }
}
