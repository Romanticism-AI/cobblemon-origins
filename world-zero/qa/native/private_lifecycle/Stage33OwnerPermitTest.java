package origins.qa.lifecycle;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
final class Stage33OwnerPermitTest{
    static int n;
    static UUID u(int x){return new UUID(0,x);}
    static void test(boolean ok){n++;if(!ok)throw new AssertionError("owner permit "+n);}
    static byte[] tag(byte[] bytes)throws Exception{
        var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));
        mac.update((Stage33OwnerPermit.SCHEMA+"\0PERMIT\0").getBytes(StandardCharsets.US_ASCII));return mac.doFinal(bytes);
    }
    public static void main(String[] args)throws Exception{
        var p=new Stage33OwnerPermit.Plan(u(1),u(2),u(3),u(4),u(5),"GEAR",1,1L<<33,(1L<<33)+80,"a".repeat(64));
        var key=new SecretKeySpec("z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
        var q=new Stage33OwnerPermit.Permit(p,"STARTED",p.observed(),null);
        var raw=q.canonical();var seal=tag(raw);
        test("983fe6c23a9165d6b836b9948aa8e90075f7a3efb6a2f2c68ff254a2ebd6bb4a".equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw))));
        test("3370b1f6d00e4dc9c0076d3948a4c69b076719c62bce636b4bbeeb8ae88a6517".equals(HexFormat.of().formatHex(seal)));
        test(q.equals(Stage33OwnerPermit.verify(raw,seal,key)));
        test(Stage33OwnerPermit.verify(raw,new byte[32],key)==null);
        test(Stage33OwnerPermit.verify(raw,seal,new SecretKeySpec(new byte[32],"HmacSHA256"))==null);
        String json=new String(raw,StandardCharsets.US_ASCII);
        for(String bad:List.of(json+" ",json.replace("\"tick\":8589934592","\"tick\":8589934592,\"tick\":8589934592"),json.replace("GEAR","OTHER"),json.replace("STARTED","SETTLED"),json.replace("8589934592","8.589934592E9"))){
            byte[] b=bad.getBytes(StandardCharsets.US_ASCII);test(Stage33OwnerPermit.verify(b,tag(b),key)==null);
        }
        for(var phase:List.of("RESERVED","STARTED","EXPIRED","SETTLED")){
            var v=new Stage33OwnerPermit.Permit(p,phase,"EXPIRED".equals(phase)?p.expires():p.observed(),"SETTLED".equals(phase)?"b".repeat(64):null);
            test(v.equals(Stage33OwnerPermit.verify(v.canonical(),tag(v.canonical()),key)));
        }
        test(Stage33NativeOwnerFence.candidate(false,null,null,null,null,null)==null);
        try{Stage33NativeOwnerFence.candidate(true,null,null,null,key,null);throw new AssertionError("unapproved owner runtime");}catch(IllegalStateException expected){n++;}
        System.out.println("PASS "+n+" owner-fence coordinator HMAC and cross-language canonical saved-clock controls; native fence OFF");
    }
}
