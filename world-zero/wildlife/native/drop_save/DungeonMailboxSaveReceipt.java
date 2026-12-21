package origins.wilddrops.save;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.HexFormat;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_7225;

/** Signs only the exact offline recovered same-record fixture marker.
 * No actual player save source, native inventory write, or production key.
 */
final class DungeonMailboxSaveReceipt {
    record Signed(byte[] payload,String mac){
        Signed{payload=payload.clone();}
        @Override public byte[] payload(){return payload.clone();}
    }
    private static final Pattern HEX=Pattern.compile("[a-f0-9]{64}");
    static Signed review(byte[] raw,SameRecordReceiptReview.Expected expected,
            AttachmentType<SameRecordReceiptReview.Record> type,class_7225.class_7874 registry,
            String receipt,String intent,String payloadDigest,byte[] fixtureKey)
            throws IOException,GeneralSecurityException {
        if(fixtureKey==null||fixtureKey.length<32||receipt==null||intent==null||payloadDigest==null
            ||!HEX.matcher(receipt).matches()||!HEX.matcher(intent).matches()||!HEX.matcher(payloadDigest).matches())
            throw new IllegalStateException("exact private fixture save receipt required");
        // The existing reader requires an independently expected generation
        // and exact compressed bytes, and the OFF fixture root marker.
        var recovered=SameRecordReceiptReview.recover(raw,expected,type,registry);
        var mark=recovered.entries().getLast();
        if(!mark.claim().equals(receipt)||!mark.intent().equals(intent)||!mark.digest().equals(payloadDigest)
            ||mark.generation()!=expected.generation())throw new IllegalStateException("wrong exact same-record mailbox marker");
        byte[] payload=String.join("\n","ORIGINS-DUNGEON-MAIL-SAVE-1",recovered.owner().toString(),
            recovered.world().toString(),receipt,intent,payloadDigest,Long.toString(mark.generation()),
            expected.bytesDigest()).getBytes(StandardCharsets.US_ASCII);
        Mac mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(fixtureKey,"HmacSHA256"));
        return new Signed(payload,HexFormat.of().formatHex(mac.doFinal(payload)));
    }
}
