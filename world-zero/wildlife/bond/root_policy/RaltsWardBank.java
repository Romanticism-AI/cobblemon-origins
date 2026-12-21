package origins.partybond.root;

import java.util.HashMap;
import java.util.Objects;
import java.util.UUID;

/** Private F018 ward layer, not stock absorption hearts. Only accepted same-room hostile settlement may debit it. */
final class RaltsWardBank{
    static final int SCALE=65536,MAX_SEATS=64;
    record Target(UUID account,Object world,Object actor,Object session,Object life,Object room,Object party,Object consent){
        boolean valid(){return real(account)&&world!=null&&actor!=null&&session!=null&&life!=null&&room!=null
            &&(party==null?consent==null:consent!=null);}
        boolean same(Target t){return t!=null&&account.equals(t.account)&&world==t.world&&actor==t.actor&&session==t.session
            &&life==t.life&&room==t.room&&party==t.party&&consent==t.consent;}
    }
    record Donor(UUID account,Object actor,Object session,Object life,Object bond,Object profile,Object cast){
        boolean valid(){return real(account)&&actor!=null&&session!=null&&life!=null&&bond!=null&&profile!=null&&cast!=null;}
    }
    record Head(UUID ward,Target who,Donor source,int remaining,int expires,int revision){}
    record Attack(UUID id,Object actualDamage,Target who, int tick,boolean controlledHostile,boolean unavoidable){}
    record Debit(UUID ward,Attack hit,int amount,float stock,float resulting){}
    interface Live {
        /** This is the uninterrupted independently accepted caster + receiver native consent, not a field from a client packet. */
        boolean stillCurrent(Target target,Donor donor,int tick);
    }
    private static final class Seat{
        Head head;Debit pending;int clock=-1;
        final java.util.HashSet<UUID> debited=new java.util.HashSet<>();
        boolean fault;
    }
    private final Thread worker=Thread.currentThread();
    private final HashMap<UUID,Seat> states=new HashMap<>();
    private final Live external;
    private boolean busy,stopped;
    RaltsWardBank(Live external){this.external=Objects.requireNonNull(external);}
    private static boolean real(UUID u){return u!=null&&(u.getMostSignificantBits()!=0||u.getLeastSignificantBits()!=0);}
    private boolean own(){return Thread.currentThread()==worker&&!busy&&!stopped;}
    static int units(float hp){
        return Float.isFinite(hp)&&hp>=0&&hp<=2048?(int)Math.floor((double)hp*SCALE):-1;
    }
    private boolean agrees(Head head,Target t,int now){
        return head!=null&&now<head.expires&&head.remaining>0&&head.who.same(t)&&external.stillCurrent(t,head.source,now);
    }
    Head exact(Target t,int now){
        if(!own()||t==null||!t.valid()||now<0)return null;
        busy=true;
        try{
            var seat=states.get(t.account);if(seat==null||seat.fault||seat.pending!=null||now<seat.clock)return null;
            if(!agrees(seat.head,t,now)){
                if(seat.head!=null&&seat.head.who.same(t)){seat.clock=now;seat.head=null;}
                return null;
            }
            return stopped?null:seat.head;
        }catch(RuntimeException|LinkageError unavailable){return null;}
        finally{busy=false;}
    }
    /** CAS replacement only. A stronger remaining ward wins across independently verified donors. */
    boolean install(Target t,Donor d,Head expected,int amount,int maxHp,int now,int until){
        if(!own()||t==null||!t.valid()||d==null||!d.valid()||now<0||now>Integer.MAX_VALUE-RaltsEmpathicWard.WARD_LIFE
            ||until!=now+RaltsEmpathicWard.WARD_LIFE||amount<=0||maxHp<=0||amount>(long)maxHp*6/100
            ||t.account.equals(d.account)!=(t.actor==d.actor)||t.party==null&&t.actor!=d.actor)return false;
        busy=true;
        try{
            var seat=states.get(t.account);
            if(seat==null){
                if(expected!=null||states.size()>=MAX_SEATS||!external.stillCurrent(t,d,now))return false;
                seat=new Seat();states.put(t.account,seat);
            }
            if(seat.fault||seat.pending!=null||now<seat.clock)return false;
            var active=agrees(seat.head,t,now)?seat.head:null;
            if(active!=expected||active!=null&&active.remaining>=amount
               ||seat.head!=null&&seat.head.revision==Integer.MAX_VALUE||!external.stillCurrent(t,d,now)||stopped)return false;
            // UUID is one private ward-layer ID, never an authorization.
            seat.head=new Head(UUID.randomUUID(),t,d,amount,until,seat.head==null?1:seat.head.revision+1);
            seat.clock=now;
            return true;
        }catch(RuntimeException|LinkageError unavailable){return false;}
        finally{busy=false;}
    }
    /** Pre-absorption native float seam; immediately fences the same event. The caller must ordinarily settle this exact token. */
    Debit debit(Attack exact,float stock){
        if(!own()||exact==null||!real(exact.id)||exact.actualDamage==null||!exact.controlledHostile||exact.unavoidable
             ||exact.who==null||!exact.who.valid()||exact.tick<0||units(stock)<=0)return null;
        busy=true;
        try{
            var seat=states.get(exact.who.account);
            if(seat==null||seat.fault||seat.pending!=null||exact.tick<seat.clock||seat.debited.contains(exact.id)
               ||stopped)return null;
            if(!agrees(seat.head,exact.who,exact.tick)){
                if(seat.head!=null&&seat.head.who.same(exact.who)){seat.clock=exact.tick;seat.head=null;}
                return null;
            }
            // Bounded fail-closed for a deliberately narrow private session.
            if(seat.debited.size()>=65536){seat.fault=true;seat.head=null;return null;}
            int max=Math.min(seat.head.remaining,units(stock));
            float out=(float)((double)stock-(double)max/SCALE);
            if((double)stock-out>(double)max/SCALE)out=Math.nextUp(out);
            if(out<0||out>=stock)return null;
            int actual=(int)Math.ceil(((double)stock-out)*SCALE);
            if(actual<1||actual>max)return null;
            seat.debited.add(exact.id);
            seat.clock=exact.tick;
            seat.pending=new Debit(seat.head.ward,exact,actual,stock,out);
            return seat.pending;
        }catch(RuntimeException|LinkageError unavailable){return null;}
        finally{busy=false;}
    }
    /** Same exact normal native return. Unknown/mispaired outcomes retire this ward instead of refunding it. */
    boolean finish(Debit token,Attack observed){
        if(!own()||token==null||observed==null||token.hit.who==null)return false;
        busy=true;
        try{
            var s=states.get(token.hit.who.account);
            if(s==null||s.pending!=token)return false;
            s.pending=null;
            var h=token.hit;
            if(!h.id.equals(observed.id)||h.actualDamage!=observed.actualDamage||!h.who.same(observed.who)||h.tick!=observed.tick
                ||!observed.controlledHostile||observed.unavoidable||s.head==null||!s.head.ward.equals(token.ward)
                ||s.head.remaining<token.amount||s.head.revision==Integer.MAX_VALUE){
                s.head=null;s.fault=true;return false;
            }
            int rest=s.head.remaining-token.amount;
            s.head=new Head(s.head.ward,s.head.who,s.head.source,rest,s.head.expires,s.head.revision+1);
            return true;
        }finally{busy=false;}
    }
    void uncertain(Debit token){
        if(!own()||token==null)return;
        var s=states.get(token.hit.who.account);
        if(s==null||s.pending!=token)return;
        s.pending=null;s.head=null;s.fault=true;
    }
    void revoke(){if(Thread.currentThread()==worker){stopped=true;states.clear();}}
}
