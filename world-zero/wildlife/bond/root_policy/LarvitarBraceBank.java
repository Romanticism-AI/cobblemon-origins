package origins.partybond.root;
import java.util.*;

/** OFF one exact native F076 custom ward, not vanilla absorption or a second stacked layer. */
final class LarvitarBraceBank {
    static final int SCALE=65536,LIFE=60;
    record Seat(Object world,Object actor,Object session,Object life,Object bond,Object profile,Object room,UUID specimen){
        boolean valid(){return world!=null&&actor!=null&&session!=null&&life!=null&&bond!=null&&profile!=null&&room!=null&&specimen!=null&&!specimen.equals(new UUID(0,0));}
        boolean same(Seat b){return b!=null&&valid()&&b.valid()&&world==b.world&&actor==b.actor&&session==b.session&&life==b.life&&bond==b.bond&&profile==b.profile&&room==b.room&&specimen.equals(b.specimen);}
    }
    record Head(Seat seat,Object cast,int remaining,int expires){}
    record Attack(UUID id,Object operation,Seat seat,int tick){}
    record Debit(Head head,Attack hit,int amount,float remainder){}
    private final Thread owner=Thread.currentThread();
    private Head current;private Debit pending;private int tick=-1;private boolean terminal;
    private final Set<UUID> ids=new HashSet<>();
    private boolean thread(){return !terminal&&Thread.currentThread()==owner;}
    static int units(float amount){return Float.isFinite(amount)&&amount>=0&&amount<=2048?(int)Math.floor((double)amount*SCALE):-1;}
    static int braceUnits(int milliB){return milliB>0&&milliB<=1_000_000?(int)((long)milliB*30*SCALE/100_000):0;}
    boolean advance(Seat live,int t){
        if(!thread()||live==null||!live.valid()||t<0||t<tick)return false;
        if(pending!=null&&t!=tick){retire();return false;}
        if(current!=null&&(t>=current.expires||t>tick+1||!current.seat.same(live)))current=null;
        tick=t;return true;
    }
    Head install(Seat s,Object cast,int amount,int t){
        if(!advance(s,t)||cast==null||amount<=0||amount>300*SCALE||pending!=null||t>Integer.MAX_VALUE-LIFE)return null;
        if(current!=null&&current.remaining>amount)return null;
        current=new Head(s,cast,amount,t+LIFE);return current;
    }
    boolean retains(Head exact,Seat live,int t){return exact!=null&&advance(live,t)&&current==exact&&pending==null;}
    Debit debit(Attack a,float stock){
        if(a==null||a.id==null||a.id.equals(new UUID(0,0))||a.operation==null||!advance(a.seat,a.tick)||pending!=null||current==null||units(stock)<=0||ids.contains(a.id))return null;
        if(ids.size()>=65536){retire();return null;}
        int max=Math.min(current.remaining,units(stock));float out=(float)((double)stock-(double)max/SCALE);
        if((double)stock-out>(double)max/SCALE)out=Math.nextUp(out);
        int actual=(int)Math.ceil(((double)stock-out)*SCALE);
        if(out<0||out>=stock||actual<1||actual>max)return null;
        ids.add(a.id);pending=new Debit(current,a,actual,out);return pending;
    }
    boolean finish(Debit exact,Attack observed){
        if(!thread()||exact==null||pending!=exact)return false;
        if(observed==null||observed.operation!=exact.hit.operation||!exact.hit.id.equals(observed.id)||!exact.hit.seat.same(observed.seat)||exact.hit.tick!=observed.tick||current!=exact.head){retire();return false;}
        int remaining=current.remaining-exact.amount;current=remaining>0?new Head(current.seat,current.cast,remaining,current.expires):null;pending=null;return true;
    }
    void clear(){if(Thread.currentThread()==owner){if(pending!=null)retire();else current=null;}}
    void retire(){if(Thread.currentThread()==owner){terminal=true;current=null;pending=null;}}
}
