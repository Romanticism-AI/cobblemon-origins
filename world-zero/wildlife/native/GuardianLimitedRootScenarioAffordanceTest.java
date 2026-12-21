package origins.nativeproof;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;

final class GuardianLimitedRootScenarioAffordanceTest {
    static int cases;
    static void need(boolean q,String m){cases++;if(!q)throw new AssertionError(m);}
    static String id(int n){return new UUID(0,n).toString();}
    static byte[] raw(String[] s){return String.join("\n",s).getBytes(StandardCharsets.US_ASCII);}
    static GuardianLimitedRootScenarioAffordance.Permit verify(byte[] k,String[] v,Instant n){
        byte[] bytes=raw(v);return GuardianLimitedRootScenarioAffordance.verify(k,bytes,GuardianMultiReviewReceipt.mac(k,bytes),n);
    }
    static String[] permit(String site,GuardianLimitedRootScenarioAffordance.Rule r){
        return new String[]{GuardianLimitedRootScenarioAffordance.FORMAT,id(1),"0".repeat(32),site,GuardianLimitedRootScenarioAffordance.MAP,
            GuardianLimitedRootScenarioAffordance.scope(site),GuardianLimitedRootScenarioAffordance.CATALOG,GuardianLimitedRootScenarioAffordance.AUDIT,
            id(2),id(3),r.root,r.move,Integer.toString(r.charges),"10020","explicit-finite-clone-only-no-native-xp-no-reward"};
    }
    public static void main(String[] args)throws Exception{
        var o=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();
        need(o.get("rootCount").getAsInt()==90&&o.get("auditSemanticSha256").getAsString().equals(GuardianLimitedRootScenarioAffordance.AUDIT),"exact all90 audit");
        var seen=new HashSet<String>();int eligible=0;
        for(var e:o.getAsJsonArray("rows")){
            var v=e.getAsJsonObject();var root=v.get("root").getAsString();need(seen.add(root),"unique root");
            var r=GuardianLimitedRootScenarioAffordance.rule(root);
            need((r!=null)==v.get("naturalNoDamageThrough10").getAsBoolean(),"only genuine blocked root "+root);
            if(r!=null){eligible++;need(r.role.equals(v.get("role").getAsString()),"preserve actual class");}
        }
        need(eligible==2&&seen.size()==90,"no blanket action");
        var mag=GuardianLimitedRootScenarioAffordance.rule("F003");var abra=GuardianLimitedRootScenarioAffordance.rule("F007");
        need(mag.charges==5&&abra.charges==2,"explicit finite stock current PP");
        byte[] k=new byte[32];Arrays.fill(k,(byte)53);var now=Instant.ofEpochSecond(10000);
        for(var r:List.of(mag,abra)){
            for(var site:r.sites){
                var good=permit(site,r);need(verify(k,good,now)!=null,"explicit signed site "+site);
                for(int i=0;i<good.length;i++){
                    var bad=good.clone();bad[i]="invalid";need(verify(k,bad,now)==null,"signed unrelated field "+i);
                }
                var changed=good.clone();changed[12]=Integer.toString(r.pp);need(verify(k,changed,now)==null,"full PP refused");
                changed=good.clone();changed[4]="31db"+"0".repeat(60);need(verify(k,changed,now)==null,"unreviewed map refused");
                changed=good.clone();changed[9]=id(2);need(verify(k,changed,now)==null,"player/lead alias");
                changed=good.clone();changed[13]="10000";need(verify(k,changed,now)==null,"expired");
            }
            var old=List.of(new GuardianMagikarpScenarioAffordance.Stamp(0,r.status,20,20,0));
            var clone=List.of(old.getFirst(),new GuardianMagikarpScenarioAffordance.Stamp(1,r.move,r.charges,r.pp,0));
            need(GuardianMagikarpScenarioAffordance.limitedShape(old,clone,1,r.status,r.move,r.pp,r.charges,false),"exact finite slot");
            var restored=List.of(old.getFirst(),new GuardianMagikarpScenarioAffordance.Stamp(1,r.move,r.charges+1,r.pp,0));
            need(!GuardianMagikarpScenarioAffordance.limitedShape(old,restored,1,r.status,r.move,r.pp,r.charges,true),"no recharge beyond explicit charges");
            var spent=List.of(old.getFirst(),new GuardianMagikarpScenarioAffordance.Stamp(1,r.move,0,r.pp,0));
            need(GuardianMagikarpScenarioAffordance.limitedShape(old,spent,1,r.status,r.move,r.pp,r.charges,true),"spent native clone PP allowed");
            need(!GuardianMagikarpScenarioAffordance.limitedShape(old,spent,1,r.status,r.move,r.pp,r.charges,false),"not fresh clone");
        }
        for(var stage:GuardianMultiLateInstalledWorldTrust.Stage.values()){
            var other=stage==GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31?GuardianMultiLateInstalledWorldTrust.Stage.WORKSHOP32:GuardianMultiLateInstalledWorldTrust.Stage.COMMERCIAL31;
            for(var r:List.of(mag,abra))for(var site:r.sites){
                var v=new String[]{GuardianLimitedRootScenarioAffordance.LATE_FORMAT,id(1),"0".repeat(32),site,
                    GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.mapGeometry(),GuardianLimitedRootScenarioAffordance.lateScope(site),
                    GuardianLimitedRootScenarioAffordance.CATALOG,GuardianLimitedRootScenarioAffordance.AUDIT,id(2),id(3),r.root,r.move,Integer.toString(r.charges),
                    "10020","explicit-finite-clone-only-exact-stage-no-native-xp-no-reward",stage.code,stage.archive,stage.packset};
                var raw=raw(v);var mac=GuardianMultiReviewReceipt.mac(k,raw);
                need(GuardianLimitedRootScenarioAffordance.verifyLate(k,raw,mac,stage,now)!=null,"explicit exact late scenario");
                need(GuardianLimitedRootScenarioAffordance.verifyLate(k,raw,mac,other,now)==null,"same-map other stage refused");
                need(GuardianLimitedRootScenarioAffordance.verify(k,raw,mac,now)==null,"late cannot use old permit");
                need(GuardianLimitedRootScenarioAffordance.verifyLate(k,raw(permit(site,r)),GuardianMultiReviewReceipt.mac(k,raw(permit(site,r))),stage,now)==null,"old cannot transfer to late");
                for(int i:new int[]{4,5,12,15,16,17}){var bad=v.clone();bad[i]="invalid";var bytes=raw(bad);
                    need(GuardianLimitedRootScenarioAffordance.verifyLate(k,bytes,GuardianMultiReviewReceipt.mac(k,bytes),stage,now)==null,"wrong stage/PP/scope field");}
            }
        }
        var bad=permit("reedglass",abra);need(verify(k,bad,now)==null,"Abra cannot use another realm scope");
        need(GuardianLimitedRootScenarioAffordance.openReviewed(false,null,null,null,k,"",new byte[0],"").isEmpty(),"OFF default");
        System.out.println("All90 finite scenario restricted native source "+cases+" pure permit/allowlist/PP cases PASS; actual clone not invoked");
    }
}
