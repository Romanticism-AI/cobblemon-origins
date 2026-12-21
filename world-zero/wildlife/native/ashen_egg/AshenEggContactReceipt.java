package origins.nativeproof.ashenegg;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Signed contact observation only; not an egg seal, item, or activation. */
final class AshenEggContactReceipt {
    record Signed(byte[] payload,String mac) {
        Signed{payload=payload.clone();}
        @Override public byte[] payload(){return payload.clone();}
    }
    static Signed sign(AshenEggWitness.Sample sample,long epochSecond,byte[] key) throws GeneralSecurityException {
        if(sample==null||sample.victory()==null||key==null||key.length<32||epochSecond<0)
            throw new IllegalArgumentException("missing private contact observation");
        var v=sample.victory();
        int role=sample.role();
        if(role<1||role>2||!v.owners().get(role-1).equals(sample.owner())
            ||!AshenEggWitness.PADS.get(role-1).equals(sample.feet())||!AshenEggWitness.DAIS.equals(sample.hit())
            ||!v.current(sample.observedWorldTick()))
            throw new IllegalArgumentException("wrong original role or contact");
        var feet=sample.feet();
        var hit=sample.hit();
        String text=String.join("\n","ORIGINS-ASHEN-EGG-CONTACT-1",v.deployment().toString(),v.run(),
            "minecraft:overworld","ashencrown",v.nativeBattle().toString(),v.guardian().toString(),
            v.faction().toString(),Integer.toString(v.ticket()),Integer.toString(v.group()),
            sample.owner().toString(),Integer.toString(role),Long.toString(v.acceptedWorldTick()),
            Long.toString(v.expiresWorldTick()),Long.toString(sample.observedWorldTick()),Long.toString(epochSecond),
            feet.x()+","+feet.y()+","+feet.z(),hit.x()+","+hit.y()+","+hit.z());
        byte[] bytes=text.getBytes(StandardCharsets.US_ASCII);
        Mac mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));
        return new Signed(bytes,HexFormat.of().formatHex(mac.doFinal(bytes)));
    }
}
