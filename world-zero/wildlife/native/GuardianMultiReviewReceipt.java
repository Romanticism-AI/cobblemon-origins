package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Separate review envelope; cannot be interpreted as ORIGINS-GUARDIAN-1.
 * Not installed as a native writer or scheduler clear. */
final class GuardianMultiReviewReceipt {
    private GuardianMultiReviewReceipt(){}
    static byte[] canonical(GuardianMultiEvidence.Review r){
        if(r==null||GuardianMultiEvidence.supportProfile(r.site())==null||r.run()==null||!r.run().matches("[a-f0-9]{32}")
            ||r.observed()==null||r.observed().getEpochSecond()<=0||r.guardianFaint()<0||r.supportFaint()<0
            ||r.battle()==null||r.first()==null||r.second()==null||r.first().equals(r.second())
            ||!unique(r.battle(),r.first(),r.second(),r.guardianEntity(),r.guardian(),r.supportEntity(),r.support())
            ||!modes(r.firstMode(),r.secondMode()))throw new IllegalArgumentException("invalid symmetric review");
        return String.join("\n","ORIGINS-GUARDIAN-MULTI-REVIEW-1",r.run(),"minecraft:overworld",r.site(),
            r.battle().toString(),r.first().toString(),r.second().toString(),r.guardianEntity().toString(),r.guardian().toString(),
            r.supportEntity().toString(),r.support().toString(),Long.toString(r.observed().getEpochSecond()),
            Integer.toString(r.guardianFaint()),Integer.toString(r.supportFaint()),r.firstMode(),r.secondMode())
            .getBytes(StandardCharsets.US_ASCII);
    }
    private static boolean unique(UUID... ids){
        return Arrays.stream(ids).allMatch(id->id!=null&&(id.getMostSignificantBits()!=0||id.getLeastSignificantBits()!=0))
            &&new HashSet<>(Arrays.asList(ids)).size()==ids.length;
    }
    static boolean modes(String a,String b){
        var modes=Set.of("attack","heal","both");return a!=null&&b!=null&&modes.contains(a)&&modes.contains(b)
            &&(!a.equals("heal")||!b.equals("heal"));
    }
    static String mac(byte[] key,byte[] message){
        if(key==null||key.length<32)throw new IllegalArgumentException("fixture key only");
        try{
            var h=Mac.getInstance("HmacSHA256");h.init(new SecretKeySpec(key,"HmacSHA256"));
            return HexFormat.of().formatHex(h.doFinal(message));
        }catch(java.security.GeneralSecurityException impossible){throw new IllegalStateException(impossible);}
    }
}
