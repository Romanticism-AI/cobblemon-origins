package origins.partybond.root;
import static origins.partybond.root.PrivateMitigationArbiter.Entry;
public final class PrivateNativeMitigationCoordinatorTest{
    public static void main(String[] ignored){
        var c=PrivateNativeMitigationCoordinator.candidateOnly(false,null,null,null,null);
        if(c.head(null,0)!=Entry.OFF||c.postArmor(null,8,0)!=8||c.finish(null,0))throw new AssertionError();
        try{PrivateNativeMitigationCoordinator.shellGuard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeMitigationCoordinator.raltsWard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeMitigationCoordinator.braveStance(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeMitigationCoordinator.aronBrace(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeMitigationCoordinator.larvitarBrace(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeMitigationCoordinator.southernSupportWard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeMitigationCoordinator.vulpixFlash(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeMitigationCoordinator.poliwagWater(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        System.out.println("PASS typed common mitigation coordinator OFF, null and unbound writer exclusions");
    }
}
