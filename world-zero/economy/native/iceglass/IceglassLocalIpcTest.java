package origins.iceglass;
import java.util.concurrent.CompletableFuture;
final class IceglassLocalIpcTest {
    public static void main(String[] args){
        if(IceglassLocalIpc.exchange(System.in,System.out,Thread.currentThread(),5000,p->null))throw new AssertionError("game thread IPC accepted");
        boolean ok=IceglassLocalIpc.exchange(System.in,System.out,new Thread(),5000,p->{
            var s=p.beforeSeat();
            // Explicit detached proof fixture, no game player or actual native save.
            var saved=new IceglassNativeRead.Saved(p.nonce(),s.owner(),s.session(),s.world(),s.revision()+1,p.beforeSha(),p.afterSha(),p.selected(),p.after(),s.geometry());
            return CompletableFuture.completedFuture(new IceglassNativeMutation.DurableProof("a".repeat(64),saved));
        });
        if(!ok)throw new AssertionError("private HMAC inherited pipe exchange refused");
        System.err.println("Iceglass bounded Python-Java private inherited IPC passed");
    }
}
