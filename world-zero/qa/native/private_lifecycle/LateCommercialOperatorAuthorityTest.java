package origins.qa.lifecycle;

import java.io.IOException;
import java.security.KeyPairGenerator;
import java.security.Signature;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import static origins.qa.lifecycle.LateCommercialOperatorAuthority.*;
import static origins.qa.lifecycle.LateCommercialRehearsalAdmission.*;

final class LateCommercialOperatorAuthorityTest{
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    static Permit permit(int bad){
        var order=new ArrayList<String>();order.add("vanilla");order.add("fabric");order.addAll(LateNativePackInventory.FILE_IDS);
        if(bad==7)order.remove(2);
        var mods=new ArrayList<>(List.of("minecraft@1.21.1","fabricloader@0.20.1","fabric-api@0.116.19+1.21.1","cobblemon@1.8.4+1.21.1"));
        mods.sort(String::compareTo);if(bad==8)mods.remove(0);
        return new Permit(new UUID(1,1),bad==0?new UUID(1,1):new UUID(1,2),
            bad==1?RegionalStagedRehearsalAdmission.ARCHIVE:ARCHIVE,bad==2?RegionalStagedRehearsalAdmission.GEOMETRY:GEOMETRY,
            bad==3?RegionalStagedRehearsalAdmission.PACKSET:PACKSET,QUAL,COMMERCIAL,
            bad==4?"f".repeat(64):INSTALL_INVENTORY,bad==5?"not hash":"a".repeat(64),
            bad==6?0:1200,order,mods,bad==9?List.of(new UUID(0,0)):List.of(new UUID(1,4)),bad!=10,bad!=11);
    }
    public static void main(String[] a)throws Exception{
        var p=permit(-1);need(p.valid());
        var pair=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();
        var signing=Signature.getInstance("Ed25519");signing.initSign(pair.getPrivate());signing.update(payload(p));byte[] sig=signing.sign();
        need(verifies(pair.getPublic(),p,sig));
        for(int i=0;i<12;i++){var wrong=permit(i);need(!wrong.valid());need(!verifies(pair.getPublic(),wrong,sig));}
        need(!verifies(KeyPairGenerator.getInstance("Ed25519").generateKeyPair().getPublic(),p,sig));
        var bad=sig.clone();bad[0]^=1;need(!verifies(pair.getPublic(),p,bad));
        need(candidateOnly(false,null,null,null,null,null)==null);
        try{candidateOnly(true,null,pair.getPublic(),p,sig,null);throw new AssertionError("signed but no actual server");}
        catch(IOException expected){n++;}
        need(!verifiedLive(null,null,p.run(),p.savedWorld(),0));
        System.out.println("PASS "+n+" exact operator signature/roster/mods/late source and missing native runtime refused; no key stored");
    }
}
