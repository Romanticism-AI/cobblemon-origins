package origins.nativeproof;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
/** Exact signed stored ordinary P/B acknowledgement, separate from capture Ball ACK. */
public final class ModeOrdinarySpawnAck {
    static final String DOMAIN="ORIGINS-STAGE33-ORDINARY-SPAWN-DURABLE-ACK-V2";
    public record Identity(FiftyRegionalAdmission.Scope scope,String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID session){
        boolean valid(){return scope!=null&&scope.exact()&&FiftyStage33Roster.exact(slot)!=null&&generation>0&&generation<(1L<<62)
            &&FiftyRegionalAdmission.real(entity)&&FiftyRegionalAdmission.real(pokemon)&&FiftyRegionalAdmission.real(actor)&&FiftyRegionalAdmission.real(session)
            &&new HashSet<>(List.of(entity,pokemon,actor,session)).size()==4;}
        Map<String,Object> fields(){return Map.of("scope",ModeCaptureNativeObserver.modeScope(scope),"slot",slot,"generation",generation,
            "entity",FiftyRegionalAdmission.hex(entity),"pokemon",FiftyRegionalAdmission.hex(pokemon),"actor",FiftyRegionalAdmission.hex(actor),"session",FiftyRegionalAdmission.hex(session));}
        Stage33PopulationModeFence.V2Seat shared(){return new Stage33PopulationModeFence.V2Seat(scope,Stage33PopulationModeFence.Role.ORDINARY_PVW,slot,generation,entity,pokemon,null,null,null);}
    }
    public record Ack(Identity identity,String phase,String preparedSerial,String boundSerial,long observed,long expires){
        public byte[] payload(){var f=new TreeMap<String,Object>(identity.fields());f.put("phase",phase);f.put("preparedSerial",preparedSerial);f.put("boundSerial",boundSerial);f.put("observed",observed);f.put("expires",expires);
            return FiftyRegionalAdmission.canonical(List.of(DOMAIN,f));}
        boolean exact(Identity i,String expected,String p,String b,long now){
            return i!=null&&i.valid()&&i.equals(identity)&&expected.equals(phase)&&FiftyRegionalAdmission.digest(p)&&p.equals(preparedSerial)
                &&Objects.equals(b,boundSerial)&&("PENDING".equals(phase)?b==null:"BOUND".equals(phase)&&FiftyRegionalAdmission.digest(b))
                &&observed>=0&&observed<=now&&now<=expires&&expires-observed<=("PENDING".equals(phase)?24:20);
        }
    }
    public record Seal(Ack ack,byte[] tag){
        public Seal{if(tag==null)throw new IllegalArgumentException("exact durable ordinary tag");tag=tag.clone();}
        @Override public byte[] tag(){return tag.clone();}
        boolean exact(Identity i,String phase,String p,String b,long now,SecretKey key)throws GeneralSecurityException{
            return ack!=null&&ack.exact(i,phase,p,b,now)&&ModeCaptureSpawnProof.authentic(key,ack.payload(),tag);
        }
    }
    public record Retirement(Identity identity,String boundSerial,String terminalSerial,String retireSerial,long savedTick,long retiredTick,long observed,long expires){
        public byte[] payload(){var f=new TreeMap<String,Object>(identity.fields());f.put("boundSerial",boundSerial);f.put("terminalSerial",terminalSerial);
            f.put("retireSerial",retireSerial);f.put("savedTick",savedTick);f.put("retiredTick",retiredTick);f.put("observed",observed);f.put("expires",expires);
            return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-ORDINARY-SPAWN-RETIREMENT-ACK-V2",f));}
        boolean exact(Identity i,String b,long now){
            return i!=null&&i.valid()&&i.equals(identity)&&FiftyRegionalAdmission.digest(b)&&b.equals(boundSerial)
                &&FiftyRegionalAdmission.digest(terminalSerial)&&FiftyRegionalAdmission.digest(retireSerial)
                &&new HashSet<>(List.of(boundSerial,terminalSerial,retireSerial)).size()==3
                &&savedTick>=0&&savedTick<=retiredTick&&retiredTick<=observed&&observed<=now&&now<=expires&&expires-observed<=20;
        }
    }
    public record RetirementSeal(Retirement retirement,byte[] tag){
        public RetirementSeal{if(tag==null)throw new IllegalArgumentException("exact durable retirement tag");tag=tag.clone();}
        @Override public byte[] tag(){return tag.clone();}
        boolean exact(Identity i,String b,long now,SecretKey key)throws GeneralSecurityException{
            return retirement!=null&&retirement.exact(i,b,now)&&ModeCaptureSpawnProof.authentic(key,retirement.payload(),tag);
        }
    }
    static Map<String,Object> modeFields(Map<String,Object> f){
        var m=new TreeMap<String,Object>(f);m.put("mode","ORDINARY_PVW");m.put("capture_actor",null);m.put("capture_session",null);m.put("ball_reservation",null);return Collections.unmodifiableMap(m);
    }
    static byte[] payload(String kind,FiftyRegionalAdmission.Scope scope,Map<String,Object> fields,String regionalHash){
        return FiftyRegionalAdmission.canonical(Arrays.asList(ModeCaptureSpawnProof.NATIVE,kind,ModeCaptureNativeObserver.modeScope(scope),fields,regionalHash,null));
    }
    private ModeOrdinarySpawnAck(){}
}
