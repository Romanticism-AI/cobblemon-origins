package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.security.MessageDigest;
import java.util.*;

/** Offline exact source packet verifier. Deliberately does not implement
 * actual upstream authority, authenticate a live player, or approve a boss. */
final class GuardianMultiSignedDraft {
    static final String FORMAT="ORIGINS-GUARDIAN-MULTI-RESERVATION-DRAFT-1";
    static final String FULL_FORMAT="ORIGINS-GUARDIAN-MULTI-FULL-MAP-DRAFT-1";
    record Draft(String run,String site,int nonce,int issuedTick,int expiresTick,Instant opened,Instant expires,
                 UUID first,int firstLevel,UUID second,int secondLevel,UUID firstLead,UUID secondLead,
                 UUID guardianEntity,UUID guardian,UUID supportEntity,UUID support,String ticketDigest,GuardianMultiArena.Scope scope) {
        GuardianMultiSeatAuthority.Ticket ticket(){
            return new GuardianMultiSeatAuthority.Ticket(run,site,first,second,firstLevel,secondLevel,
                nonce,issuedTick,expiresTick,expires);
        }
    }
    private static boolean u(String s){
        try{var id=UUID.fromString(s);return id.toString().equals(s)&&(id.getMostSignificantBits()!=0||id.getLeastSignificantBits()!=0);}
        catch(IllegalArgumentException denied){return false;}
    }
    private static int integer(String s){
        if(!s.matches("0|[1-9][0-9]{0,9}"))throw new IllegalArgumentException("unsigned score");return Integer.parseInt(s);
    }
    private static Instant epoch(String s){
        if(!s.matches("[1-9][0-9]{0,10}"))throw new IllegalArgumentException("epoch");return Instant.ofEpochSecond(Long.parseLong(s));
    }
    static Optional<Draft> verify(byte[] key,byte[] payload,String mac,Instant now,int tick){
        return decode(key,payload,mac,now,tick,GuardianMultiArena.ROOM_ONLY);
    }
    /** Full scope requires the explicit independently archive-verified arena object;
     * room-only draft intentionally cannot authorize full geometry. */
    static Optional<Draft> verifyFull(byte[] key,byte[] payload,String mac,Instant now,int tick,GuardianMultiArena exact){
        return exact==null||exact.scope().equals(GuardianMultiArena.ROOM_ONLY)||exact.scope().equals(GuardianMultiArena.STAGE33_PAIR)?Optional.empty()
            :decode(key,payload,mac,now,tick,exact.scope());
    }
    static Optional<Draft> reviewFullPacket(byte[] key,byte[] payload,String mac,Instant now,int tick,GuardianMultiArena.FullMap exact){
        return exact==null?Optional.empty():decode(key,payload,mac,now,tick,exact.scope);
    }
    private static Optional<Draft> decode(byte[] key,byte[] payload,String mac,Instant now,int tick,GuardianMultiArena.Scope scope){
        try{
            if(key==null||key.length<32||payload==null||payload.length>4096||mac==null||!mac.matches("[a-f0-9]{64}")
                ||now==null||tick<0||!MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),
                    GuardianMultiReviewReceipt.mac(key,payload).getBytes(StandardCharsets.US_ASCII)))return Optional.empty();
            var s=new String(payload,StandardCharsets.US_ASCII).split("\n",-1);
            boolean room=scope.equals(GuardianMultiArena.ROOM_ONLY);
            if(room?s.length!=21||!s[0].equals(FORMAT)||!s[19].equals(scope.manifest())
                :s.length!=22||!s[0].equals(FULL_FORMAT)||!s[19].equals(scope.mapGeometry())||!s[20].equals(scope.manifest()))return Optional.empty();
            if(!s[1].matches("[a-f0-9]{32}")||!s[2].equals("minecraft:overworld")
                ||GuardianMultiSeatAuthority.site(s[3])==null||!s[s.length-1].matches("[a-f0-9]{64}"))return Optional.empty();
            var ids=List.of(s[9],s[11],s[13],s[14],s[15],s[16],s[17],s[18]);
            if(ids.stream().anyMatch(x->!u(x))||new HashSet<>(ids).size()!=8)return Optional.empty();
            var d=new Draft(s[1],s[3],integer(s[4]),integer(s[5]),integer(s[6]),epoch(s[7]),epoch(s[8]),
                UUID.fromString(s[9]),integer(s[10]),UUID.fromString(s[11]),integer(s[12]),UUID.fromString(s[13]),
                UUID.fromString(s[14]),UUID.fromString(s[15]),UUID.fromString(s[16]),UUID.fromString(s[17]),
                UUID.fromString(s[18]),s[s.length-1],scope);
            if(!GuardianMultiSeatAuthority.shape(d.ticket())||d.opened().isAfter(now)||!d.expires().isAfter(now)
                ||d.expires().getEpochSecond()-d.opened().getEpochSecond()>900
                ||tick<d.issuedTick()||tick>=d.expiresTick())return Optional.empty();
            return Optional.of(d);
        }catch(RuntimeException|LinkageError denied){return Optional.empty();}
    }
    static boolean matches(Draft d,GuardianMultiEvidence.Reservation r){
        try{return d!=null&&r!=null&&d.run().equals(r.run())&&d.site().equals(r.site())&&d.expires().equals(r.expires())
            &&d.first().equals(r.first().player().method_5667())&&d.second().equals(r.second().player().method_5667())
            &&d.guardianEntity().equals(r.guardian().entity().method_5667())&&d.guardian().equals(r.guardian().pokemon().getUuid())
            &&d.supportEntity().equals(r.support().entity().method_5667())&&d.support().equals(r.support().pokemon().getUuid());}
        catch(RuntimeException|LinkageError denied){return false;}
    }
    static boolean lead(Draft d,GuardianMultiEvidence.Reservation r,GuardianMultiRoster.Lead l){
        try{return matches(d,r)&&l!=null&&((l.seat()==r.first()&&d.firstLead().equals(l.mon().getUuid()))
            ||(l.seat()==r.second()&&d.secondLead().equals(l.mon().getUuid())));}
        catch(RuntimeException|LinkageError denied){return false;}
    }
}
