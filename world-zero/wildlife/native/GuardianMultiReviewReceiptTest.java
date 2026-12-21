package origins.nativeproof;

import java.time.Instant;
import java.util.UUID;

final class GuardianMultiReviewReceiptTest {
    static UUID u(int n){return new UUID(0,n);}
    public static void main(String[] args){
        byte[] key=new byte[32];for(int i=0;i<key.length;i++)key[i]=(byte)i;
        var r=new GuardianMultiEvidence.Review("whiteout","a".repeat(32),u(7),u(1),u(2),u(3),u(4),u(5),u(6),
            4,5,Instant.ofEpochSecond(130),"attack","heal",GuardianMultiArena.ROOM_ONLY);
        if(!GuardianMultiReviewReceipt.mac(key,GuardianMultiReviewReceipt.canonical(r)).equals(
            "147d455456db7b1de752e8b970d9d70c3a90a69ef11f25637b06ec3d5076e97c"))
            throw new AssertionError("Cross-language canonical HMAC differs");
        if(GuardianMultiReviewReceipt.modes("heal","heal")||GuardianMultiReviewReceipt.modes("none","attack")
            ||!GuardianMultiReviewReceipt.modes("both","heal")||!GuardianMultiReviewReceipt.modes("attack","attack"))
            throw new AssertionError("Exact two contributions, at least one attack");
        var v1=GuardianMultiArena.FullMap.V1.scope;
        var v3=GuardianMultiArena.FullMap.V3.scope;
        var full=new GuardianMultiEvidence.Review("whiteout","a".repeat(32),u(7),u(1),u(2),u(3),u(4),u(5),u(6),
            4,5,Instant.ofEpochSecond(130),"attack","heal",v1);
        if(!GuardianMultiReviewReceipt.mac(key,GuardianMultiReviewReceipt.canonicalFull(full,v1)).equals(
            "2680a930d3d684f67bf59baf1924bb2d99251d54666295987786999607e5aae7"))
            throw new AssertionError("full review HMAC cross-language vector");
        try{GuardianMultiReviewReceipt.canonicalFull(full,v3);throw new AssertionError("crossed full review");}
        catch(IllegalArgumentException correctlyDenied){}
        try{GuardianMultiReviewReceipt.canonicalFull(full,GuardianMultiArena.FullMap.V3_PHYSICAL.scope);throw new AssertionError("crossed physical review");}
        catch(IllegalArgumentException correctlyDenied){}
        try{GuardianMultiReviewReceipt.canonical(full);throw new AssertionError("full review as legacy");}
        catch(IllegalArgumentException correctlyDenied){}
        try{GuardianMultiReviewReceipt.canonicalFull(r,v1);throw new AssertionError("legacy as full review");}
        catch(IllegalArgumentException correctlyDenied){}
        var physical=GuardianMultiArena.FullMap.V3_PHYSICAL.scope;
        var physicalReview=new GuardianMultiEvidence.Review("whiteout","a".repeat(32),u(7),u(1),u(2),u(3),u(4),u(5),u(6),
            4,5,Instant.ofEpochSecond(130),"attack","heal",physical);
        if(!GuardianMultiReviewReceipt.mac(key,GuardianMultiReviewReceipt.canonicalFull(physicalReview,physical)).equals(
            "5d30d5d5d7357f815ca3cb69f246a8028ee1a9b532365d7b8427a1c782c96389"))
            throw new AssertionError("physical review HMAC cross-language vector");
        try{GuardianMultiReviewReceipt.canonicalFull(physicalReview,v3);throw new AssertionError("physical scope as V3");}
        catch(IllegalArgumentException correctlyDenied){}
        var starters=GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS.scope;
        var startersReview=new GuardianMultiEvidence.Review("whiteout","a".repeat(32),u(7),u(1),u(2),u(3),u(4),u(5),u(6),
            4,5,Instant.ofEpochSecond(130),"attack","heal",starters);
        if(!GuardianMultiReviewReceipt.mac(key,GuardianMultiReviewReceipt.canonicalFull(startersReview,starters)).equals(
            "6fe1d989543dfea2747c82bd0debe402a866b0195d3d232cc4391d29a981d2aa"))
            throw new AssertionError("starter-restored map review HMAC");
        try{GuardianMultiReviewReceipt.canonicalFull(startersReview,physical);throw new AssertionError("starter-restored map as physical");}
        catch(IllegalArgumentException correctlyDenied){}
        System.out.println("PASS: separate symmetric review canonical HMAC vector and contribution modes");
    }
}
