package origins.workshop;
import java.util.*;
final class WorkshopAdmissionTest{
 static void need(boolean b){if(!b)throw new AssertionError("Workshop admission");}
 public static void main(String[] args)throws Exception{
  for(var r:WorkshopAdmission.Realm.values()){
   need(WorkshopAdmission.near(r,r.sx,r.sy,r.sz));need(WorkshopAdmission.near(r,r.sx+3,r.sy,r.sz));need(!WorkshopAdmission.near(r,r.sx+3.00001,r.sy,r.sz));need(!WorkshopAdmission.near(r,Double.NaN,r.sy,r.sz));
   System.out.println(r.key+","+r.x+","+r.y+","+r.z+","+r.block+","+r.sx+","+r.sy+","+r.sz);
  }
  UUID nonce=new UUID(0,1),owner=new UUID(0,2),world=new UUID(0,3),session=new UUID(0,4),token=new UUID(0,5);
  var seat=new WorkshopAdmission.Seat(owner,world,session,100,0,WorkshopAdmission.Realm.ZAPDOS,0);
  var full=new WorkshopAdmission.Lease(token,nonce,seat,140,WorkshopAdmission.ALL,WorkshopAdmission.Phase.STARTED);
  var before=Collections.<WorkshopNativeProjection.Cell>nCopies(41,null);
  var plan=new WorkshopNativeProjection.Plan(nonce,owner,world,session,0,0,"stormfern_wrap",1,"a".repeat(64),"b".repeat(64),"c".repeat(64),"d".repeat(64),before,before,List.of(),0);
  need(WorkshopAdmission.permitsStarted(full,plan,seat));
  for(var b:WorkshopAdmission.Barrier.values()){var bars=EnumSet.allOf(WorkshopAdmission.Barrier.class);bars.remove(b);var missing=new WorkshopAdmission.Lease(token,nonce,seat,140,bars,WorkshopAdmission.Phase.STARTED);need(!WorkshopAdmission.permitsStarted(missing,plan,seat));}
  need(!WorkshopAdmission.permitsStarted(full,plan,new WorkshopAdmission.Seat(owner,world,session,141,0,seat.realm(),0)));
  need(!WorkshopAdmission.permitsStarted(full,plan,new WorkshopAdmission.Seat(owner,world,session,101,0,seat.realm(),1)));
  need(!WorkshopAdmission.permitsStarted(full,plan,new WorkshopAdmission.Seat(owner,world,session,99,0,seat.realm(),0)));
  need(!WorkshopAdmission.permitsStarted(full,plan,new WorkshopAdmission.Seat(owner,world,new UUID(0,9),101,0,seat.realm(),0)));
  need(!WorkshopAdmission.mayRelease(full,true,true));
  var prep=new WorkshopAdmission.Lease(token,nonce,seat,140,WorkshopAdmission.ALL,WorkshopAdmission.Phase.PREPARED);
  need(WorkshopAdmission.mayRelease(prep,false,false));need(!WorkshopAdmission.mayRelease(prep,true,false));
  var settled=new WorkshopAdmission.Lease(token,nonce,seat,140,WorkshopAdmission.ALL,WorkshopAdmission.Phase.SETTLED);
  need(WorkshopAdmission.mayRelease(settled,true,true));need(!WorkshopAdmission.mayRelease(settled,true,false));
  need(WorkshopAdmission.explicitReview(false,null).admit(null,null,nonce,"stormfern_wrap",1)==null);
  need(WorkshopAdmission.explicitPhysicalShelfReview(false,null).admit(null,null,nonce,"stormfern_wrap",1)==null);
  var wrong=new WorkshopAdmission.Seat(seat.owner(),seat.world(),seat.session(),seat.tick(),seat.revision(),seat.realm(),seat.leaves(),WorkshopAdmission.PHYSICAL_MAP);need(!WorkshopAdmission.permitsStarted(full,plan,wrong));
  System.out.println("PASS: three courts, fifteen barrier omissions, expiry/session/leave refusal, unresolved release fence");
 }
}
