package origins.workshop;
import java.util.*;
final class NativeGatherCallbackTest{
 public static void main(String[] args)throws Exception{
  var owner=new UUID(0,1);var marker=new UUID(0,2);var ids=new HashSet<UUID>();int count=0;
  for(var site:NativeGatherCallback.Site.values()){
   if(site.shape.size()!=(site.realm==1?8:7)||!NativeGatherCallback.close(0,0,0,site.radius)||NativeGatherCallback.close(site.radius+.01,0,0,site.radius)||!WorkshopNativeProjection.hash(site.source))throw new AssertionError("native gather shape source");
   var e=NativeGatherCallback.event(owner,marker,site,100);if(e.equals(NativeGatherCallback.event(owner,marker,site,100,NativeGatherCallback.PHYSICAL_HOSTS)))throw new AssertionError("geometry event alias");if(!ids.add(e)||!e.equals(NativeGatherCallback.event(owner,marker,site,100))||e.equals(NativeGatherCallback.event(owner,marker,site,101)))throw new AssertionError("native event identity");
   count+=site.shape.size();
  }
  if(count!=45||NativeGatherCallback.explicitReview(false,null).observe(null,null,null,null)!=null||NativeGatherCallback.explicitPhysicalHostsReview(false,null).observe(null,null,null,null)!=null)throw new AssertionError("closed native callback");
  System.out.println("PASS: native six-site marker/event/source contract, closed observer");
 }
}
