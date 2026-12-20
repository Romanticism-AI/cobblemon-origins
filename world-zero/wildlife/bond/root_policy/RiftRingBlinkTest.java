package origins.partybond.root;

import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;
import static origins.partybond.root.RiftRingBlink.*;

public final class RiftRingBlinkTest {
    private static final Object SERVER=new Object(), WORLD=new Object(), ACTOR=new Object(), SESSION=new Object(),
        PARTY=new Object(), ABRA=new Object(), ROOM=new Object(), RING=new Object(), BOND=new Object();
    private static final UUID ACCOUNT=new UUID(4,4), MON=new UUID(7,7), WRONG=new UUID(8,8);
    private static final Box LEASH=new Box(-6,62,-6,6,68,6);
    private static final Equipment RIFT=new Equipment(RING,BOND,MON,true,true);

    private static Witness state(int tick,Object session,Equipment gear,PlayerClass role,boolean realm,boolean free,
                                 String species,boolean rooted,UUID owner,float yaw,Box leash) {
        var r=new Read(SERVER,WORLD,ACTOR,session,PARTY,ABRA,tick,ACCOUNT,ACCOUNT,owner,MON,species,true,true,rooted,true);
        return new Witness(new Frame(r,ROOM,leash,new V(.5,64,.5),yaw,new Box(.2,64,.2,.8,65.8,.8)),
            role,gear,realm,free,3);
    }
    private static Witness frame(int tick) {
        return state(tick,SESSION,RIFT,PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,0,LEASH);
    }
    private static final class Host implements RiftRingBlink.Attempt,Ground {
        Witness first,replacement;
        int reads, writes, solidZ=999, wetZ=999, unloadedZ=999, groundReads;
        boolean collision=true, refuse, crash;
        V destination;
        Host(Witness first){this.first=first;}
        public Witness current(){return ++reads>1&&replacement!=null?replacement:first;}
        public Ground ground(){return this;}
        public boolean loaded(int x,int z){return z!=unloadedZ;}
        public boolean drySupport(int x,int y,int z){groundReads++;return z!=wetZ;}
        public boolean dryAir(int x,int y,int z){groundReads++;return z!=solidZ;}
        public boolean collisionFree(Box sweep){return collision;}
        public boolean move(Witness expected, Path path){
            if(crash)throw new IllegalStateException("unknown sink state");
            if(refuse)return false;
            writes++;destination=path.arrival();return true;
        }
    }
    private static void want(Outcome expected,Outcome got){if(expected!=got)throw new AssertionError("wanted "+expected+", got "+got);}
    private static void check(boolean valid,String what){if(!valid)throw new AssertionError(what);}
    static void verify(RootBondPolicy roots) throws Exception {
        var policy=RiftRingBlink.candidateOnly(true,roots,SERVER,ACCOUNT);
        var start=new Host(frame(10));
        want(Outcome.OFF,RiftRingBlink.candidateOnly(false,null,null,null).cast(1,10,MON,start));
        check(start.reads==0,"OFF queried host");
        var wrongThread=new java.util.concurrent.atomic.AtomicReference<Outcome>();
        var thread=Thread.ofPlatform().start(()->wrongThread.set(policy.cast(1,10,MON,start)));
        thread.join();
        want(Outcome.OFF,wrongThread.get());
        want(Outcome.DENIED,policy.cast(1,10,WRONG,start));
        long id=2;
        for(var bad:new Witness[]{
            state(10,SESSION,new Equipment(RING,BOND,MON,false,true),PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,0,LEASH),
            state(10,SESSION,new Equipment(RING,BOND,MON,true,false),PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,0,LEASH),
            state(10,SESSION,RIFT,PlayerClass.HUNTER,true,true,"cobblemon:abra",true,ACCOUNT,0,LEASH),
            state(10,SESSION,RIFT,PlayerClass.MAGE,false,true,"cobblemon:abra",true,ACCOUNT,0,LEASH),
            state(10,SESSION,RIFT,PlayerClass.MAGE,true,false,"cobblemon:abra",true,ACCOUNT,0,LEASH),
            state(10,SESSION,RIFT,PlayerClass.MAGE,true,true,"cobblemon:kadabra",false,ACCOUNT,0,LEASH),
            state(10,SESSION,RIFT,PlayerClass.MAGE,true,true,"cobblemon:abra",true,WRONG,0,LEASH)
        }) {
            var host=new Host(bad);
            want(Outcome.DENIED,policy.cast(id++,10,MON,host));
            check(host.writes==0&&host.groundReads==0,"denied state touched terrain or moved");
        }
        var baseline=frame(10);
        for(int level:new int[]{1,11}) {
            var badLevel=new Host(new Witness(baseline.frame(),baseline.role(),baseline.equipment(),true,true,level));
            want(Outcome.DENIED,policy.cast(id++,10,MON,badLevel));
            check(badLevel.groundReads==0&&badLevel.writes==0,"bad level touched world");
        }
        var swappedRing=new Host(frame(10));
        swappedRing.replacement=state(10,SESSION,new Equipment(new Object(),BOND,MON,true,true),
            PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,0,LEASH);
        want(Outcome.DENIED,policy.cast(id++,10,MON,swappedRing));
        var reconnect=new Host(frame(10));
        reconnect.replacement=state(10,new Object(),RIFT,PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,0,LEASH);
        want(Outcome.DENIED,policy.cast(id++,10,MON,reconnect));
        check(swappedRing.writes==0&&reconnect.writes==0,"swapped live witness moved");
        var wall=new Host(frame(10));wall.solidZ=2;
        want(Outcome.BLOCKED,policy.cast(id++,10,MON,wall));
        var wet=new Host(frame(10));wet.wetZ=3;
        want(Outcome.BLOCKED,policy.cast(id++,10,MON,wet));
        var unloaded=new Host(frame(10));unloaded.unloadedZ=5;
        want(Outcome.BLOCKED,policy.cast(id++,10,MON,unloaded));
        check(unloaded.groundReads==0,"read outside loaded margin");
        var clipped=new Host(state(10,SESSION,RIFT,PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,0,
            new Box(-2,62,-2,2,68,3)));
        want(Outcome.BLOCKED,policy.cast(id++,10,MON,clipped));
        var occupied=new Host(frame(10));occupied.collision=false;
        want(Outcome.BLOCKED,policy.cast(id++,10,MON,occupied));
        var refused=new Host(frame(10));refused.refuse=true;
        want(Outcome.BLOCKED,policy.cast(id++,10,MON,refused));

        want(Outcome.MOVED,policy.cast(id++,10,MON,start));
        check(start.writes==1&&Math.abs(start.destination.x()-.5)<1e-12&&start.destination.y()==64
            &&Math.abs(start.destination.z()-4.5)<1e-12,"not one exact 4-block forward move");
        want(Outcome.REPLAY,policy.cast(id-1,10,MON,start));
        var changedRingAfter=new Host(state(509,new Object(),new Equipment(new Object(),BOND,MON,true,true),
            PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,90,LEASH));
        want(Outcome.NOT_READY,policy.cast(id++,509,MON,changedRingAfter));
        check(changedRingAfter.reads==0,"re-equip or reconnect bypassed cooldown");
        var east=new Host(state(510,SESSION,RIFT,PlayerClass.MAGE,true,true,"cobblemon:abra",true,ACCOUNT,90,LEASH));
        want(Outcome.MOVED,policy.cast(id++,510,MON,east));
        check(Math.abs(east.destination.x()+3.5)<1e-12&&Math.abs(east.destination.z()-.5)<1e-12,"wrong yaw");
        var uncertain=new Host(frame(1010));uncertain.crash=true;
        want(Outcome.OFF,policy.cast(id++,1010,MON,uncertain));
        want(Outcome.OFF,policy.cast(id,1011,MON,new Host(frame(1011))));
        var revoked=RiftRingBlink.candidateOnly(true,roots,SERVER,ACCOUNT);
        revoked.revoke();
        want(Outcome.OFF,revoked.cast(1,10,MON,start));
    }
    public static void main(String[] args) throws Exception {
        verify(RootBondPolicy.readExact(java.nio.file.Path.of(args[0])));
        System.out.println("F007 Rift Ring Blink: exact ownership, equipment/affinity, dry 4-block move, 500-tick cooldown and refusal PASS");
    }
}
