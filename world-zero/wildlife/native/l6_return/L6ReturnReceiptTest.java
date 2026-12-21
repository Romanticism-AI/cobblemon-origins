package origins.nativeproof.l6return;
import java.util.List;
import java.util.UUID;
import java.util.Arrays;
import java.nio.charset.StandardCharsets;

public final class L6ReturnReceiptTest {
    private static UUID u(long n){return new UUID(0,n);}
    public static void main(String[] args)throws Exception{
        var site=L6ReturnEvidence.Site.MORAINE;
        var v=new L6ReturnEvidence.Victory(site,u(90),"1".repeat(32),u(13),u(11),u(12),
            List.of(u(1),u(2)),100,101,8589934606L,8589934692L);
        byte[] key=new byte[32];Arrays.fill(key,(byte)'R');
        var observer=new L6ReturnEvidence(v);
        var session=new L6ReturnEvidence.NativeSession(new Object(),new Object(),new Object(),new Object(),0);
        if(observer.observe(new L6ReturnEvidence.Tick(v,u(2),2,8589934606L,session,session,true,0,true,site.exit)).isPresent())
            throw new AssertionError("armed before exit stamp");
        var observation=observer.observe(new L6ReturnEvidence.Tick(v,u(2),2,8589934608L,session,session,true,100,true,site.exit)).orElseThrow();
        var signed=L6ReturnReceipt.sign(observation,16,key);
        if(!signed.mac().equals("01b427bc240002d9060879edd50c9bbde7bf9389cf65a5a2a7c58ad565adb3df"))
            throw new AssertionError("cross-language canonical vector changed");
        System.out.println(new String(signed.payload(),StandardCharsets.US_ASCII));
        System.out.println(signed.mac());
        byte[] escaped=signed.payload();escaped[0]=0;
        if(signed.payload()[0]==0)throw new AssertionError("mutable payload");
        try{
            L6ReturnReceipt.sign(new L6ReturnEvidence.Observation(v,u(1),2,8589934608L,site.exit),16,key);
            throw new AssertionError("wrong seat accepted");
        }catch(IllegalArgumentException expected){}
        try{
            L6ReturnReceipt.sign(new L6ReturnEvidence.Observation(v,u(2),2,8589934606L,site.exit),16,key);
            throw new AssertionError("pre-victory accepted");
        }catch(IllegalArgumentException expected){}
    }
}
