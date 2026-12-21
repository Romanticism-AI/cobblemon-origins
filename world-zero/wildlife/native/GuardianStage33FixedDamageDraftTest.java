package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.util.*;
final class GuardianStage33FixedDamageDraftTest {
    static int n;
    static void need(boolean b,String why){n++;if(!b)throw new AssertionError(why);}
    static String id(int i){return String.format("%032x",i);}
    static GuardianMagikarpScenarioAffordance.Stamp m(int slot,String name,int pp){return new GuardianMagikarpScenarioAffordance.Stamp(slot,name,pp,pp,0);}
    static byte[] raw(String[] x){return String.join("\n",x).getBytes(StandardCharsets.US_ASCII);}
    public static void main(String[] args){
        var scope=Map.of("deployment",id(1),"world",id(2),"archive",Stage33NativeEventSpool.ARCHIVE,"stage",Stage33NativeEventSpool.STAGE,
            "packset",Stage33NativeEventSpool.PACKSET,"policy",Stage33NativeEventSpool.POLICY);
        byte[] key=new byte[32];Arrays.fill(key,(byte)50);
        for(var rule:GuardianStage33FixedDamageDraft.RULES.values()){
            var original=List.of(m(0,"tackle",35),m(1,rule.move(),10),m(3,"growl",40));
            var filtered=GuardianStage33FixedDamageDraft.filtered(rule,original);
            need(filtered.equals(List.of(original.get(0),original.get(2)))&&original.size()==3,"remove only one exact fixed move from prospective clone");
            need(GuardianStage33FixedDamageDraft.filtered(rule,List.of(m(1,rule.move(),10))).isEmpty(),"never statusless clone");
            need(GuardianStage33FixedDamageDraft.filtered(rule,List.of(m(1,"tackle",35))).isEmpty(),"no unnecessary copy");
            need(GuardianStage33FixedDamageDraft.filtered(rule,List.of(m(1,rule.move(),10),m(2,rule.move(),10))).isEmpty(),"duplicate fixed move refusal");
            String other=rule.move().equals("dragonrage")?"sonicboom":"dragonrage";
            need(GuardianStage33FixedDamageDraft.filtered(rule,List.of(m(1,rule.move(),10),m(3,other,20))).isEmpty(),"cannot leave a second fixed damage move");
            String[] v={GuardianStage33FixedDamageDraft.FORMAT,id(1),id(2),scope.get("archive"),scope.get("stage"),scope.get("packset"),scope.get("policy"),
                id(3),"fulgar",id(4),id(5),id(6),rule.root(),"100","200","explicit-mandatory-guardian-copy-no-native-xp-no-reward"};
            byte[] r=raw(v);
            need(GuardianStage33FixedDamageDraft.verify(key,r,GuardianMultiReviewReceipt.mac(key,r),scope,110)!=null,"exact signed candidate only");
            for(int ix=0;ix<v.length;ix++){var b=v.clone();b[ix]="invalid";var bytes=raw(b);need(GuardianStage33FixedDamageDraft.verify(key,bytes,GuardianMultiReviewReceipt.mac(key,bytes),scope,110)==null,"changed signed field");}
            need(GuardianStage33FixedDamageDraft.verify(key,r,GuardianMultiReviewReceipt.mac(key,r),scope,200)==null,"expired");
        }
        need(GuardianStage33FixedDamageDraft.reviewedOnly(false,null,null,scope,key,null,null,null,null).isEmpty(),"inert unless independent native review");
        System.out.println("Stage33 two fixed-damage move clone availability proposal "+n+" pure cases PASS; no actual clone or policy activation");
    }
}
