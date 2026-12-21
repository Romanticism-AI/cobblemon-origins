package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.HexFormat;
import java.util.UUID;
import javax.crypto.Mac;
import javax.crypto.SecretKey;

/** Private receipt encoder; the only evidence parameter is the actual opaque signed native observation. */
public final class SignedBergmiteEntitlementReceipt {
    private SignedBergmiteEntitlementReceipt(){}
    static final String DOMAIN="ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V1";
    public record Recipient(UUID authenticatedProfile,String issuedRealm,UUID deployment,UUID retainedWorld,String retainedInstance){}
    public interface Review {
        /** Exact same live reviewed admission, never a tag, user record or display name. */
        Recipient current(WildDropEndObserver.SignedObservation nativeProof);
        default boolean approvedComposedMap(WildDropEndObserver.SignedObservation nativeProof){return false;}
        default boolean approvedCommercialMap(WildDropEndObserver.SignedObservation nativeProof){return false;}
        default boolean approvedCurrentMap(WildDropEndObserver.SignedObservation nativeProof){return false;}
    }

    public static byte[] sealPrivate(WildDropEndObserver.SignedObservation event,Review independent,
            SecretKey dedicatedKey)throws GeneralSecurityException{
        if(event!=null&&(event.laterMap()||event.currentMap()||event.commercialMap()))throw new IllegalStateException("composed map requires separate review");
        return seal(event,independent,dedicatedKey);
    }
    public static byte[] sealLaterMapPrivate(WildDropEndObserver.SignedObservation event,Review independent,
            SecretKey dedicatedKey)throws GeneralSecurityException{
        if(event==null||!event.laterMap()||event.commercialMap()||independent==null||!independent.approvedComposedMap(event))
            throw new IllegalStateException("independent composed map receipt review required");
        return seal(event,independent,dedicatedKey);
    }
    public static byte[] sealCurrentMapPrivate(WildDropEndObserver.SignedObservation event,Review independent,
            SecretKey dedicatedKey)throws GeneralSecurityException{
        if(event==null||!event.currentMap()||event.laterMap()||event.commercialMap()||independent==null||!independent.approvedCurrentMap(event))
            throw new IllegalStateException("independent current map receipt review required");
        return seal(event,independent,dedicatedKey);
    }
    public static byte[] sealCommercialMapPrivate(WildDropEndObserver.SignedObservation event,Review independent,
            SecretKey dedicatedKey)throws GeneralSecurityException{
        if(event==null||!event.commercialMap()||event.currentMap()||event.laterMap()||independent==null||!independent.approvedCommercialMap(event))
            throw new IllegalStateException("independent commercial map receipt review required");
        return seal(event,independent,dedicatedKey);
    }
    private static byte[] seal(WildDropEndObserver.SignedObservation event,Review independent,
            SecretKey dedicatedKey)throws GeneralSecurityException{
        if(event==null||independent==null||dedicatedKey==null||!"HmacSHA256".equals(dedicatedKey.getAlgorithm()))
            throw new IllegalStateException("Missing real native entitlement proof or private key");
        byte[] rawKey=dedicatedKey.getEncoded();
        if(rawKey==null||rawKey.length!=32)throw new IllegalStateException("Missing exact 32-byte receipt key");
        var c=event.consumedClaim();var recipient=independent.current(event);
        if(recipient==null||!c.participant().equals(recipient.authenticatedProfile())
            ||!"Articuno".equals(recipient.issuedRealm())||!c.deployment().equals(recipient.deployment())
            ||!c.retainedWorld().equals(recipient.retainedWorld())||!event.instance().equals(recipient.retainedInstance())
            ||!event.instance().matches("[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}")
            ||!event.consumedSerial().matches("[a-f0-9]{64}"))
            throw new IllegalStateException("Wrong retained native Articuno recipient scope");
        String body=String.join("\t",event.commercialMap()?"ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V5":event.currentMap()?"ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V4":event.laterMap()?"ORIGINS-BERGMITE-ENTITLEMENT-EVENT-V2":DOMAIN,c.deployment().toString(),c.retainedWorld().toString(),event.instance(),
            "split-ice-wash-f008","F008","cobblemon:bergmite","Articuno","6",c.entity().toString(),c.pokemon().toString(),
            Long.toString(c.boundSavedTick()),c.encounter().toString(),c.participant().toString(),c.battle().toString(),
            event.consumedSerial(),"NATIVE_PVW_VICTORY");
        if(event.commercialMap()||event.currentMap()||event.laterMap()){
            if(event.commercialMap()?!independent.approvedCommercialMap(event):event.currentMap()?!independent.approvedCurrentMap(event):!independent.approvedComposedMap(event))throw new IllegalStateException("map review revoked");
            body+="\t"+event.composedArchive()+"\t"+event.composedLocalPin().replace(" ","\t");
        }
        return authenticatedBody(body,dedicatedKey);
    }

    /** Protocol encoding, not a public path to supply evidence. */
    private static byte[] authenticatedBody(String body,SecretKey key)throws GeneralSecurityException{
        var mac=Mac.getInstance("HmacSHA256");mac.init(key);
        var raw=body.getBytes(StandardCharsets.US_ASCII);
        return (body+"\t"+HexFormat.of().formatHex(mac.doFinal(raw))+"\n").getBytes(StandardCharsets.US_ASCII);
    }
}
