package origins.nativeproof;
import java.util.*;
public final class FiftyFirstEngagementHostTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 static UUID id(long n){return new UUID(0,n);}
 public static void main(String[] a)throws Exception{
   var h=FiftyPreChallengeIngress.HANDLE;var b=FiftyPreChallengeIngress.BRIDGE;var f=FiftyPreChallengeIngress.FABRIC;
   need(FiftyPreChallengeIngress.path(List.of(h,b,f)));need(!FiftyPreChallengeIngress.path(List.of(h,b)));need(!FiftyPreChallengeIngress.path(List.of(b,h,b,f)));need(!FiftyPreChallengeIngress.nativeStack());
   need(FiftyFirstEngagementHost.timely(111,111)&&FiftyFirstEngagementHost.timely(111,170));need(!FiftyFirstEngagementHost.timely(111,171));need(!FiftyFirstEngagementHost.timely(111,110));
   need(FiftyFirstEngagementHost.Claim.class.getConstructors().length==0&&FiftyFirstEngagementHost.Expired.class.getConstructors().length==0);
   need(FiftyFirstEngagementHost.arm(false,null,null,null,null,null)==null);need(!FiftyFirstEngagementHost.withhold(null,null,null));
   var site=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");
   var s=new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
   var fields=new TreeMap<String,Object>();fields.put("slot",site.slot());fields.put("generation",1L);fields.put("entity",RenewableBattleReceiptSeal.hex(id(10)));fields.put("pokemon",RenewableBattleReceiptSeal.hex(id(11)));fields.put("now",111L);fields.put("family",site.family());fields.put("species",site.species());fields.put("realm",site.realm());fields.put("level",site.level());fields.put("region",site.region());fields.put("witness",site.witness());fields.put("actor",RenewableBattleReceiptSeal.hex(id(20)));fields.put("session",RenewableBattleReceiptSeal.hex(id(21)));
   var p=new FiftyRegionalAdmission.Projection(s,id(20),id(21),site.realm(),site.level(),6,110,"a".repeat(64));
   String gate=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(FiftyRegionalAdmission.gateFields(p,site,FiftyFirstEngagementHost.CLAIM,1,111)));
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(Arrays.asList(FiftyFirstEngagementHost.DOMAIN,FiftyFirstEngagementHost.CLAIM,s.fields(),fields,gate))).equals("0d51484234d5fba71771a1927ff64e5e2845cc0d8d707a0436fd4e6705172d94"));
   fields.put("now",171L);fields.put("battle",null);fields.put("reason","EXPIRED_IDLE");
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(Arrays.asList(FiftyFirstEngagementHost.DOMAIN,FiftyFirstEngagementHost.IDLE,s.fields(),fields,null))).equals("a6ae3fc2bad37c1a0b9423be82aad102ffc3a9a15e99141ded84451d313e12e1"));
   System.out.println(n+" exact genuine challenge ingress, permit window, opaque refusal and cross-language claim/idle wire cases passed");
 }
}
