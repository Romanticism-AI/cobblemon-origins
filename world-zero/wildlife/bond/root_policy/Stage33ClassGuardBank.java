package origins.partybond.root;
import java.util.*;
/** OFF shared strongest percentage ward for one exact ordinary direct native hit, not vanilla absorption. */
final class Stage33ClassGuardBank{
 record Seat(UUID recipient,UUID donor,Object world,Object recipientActor,Object recipientSession,Object recipientLife,Object donorActor,Object donorSession,Object donorLife,Object profile,Object room,Object party,Object revision,Object consent){
  boolean valid(){return id(recipient)&&id(donor)&&world!=null&&recipientActor!=null&&recipientSession!=null&&recipientLife!=null&&donorActor!=null&&donorSession!=null&&donorLife!=null&&profile!=null&&room!=null&&recipient.equals(donor)==(recipientActor==donorActor)&&(recipientActor==donorActor?recipientSession==donorSession&&recipientLife==donorLife:party!=null&&revision!=null&&consent!=null);}
  boolean same(Seat a){return sameRecipient(a)&&donor.equals(a.donor)&&donorActor==a.donorActor&&donorSession==a.donorSession&&donorLife==a.donorLife&&profile==a.profile&&party==a.party&&revision==a.revision&&consent==a.consent;}
  boolean sameRecipient(Seat a){return a!=null&&valid()&&a.valid()&&recipient.equals(a.recipient)&&recipientActor==a.recipientActor&&recipientSession==a.recipientSession&&recipientLife==a.recipientLife&&world==a.world&&room==a.room;}
 }
 record Head(Seat seat,Object cast,int percent,int expires,boolean frontOnly,boolean groundedOnly){}
 record Attack(UUID id,Object operation,Seat seat,int tick){}
 record Debit(Head head,Attack attack,float stock,float remainder){}
 enum Install{REFUSED,APPLIED,KEPT}
 interface Authority{boolean current(Seat s,int t);boolean exclusive(Seat s,int t);}
 private static final class Entry{Head head;Debit pending;boolean fault;final Set<UUID> used=new HashSet<>();}
 private final Object world;private final Authority authority;private final Thread worker=Thread.currentThread();private final Map<UUID,Entry> entries=new HashMap<>();private boolean closed,busy;private int last=-1;
 Stage33ClassGuardBank(boolean on,Object w,Authority h){if(on&&(w==null||h==null))throw new IllegalArgumentException("missing class guard authority");world=w;authority=h;closed=!on;}
 private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
 private boolean thread(){return !closed&&!busy&&Thread.currentThread()==worker;}
 private boolean current(Seat s,int t){return s!=null&&s.valid()&&s.world==world&&authority.current(s,t)&&authority.exclusive(s,t);}
 private boolean sweep(int t){if(t<0||t>Integer.MAX_VALUE-40||last>=0&&(t<last||t>last+1)){closed=true;entries.clear();return false;}
  for(var e:entries.values()){if(e.pending!=null&&t!=last){e.pending=null;e.head=null;e.fault=true;}if(e.head!=null&&(t>=e.head.expires||!current(e.head.seat,t)))e.head=null;}last=t;return true;}
 boolean advance(int t){if(!thread())return false;busy=true;try{return sweep(t);}catch(RuntimeException|LinkageError e){closed=true;entries.clear();return false;}finally{busy=false;}}
 static boolean allowed(int p){return p==5||p==8||p==10||p==12;}
 Head exact(Seat s,int t){if(!advance(t)||!current(s,t))return null;var e=entries.get(s.recipient);return e!=null&&!e.fault&&e.pending==null&&e.head!=null&&e.head.seat.sameRecipient(s)?e.head:null;}
 Head currentRecipient(net.minecraft.class_3222 actor,int t){if(actor==null||!advance(t))return null;var e=entries.get(actor.method_5667());return e!=null&&!e.fault&&e.pending==null&&e.head!=null&&e.head.seat.recipientActor()==actor&&current(e.head.seat,t)?e.head:null;}
 void close(){if(thread()){closed=true;entries.clear();}}
 boolean canInstall(Seat s,int pct,int t){if(!allowed(pct)||!advance(t)||!current(s,t))return false;var e=entries.get(s.recipient);return e==null?entries.size()<64:!e.fault&&e.pending==null&&(e.head==null||e.head.seat.sameRecipient(s));}
 Install install(Seat s,Object cast,int pct,int t){return install(s,cast,pct,t,false,false);}
 Install install(Seat s,Object cast,int pct,int t,boolean frontOnly,boolean groundedOnly){if(cast==null||!canInstall(s,pct,t))return Install.REFUSED;busy=true;
  try{var e=entries.computeIfAbsent(s.recipient,k->new Entry());if(!current(s,t)||e.fault||e.pending!=null)return Install.REFUSED;
   if(e.head!=null&&e.head.percent>=pct)return Install.KEPT;e.head=new Head(s,cast,pct,t+40,frontOnly,groundedOnly);return Install.APPLIED;
  }catch(RuntimeException|LinkageError ex){closed=true;entries.clear();return Install.REFUSED;}finally{busy=false;}}
 static float reduce(float stock,int pct){if(!allowed(pct)||!Float.isFinite(stock)||stock<=0)return stock;double d=(double)stock*(100-pct)/100.0;float r=(float)d;if(r<d)r=Math.nextUp(r);return r;}
 Debit debit(Attack a,float stock){if(a==null||!id(a.id)||a.operation==null||!advance(a.tick)||!current(a.seat,a.tick))return null;busy=true;
  try{var e=entries.get(a.seat.recipient);if(e==null||e.fault||e.pending!=null||e.head==null||!e.head.seat.same(a.seat)||e.used.contains(a.id))return null;
   if(e.used.size()>=65536){e.fault=true;e.head=null;return null;}float out=reduce(stock,e.head.percent);if(out>=stock)return null;
   e.used.add(a.id);e.pending=new Debit(e.head,a,stock,out);return e.pending;
  }catch(RuntimeException|LinkageError ex){closed=true;entries.clear();return null;}finally{busy=false;}}
 boolean finish(Debit d,Attack a){if(!thread()||d==null)return false;busy=true;
  try{var e=entries.get(d.attack.seat.recipient);if(e==null||e.pending!=d)return false;if(a==null||!d.attack.id.equals(a.id)||d.attack.operation!=a.operation||d.attack.tick!=a.tick||!d.attack.seat.same(a.seat)||e.head!=d.head||!current(a.seat,a.tick)){e.fault=true;e.head=null;e.pending=null;return false;}
   e.head=null;e.pending=null;return true;
  }catch(RuntimeException|LinkageError ex){closed=true;entries.clear();return false;}finally{busy=false;}}
 void uncertain(Debit d){if(thread()&&d!=null){var e=entries.get(d.attack.seat.recipient);if(e!=null&&e.pending==d){e.fault=true;e.pending=null;e.head=null;}}}
 void retireDonor(Object actor,Object session){if(!thread())return;for(var e:entries.values())if(e.head!=null&&e.head.seat.donorActor==actor&&e.head.seat.donorSession==session){if(e.pending!=null){e.fault=true;e.pending=null;}e.head=null;}}
 void discard(Head h){if(thread()&&h!=null){var e=entries.get(h.seat.recipient);if(e!=null&&e.pending==null&&e.head==h)e.head=null;}}
}
