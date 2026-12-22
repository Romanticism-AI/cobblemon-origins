package origins.partybond.root;
import java.util.*;

/** OFF exclusive custom support ward, no vanilla absorption or stacked native debit. */
final class SouthernSupportWardBank {
    static final int SCALE=65536;
    enum Source{PURIFY(50),AROMATIC(80),INFUSION(100),TRIAGE(60);final int life;Source(int n){life=n;}}
    record Seat(UUID recipient,UUID donor,Object world,Object recipientActor,Object recipientSession,Object recipientLife,Object donorActor,Object donorSession,Object donorLife,
                Object bond,Object profile,Object room,Object party,Object revision,Object consent){
        boolean valid(){return id(recipient)&&id(donor)&&world!=null&&recipientActor!=null&&recipientSession!=null&&recipientLife!=null&&donorActor!=null&&donorSession!=null&&donorLife!=null&&bond!=null&&profile!=null&&room!=null&&revision!=null
                &&recipient.equals(donor)==(recipientActor==donorActor)&&(recipientActor==donorActor?recipientSession==donorSession&&recipientLife==donorLife:party!=null&&consent!=null);}
        boolean same(Seat s){return s!=null&&valid()&&s.valid()&&recipient.equals(s.recipient)&&donor.equals(s.donor)&&world==s.world&&recipientActor==s.recipientActor&&recipientSession==s.recipientSession&&recipientLife==s.recipientLife&&donorActor==s.donorActor&&donorSession==s.donorSession&&donorLife==s.donorLife&&bond==s.bond&&profile==s.profile&&room==s.room&&party==s.party&&revision==s.revision&&consent==s.consent;}}
    record Head(Seat seat,Source source,Object cast,int remaining,int expires){}
    record Attack(UUID id,Object exactOperation,Seat seat,int tick){}
    record Debit(Head head,Attack attack,int amount,float stock,float remainder){}
    enum Install{APPLIED,KEPT,REFUSED}
    interface Authority{boolean current(Seat seat,int t);boolean exactExclusive(Seat seat,int t);}
    private static final class Entry{Head head;Debit pending;boolean fault;final Set<UUID> ids=new HashSet<>();}
    private final Thread worker=Thread.currentThread();private final Object world;private final Authority authority;private int last=-1;private boolean retired,busy;
    private final Map<UUID,Entry> entries=new HashMap<>();
    SouthernSupportWardBank(Object world,Authority authority){this.world=world;this.authority=authority;}
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean thread(){return !retired&&!busy&&Thread.currentThread()==worker&&world!=null&&authority!=null;}
    static int units(float damage){return Float.isFinite(damage)&&damage>=0&&damage<=2048?(int)Math.floor((double)damage*SCALE):-1;}
    static int wardUnits(int milli,int pct){return milli>0&&milli<=1_000_000&&pct>0&&pct<=180?(int)((long)milli*pct*SCALE/100000):0;}
    private boolean valid(Seat s,int t){return s!=null&&s.valid()&&s.world==world&&authority.current(s,t)&&authority.exactExclusive(s,t);}
    private boolean advanceInternal(int t){
        if(t<0||t>Integer.MAX_VALUE-100||t<last)return false;boolean gap=last>=0&&t>last+1;int old=last;last=t;
        for(var e:entries.values()){
            if(e.pending!=null&&t!=old){e.fault=true;e.head=null;e.pending=null;}
            if(e.head!=null&&(gap||t>=e.head.expires||!valid(e.head.seat,t)))e.head=null;}
        return true;}
    boolean advance(int t){if(!thread())return false;busy=true;try{return advanceInternal(t);}catch(RuntimeException|LinkageError ex){retired=true;entries.clear();return false;}finally{busy=false;}}
    Head exact(Seat s,int t){if(!advance(t)||!thread()||!valid(s,t))return null;var e=entries.get(s.recipient);return e!=null&&!e.fault&&e.pending==null&&e.head!=null&&e.head.seat.same(s)?e.head:null;}
    boolean canInstall(Seat s,int t){
        if(!advance(t)||!thread()||!valid(s,t))return false;var e=entries.get(s.recipient);return e==null?entries.size()<64:!e.fault&&e.pending==null&&(e.head==null||e.head.seat.same(s));}
    Install install(Seat s,Source source,Object cast,int amount,int t){
        if(source==null||cast==null||amount<=0||amount>1800*SCALE||!canInstall(s,t)||!thread())return Install.REFUSED;
        busy=true;try{var e=entries.computeIfAbsent(s.recipient,k->new Entry());if(e.fault||e.pending!=null||!valid(s,t)||e.head!=null&&!e.head.seat.same(s))return Install.REFUSED;
            if(e.head!=null&&e.head.remaining>=amount)return Install.KEPT;
            e.head=new Head(s,source,cast,amount,t+source.life);return Install.APPLIED;
        }catch(RuntimeException|LinkageError ex){retired=true;entries.clear();return Install.REFUSED;}finally{busy=false;}}
    Debit debit(Attack a,float stock){
        if(a==null||!id(a.id)||a.exactOperation==null||!advance(a.tick)||!thread()||!valid(a.seat,a.tick)||units(stock)<=0)return null;
        busy=true;try{var e=entries.get(a.seat.recipient);if(e==null||e.fault||e.pending!=null||e.head==null||!e.head.seat.same(a.seat)||e.ids.contains(a.id))return null;
            if(e.ids.size()>=65536){e.fault=true;e.head=null;return null;}
            int max=Math.min(e.head.remaining,units(stock));float out=(float)((double)stock-(double)max/SCALE);if((double)stock-out>(double)max/SCALE)out=Math.nextUp(out);
            int actual=(int)Math.ceil(((double)stock-out)*SCALE);if(out<0||out>=stock||actual<1||actual>max)return null;
            e.ids.add(a.id);e.pending=new Debit(e.head,a,actual,stock,out);return e.pending;
        }catch(RuntimeException|LinkageError ex){retired=true;entries.clear();return null;}finally{busy=false;}}
    boolean finish(Debit exact,Attack observed){
        if(!thread()||exact==null)return false;busy=true;
        try{var e=entries.get(exact.attack.seat.recipient);if(e==null||e.pending!=exact)return false;
            if(observed==null||!exact.attack.id.equals(observed.id)||exact.attack.exactOperation!=observed.exactOperation||!exact.attack.seat.same(observed.seat)||exact.attack.tick!=observed.tick||e.head!=exact.head||!valid(observed.seat,observed.tick)){e.fault=true;e.head=null;e.pending=null;return false;}
            int remaining=e.head.remaining-exact.amount;e.head=remaining>0?new Head(e.head.seat,e.head.source,e.head.cast,remaining,e.head.expires):null;e.pending=null;return true;
        }catch(RuntimeException|LinkageError ex){retired=true;entries.clear();return false;}finally{busy=false;}}
    void discard(Head exact){if(!thread()||exact==null)return;var e=entries.get(exact.seat.recipient);if(e==null||e.head!=exact)return;if(e.pending!=null){e.fault=true;e.pending=null;}e.head=null;}
    void uncertain(Debit p){if(!thread()||p==null)return;var e=entries.get(p.attack.seat.recipient);if(e!=null&&e.pending==p){e.fault=true;e.head=null;e.pending=null;}}
}
