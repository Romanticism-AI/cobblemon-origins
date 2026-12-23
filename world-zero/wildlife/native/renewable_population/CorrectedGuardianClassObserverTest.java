package origins.nativeproof;
import java.util.*;
import static origins.nativeproof.CorrectedGuardianClassObserver.*;
final class CorrectedGuardianClassObserverTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] a)throws Exception{
  var s=new TreeMap<String,String>();s.put("deployment","1".repeat(32));s.put("world","2".repeat(32));s.put("archive","60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba");s.put("stage","cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65");s.put("packset",SELECTED_PACKSET);s.put("policy","1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296");s.put("geometryBasis","cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e");s.put("pairSelection","ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1");s.put("soloSelection","cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09");
  ok(exactScope(s));var h=new Home(s,UUID.randomUUID(),UUID.randomUUID(),2,"f".repeat(64),new Object(),new Object(),new Object(),new Object(),new Object());ok(h.valid()&&h.same(h));s.put("packset","0".repeat(64));ok(!exactScope(s)&&h.valid());
  for(int realm=1;realm<=3;realm++){
    var fresh=new Scores(realm,0,0,0,0,0,List.of(0,0,0,0),0,0,0,0,0,0,1,1);var chosen=new Scores(realm,realm,6,0,1,0,List.of(0,0,0,0),0,0,1,0,0,0,1,1);
    ok(fresh(fresh,realm)&&!fresh(chosen,realm)&&adopted(chosen,realm)&&!adopted(fresh,realm));
    ok(!fresh(new Scores(realm,0,0,0,0,0,List.of(0,0,0,0),0,0,0,0,0,6,1,1),realm));}
  ok(arm(false,null,null,null)==null&&armWoodland(false,null,null,null,null)==null&&!exactCaller(List.of(),"origins$guardianPlainHead"));
  long t=1L<<33;ok(guardianDigest(h,t+8).matches("[0-9a-f]{64}")&&!guardianDigest(h,t+8).equals(guardianDigest(h,t)));
  System.out.println("PASS corrected Guardian class OFF exact selected scope, all three realms fresh→role6 and historical/reserved/foreign request refusal");
 }
}
