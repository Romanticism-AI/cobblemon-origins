package origins.nativeproof;

import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;

/** Exact wire for the isolated mode-capable physical slot, not an ordinary-v1 receipt. */
public final class ModeCaptureSpawnProof {
    static final String NATIVE="ORIGINS-STAGE33-MODE-CAPABLE-NATIVE-V1";
    static final String REGIONAL="ORIGINS-STAGE33-MODE-CAPABLE-REGIONAL-V1";
    static final String BALL="ORIGINS-STAGE33-CAPTURE-PAID-BALL-RESERVATION-V1";
    static final String ACK="ORIGINS-STAGE33-CAPTURE-SPAWN-DURABLE-ACK-V1";
    static final String PREPARE="SAFE_NATIVE_CAPTURE_PREPARE",BOUND="EXACT_NATIVE_ADD_AND_LOAD";
    private ModeCaptureSpawnProof(){}

    static boolean key(SecretKey key){
        if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)return false;
        for(byte b:key.getEncoded())if(b!=0)return true;
        return false;
    }
    static boolean distinct(SecretKey...keys){
        for(int i=0;i<keys.length;i++){
            if(!key(keys[i]))return false;
            for(int j=0;j<i;j++)if(MessageDigest.isEqual(keys[i].getEncoded(),keys[j].getEncoded()))return false;
        }
        return true;
    }
    static byte[] mac(SecretKey k,byte[] raw)throws GeneralSecurityException{
        if(!key(k))throw new GeneralSecurityException("exact nonzero HMAC key required");
        var h=Mac.getInstance("HmacSHA256");h.init(k);return h.doFinal(raw);
    }
    static boolean authentic(SecretKey k,byte[] raw,byte[] tag)throws GeneralSecurityException{
        return tag!=null&&tag.length==32&&MessageDigest.isEqual(tag,mac(k,raw));
    }
    private static String hex(UUID u){return FiftyRegionalAdmission.hex(u);}
    private static String sha(byte[] raw)throws GeneralSecurityException{
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));
    }
    private static boolean window(long start,long end,long now,long maximum){
        return start>=0&&start<=now&&now<=end&&end-start<=maximum;
    }
    public record Identity(FiftyRegionalAdmission.Scope scope,String slot,long generation,UUID actor,UUID session,
                           UUID entity,UUID pokemon,UUID reservation){
        boolean valid(){return scope!=null&&scope.exact()&&FiftyStage33Roster.exact(slot)!=null&&generation>0&&generation<(1L<<62)
                &&FiftyRegionalAdmission.real(actor)&&FiftyRegionalAdmission.real(session)&&FiftyRegionalAdmission.real(entity)
                &&FiftyRegionalAdmission.real(pokemon)&&FiftyRegionalAdmission.real(reservation)
                &&new HashSet<>(List.of(actor,session,entity,pokemon,reservation)).size()==5;}
        Map<String,Object> fields(){
            return Map.ofEntries(Map.entry("scope",ModeCaptureNativeObserver.modeScope(scope)),Map.entry("slot",slot),
                Map.entry("generation",generation),Map.entry("actor",hex(actor)),Map.entry("session",hex(session)),
                Map.entry("entity",hex(entity)),Map.entry("pokemon",hex(pokemon)),Map.entry("reservation",hex(reservation)));
        }
    }
    public record Paid(FiftyRegionalAdmission.Scope scope,String slot,long generation,UUID actor,UUID session,UUID reservation,
                       String ballItem,String paidBallProofSha,String unitFingerprint,long observed,long expires){
        public Map<String,Object> fields(){
            return Map.ofEntries(Map.entry("schema",BALL),Map.entry("scope",ModeCaptureNativeObserver.modeScope(scope)),
                Map.entry("slot",slot),Map.entry("generation",generation),Map.entry("actor",hex(actor)),
                Map.entry("session",hex(session)),Map.entry("reservation",hex(reservation)),Map.entry("ballItem",ballItem),
                Map.entry("paidBallProofSha",paidBallProofSha),Map.entry("unitFingerprint",unitFingerprint),
                Map.entry("observed",observed),Map.entry("expires",expires));
        }
        public byte[] payload(){return FiftyRegionalAdmission.canonical(fields());}
        boolean exact(Identity i,long now){
            return i!=null&&i.valid()&&i.scope.equals(scope)&&i.slot.equals(slot)&&i.generation==generation
                &&i.actor.equals(actor)&&i.session.equals(session)&&i.reservation.equals(reservation)
                &&"cobblemon:poke_ball".equals(ballItem)&&FiftyRegionalAdmission.digest(paidBallProofSha)
                &&FiftyRegionalAdmission.digest(unitFingerprint)&&window(observed,expires,now,40);
        }
    }
    public record PaidSeal(Paid paid,byte[] tag){
        public PaidSeal{if(tag==null)throw new IllegalArgumentException("missing ball seal");tag=tag.clone();}
        @Override public byte[] tag(){return tag.clone();}
        boolean exact(Identity i,long now,SecretKey ballKey)throws GeneralSecurityException{
            return paid!=null&&paid.exact(i,now)&&authentic(ballKey,paid.payload(),tag);
        }
    }
    static Map<String,Object> regional(FiftyRegionalAdmission.Projection p,FiftyStage33Roster.Site s,long generation,long now){
        var m=new TreeMap<>(FiftyRegionalAdmission.gateFields(p,s,PREPARE,generation,now));
        m.put("schema",REGIONAL);m.put("scope",ModeCaptureNativeObserver.modeScope(p.scope()));
        return Map.copyOf(m);
    }
    static byte[] nativePayload(String kind,Identity id,Map<String,Object> fields,byte[] regional,byte[] ball)throws GeneralSecurityException{
        return FiftyRegionalAdmission.canonical(Arrays.asList(NATIVE,kind,ModeCaptureNativeObserver.modeScope(id.scope),fields,
            regional==null?null:sha(regional),ball==null?null:sha(ball)));
    }
    static Map<String,Object> fields(Identity i,long now){
        var s=FiftyStage33Roster.exact(i.slot);
        var m=new TreeMap<String,Object>();
        m.put("slot",i.slot);m.put("generation",i.generation);m.put("entity",hex(i.entity));m.put("pokemon",hex(i.pokemon));
        m.put("now",now);m.put("species",s.species());m.put("realm",s.realm());m.put("level",s.level());m.put("region",s.region());
        m.put("witness",s.witness());m.put("mode","CAPTURE_ONLY");m.put("capture_actor",hex(i.actor));
        m.put("capture_session",hex(i.session));m.put("ball_reservation",hex(i.reservation));return m;
    }
    public record Envelope(byte[] nativeTag,byte[] regional,byte[] regionalTag,byte[] ball,byte[] ballTag){
        public Envelope{
            nativeTag=copy(nativeTag);regional=copy(regional);regionalTag=copy(regionalTag);ball=copy(ball);ballTag=copy(ballTag);
        }
        private static byte[] copy(byte[] b){return b==null?null:b.clone();}
        @Override public byte[] nativeTag(){return copy(nativeTag);}
        @Override public byte[] regional(){return copy(regional);}
        @Override public byte[] regionalTag(){return copy(regionalTag);}
        @Override public byte[] ball(){return copy(ball);}
        @Override public byte[] ballTag(){return copy(ballTag);}
    }
    public record Retirement(Identity identity,String boundSerial,String terminalSerial,String retireSerial,String reason,long savedTick,long retiredTick,long observed,long expires){
        public byte[] payload(){
            var f=new TreeMap<String,Object>(identity.fields());f.put("boundSerial",boundSerial);f.put("terminalSerial",terminalSerial);f.put("retireSerial",retireSerial);f.put("reason",reason);
            f.put("savedTick",savedTick);f.put("retiredTick",retiredTick);f.put("observed",observed);f.put("expires",expires);
            return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-CAPTURE-SPAWN-RETIREMENT-ACK-V2",f));
        }
        boolean exact(Identity i,String b,String t,String why,long now){
            return i!=null&&i.valid()&&i.equals(identity)&&FiftyRegionalAdmission.digest(b)&&b.equals(boundSerial)&&FiftyRegionalAdmission.digest(t)&&t.equals(terminalSerial)
                &&FiftyRegionalAdmission.digest(retireSerial)&&new HashSet<>(List.of(boundSerial,terminalSerial,retireSerial)).size()==3&&why.equals(reason)
                &&Set.of("NATIVE_CAPTURE","NATIVE_CAPTURE_FAILED","NATIVE_CAPTURE_MISSED_RETURN").contains(reason)&&savedTick>=0&&savedTick<=retiredTick&&retiredTick<=observed&&window(observed,expires,now,20);
        }
    }
    public record RetirementSeal(Retirement retirement,byte[] tag){
        public RetirementSeal{if(tag==null)throw new IllegalArgumentException("exact capture retirement tag");tag=tag.clone();}
        @Override public byte[] tag(){return tag.clone();}
        boolean exact(Identity i,String b,String t,String reason,long now,SecretKey key)throws GeneralSecurityException{
            return retirement!=null&&retirement.exact(i,b,t,reason,now)&&authentic(key,retirement.payload(),tag);
        }
    }
    public record Ack(Identity identity,String phase,String preparedSerial,String boundSerial,long observed,long expires){
        public byte[] payload(){
            var m=new TreeMap<String,Object>(identity.fields());
            m.put("phase",phase);m.put("preparedSerial",preparedSerial);m.put("boundSerial",boundSerial);m.put("observed",observed);m.put("expires",expires);
            return FiftyRegionalAdmission.canonical(List.of(ACK,m));
        }
        boolean exact(Identity i,String expectedPhase,String p,String b,long now){
            return i!=null&&i.valid()&&i.equals(identity)&&expectedPhase.equals(phase)&&FiftyRegionalAdmission.digest(p)&&p.equals(preparedSerial)
                &&Objects.equals(b,boundSerial)&&("PENDING".equals(phase)?b==null:"BOUND".equals(phase)&&FiftyRegionalAdmission.digest(b))
                &&window(observed,expires,now,"PENDING".equals(phase)?24:20);
        }
    }
    public record AckSeal(Ack ack,byte[] tag){
        public AckSeal{if(tag==null)throw new IllegalArgumentException("missing ledger seal");tag=tag.clone();}
        @Override public byte[] tag(){return tag.clone();}
        boolean exact(Identity i,String phase,String p,String b,long now,SecretKey key)throws GeneralSecurityException{
            return ack!=null&&ack.exact(i,phase,p,b,now)&&authentic(key,ack.payload(),tag);
        }
    }
    static String serial(byte[] payload)throws GeneralSecurityException{return sha(payload);}
    static boolean due(long now,long planned,boolean durable){return now>=0&&now==planned&&durable;}
}
