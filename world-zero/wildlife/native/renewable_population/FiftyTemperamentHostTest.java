package origins.nativeproof;
import java.util.*;
public final class FiftyTemperamentHostTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 static UUID id(long n){return new UUID(0,n);}
 public static void main(String[] a){
   var counts=new EnumMap<FiftyTemperamentPolicy.Kind,Integer>(FiftyTemperamentPolicy.Kind.class);
   for(var h:FiftyStage33Roster.SITES){var k=FiftyTemperamentPolicy.exact(h.slot());need(k!=null);counts.merge(k,1,Integer::sum);}
   need(counts.get(FiftyTemperamentPolicy.Kind.PASSIVE)==11&&counts.get(FiftyTemperamentPolicy.Kind.DEFENSIVE)==24&&counts.get(FiftyTemperamentPolicy.Kind.SKITTISH)==8&&counts.get(FiftyTemperamentPolicy.Kind.AGGRESSIVE)==7);
   need(FiftyTemperamentPolicy.exact("rushwater-flats/bed-01")==FiftyTemperamentPolicy.Kind.AGGRESSIVE);
   need(FiftyTemperamentPolicy.exact("unknown")==null);need(FiftyTemperamentHost.warnedFor(120,100,119));need(!FiftyTemperamentHost.warnedFor(119,100,118));need(!FiftyTemperamentHost.warnedFor(120,100,118));
   var s=new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);var h=FiftyStage33Roster.exact("rushwater-flats/bed-01");
   var l=new FiftyTemperamentHost.Lease(s,h.slot(),1,id(3),id(4),id(5),id(6),"aggressive",100,200,"a".repeat(64),"b".repeat(64));
   need(FiftyTemperamentHost.validLease(l,s,h,FiftyTemperamentPolicy.Kind.AGGRESSIVE,119));need(!FiftyTemperamentHost.validLease(l,s,h,FiftyTemperamentPolicy.Kind.DEFENSIVE,119));need(!FiftyTemperamentHost.validLease(l,s,h,FiftyTemperamentPolicy.Kind.AGGRESSIVE,200));
   need(FiftyTemperamentHost.arm(false,null,null,null,null,null,null)==null);
   System.out.println(n+" exact stage33 temperament roster, bounded warning and scope fixture cases passed");
 }
}
