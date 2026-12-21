package origins.nativeproof.capstonereturn;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Signed candidate route sample; no egg issuer, registration or reward. */
final class CapstoneReturnReceipt {
    record Signed(byte[] payload,String mac) {
        Signed {payload=payload.clone();}
        @Override public byte[] payload(){return payload.clone();}
    }
    static Signed sign(CapstoneReturnWitness.Sample sample,long observedEpochSecond,byte[] key) throws GeneralSecurityException {
        if(sample==null||sample.seal()==null||key==null||key.length<32||observedEpochSecond<0)
            throw new IllegalArgumentException("missing private route authorization");
        var seal=sample.seal();
        var pads=seal.route().pads;
        var marks=sample.checkpointTicks();
        int role=sample.role();
        if(role<1||role>2||!seal.owners().get(role-1).equals(sample.owner())
            ||marks.size()!=pads.size()||!pads.getLast().equals(sample.last()))
            throw new IllegalArgumentException("wrong original role or route");
        long previous=-1;
        for(long tick:marks){
            if(!seal.current(tick)||tick<=previous)throw new IllegalArgumentException("invalid checkpoint sequence");
            previous=tick;
        }
        var last=sample.last();
        var ticks=String.join(",",marks.stream().map(String::valueOf).toList());
        var point=last.x()+","+last.y()+","+last.z()+","+last.floor();
        String text=String.join("\n","ORIGINS-CAPSTONE-RETURN-1",seal.deployment().toString(),seal.run(),
            "minecraft:overworld",seal.route().site,seal.battle().toString(),seal.guardian().toString(),
            seal.faction().toString(),seal.eggEvent(),Integer.toString(seal.ticket()),Integer.toString(seal.group()),
            sample.owner().toString(),Integer.toString(role),Long.toString(seal.observedVictory()),
            Long.toString(seal.observedSeal()),Long.toString(seal.expires()),ticks,Long.toString(observedEpochSecond),point);
        byte[] bytes=text.getBytes(StandardCharsets.US_ASCII);
        Mac mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));
        return new Signed(bytes,HexFormat.of().formatHex(mac.doFinal(bytes)));
    }
}
