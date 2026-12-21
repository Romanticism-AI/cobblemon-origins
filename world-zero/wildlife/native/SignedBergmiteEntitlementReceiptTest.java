package origins.nativeproof;

import javax.crypto.spec.SecretKeySpec;

public final class SignedBergmiteEntitlementReceiptTest {
    public static void main(String[] args)throws Exception{
        if(WildDropEndObserver.SignedObservation.class.getConstructors().length!=0)
            throw new AssertionError("native evidence type may not have a public constructor");
        var key=new SecretKeySpec(new byte[32],"HmacSHA256");
        try{
            SignedBergmiteEntitlementReceipt.sealPrivate(null,
                event->{throw new AssertionError("attested account lookup reached without native evidence");},key);
            throw new AssertionError("signed missing native victory");
        }catch(IllegalStateException expected){
            if(!expected.getMessage().startsWith("Missing real native entitlement proof"))throw expected;
        }
        try{
            SignedBergmiteEntitlementReceipt.sealCommercialMapPrivate(null,event->null,key);
            throw new AssertionError("V5 missing native start/terminal proof");
        }catch(IllegalStateException expected){/* default deny */}
        System.out.println("Opaque native Bergmite signer refused caller data without an actual receipt; no event or item.");
    }
}
