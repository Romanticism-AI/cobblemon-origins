package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

public final class PidgeyKeenEyeTest {
    private static final Object SERVER=new Object(), WORLD=new Object(), ACTOR=new Object(), SESSION=new Object(),
        PARTY=new Object(), BIRD=new Object(), ROOM=new Object(), BOND=new Object(), FOE=new Object(), OTHER=new Object();
    private static final UUID ACCOUNT=new UUID(4,1), PIDGEY=new UUID(4,2), FOE_ID=new UUID(4,3), OTHER_ID=new UUID(4,4);
    private static final V EYE=new V(0,65.62,0);
    private static final Body BOX=new Body(new V(-.35,64,3),new V(.35,66,4));
    private static final Rules RULES=new Rules(20,40,16,4);
    private static Witness frame(int tick,Source source,Object target,UUID id,Object session,Object room,Object bond,
            PlayerClass role,Affinity aff,boolean validNpc,boolean load,boolean ray,boolean hit,V at,UUID owner,String species){
        var r=new Read(SERVER,WORLD,ACTOR,session,PARTY,BIRD,tick,ACCOUNT,ACCOUNT,owner,PIDGEY,species,true,true,true,true);
        return new Witness(r,role,aff,PIDGEY,bond,room,target,id,BOX,EYE,at,source,validNpc,load,ray,hit);
    }
    private static Witness normal(int tick,Source source){
        return frame(tick,source,FOE,FOE_ID,SESSION,ROOM,BOND,PlayerClass.HUNTER,Affinity.FLYING,
            true,true,true,true,new V(0,65.62,4),ACCOUNT,"cobblemon:pidgey");
    }
    private static Witness change(Witness w,Body box,V eye,V at,boolean npc,boolean load,boolean ray,boolean hit){
        return new Witness(w.read(),w.role(),w.affinity(),w.bondedPokemon(),w.activeBond(),w.encounter(),w.target(),
            w.targetId(),box,eye,at,w.source(),npc,load,ray,hit);
    }
    private static void is(Outcome expected,Outcome got){if(expected!=got)throw new AssertionError(expected+" != "+got);}

    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));
        var design=Path.of(args[1]);
        var off=PidgeyKeenEye.candidateOnly(false,null,null,null,null,null);
        is(Outcome.OFF,off.observeConfirmedHit(1,10,null,null));
        try{
            PidgeyKeenEye.candidateOnly(true,roots,SERVER,ACCOUNT,RULES,Path.of(args[0]));
            throw new AssertionError("unreviewed catalog accepted");
        }catch(IOException expected){}
        var k=PidgeyKeenEye.candidateOnly(true,roots,SERVER,ACCOUNT,RULES,design);
        var hit=normal(10,Source.HUNTER_DIRECT);
        var otherThread=new AtomicReference<Outcome>();
        Thread.ofPlatform().start(()->otherThread.set(k.observeConfirmedHit(1,10,hit,hit))).join();
        is(Outcome.OFF,otherThread.get());
        long id=1;
        for(var bad:new Witness[]{
          normal(10,Source.DAMAGE_OVER_TIME),normal(10,Source.OTHER),
          change(hit,BOX,EYE,hit.impact(),false,true,true,true),
          change(hit,BOX,EYE,hit.impact(),true,false,true,true),
          change(hit,BOX,EYE,hit.impact(),true,true,false,true),
          change(hit,BOX,EYE,hit.impact(),true,true,true,false),
          change(hit,BOX,new V(0,65.62,-13),hit.impact(),true,true,true,true),
          change(hit,BOX,EYE,new V(2,65.62,4),true,true,true,true),
          change(hit,BOX,EYE,new V(Double.NaN,65.62,4),true,true,true,true),
          frame(10,Source.HUNTER_DIRECT,ACTOR,FOE_ID,SESSION,ROOM,BOND,PlayerClass.HUNTER,Affinity.FLYING,
            true,true,true,true,hit.impact(),ACCOUNT,"cobblemon:pidgey"),
          frame(10,Source.HUNTER_DIRECT,FOE,FOE_ID,SESSION,ROOM,BOND,PlayerClass.MAGE,Affinity.FLYING,
            true,true,true,true,hit.impact(),ACCOUNT,"cobblemon:pidgey"),
          frame(10,Source.HUNTER_DIRECT,FOE,FOE_ID,SESSION,ROOM,BOND,PlayerClass.HUNTER,Affinity.OTHER,
            true,true,true,true,hit.impact(),ACCOUNT,"cobblemon:pidgey"),
          frame(10,Source.HUNTER_DIRECT,FOE,FOE_ID,SESSION,ROOM,BOND,PlayerClass.HUNTER,Affinity.FLYING,
            true,true,true,true,hit.impact(),OTHER_ID,"cobblemon:pidgey"),
          frame(10,Source.HUNTER_DIRECT,FOE,FOE_ID,SESSION,ROOM,BOND,PlayerClass.HUNTER,Affinity.FLYING,
            true,true,true,true,hit.impact(),ACCOUNT,"cobblemon:pidgeotto")
        })is(Outcome.INELIGIBLE,k.observeConfirmedHit(id++,10,bad,bad));
        is(Outcome.STALE,k.observeConfirmedHit(id++,10,hit,change(hit,BOX,EYE,new V(0,65.62,3.8),true,true,true,true)));
        is(Outcome.MARKED,k.observeConfirmedHit(id++,10,hit,hit));
        is(Outcome.REPLAY,k.observeConfirmedHit(id-1,10,hit,hit));
        var q=normal(12,Source.QUICK_ATTACK);
        var qfar=change(q,BOX,new V(0,65.62,-.01),q.impact(),true,true,true,true);
        is(Outcome.INELIGIBLE,k.observeConfirmedHit(id++,12,qfar,qfar));
        var other=frame(12,Source.QUICK_ATTACK,OTHER,FOE_ID,SESSION,ROOM,BOND,PlayerClass.HUNTER,Affinity.FLYING,
            true,true,true,true,q.impact(),ACCOUNT,"cobblemon:pidgey");
        is(Outcome.NO_MATCH,k.observeConfirmedHit(id++,12,other,other)); // same UUID, different object
        is(Outcome.CONSUMED,k.observeConfirmedHit(id++,12,q,q)); // exact current native target
        is(Outcome.NO_MATCH,k.observeConfirmedHit(id++,12,q,q)); // no second proc
        var early=normal(49,Source.HUNTER_DIRECT);
        is(Outcome.COOLDOWN,k.observeConfirmedHit(id++,49,early,early));
        var ready=normal(50,Source.HUNTER_DIRECT);
        is(Outcome.MARKED,k.observeConfirmedHit(id++,50,ready,ready));
        var expired=normal(70,Source.QUICK_ATTACK);
        is(Outcome.NO_MATCH,k.observeConfirmedHit(id++,70,expired,expired)); // exact expiry boundary
        var mark=normal(90,Source.HUNTER_DIRECT);
        is(Outcome.MARKED,k.observeConfirmedHit(id++,90,mark,mark));
        var switched=frame(91,Source.QUICK_ATTACK,FOE,FOE_ID,new Object(),ROOM,BOND,
            PlayerClass.HUNTER,Affinity.FLYING,true,true,true,true,q.impact(),ACCOUNT,"cobblemon:pidgey");
        is(Outcome.NO_MATCH,k.observeConfirmedHit(id++,91,switched,switched));
        var stale=normal(92,Source.QUICK_ATTACK);
        is(Outcome.NO_MATCH,k.observeConfirmedHit(id++,92,stale,stale));
        var late=normal(130,Source.HUNTER_DIRECT);
        is(Outcome.MARKED,k.observeConfirmedHit(id++,130,late,late));
        k.clearMark();
        is(Outcome.NO_MATCH,k.observeConfirmedHit(id++,131,normal(131,Source.QUICK_ATTACK),normal(131,Source.QUICK_ATTACK)));
        is(Outcome.COOLDOWN,k.observeConfirmedHit(id++,132,normal(132,Source.HUNTER_DIRECT),normal(132,Source.HUNTER_DIRECT)));
        k.revoke();
        is(Outcome.OFF,k.observeConfirmedHit(id,133,null,null));
        System.out.println("F004 Keen Eye: exact rooted Hunter mark, private geometry/ownership scope, one use and cooldown PASS");
    }
}
