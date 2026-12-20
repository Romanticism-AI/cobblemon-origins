package origins.equipment;

import java.nio.charset.StandardCharsets;
import java.util.UUID;
import net.minecraft.class_7225;

/** Canonical private wire data; serialization never substitutes for independently authenticated transport. */
final class NativePilotDebitWire {
    private NativePilotDebitWire(){}
    private static String id(UUID id){return id.toString().replace("-","");}

    static byte[] inspect(NativePilotSignatureDebits.Reader host,UUID world,UUID serial,
                          class_7225.class_7874 registry) {
        var proven=NativePilotSignatureDebits.inspect(host,world,serial,registry);
        if(proven==null)return null;
        var p=proven.primary();var i=p.scope();
        var out=new StringBuilder("origins/pilot-signature-debit/1");
        for(var part:new String[]{i.recipe(),id(i.world()),id(i.owner()),id(i.session()),id(i.serial()),id(i.order()),
            id(i.payment()),Integer.toString(i.outputSlot()),Long.toString(i.beforeGeneration()),i.beforeDigest(),
            Long.toString(p.generation()),p.primaryDigest()})out.append('\t').append(part);
        out.append('\n');
        for(var l:proven.debits())out.append(l.slot()).append('\t').append(l.key()).append('\t')
            .append(l.grade()).append('\t').append(l.before()).append('\t').append(l.after()).append('\n');
        return out.toString().getBytes(StandardCharsets.US_ASCII);
    }
}
