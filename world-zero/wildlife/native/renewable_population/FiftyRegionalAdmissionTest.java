package origins.nativeproof;
import java.util.*;
public final class FiftyRegionalAdmissionTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 static UUID id(long v){return new UUID(0,v);}
 public static void main(String[] a)throws Exception{
   var scope=new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
   need(scope.exact());need(!new FiftyRegionalAdmission.Scope(id(1),id(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,"a".repeat(64),FiftyStage33Roster.PACKSET).exact());
   need(FiftyStage33Roster.SITES.size()==50&&FiftyStage33Roster.PACKS.size()==33);
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(FiftyStage33Roster.PACKS)).equals(FiftyStage33Roster.PACKSET));
   var order=new ArrayList<String>();order.add("vanilla");order.addAll(FiftyStage33Roster.FILES);
   need(FiftyStage33NativeInventory.exactOrder(order,order,order,order));
   need(!FiftyStage33NativeInventory.exactOrder(order,List.of("vanilla"),List.of("vanilla"),order));
   var extra=new ArrayList<>(order);extra.add("file/unknown.zip");need(!FiftyStage33NativeInventory.exactOrder(extra,extra,extra,extra));
   var reversed=new ArrayList<>(order);Collections.reverse(reversed);need(!FiftyStage33NativeInventory.exactOrder(order,order,reversed,order));
   var site=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");need(site!=null&&site.level()==7&&site.milestone()==6);
   var p=new FiftyRegionalAdmission.Projection(scope,id(20),id(21),"Articuno",7,6,99,"a".repeat(64));
   need(FiftyRegionalAdmission.eligible(p,scope,site,id(20),id(21),100));
   need(!FiftyRegionalAdmission.eligible(p,scope,site,id(22),id(21),100));
   need(!FiftyRegionalAdmission.eligible(p,scope,site,id(20),id(22),100));
   need(!FiftyRegionalAdmission.eligible(p,scope,site,id(20),id(21),140));
   need(!FiftyRegionalAdmission.eligible(new FiftyRegionalAdmission.Projection(scope,id(20),id(21),"Articuno",7,3,99,"a".repeat(64)),scope,site,id(20),id(21),100));
   need(!FiftyRegionalAdmission.eligible(new FiftyRegionalAdmission.Projection(scope,id(20),id(21),"Moltres",7,6,99,"a".repeat(64)),scope,site,id(20),id(21),100));
   need(!FiftyRegionalAdmission.eligible(new FiftyRegionalAdmission.Projection(scope,id(20),id(21),"Articuno",6,6,99,"a".repeat(64)),scope,site,id(20),id(21),100));
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(List.of(FiftyRegionalAdmission.PROJECTION,p.fields()))).equals("d0b259c12d199502ca79e08277ea50562f8bc333a4d02d6b71dfd8433efad1b6"));
   need(FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(FiftyRegionalAdmission.gateFields(p,site,"SAFE_NATIVE_SPAWN_PREPARE",1,100))).equals("262ba5e5f2dcf19ef288a98890a9c632309a35b8b36e0024518729b14c898170"));
   need(FiftyRegionalAdmission.Gate.class.getConstructors().length==0);
   need(FiftyRegionalAdmission.observe(false,null,null,null,scope,site.slot(),1,"SAFE_NATIVE_SPAWN_PREPARE",null,null,null,null,null,null)==null);
   System.out.println(n+" exact stage33 packset, regional eligibility and cross-language wire cases passed");
 }
}
