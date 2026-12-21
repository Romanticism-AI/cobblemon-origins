package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.UUID;

final class GuardianMultiSignedDraftTest {
    static UUID u(int n){return new UUID(0,n);}
    public static void main(String[] args){
        byte[] key=new byte[32];for(int i=0;i<key.length;i++)key[i]=(byte)i;
        String raw=String.join("\n",GuardianMultiSignedDraft.FORMAT,"a".repeat(32),"minecraft:overworld","moraine","500",
            "2000","3000","30","130",u(1).toString(),"10",u(2).toString(),"10",
            u(101).toString(),u(102).toString(),u(103).toString(),u(104).toString(),u(105).toString(),u(106).toString(),
            GuardianMultiArena.PIN,"f".repeat(64));
        byte[] bytes=raw.getBytes(StandardCharsets.US_ASCII);
        String mac=GuardianMultiReviewReceipt.mac(key,bytes);
        if(!mac.equals("a765b730dd0de9d64e91a6a2220aafc5880fe3519f72a037c6f00809eef59892"))
            throw new AssertionError("cross-language HMAC vector");
        var d=GuardianMultiSignedDraft.verify(key,bytes,mac,Instant.ofEpochSecond(34),2004).orElseThrow();
        if(!d.firstLead().equals(u(101))||!d.support().equals(u(106))||d.ticket().nonce()!=500)
            throw new AssertionError("draft exact IDs");
        for(String bad:new String[]{raw.replace("moraine","reedglass"),raw.replace(u(106).toString(),u(104).toString()),
                raw.replace(GuardianMultiArena.PIN,"0".repeat(64)),raw.replace("\n10\n","\n11\n"),raw+"\n"}){
            byte[] b=bad.getBytes(StandardCharsets.US_ASCII);
            if(GuardianMultiSignedDraft.verify(key,b,GuardianMultiReviewReceipt.mac(key,b),Instant.ofEpochSecond(34),2004).isPresent())
                throw new AssertionError("invalid re-signed packet");
        }
        if(GuardianMultiSignedDraft.verify(key,bytes,mac,Instant.ofEpochSecond(130),2004).isPresent()
            ||GuardianMultiSignedDraft.verify(key,bytes,mac,Instant.ofEpochSecond(34),3000).isPresent()
            ||GuardianMultiSignedDraft.verify(key,bytes,"0".repeat(64),Instant.ofEpochSecond(34),2004).isPresent())
            throw new AssertionError("stale/changed HMAC");
        var v1=GuardianMultiArena.FullMap.V1;
        var v3=GuardianMultiArena.FullMap.V3;
        String fullRaw=raw.replace(GuardianMultiSignedDraft.FORMAT,GuardianMultiSignedDraft.FULL_FORMAT)
            .replace(GuardianMultiArena.PIN,v1.scope.mapGeometry()+"\n"+v1.scope.manifest());
        byte[] full=fullRaw.getBytes(StandardCharsets.US_ASCII);String fullMac=GuardianMultiReviewReceipt.mac(key,full);
        if(!fullMac.equals("ffc8d092615324cf4923126d0f1d498f3c28e29adfe6adaf21032eedfb655d06"))
            throw new AssertionError("full scope cross-language HMAC");
        var fd=GuardianMultiSignedDraft.reviewFullPacket(key,full,fullMac,Instant.ofEpochSecond(34),2004,v1).orElseThrow();
        if(!fd.scope().equals(v1.scope)||GuardianMultiSignedDraft.reviewFullPacket(key,full,fullMac,Instant.ofEpochSecond(34),2004,v3).isPresent()
            ||GuardianMultiSignedDraft.reviewFullPacket(key,full,fullMac,Instant.ofEpochSecond(34),2004,GuardianMultiArena.FullMap.V3_PHYSICAL).isPresent()
            ||GuardianMultiSignedDraft.verify(key,full,fullMac,Instant.ofEpochSecond(34),2004).isPresent()
            ||GuardianMultiSignedDraft.reviewFullPacket(key,bytes,mac,Instant.ofEpochSecond(34),2004,v1).isPresent())
            throw new AssertionError("crossed signed map draft");
        var physical=GuardianMultiArena.FullMap.V3_PHYSICAL;
        byte[] physicalBytes=fullRaw.replace(v1.scope.mapGeometry(),physical.scope.mapGeometry())
            .replace(v1.scope.manifest(),physical.scope.manifest()).getBytes(StandardCharsets.US_ASCII);
        var physicalMac=GuardianMultiReviewReceipt.mac(key,physicalBytes);
        if(!physicalMac.equals("dc0ff13fcb20d8528f8a3a0e37b0020d32a2da83857c74d03d43b8a64d8519b3")
            ||GuardianMultiSignedDraft.reviewFullPacket(key,physicalBytes,physicalMac,Instant.ofEpochSecond(34),2004,physical).isEmpty()
            ||GuardianMultiSignedDraft.reviewFullPacket(key,physicalBytes,physicalMac,Instant.ofEpochSecond(34),2004,v3).isPresent())
            throw new AssertionError("physical map draft exact HMAC and scope");
        var starters=GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS;
        byte[] startersBytes=fullRaw.replace(v1.scope.mapGeometry(),starters.scope.mapGeometry())
            .replace(v1.scope.manifest(),starters.scope.manifest()).getBytes(StandardCharsets.US_ASCII);
        var startersMac=GuardianMultiReviewReceipt.mac(key,startersBytes);
        if(!startersMac.equals("47c8c36cec962b293df996460382a294c2dc624610164e1352b7c270b96f777d")
            ||GuardianMultiSignedDraft.reviewFullPacket(key,startersBytes,startersMac,Instant.ofEpochSecond(34),2004,starters).isEmpty()
            ||GuardianMultiSignedDraft.reviewFullPacket(key,startersBytes,startersMac,Instant.ofEpochSecond(34),2004,physical).isPresent())
            throw new AssertionError("starter-restored map draft exact HMAC and scope");
        System.out.println("PASS: native typed reservation draft cross-language HMAC/identity/clock refusals");
    }
}
