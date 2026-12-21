package origins.iceglass;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.UUID;
final class IceglassAdmissionTest {
    static void need(boolean a){if(!a)throw new AssertionError("exclusive authenticated admission contract");}
    public static void main(String[] x)throws Exception{
        var seat=new IceglassNativeRead.Seat(UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),100,4);
        var nonce=UUID.randomUUID();
        var lease=new IceglassAdmission.Lease(UUID.randomUUID(),nonce,seat,140,IceglassAdmission.ALL,IceglassAdmission.Phase.PREPARED);
        need(IceglassAdmission.matches(lease,seat,nonce));need(IceglassAdmission.mayRelease(lease,false,false));
        need(!IceglassAdmission.mayRelease(lease,true,false));
        var subset=EnumSet.allOf(IceglassAdmission.Barrier.class);subset.remove(IceglassAdmission.Barrier.EXTERNAL_MOD_MUTATION);
        need(!IceglassAdmission.matches(new IceglassAdmission.Lease(lease.token(),nonce,seat,140,subset,lease.phase()),seat,nonce));
        var before=new ArrayList<IceglassNativeRead.Cell>();for(int i=0;i<41;i++)before.add(null);
        var after=new ArrayList<>(before);after.set(0,new IceglassNativeRead.Cell("a".repeat(64),1,1,null));
        var plan=new IceglassNativeMutation.Plan(nonce,seat,0,"0".repeat(64),"1".repeat(64),before,after);
        var started=new IceglassAdmission.Lease(lease.token(),nonce,seat,140,IceglassAdmission.ALL,IceglassAdmission.Phase.STARTED);
        need(IceglassAdmission.permitsStarted(started,plan,new IceglassNativeRead.Seat(seat.owner(),seat.session(),seat.world(),140,4)));
        need(!IceglassAdmission.permitsStarted(started,plan,new IceglassNativeRead.Seat(seat.owner(),seat.session(),seat.world(),141,4)));
        need(!IceglassAdmission.permitsStarted(started,plan,new IceglassNativeRead.Seat(seat.owner(),UUID.randomUUID(),seat.world(),101,4)));
        need(!IceglassAdmission.mayRelease(started,true,true));
        need(!IceglassAdmission.mayRelease(new IceglassAdmission.Lease(lease.token(),nonce,seat,140,IceglassAdmission.ALL,IceglassAdmission.Phase.QUARANTINED),true,true));
        need(IceglassAdmission.level(6,15)&&IceglassAdmission.level(10,45)&&!IceglassAdmission.level(5,15)&&!IceglassAdmission.level(6,21));
        need(IceglassAdmission.explicitReview(false,null).admit(null,null,null,nonce)==null);
        need(IceglassAdmission.explicitCurrentReview(false,null).admit(null,null,null,nonce)==null);
        need(!IceglassAdmission.CURRENT_GEOMETRY.equals(IceglassAdmission.GEOMETRY)&&!IceglassAdmission.CURRENT_REGION.equals(IceglassAdmission.REGION)&&!IceglassAdmission.CURRENT_PACK.equals(IceglassAdmission.PACK));
        System.out.println("Iceglass authenticated native admission and full freeze contract passed");
    }
}
