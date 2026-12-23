package origins.partybond.root;
import java.util.*;import java.util.function.BiPredicate;
final class CorrectedCombatEventWindow<R,S>{
 enum Phase{START,FINISH,PULSE,DELIVERY}
 private static final int MAX=4,WAIT=40,LIFETIME=600;
 private final Thread owner=Thread.currentThread();private final BiPredicate<S,S> exactScope;private final Map<UUID,Entry<R,S>> byId=new HashMap<>();private final IdentityHashMap<Object,UUID> byOriginal=new IdentityHashMap<>();private boolean retired;
 private static final class Entry<R,S>{final UUID id;final Object original;final R request;final S scope;final int accepted;final long saved;Object cue;Phase expected;int due=-1,last=-1;long lastSaved;boolean dispatching;Entry(UUID i,Object o,R r,S s,int t,long n){id=i;original=o;request=r;scope=s;accepted=t;saved=n;lastSaved=n;}}
 CorrectedCombatEventWindow(BiPredicate<S,S> same){exactScope=Objects.requireNonNull(same);}
 private boolean thread(){return !retired&&Thread.currentThread()==owner;}
 private boolean valid(Entry<R,S> e,S current,int t,long saved){return e!=null&&current!=null&&exactScope.test(e.scope,current)&&t>=e.accepted&&saved>=e.lastSaved&&(long)t-e.accepted<=LIFETIME&&(saved-e.saved)<=LIFETIME&&(e.cue!=null||(long)t-e.accepted<=WAIT&&saved-e.saved<=WAIT);}
 boolean accept(UUID id,Object original,R request,S scope,int t,long saved){if(!thread()||id==null||id.equals(new UUID(0,0))||original==null||request==null||scope==null||!exactScope.test(scope,scope)||t<0||saved<0||byId.size()>=MAX||byId.containsKey(id)||byOriginal.containsKey(original))return false;var e=new Entry<>(id,original,request,scope,t,saved);byId.put(id,e);byOriginal.put(original,id);return true;}
 R read(Object original,S current,int t,long saved){if(!thread()||original==null)return null;var e=byId.get(byOriginal.get(original));return valid(e,current,t,saved)?e.request:null;}
 boolean preview(UUID id,R request,S current,int t,long saved){if(!thread())return false;var e=byId.get(id);return valid(e,current,t,saved)&&e.request==request&&e.cue==null;}
 boolean allows(UUID id,R request,S current,Phase phase,int t,long saved){if(!thread()||phase==null)return false;var e=byId.get(id);return valid(e,current,t,saved)&&e.request==request&&e.cue!=null&&e.dispatching&&e.expected==phase&&e.due==t;}
 boolean arm(UUID id,R request,S current,Object cue,Phase phase,int t,long saved){if(!thread()||cue==null||phase==null)return false;var e=byId.get(id);if(!valid(e,current,t,saved)||e.request!=request||e.dispatching)return false;if(e.cue==null){if(phase!=Phase.START)return false;e.cue=cue;e.expected=phase;e.due=t;}else if(e.cue!=cue||e.expected!=phase||e.due!=t||t<=e.last)return false;e.dispatching=true;e.lastSaved=saved;return true;}
 boolean settled(UUID id,Object cue,Phase completed,int t,long saved,Phase next,int due){if(!thread())return false;var e=byId.get(id);if(e==null||e.cue!=cue||!e.dispatching||e.expected!=completed||e.due!=t||saved<e.lastSaved)return false;if(next==null){cancel(id);return true;}boolean legal=completed==Phase.START&&next==Phase.FINISH||completed==Phase.FINISH&&(next==Phase.PULSE||next==Phase.DELIVERY)||completed==Phase.PULSE&&next==Phase.PULSE;if(!legal||due<=t||(long)due-e.accepted>LIFETIME){cancel(id);return false;}e.dispatching=false;e.last=t;e.lastSaved=saved;e.expected=next;e.due=due;return true;}
 void cancelOriginal(Object original){if(thread()&&original!=null){var id=byOriginal.get(original);if(id!=null)cancel(id);}}
 void cancel(UUID id){if(!thread())return;var e=byId.remove(id);if(e!=null)byOriginal.remove(e.original);}
 void reap(int t,long saved){if(!thread())return;for(var e:List.copyOf(byId.values()))if(t<e.accepted||saved<e.lastSaved||(long)t-e.accepted>LIFETIME||saved-e.saved>LIFETIME||e.cue==null&&((long)t-e.accepted>WAIT||saved-e.saved>WAIT)||e.cue!=null&&t>e.due)cancel(e.id);}
 void retire(){if(Thread.currentThread()!=owner)return;retired=true;byId.clear();byOriginal.clear();}
}
