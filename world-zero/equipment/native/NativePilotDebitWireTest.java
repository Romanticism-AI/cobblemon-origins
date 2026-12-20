package origins.equipment;

import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.UUID;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7887;

final class NativePilotDebitWireTest {
    private NativePilotDebitWireTest(){}
    public static void main(String[] args)throws Exception {
        class_155.method_36208();class_2966.method_12851();
        var reg=class_7887.method_46817();
        var ops=reg.method_57093(class_2509.field_11560);
        var w=new UUID(0,1);var s=new UUID(0,4);
        var i=new NativeSignatureDebitEvidence.PaidScope(NativeSignatureDebitEvidence.SCOPE,w,new UUID(0,2),new UUID(0,3),
            s,new UUID(0,5),new UUID(0,6),7,18,"1".repeat(64));
        var p=new NativeSignatureDebitEvidence.PrimaryDebit(i,19,"2".repeat(64));
        var before=new class_2499();var after=new class_2499();
        var shard=NativeSignatureDebitEvidence.definition(0,reg).method_46651(12);
        var timber=NativeSignatureDebitEvidence.definition(1,reg).method_46651(4);
        var ingot=NativeSignatureDebitEvidence.definition(2,reg);
        for(var pair:new class_1799[]{shard,timber,ingot}){
            int slot=pair==shard?0:pair==timber?2:3;
            var row=(class_2487)class_1799.field_24671.encodeStart(ops,pair).getOrThrow();
            row.method_10567("Slot",(byte)slot);before.add(row);
        }
        var row=(class_2487)class_1799.field_24671.encodeStart(ops,timber.method_46651(2)).getOrThrow();
        row.method_10567("Slot",(byte)2);after.add(row);
        var reader=new NativePilotSignatureDebits.Reader(){
            public NativeSignatureDebitEvidence.PaidScope sealedOrder(UUID world,UUID serial){return i;}
            public NativeSignatureDebitEvidence.PrimaryDebit durablePrimary(UUID world,UUID serial){return p;}
            public class_2499 copySealedBefore(NativeSignatureDebitEvidence.PaidScope scope){return before;}
            public class_2499 copyPrimaryAfter(NativeSignatureDebitEvidence.PrimaryDebit primary){return after;}
            public NativePilotSignatureDebits.Practice paidPractice(NativeSignatureDebitEvidence.PaidScope scope){throw new AssertionError("not required");}
        };
        var wire=NativePilotDebitWire.inspect(reader,w,s,reg);
        var hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(wire));
        if(!hash.equals("0401430e284a3a9ccd2ef056dbecf796f971e90e2cdcc2a231cdcbeff5ffcc71"))throw new AssertionError(hash);
        if(NativePilotDebitWire.inspect(reader,w,new UUID(0,7),reg)!=null)throw new AssertionError("wrong serial");
        after.add(row);
        if(NativePilotDebitWire.inspect(reader,w,s,reg)!=null)throw new AssertionError("duplicate slot");
        System.out.println("Exact native pilot debit wire SHA-256 "+hash);
    }
}
