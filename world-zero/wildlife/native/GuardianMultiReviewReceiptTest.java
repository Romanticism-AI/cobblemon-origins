package origins.nativeproof;

import java.time.Instant;
import java.util.UUID;

final class GuardianMultiReviewReceiptTest {
    static UUID u(int n){return new UUID(0,n);}
    public static void main(String[] args){
        byte[] key=new byte[32];for(int i=0;i<key.length;i++)key[i]=(byte)i;
        var r=new GuardianMultiEvidence.Review("whiteout","a".repeat(32),u(7),u(1),u(2),u(3),u(4),u(5),u(6),
            4,5,Instant.ofEpochSecond(130),"attack","heal");
        if(!GuardianMultiReviewReceipt.mac(key,GuardianMultiReviewReceipt.canonical(r)).equals(
            "147d455456db7b1de752e8b970d9d70c3a90a69ef11f25637b06ec3d5076e97c"))
            throw new AssertionError("Cross-language canonical HMAC differs");
        if(GuardianMultiReviewReceipt.modes("heal","heal")||GuardianMultiReviewReceipt.modes("none","attack")
            ||!GuardianMultiReviewReceipt.modes("both","heal")||!GuardianMultiReviewReceipt.modes("attack","attack"))
            throw new AssertionError("Exact two contributions, at least one attack");
        System.out.println("PASS: separate symmetric review canonical HMAC vector and contribution modes");
    }
}
