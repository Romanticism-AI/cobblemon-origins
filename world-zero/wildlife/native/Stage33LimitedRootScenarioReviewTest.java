package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
final class Stage33LimitedRootScenarioReviewTest{
    static int n;
    static void need(boolean x,String why){n++;if(!x)throw new AssertionError(why);}
    static String id(int i){return String.format("%032x",i);}
    static byte[] raw(String[] x){return String.join("\n",x).getBytes(StandardCharsets.US_ASCII);}
    public static void main(String[] args)throws Exception{
        byte[] policy=Files.readAllBytes(Path.of(args[0]));need(Stage33LimitedRootScenarioReview.exactPolicy(policy),"exact distinct finite review policy");
        byte[] key=new byte[32];Arrays.fill(key,(byte)88);
        String[] f={Stage33LimitedRootScenarioReview.FORMAT,id(1),id(2),Stage33NativeEventSpool.ARCHIVE,"1".repeat(64),
            Stage33SurveyProgressWitness.CORRECTED_PACKSET,Stage33LimitedRootScenarioReview.POLICY,Stage33LimitedRootScenarioReview.PROFILES.get("reedglass"),
            id(3),"reedglass",id(4),id(5),id(6),"F003","tackle","5","100","200","explicit-original-l3-duo-clone-only-no-native-xp-no-reward"};
        byte[] p=raw(f);need(Stage33LimitedRootScenarioReview.verify(key,p,GuardianMultiReviewReceipt.mac(key,p),115)!=null,"separate exact finite candidate permit shape");
        for(int i=0;i<f.length;i++){var bad=f.clone();bad[i]="invalid";var b=raw(bad);need(Stage33LimitedRootScenarioReview.verify(key,b,GuardianMultiReviewReceipt.mac(key,b),115)==null,"wrong finite field "+i);}
        for(String old:List.of(Stage33NativeEventSpool.STAGE,"0".repeat(64),Stage33NativeEventSpool.ARCHIVE)){
            var bad=f.clone();bad[4]=old;var b=raw(bad);need(Stage33LimitedRootScenarioReview.verify(key,b,GuardianMultiReviewReceipt.mac(key,b),115)==null,"legacy stage or alias refused");
        }
        var a=f.clone();a[7]=Stage33LimitedRootScenarioReview.PROFILES.get("moraine");a[9]="moraine";a[13]="F007";a[14]="confusion";a[15]="2";var ar=raw(a);
        need(Stage33LimitedRootScenarioReview.verify(key,ar,GuardianMultiReviewReceipt.mac(key,ar),115)!=null,"exact two-charge Abra distinct home");
        a[7]=Stage33LimitedRootScenarioReview.PROFILES.get("reedglass");a[9]="reedglass";ar=raw(a);
        need(Stage33LimitedRootScenarioReview.verify(key,ar,GuardianMultiReviewReceipt.mac(key,ar),115)==null,"Abra foreign realm refused");
        need(Stage33LimitedRootScenarioReview.verify(key,p,GuardianMultiReviewReceipt.mac(key,p),200)==null,"expires");
        need(Stage33LimitedRootScenarioReview.openReviewed(false,policy,null,null,null,null,null,null,null,key,p,null,null,null).isEmpty(),"no mount or native consent");
        var old=List.of(new GuardianMagikarpScenarioAffordance.Stamp(0,"splash",40,40,0));
        var clone=List.of(old.getFirst(),new GuardianMagikarpScenarioAffordance.Stamp(1,"tackle",5,35,0));
        need(GuardianMagikarpScenarioAffordance.limitedShape(old,clone,1,"splash","tackle",35,5,false),"existing exact finite safe-copy shape");
        System.out.println("Stage33 finite root separate review "+n+" pure permit/copy cases PASS; no actual native clone or battle");
    }
}
