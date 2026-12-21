package origins.nativeproof.l6return;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Canonical signed handoff bytes; no callback registration, file or reward writer. */
final class L6ReturnReceipt {
    record Signed(byte[] payload,String mac) {
        Signed { payload=payload.clone(); }
        @Override public byte[] payload(){return payload.clone();}
    }
    static Signed sign(L6ReturnEvidence.Observation o, long observedEpochSecond, byte[] key) throws GeneralSecurityException {
        if (o==null || observedEpochSecond<0 || key==null || key.length<32 || o.victory()==null)
            throw new IllegalArgumentException("private return authority missing");
        var v=o.victory();
        int role=o.role();
        if (role<1 || role>v.roleOwners().size() || !v.roleOwners().get(role-1).equals(o.owner())
            || !v.site().exit.equals(o.exit()) || !v.during(o.observedAt()) || o.observedAt()<=v.verifiedAt())
            throw new IllegalArgumentException("observation must match original victory and exit");
        var p=o.exit();
        var point=p.x()+","+p.y()+","+p.z()+","+p.support();
        String envelope=String.join("\n","ORIGINS-DUNGEON-RETURN-1",v.deployment().toString(),v.run(),
            "minecraft:overworld",v.site().name,v.nativeBattle().toString(),v.originalGuardian().toString(),
            v.originalPokemon().toString(),Integer.toString(v.ticket()),Integer.toString(v.group()),
            o.owner().toString(),Integer.toString(role),Long.toString(v.verifiedAt()),Long.toString(v.expiresAt()),
            Long.toString(o.observedAt()),Long.toString(observedEpochSecond),point);
        byte[] bytes=envelope.getBytes(StandardCharsets.US_ASCII);
        Mac mac=Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(key,"HmacSHA256"));
        return new Signed(bytes,HexFormat.of().formatHex(mac.doFinal(bytes)));
    }
}
