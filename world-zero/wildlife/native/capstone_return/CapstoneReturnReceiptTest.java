package origins.nativeproof.capstonereturn;
import java.util.*;
import java.nio.charset.StandardCharsets;

public final class CapstoneReturnReceiptTest {
    static UUID u(long n){return new UUID(0,n);}
    static void check(CapstoneReturnWitness.Route route)throws Exception{
        long base=1L<<33;
        var seal=new CapstoneReturnWitness.Seal(route,u(90),"1".repeat(32),u(13),u(11),u(91),
            "egg-fixture",List.of(u(1),u(2)),100,101,base+14,base+15,base+500);
        var witness=new CapstoneReturnWitness(seal);
        var player=new Object();var conn=new Object();
        long t=base+16;
        CapstoneReturnWitness.Sample sample=null;
        CapstoneReturnWitness.Position from=null;
        for(var pad:route.pads){
            var target=new CapstoneReturnWitness.Position(pad.x()+.5,pad.y(),pad.z()+.5);
            if(from!=null){
                int steps=(int)Math.ceil(Math.max(Math.hypot(target.x()-from.x(),target.z()-from.z()),Math.abs(target.y()-from.y())));
                for(int i=1;i<steps;i++){
                    double k=i/(double)steps;
                    var p=new CapstoneReturnWitness.Position(from.x()+k*(target.x()-from.x()),from.y()+k*(target.y()-from.y()),from.z()+k*(target.z()-from.z()));
                    witness.observe(new CapstoneReturnWitness.Tick(seal,u(2),t++,player,conn,p,true,true,null));
                }
            }
            var r=witness.observe(new CapstoneReturnWitness.Tick(seal,u(2),t++,player,conn,target,true,true,pad));
            if(r.isPresent())sample=r.get();
            from=target;
        }
        if(sample==null)throw new AssertionError("contiguous original route absent");
        byte[] key=new byte[32];Arrays.fill(key,(byte)'C');
        var signed=CapstoneReturnReceipt.sign(sample,20,key);
        if(route==CapstoneReturnWitness.Route.WHITEOUT&&!signed.mac().equals("9f7426578d7417008b09e337e3d1ba2a67970391b68ed58bb77a642efe83a96a"))
            throw new AssertionError("canonical Whiteout vector changed");
        if(route==CapstoneReturnWitness.Route.THUNDERHEAD&&!signed.mac().equals("2cb98c6b7adcab74f96c16053b1ffc477a824fc589b090cb4e13059e01b40159"))
            throw new AssertionError("canonical Thunderhead vector changed");
        if(route==CapstoneReturnWitness.Route.ASHENCROWN&&!signed.mac().equals("55dca91ab3e4497bc900170ca8629ab5613548c740fc60434543ae447ca21511"))
            throw new AssertionError("canonical Ashen vector changed");
        System.out.println(new String(signed.payload(),StandardCharsets.US_ASCII));
        System.out.println(signed.mac());
        try{
            CapstoneReturnReceipt.sign(new CapstoneReturnWitness.Sample(seal,u(1),2,sample.checkpointTicks(),sample.last()),20,key);
            throw new AssertionError("cross-role sign");
        }catch(IllegalArgumentException expected){}
    }
    public static void main(String[] args)throws Exception{
        for(var route:CapstoneReturnWitness.Route.values())check(route);
    }
}
