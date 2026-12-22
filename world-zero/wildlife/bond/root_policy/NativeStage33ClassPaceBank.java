package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
/** OFF shared strongest-only 30t class movement benefit, exact native attribute and recipient consent/life. */
final class NativeStage33ClassPaceBank{
 enum Source{CLASS(30),F079_SPROUT(60),F074_TRAVEL(40),F082_DUNE(30),F088_SLIPSTREAM(30),F075_VOICE(40),F085_RETREAT(40);final int duration;Source(int t){duration=t;}boolean allows(int p){return this==CLASS?allowed(p):this==F079_SPROUT?(p==8||p==12):this==F088_SLIPSTREAM||this==F075_VOICE?p==10:this==F085_RETREAT?p==15:p==12;}}
 enum Result{OFF,REFUSED,APPLIED,KEPT,UNKNOWN}
 record Seat(class_3218 world,class_3222 donor,class_3222 recipient,Object donorSession,Object donorLife,Object donorProfile,Object recipientSession,Object recipientLife,Object party,Object revision,Object consent,Object room,class_1324 attribute){
  boolean valid(){return world!=null&&donor!=null&&recipient!=null&&donorSession!=null&&donorLife!=null&&donorProfile!=null&&recipientSession!=null&&recipientLife!=null&&room!=null&&attribute!=null&&(donor==recipient?donorSession==recipientSession&&donorLife==recipientLife:party!=null&&revision!=null&&consent!=null);}
  boolean sameRecipient(Seat a){return a!=null&&valid()&&a.valid()&&world==a.world&&recipient==a.recipient&&recipientSession==a.recipientSession&&recipientLife==a.recipientLife&&room==a.room&&attribute==a.attribute;}
 }
 interface Authority{boolean exact(Seat seat,int t);boolean tick(class_3218 w,int t);default boolean exactSource(Seat s,Source source,int t){return source==Source.CLASS;}}
 record Entry(Seat seat,NativeStage33ClassPace.Lease lease,int expires,Source source){}
 private final Thread worker=Thread.currentThread();private final class_3218 world;private final Authority authority;
 private final IdentityHashMap<class_1324,Entry> active=new IdentityHashMap<>(),cleanup=new IdentityHashMap<>();private boolean closed,busy;private int last=-1;
 NativeStage33ClassPaceBank(boolean on,class_3218 w,Authority a){if(on&&(w==null||a==null))throw new IllegalArgumentException("missing exact class pace host");world=w;authority=a;closed=!on;}
 private boolean thread(){return Thread.currentThread()==worker;}
 private boolean exact(Seat s,int t){return s!=null&&s.valid()&&s.world==world&&s.recipient.method_5996(class_5134.field_23719)==s.attribute&&authority.exact(s,t);}
 private void cleanup(){for(var it=cleanup.values().iterator();it.hasNext();){var e=it.next();try{if(NativeStage33ClassPace.owns(e.lease))NativeStage33ClassPace.remove(e.lease);if(!NativeStage33ClassPace.owns(e.lease))it.remove();}catch(RuntimeException|LinkageError ex){/* keep exact modifier for future cleanup only */}}}
 private void retire(){closed=true;cleanup.putAll(active);active.clear();cleanup();}
 private boolean sweep(int t){if(t<0||t>Integer.MAX_VALUE-60||!authority.tick(world,t)||last>=0&&(t<last||t>last+1)){retire();return false;}last=t;
  for(var it=active.values().iterator();it.hasNext();){var e=it.next();if(!NativeStage33ClassPace.owns(e.lease)){retire();return false;}
   if(t>=e.expires||!exact(e.seat,t)||!authority.exactSource(e.seat,e.source,t)){var r=NativeStage33ClassPace.remove(e.lease);it.remove();if(r!=NativeStage33ClassPace.Result.REMOVED){cleanup.put(e.seat.attribute,e);retire();return false;}}}return true;}
 boolean advance(int t){if(!thread()||busy)return false;if(closed){cleanup();return false;}busy=true;try{return sweep(t);}catch(RuntimeException|LinkageError ex){retire();return false;}finally{busy=false;}}
 static boolean allowed(int p){return p==8||p==10||p==12||p==14||p==16;}
 boolean canOffer(Seat s,int pct,int t){return canOffer(Source.CLASS,s,pct,t);}
 boolean canOffer(Source source,Seat s,int pct,int t){if(source==null||!source.allows(pct)||!advance(t)||!exact(s,t)||!authority.exactSource(s,source,t))return false;var old=active.get(s.attribute);return old==null?s.attribute.method_6199(NativeStage33ClassPace.id())==null&&active.size()<64:old.seat.sameRecipient(s)&&NativeStage33ClassPace.owns(old.lease);}
 Result apply(Seat s,int pct,int t){return apply(Source.CLASS,s,pct,t);}
 Result apply(Source source,Seat s,int pct,int t){if(!thread()||closed||busy)return Result.OFF;if(!canOffer(source,s,pct,t))return Result.REFUSED;busy=true;
  try{var old=active.get(s.attribute);if(old!=null){if(old.lease.percent()>=pct)return Result.KEPT;if(NativeStage33ClassPace.remove(old.lease)!=NativeStage33ClassPace.Result.REMOVED){retire();return Result.UNKNOWN;}active.remove(s.attribute);}
   if(!exact(s,t)||!authority.exactSource(s,source,t))return Result.REFUSED;var r=NativeStage33ClassPace.add(s.attribute,pct);
   if(r.result()!=NativeStage33ClassPace.Result.APPLIED){if(r.lease()!=null)cleanup.put(s.attribute,new Entry(s,r.lease(),t+source.duration,source));retire();return Result.UNKNOWN;}
   active.put(s.attribute,new Entry(s,r.lease(),t+source.duration,source));return Result.APPLIED;
  }catch(RuntimeException|LinkageError ex){retire();return Result.UNKNOWN;}finally{busy=false;}}
 void discardFresh(Seat s,int pct,int t){discardFresh(Source.CLASS,s,pct,t);}
 void discardFresh(Source source,Seat s,int pct,int t){if(source==null||!thread()||busy||s==null)return;var e=active.get(s.attribute);if(e==null||e.seat!=s||e.source!=source||e.expires!=t+source.duration||e.lease.percent()!=pct)return;active.remove(s.attribute);cleanup.put(s.attribute,e);cleanup();}
 void retireDonor(class_3222 donor,Object session){retireDonor(Source.CLASS,donor,session);}
 void retireDonor(Source source,class_3222 donor,Object session){if(source==null||!thread()||busy)return;for(var it=active.values().iterator();it.hasNext();){var e=it.next();if(e.source==source&&e.seat.donor==donor&&e.seat.donorSession==session){it.remove();cleanup.put(e.seat.attribute,e);}}cleanup();}
 void close(){if(thread())retire();}
}
