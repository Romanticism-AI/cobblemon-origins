package origins.partybond.root;
import java.util.*;
/** OFF separate repeated ordinary-hit Guardian stance budget; never reuses one-hit Warrior/Priest bank. */
final class Stage33GuardianGuardBank{
 record Seat(Stage33ClassGuardBank.Seat actual,Object shieldProof){boolean valid(){return actual!=null&&actual.valid()&&shieldProof!=null;}}
 enum Kind{BRACE(20,36,false),LINK(20,40,false),LINE(25,44,true),SHELTER(15,40,false);final int pct,duration;final boolean frontal;Kind(int p,int d,boolean f){pct=p;duration=d;frontal=f;}}
 record Head(Seat seat,Kind kind,Object cue,int expires,Stage33GuardianTalentPlan.Plan plan){}
 record Attack(UUID id,Object operation,Seat seat,int tick){}
 record Debit(Head head,Attack attack,float remainder){}
 interface Authority{boolean exact(Seat s,int t);boolean exclusive(Seat s,int t);}
 private static final class Entry{Head head;Debit pending;boolean fault,firstUsed;final Set<UUID> hits=new HashSet<>();final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>());}
 private final Thread worker=Thread.currentThread();private final Object world;private final Authority authority;private final Map<UUID,Entry> entries=new HashMap<>();private boolean closed,busy;private int last=-1;
 Stage33GuardianGuardBank(boolean on,Object w,Authority a){if(on&&(w==null||a==null))throw new IllegalArgumentException("missing Guardian guard seat");world=w;authority=a;closed=!on;}
 private boolean thread(){return !closed&&!busy&&Thread.currentThread()==worker;}
 private boolean exact(Seat s,int t){return s!=null&&s.valid()&&s.actual.world()==world&&authority.exact(s,t)&&authority.exclusive(s,t);}
 private boolean sweep(int t){if(t<0||t>Integer.MAX_VALUE-52||last>=0&&(t<last||t>last+1)){close();return false;}last=t;
  for(var e:entries.values()){if(e.pending!=null&&e.pending.attack.tick<t){e.pending=null;e.head=null;e.fault=true;}
   if(e.head!=null&&(t>=e.head.expires||!exact(e.head.seat,t)))e.head=null;}return true;}
 boolean advance(int t){if(!thread())return false;busy=true;try{return sweep(t);}catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}}
 boolean guarding(UUID owner,int t){return owner!=null&&advance(t)&&entries.values().stream().anyMatch(e->e.head!=null&&(e.head.seat.actual.donor().equals(owner)||e.head.seat.actual.recipient().equals(owner)));}
 boolean canInstall(Seat s,Kind kind,int t){if(kind==null||!advance(t)||!exact(s,t))return false;var a=s.actual;boolean self=a.recipient().equals(a.donor());if(self!=(kind==Kind.BRACE||kind==Kind.LINE))return false;
  var e=entries.get(a.recipient());return (e==null?entries.size()<128:!e.fault&&e.head==null&&e.pending==null)&&!guarding(a.donor(),t);}
 Head install(Seat s,Kind k,Object cue,int t){return install(s,k,cue,Stage33GuardianTalentPlan.base(),t);}
 Head install(Seat s,Kind k,Object cue,Stage33GuardianTalentPlan.Plan plan,int t){if(cue==null||plan==null||!plan.valid()||plan.lease()!=0||!canInstall(s,k,t))return null;var h=new Head(s,k,cue,t+k.duration+plan.guard(),plan);var e=entries.computeIfAbsent(s.actual.recipient(),x->new Entry());e.head=h;e.firstUsed=false;return h;}
 Head current(Seat s,int t){if(!advance(t)||!exact(s,t))return null;var e=entries.get(s.actual.recipient());return e==null||e.fault||e.pending!=null||e.head==null||!same(e.head.seat,s)?null:e.head;}
 Head currentRecipient(net.minecraft.class_3222 actor,int t){if(actor==null||!advance(t))return null;var e=entries.get(actor.method_5667());return e!=null&&!e.fault&&e.pending==null&&e.head!=null&&e.head.seat.actual.recipientActor()==actor&&exact(e.head.seat,t)?e.head:null;}
 static boolean same(Seat a,Seat b){return a!=null&&b!=null&&a.valid()&&b.valid()&&a.actual.same(b.actual)&&a.shieldProof==b.shieldProof;}
 static float reduce(float stock,Kind k){return reduce(stock,k,0);}
 static float reduce(float stock,Kind k,int firstBps){if(k==null||!Float.isFinite(stock)||stock<=0||firstBps<0||firstBps>500||firstBps%100!=0)return stock;double d=(double)stock*(10000-Math.min(3500,k.pct*100+firstBps))/10000;float r=(float)d;return r<d?Math.nextUp(r):r;}
 Debit debit(Attack a,float stock){if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.operation==null||!advance(a.tick)||!exact(a.seat,a.tick))return null;
  var e=entries.get(a.seat.actual.recipient());if(e==null||e.fault||e.pending!=null||e.head==null||!same(e.head.seat,a.seat)||e.hits.size()>=65536||e.ops.size()>=65536||e.hits.contains(a.id)||e.ops.contains(a.operation))return null;
  float rest=reduce(stock,e.head.kind,e.firstUsed?0:e.head.plan.first());if(rest>=stock)return null;e.hits.add(a.id);e.ops.add(a.operation);e.pending=new Debit(e.head,a,rest);return e.pending;}
 boolean finish(Debit d,Attack a){if(!thread()||d==null||a==null)return false;var e=entries.get(d.attack.seat.actual.recipient());if(e==null||e.pending!=d)return false;
  if(!d.attack.id.equals(a.id)||d.attack.operation!=a.operation||d.attack.tick!=a.tick||!same(d.attack.seat,a.seat)||e.head!=d.head||!exact(a.seat,a.tick)){uncertain(d);return false;}
  e.pending=null;e.firstUsed=true;return true;}
 void uncertain(Debit d){if(d!=null&&thread()){var e=entries.get(d.attack.seat.actual.recipient());if(e!=null&&e.pending==d){e.pending=null;e.head=null;e.fault=true;}}}
 void retireDonor(Object a,Object session){if(thread())for(var e:entries.values())if(e.head!=null&&e.head.seat.actual.donorActor()==a&&e.head.seat.actual.donorSession()==session){if(e.pending!=null)e.fault=true;e.pending=null;e.head=null;}}
 void close(){closed=true;entries.clear();}
}
