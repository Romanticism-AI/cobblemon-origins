package origins.workshop;
import java.util.*;
final class FieldUseAdmissionTest{
 static void need(boolean b){if(!b)throw new AssertionError("field native admission");}
 public static void main(String[] args)throws Exception{
  for(int q=1;q<=3;q++){need(FieldUseAdmission.code("frostiron_brace",q)==70+q);need(FieldUseAdmission.code("reedlock_poultice",q)==80+q);need(FieldUseAdmission.code("cistern_fitting",q)==90+q);need(WorkshopAdmission.paidCode("frostiron_brace",q)==10+q);}
  UUID owner=new UUID(0,1),world=new UUID(0,2),session=new UUID(0,3),nonce=new UUID(0,4);
  var seat=new FieldUseAdmission.Seat(owner,world,session,100,0,1,WorkshopAdmission.Realm.MOLTRES,"cistern_fitting",3);
  var l=new FieldUseAdmission.Lease(new UUID(0,5),nonce,seat,140,WorkshopAdmission.ALL,WorkshopAdmission.Phase.STARTED);
  var cells=Collections.<WorkshopNativeProjection.Cell>nCopies(41,null);
  var plan=new FieldUseNativeProjection.Plan(owner,nonce,0,"cistern_fitting",3,2,12,true,0,cells,cells,"a".repeat(64));
  need(FieldUseAdmission.permits(l,plan,seat));
  for(var barrier:WorkshopAdmission.Barrier.values()){var set=EnumSet.allOf(WorkshopAdmission.Barrier.class);set.remove(barrier);need(!FieldUseAdmission.permits(new FieldUseAdmission.Lease(l.token(),nonce,seat,140,set,l.phase()),plan,seat));}
  need(!FieldUseAdmission.permits(l,plan,new FieldUseAdmission.Seat(owner,world,session,141,0,1,seat.realm(),seat.key(),3)));
  need(!FieldUseAdmission.permits(l,plan,new FieldUseAdmission.Seat(owner,world,session,101,0,2,seat.realm(),seat.key(),3)));
  need(!FieldUseAdmission.mayRelease(l,true,true));need(FieldUseAdmission.explicitReview(false,null).admit(null,null,nonce,seat.key(),3)==null);
  System.out.println("PASS: distinct field request codes, all barrier omissions, tick/leave/refusal and closed native host");
 }
}
