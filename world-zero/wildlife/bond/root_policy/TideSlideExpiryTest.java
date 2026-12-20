package origins.partybond.root;

import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.Read;
import static origins.partybond.root.TideSlidePolicy.*;

/** Runs without Minecraft libraries; isolates a lost exact-tick callback from terrain integration. */
public final class TideSlideExpiryTest {
    private static final Object SERVER=new Object(), WORLD=new Object(), ACTOR=new Object(), SESSION=new Object(),
        PARTY=new Object(), MON=new Object(), ROOM=new Object();
    private static final UUID OWNER=new UUID(1,1), SPECIMEN=new UUID(2,2);
    private static Frame frame(int tick) {
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,MON,tick,OWNER,OWNER,OWNER,SPECIMEN,
            "cobblemon:piplup",true,true,true,true);
        return new Frame(r,ROOM,new Box(-6,62,-6,6,68,6),new V(.5,64,.5),0,new Box(.2,64,.2,.8,65.8,.8));
    }
    private static final class DryAttempt implements Attempt, Ground {
        private final int tick;
        private int writes;
        DryAttempt(int tick){this.tick=tick;}
        public Frame current(){return frame(tick);}
        public Ground ground(){return this;}
        public boolean loaded(int x,int z){return true;}
        public boolean drySupport(int x,int y,int z){return true;}
        public boolean dryAir(int x,int y,int z){return true;}
        public boolean collisionFree(Box box){return true;}
        public boolean commit(Frame expected,Path path){writes++;return true;}
    }
    private static void expect(Result want,Result actual) {
        if(want!=actual)throw new AssertionError("wanted "+want+", saw "+actual);
    }
    public static void main(String[] args) {
        var s=new TideSlidePolicy(true);
        expect(Result.CASTING,s.begin(1,10,Input.LEFT,frame(10)));
        expect(Result.BUSY,s.begin(2,16,Input.RIGHT,frame(16)));
        expect(Result.BUSY,s.begin(2,17,Input.RIGHT,frame(17))); // still committable at its exact due tick
        expect(Result.REPLAY,s.begin(1,18,Input.LEFT,frame(18))); // expired sequence never reopens
        expect(Result.INVALID,s.begin(2,18,Input.SHORE_BRAKE,frame(18))); // retirement isn't a new cast
        expect(Result.CASTING,s.begin(2,18,Input.RIGHT,frame(18))); // missed callback cannot wedge the lease
        expect(Result.REPLAY,s.finish(1,19,null)); // late callback cannot consume or move the replacement
        expect(Result.WAIT,s.finish(2,24,null));
        expect(Result.INVALID,s.finish(2,25,null)); // exact due tick preserved, no terrain or commit
        expect(Result.CASTING,s.begin(3,25,Input.BACK,frame(25))); // no cooldown for abandoned casts
        expect(Result.EXPIRED,s.finish(3,33,null)); // late finish before replacement remains explicitly expired
        expect(Result.CASTING,s.begin(4,33,Input.BACK,frame(33)));
        var safe=new DryAttempt(40);
        expect(Result.MOVED,s.finish(4,40,safe));
        expect(Result.REPLAY,s.finish(4,40,safe));
        if(safe.writes!=1)throw new AssertionError("replacement commits exactly once");
        expect(Result.COOLDOWN_ACTIVE,s.begin(5,299,Input.LEFT,frame(299)));
        expect(Result.CASTING,s.begin(5,300,Input.LEFT,frame(300)));
        s.revoke();
        expect(Result.OFF,s.begin(6,309,Input.LEFT,frame(309)));
        System.out.println("Tide Slide exact-tick expiry, replay rejection and replacement PASS");
    }
}
