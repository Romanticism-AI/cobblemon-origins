package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.MagikarpDesperateFighter.*;

public final class MagikarpDesperateFighterTest {
    static final UUID OWNER=new UUID(3,1),PET_ID=new UUID(3,2),FOE_ID=new UUID(3,3),FOREIGN=new UUID(3,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),LIFE=new Object(),BOND=new Object(),PROFILE=new Object(),FOE=new Object(),ROOM=new Object(),OBSERVER=new Object();
    static Strike hit(int n,int tick,Source source,boolean hostile){
        return new Strike(new UUID(33,n),new Object(),ACTOR,FOE,FOE_ID,ROOM,tick,source,true,hostile);
    }
    static Frame frame(Strike h,UUID owner,PlayerClass role,boolean affinity,Object life,String species){
        var root=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,h.tick(),OWNER,OWNER,owner,PET_ID,species,true,true,true,true);
        return new Frame(root,role,affinity,PET_ID,BOND,PROFILE,life,ROOM,h);
    }
    static Health hp(Strike h,float hp,float max,Object observer,Object life,boolean alive){
        return new Health(observer,h.nativeAction(),ACTOR,life,h.tick(),hp,max,alive);
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static final class Reader implements Host {
        Frame a,b;Health before,after;int r,h,calls;boolean unknown;
        void set(Strike s,float hp,float max){
            a=frame(s,OWNER,PlayerClass.WARRIOR,true,LIFE,"cobblemon:magikarp");b=a;
            before=hp(s,hp,max,OBSERVER,LIFE,true);after=before;r=0;h=0;
        }
        public Frame current(UUID own,int tick){eq(OWNER,own);eq(a.strike().tick(),tick);return r++==0?a:b;}
        public Health nativeHealthAtAction(Strike exact){eq(a.strike(),exact);return h++==0?before:after;}
        public Commit claimLowLifeAttackOnce(Frame f,Risk p){
            if(f!=b||p.strike()!=b.strike()||p.health()!=after||!p.warrior().equals(OWNER))throw new AssertionError("wrong effect");
            calls++;
            if(unknown)throw new IllegalStateException("indeterminate");
            return Commit.APPLIED;
        }
    }
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);var h=new Reader();
        var knobs=new Rules(300,20);
        eq(State.OFF,MagikarpDesperateFighter.candidateOnly(false,null,null,null,null,null,null).evaluate(0,0));
        try{MagikarpDesperateFighter.candidateOnly(true,roots,SERVER,OWNER,knobs,h,Path.of(args[0]));throw new AssertionError("bad pin");}
        catch(java.io.IOException expected){}
        var p=MagikarpDesperateFighter.candidateOnly(true,roots,SERVER,OWNER,knobs,h,catalog);
        var s=hit(1,1,Source.WARRIOR_DIRECT,true);h.set(s,6.01f,20f);
        eq(State.NORMAL,p.evaluate(0,1));eq(0,h.calls);
        h.set(s,5f,20f);eq(State.REPLAY,p.evaluate(1,1));
        s=hit(2,2,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);
        h.b=frame(s,OWNER,PlayerClass.HUNTER,true,LIFE,"cobblemon:magikarp");
        eq(State.STALE,p.evaluate(2,2));
        s=hit(3,3,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);
        h.a=frame(s,FOREIGN,PlayerClass.WARRIOR,true,LIFE,"cobblemon:magikarp");
        eq(State.INVALID,p.evaluate(3,3));
        s=hit(4,4,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);
        h.a=frame(s,OWNER,PlayerClass.WARRIOR,false,LIFE,"cobblemon:magikarp");
        eq(State.INVALID,p.evaluate(4,4));
        s=hit(5,5,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);
        h.a=frame(s,OWNER,PlayerClass.WARRIOR,true,LIFE,"cobblemon:gyarados");
        eq(State.INVALID,p.evaluate(5,5));
        s=hit(6,6,Source.INDIRECT,true);h.set(s,2f,20f);eq(State.INVALID,p.evaluate(6,6));
        s=hit(7,7,Source.WARRIOR_DIRECT,false);h.set(s,2f,20f);eq(State.INVALID,p.evaluate(7,7));
        s=hit(8,8,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);
        h.after=hp(s,8f,20f,OBSERVER,LIFE,true);eq(State.STALE,p.evaluate(8,8));
        s=hit(9,9,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);
        h.after=hp(s,2f,20f,OBSERVER,new Object(),true);eq(State.STALE,p.evaluate(9,9));
        s=hit(10,10,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);
        h.before=hp(s,2f,20f,s.nativeAction(),LIFE,true);h.after=h.before;eq(State.STALE,p.evaluate(10,10));
        s=hit(11,11,Source.WARRIOR_DIRECT,true);h.set(s,0f,20f);eq(State.STALE,p.evaluate(11,11));eq(0,h.calls);
        s=hit(12,12,Source.WARRIOR_DIRECT,true);h.set(s,12f,40f);eq(State.QUALIFIED,p.evaluate(12,12));eq(1,h.calls);
        s=hit(13,31,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);eq(State.COOLDOWN,p.evaluate(13,31));
        s=hit(14,32,Source.WARRIOR_DIRECT,true);h.set(s,2f,20f);h.unknown=true;
        eq(State.UNKNOWN,p.evaluate(14,32));eq(State.OFF,p.evaluate(15,33));eq(2,h.calls);
        System.out.println("PASS F003 low native HP Warrior qualification, no coined move or stat increase");
    }
}
