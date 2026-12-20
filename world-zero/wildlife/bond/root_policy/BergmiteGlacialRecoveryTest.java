package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.BergmiteGlacialRecovery.*;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class BergmiteGlacialRecoveryTest {
    static final UUID OWNER=new UUID(8,1),PET_ID=new UUID(8,2),OTHER=new UUID(8,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),
        ROLE=new Object(),THERMO=new Object(),MEDICAL=new Object();
    static final V FEET=new V(0,65,0);
    static Hit hit(int id,int tick,float loss,boolean controlled){
        return new Hit(new UUID(80,id),new Object(),FOE,ACTOR,ROOM,LIFE,tick,loss,true,controlled);
    }
    static Climate cc(int tick,Weather w,boolean allowed,boolean safe){
        return new Climate(THERMO,WORLD,ROOM,FEET,tick,w,true,allowed,!safe);
    }
    static Frame frame(int tick,Hit h,UUID owner,Object profile){
        var root=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,"cobblemon:bergmite",
            true,true,true,true);
        return new Frame(root,new Guardian(OWNER,SESSION,profile,ROLE),true,PET_ID,BOND,LIFE,ROOM,FEET,h);
    }
    static class Fixture implements Host {
        Frame a,b;Climate c,d;Health h,j;boolean scope=true,uncertain;int reads,hReads,cReads,writes;Pulse last;
        void set(int tick,Hit strike,float hp){
            a=frame(tick,strike,OWNER,REV);b=a;c=cc(tick,Weather.SNOW,true,true);d=c;
            h=new Health(MEDICAL,ACTOR,LIFE,strike.id(),tick,hp,20f,hp>0);j=h;reads=0;hReads=0;cReads=0;
        }
        public Frame current(UUID id,int tick){eq(OWNER,id);return reads++==0?a:b;}
        public boolean provisionalGuardian(Guardian g){return scope&&g.provisionalRole()==ROLE;}
        public Health readNativeHealth(Frame f,int tick){return hReads++==0?h:j;}
        public Climate readNativeClimate(Frame f,int tick){return cReads++==0?c:d;}
        public Commit healOnce(Pulse p){
            if(p.frame()!=b||p.health()!=j||p.climate()!=d||p.owner()!=OWNER||p.exactHeal()<=0||p.health().hp()+p.exactHeal()>p.health().max())
                throw new AssertionError();
            writes++;last=p;
            if(uncertain)throw new IllegalStateException("ambiguous heal");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);var f=new Fixture();
        var rules=new Rules(4f,5,12);
        eq(State.OFF,BergmiteGlacialRecovery.candidateOnly(false,null,null,null,null,null,null).pulse(0,1));
        try{BergmiteGlacialRecovery.candidateOnly(true,roots,SERVER,OWNER,rules,f,Path.of(args[0]));throw new AssertionError("wrong catalog");}
        catch(java.io.IOException expected){}
        var m=BergmiteGlacialRecovery.candidateOnly(true,roots,SERVER,OWNER,rules,f,catalog);
        f.set(1,hit(1,0,3,true),11);f.scope=false;eq(State.INVALID,m.pulse(0,1));f.scope=true;
        f.set(2,hit(2,1,3,false),11);eq(State.INVALID,m.pulse(1,2));
        f.set(3,hit(3,3,3,true),11);eq(State.INVALID,m.pulse(2,3));
        f.set(6,hit(4,0,3,true),11);eq(State.INVALID,m.pulse(3,6));
        f.set(7,hit(5,6,0,true),11);eq(State.INVALID,m.pulse(4,7));
        f.set(8,hit(6,7,2,true),0);eq(State.STALE,m.pulse(5,8));
        f.set(9,hit(7,8,3,true),11);f.c=cc(9,Weather.SNOW,false,true);f.d=f.c;
        eq(State.NO_EFFECT,m.pulse(6,9));
        f.set(10,hit(8,9,3,true),11);f.c=cc(10,Weather.SNOW,true,false);f.d=f.c;
        eq(State.NO_EFFECT,m.pulse(7,10));
        f.set(11,hit(9,10,3,true),11);f.d=cc(11,Weather.THUNDER,true,true);
        eq(State.STALE,m.pulse(8,11));
        f.set(12,hit(10,11,3,true),11);
        f.j=new Health(MEDICAL,ACTOR,LIFE,new UUID(800,99),12,9f,20f,true);
        eq(State.STALE,m.pulse(9,12));
        var strike=hit(11,12,3,true);f.set(13,strike,11);f.b=frame(13,strike,OTHER,REV);
        eq(State.STALE,m.pulse(10,13));
        f.set(14,hit(12,13,3,true),20);eq(State.NO_EFFECT,m.pulse(11,14));eq(0,f.writes);
        strike=hit(13,14,8,true);f.set(15,strike,19.5f);eq(State.HEALED,m.pulse(12,15));eq(.5f,f.last.exactHeal());
        f.set(16,strike,19.5f);eq(State.REPLAY,m.pulse(13,16));
        f.set(17,hit(14,16,8,true),10);eq(State.COOLDOWN,m.pulse(14,17));eq(1,f.writes);
        f.set(27,hit(15,26,2,true),10);eq(State.HEALED,m.pulse(15,27));eq(2f,f.last.exactHeal());
        f.set(39,hit(16,38,9,true),11);f.uncertain=true;eq(State.UNKNOWN,m.pulse(16,39));eq(4f,f.last.exactHeal());
        eq(State.OFF,m.pulse(17,39));eq(3,f.writes);
        System.out.println("PASS F008 capped glacial recovery, native hit/weather and life/replay fence");
    }
}
