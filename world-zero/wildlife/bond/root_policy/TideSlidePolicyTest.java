package origins.partybond.root;

import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;

public final class TideSlidePolicyTest {
    private static final Object SERVER=new Object(), WORLD=new Object(), ACTOR=new Object(), SESSION=new Object(),
        PARTY=new Object(), MON=new Object(), ROOM=new Object();
    private static final UUID ACCOUNT=new UUID(1,1), PIPLUP=new UUID(2,2);
    private static final Box LEASH=new Box(-6,62,-6,6,68,6);
    private static Frame frame(int tick,Object session,Box leash,float yaw) {
        var r=new Read(SERVER,WORLD,ACTOR,session,PARTY,MON,tick,ACCOUNT,ACCOUNT,ACCOUNT,PIPLUP,
            "cobblemon:piplup",true,true,true,true);
        return new Frame(r,ROOM,leash,new V(.5,64,.5),yaw,new Box(.2,64,.2,.8,65.8,.8));
    }
    private static Frame f(int tick) {return frame(tick,SESSION,LEASH,0);}
    private static class Probe implements Ground {
        int badFloor=999,badHead=999,badLoaded=999,reads;
        boolean blocked;
        public boolean loaded(int x,int z){return x!=badLoaded;}
        public boolean drySupport(int x,int y,int z){reads++;return x!=badFloor;}
        public boolean dryAir(int x,int y,int z){reads++;return x!=badHead||y!=65;}
        public boolean collisionFree(Box box){return !blocked;}
    }
    private static class Cast implements Attempt{
        final Frame frame; final Probe probe=new Probe();
        int reads,commits; boolean stale,terrainChanged,accepted=true;
        Cast(Frame frame){this.frame=frame;}
        public Frame current(){
            return ++reads>1&&stale?frame(frame.read().tick(),new Object(),LEASH,0):frame;
        }
        public Ground ground(){
            if(terrainChanged&&reads>1)probe.badFloor=0;
            return probe;
        }
        public boolean commit(Frame expected,Path path){commits++;return accepted;}
    }
    public static void main(String[] args)throws Exception{
        var eligible=new Decision(Reason.BASE_ELIGIBLE,"F017",SkillDecision.NO_VERIFIED_ACTIVE_MAPPING);
        check(NativePiplupTideSlide.f017(eligible,PlayerClass.HUNTER,f(1).read()),"exact F017 Hunter");
        check(!NativePiplupTideSlide.f017(eligible,PlayerClass.ROGUE,f(1).read()),"no wrong class");
        check(!NativePiplupTideSlide.f017(new Decision(Reason.BASE_ELIGIBLE,"F005",SkillDecision.NO_VERIFIED_ACTIVE_MAPPING),
            PlayerClass.HUNTER,f(1).read()),"wrong root");
        check(!NativePiplupTideSlide.f017(denied(Reason.NONSTANDARD_OR_EVOLVED),PlayerClass.HUNTER,f(1).read()),
            "root denial must survive use");
        var off=NativePiplupTideSlide.candidateOnly(false,null,null,null,null,null,null);
        check(off.begin(1,null,null,1,null,Input.LEFT)==Result.OFF && off.finish(1,null,null,8,null)==Result.OFF,
            "unregistered nonoperation");
        var nativeDry=new Probe();
        var test=sweep(f(1),Input.LEFT,nativeDry);
        check(test!=null&&test.arrival().equals(new V(4.5,64,.5)),"lateral preserves horizontal Y");
        check(sweep(f(1),Input.RIGHT,nativeDry).arrival().equals(new V(-3.5,64,.5)),"right");
        check(sweep(f(1),Input.BACK,nativeDry).arrival().equals(new V(.5,64,-3.5)),"back");
        check(sweep(f(1),Input.SHORE_BRAKE,nativeDry)==null,"no unauthorised Shore Brake");
        check(sweep(frame(1,SESSION,new Box(-1,62,-1,3,68,2),0),Input.LEFT,nativeDry)==null,"leash denies");
        nativeDry.badFloor=2;
        check(sweep(f(1),Input.LEFT,nativeDry)==null,"middle support hole");
        nativeDry.badFloor=999;nativeDry.badHead=3;
        check(sweep(f(1),Input.LEFT,nativeDry)==null,"intermediate headspace");
        nativeDry.badHead=999;nativeDry.badLoaded=5;nativeDry.reads=0;
        check(sweep(f(1),Input.LEFT,nativeDry)==null&&nativeDry.reads==0,"collision margin not loaded; never read blocks");
        nativeDry.badLoaded=999;nativeDry.blocked=true;
        check(sweep(f(1),Input.LEFT,nativeDry)==null,"native collision denies");
        var s=new TideSlidePolicy(true);
        check(s.begin(9,100,Input.LEFT,f(100))==Result.CASTING,"actual pending");
        var run=new Cast(f(107));
        check(s.finish(9,106,run)==Result.WAIT&&run.commits==0,"never before cast");
        check(s.finish(9,107,run)==Result.MOVED&&run.commits==1,"only stable one commit");
        check(s.finish(9,107,run)==Result.REPLAY&&run.commits==1,"replay no write");
        check(s.recovering(115)&&!s.recovering(116),"exact post-landing recovery interval");
        check(s.begin(10,366,Input.RIGHT,f(366))==Result.COOLDOWN_ACTIVE,"cooldown denies");
        check(s.begin(10,367,Input.RIGHT,f(367))==Result.CASTING,"exact cooldown expires");
        var stale=new Cast(f(374));stale.stale=true;
        check(s.finish(10,374,stale)==Result.INVALID&&stale.commits==0,"changed session same tick");
        check(s.begin(11,375,Input.BACK,f(375))==Result.CASTING,"new sequence after clean refusal");
        var shift=new Cast(f(382));shift.terrainChanged=true;
        check(s.finish(11,382,shift)==Result.UNSAFE&&shift.commits==0,"same-frame terrain changed");
        check(s.begin(12,383,Input.BACK,f(383))==Result.CASTING,"new cast before revoke");
        s.revoke();
        check(s.finish(12,390,shift)==Result.OFF&&shift.commits==0,"revocation cannot commit");
        var declined=new TideSlidePolicy(true);
        check(declined.begin(1,200,Input.BACK,f(200))==Result.CASTING,"sink refusal preparation");
        var rejects=new Cast(f(207));rejects.accepted=false;
        check(declined.finish(1,207,rejects)==Result.UNSAFE
            &&declined.begin(2,208,Input.BACK,f(208))==Result.CASTING,"sink refusal costs no cooldown");
        var ended=new TideSlidePolicy(true);
        check(ended.begin(1,5,Input.RIGHT,f(5))==Result.CASTING
            &&ended.finish(1,13,new Cast(f(13)))==Result.EXPIRED,"missed exact tick canceled");
        System.out.println("F017 Tide Slide dry cast, native eligibility bridge and swept bounds PASS (no registered ability)");
    }
    private static void check(boolean pass,String what){if(!pass)throw new AssertionError(what);}
}
