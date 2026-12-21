package origins.nativeproof;
import java.util.*;
public final class FiftyManagedSpawnHostTest{
 static int n;static void need(boolean v){n++;if(!v)throw new AssertionError("case "+n);}
 static UUID id(long n){return new UUID(0,n);}
 public static void main(String[] a)throws Exception{
   need(FiftyNativeBedGeometry.BEDS.size()==50&&FiftyStage33Roster.SITES.stream().allMatch(s->FiftyNativeBedGeometry.exact(s.slot())!=null));
   for(var b:FiftyNativeBedGeometry.BEDS.values()){need(b.floor().size()==(2*b.radius()+1)*(2*b.radius()+1));need(b.height()>=3&&b.height()<=4);}
   need(FiftyNativeBedGeometry.exact("hangingwater-dry-receiver/bed-01").radius()==0);
   need(FiftyManagedSpawnHost.due(109,110,false)==FiftyManagedSpawnHost.Due.WAIT);need(FiftyManagedSpawnHost.due(110,110,false)==FiftyManagedSpawnHost.Due.FENCE);
   need(FiftyManagedSpawnHost.due(110,110,true)==FiftyManagedSpawnHost.Due.ATTEMPT);need(FiftyManagedSpawnHost.due(111,110,true)==FiftyManagedSpawnHost.Due.FENCE);
   need(FiftyManagedSpawnHost.Prepared.class.getConstructors().length==0&&FiftyManagedSpawnHost.Bound.class.getConstructors().length==0);
   need(FiftyManagedSpawnHost.arm(false,null,null,null,null,null)==null);
   var h=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");var s=new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
   var f=new TreeMap<String,Object>();f.put("slot",h.slot());f.put("generation",1L);f.put("entity",RenewableBattleReceiptSeal.hex(id(10)));f.put("pokemon",RenewableBattleReceiptSeal.hex(id(11)));f.put("now",100L);f.put("day",6000L);f.put("planned",110L);f.put("species",h.species());f.put("realm",h.realm());f.put("level",h.level());f.put("region",h.region());f.put("witness",h.witness());
   var p=new FiftyRegionalAdmission.Projection(s,id(20),id(21),h.realm(),h.level(),6,99,"a".repeat(64));
   String gate=FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(FiftyRegionalAdmission.gateFields(p,h,"SAFE_NATIVE_SPAWN_PREPARE",1,100)));
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(Arrays.asList(FiftyManagedSpawnHost.DOMAIN,FiftyManagedSpawnHost.PREPARE,s.fields(),f,gate))).equals("1773db0a72460801a6904b76715cf5bbddb44d5ba7940217695442391c1514c3"));
   f.remove("day");f.remove("planned");f.put("family",h.family());f.put("now",110L);f.put("event_tick",110L);
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(Arrays.asList(FiftyManagedSpawnHost.DOMAIN,FiftyManagedSpawnHost.BOUND,s.fields(),f,null))).equals("1036b29ad0df9d945d2f59d28d196f73e0e618049cc042045d9f13bcd7cef73b"));
   System.out.println(n+" exact managed native bed, one-attempt timing, cross-language wire and opaque refusal fixture cases passed");
 }
}
