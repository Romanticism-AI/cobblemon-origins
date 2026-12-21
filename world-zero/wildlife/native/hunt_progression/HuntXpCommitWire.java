package origins.huntxp;

import java.nio.charset.StandardCharsets;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Current native save+absolute mirror receipt. Only genuine opaque native
 * boundary objects can produce a signed proof; the key is host-provisioned. */
final class HuntXpCommitWire {
    static final String DOMAIN="ORIGINS-HUNT-XP-COMMIT/1";
    record Wire(String payload,String mac){}
    static String payload(HuntXpPersistentProfile p,String fileSha){
        if(p==null||!p.valid()||fileSha==null||!fileSha.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("invalid current projection");
        return String.join("|",DOMAIN,p.geometry(),p.nonce().toString(),p.world().toString(),p.owner().toString(),p.battle().toString(),p.specimen().toString(),
            p.session().toString(),p.encounter().toString(),p.family(),Integer.toString(p.cohortLevel()),Integer.toString(p.realm()),Integer.toString(p.role()),Long.toString(p.revision()),
            Integer.toString(p.previousXp()),Integer.toString(p.previousLevel()),Integer.toString(p.previousPoints()),
            Integer.toString(p.xp()),Integer.toString(p.level()),Integer.toString(p.points()),Integer.toString(p.milestones()),
            p.talents().stream().map(Object::toString).collect(java.util.stream.Collectors.joining(",")),p.outcome(),fileSha,p.stage());
    }
    static String mac(String data,byte[] key)throws java.security.GeneralSecurityException{
        if(key==null||key.length<32||key.length>128)throw new IllegalArgumentException("separate host key required");
        int any=0;for(byte b:key)any|=b;if(any==0)throw new IllegalArgumentException("default key prohibited");
        var m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));
        return HexFormat.of().formatHex(m.doFinal(data.getBytes(StandardCharsets.US_ASCII)));
    }
    static Wire sign(HuntXpNativeSave.DurableProof durable,HuntXpScoreMirror.MirrorProof mirror,byte[] key)throws java.security.GeneralSecurityException{
        if(durable==null||mirror==null||!mirror.exact(durable))return null;
        String p=payload(durable.mark(),durable.playerFileSha());return new Wire(p,mac(p,key));
    }
}
