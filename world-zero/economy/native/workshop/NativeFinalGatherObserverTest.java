package origins.workshop;
import java.util.UUID;
final class NativeFinalGatherObserverTest{
 static void need(boolean b){if(!b)throw new AssertionError("final gather observer");}
 public static void main(String[] args)throws Exception{UUID owner=new UUID(0,1),marker=new UUID(0,2);for(var site:NativeGatherCallback.Site.values()){var e=NativeFinalGatherObserver.event(owner,marker,site,100);need(!e.equals(NativeGatherCallback.event(owner,marker,site,100,NativeGatherCallback.PHYSICAL_HOSTS)));System.out.println("final_gather_event,"+site.key+","+e);need(NativeFinalGatherObserver.explicitReview(false,null).observe(null,null,null,site)==null);}try{NativeFinalGatherObserver.explicitReview(true,null);throw new AssertionError("unapproved observer enabled");}catch(IllegalStateException expected){}System.out.println("PASS final six native source event identities separated from old scopes, no approved active observer");}
}
