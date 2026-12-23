package origins.workshop;

import java.util.*;
import net.minecraft.*;

/** Exact bounded temporary native ticket. No forced-chunk flag, synchronous
 * chunk lookup/generation call, terrain write or entity insertion.
 * Caller must join independently reviewed saved FULL chunk dependency ring. */
final class CorrectedCaptureNurseryRebindTickets {
 static final int DISTANCE=0,TTL=80,REVIEWED_RADIUS=11;
 private static final class_3230<UUID> TYPE=class_3230.method_20628("origins_nursery_rebind",Comparator.<UUID>naturalOrder(),TTL);
 private record Held(UUID identity,class_1923 chunk,long observed){}
 private final class_3218 world;private Held held;
 CorrectedCaptureNurseryRebindTickets(class_3218 w){world=Objects.requireNonNull(w);}
 static int requiredRadius(){return class_8563.field_51859+DISTANCE;}
 boolean active(UUID id){return held!=null&&held.identity.equals(id);}
 boolean any(){return held!=null;}
 boolean start(UUID id,int x,int z,int savedRadius,long tick){
  if(held!=null||id==null||id.equals(new UUID(0,0))||!world.method_8503().method_18854()||world.method_8510()!=tick||savedRadius!=REVIEWED_RADIUS||requiredRadius()!=REVIEWED_RADIUS)return false;
  var p=new class_1923(x,z);world.method_14178().method_17297(TYPE,p,DISTANCE,id);held=new Held(id,p,tick);return true;
 }
 void timeout(long tick){if(held!=null&&tick-held.observed>=TTL)close();}
 void finish(UUID id){if(active(id))close();}
 void close(){if(held==null)return;if(!world.method_8503().method_18854())return;var h=held;held=null;world.method_14178().method_17300(TYPE,h.chunk,DISTANCE,h.identity);}
}
