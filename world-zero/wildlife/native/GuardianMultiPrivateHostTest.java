package origins.nativeproof;

import java.security.MessageDigest;
import java.util.HexFormat;

final class GuardianMultiPrivateHostTest {
    public static void main(String[] args)throws Exception{
        byte[] key=new byte[32];
        String pin=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key));
        if(!GuardianMultiPrivateHost.independentPins(key,pin,"0".repeat(64))
            ||GuardianMultiPrivateHost.independentPins(key,pin,pin)
            ||GuardianMultiPrivateHost.independentPins(key,"1".repeat(64),"0".repeat(64))
            ||GuardianMultiPrivateHost.independentPins(new byte[31],pin,"0".repeat(64))
            ||GuardianMultiPrivateHost.independentPins(key,pin,"not-a-pin"))
            throw new AssertionError("independent draft/review key pin gate");
        System.out.println("PASS: exact independent draft/review key pins, wrong/reused keys refused (pure)");
    }
}
