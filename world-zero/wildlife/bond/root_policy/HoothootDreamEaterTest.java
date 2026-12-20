package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Affinity;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.HoothootDreamEater.*;

public final class HoothootDreamEaterTest {
    private static final Object SERVER=new Object(), WORLD=new Object(), ACTOR=new Object(), SESSION=new Object(),
        PARTY=new Object(), BIRD=new Object(), ROOM=new Object(), BOND=new Object(), FOE=new Object(), ALLY=new Object();
    private static final UUID ACCOUNT=new UUID(13,1), OWL=new UUID(13,2), FOE_ID=new UUID(13,3);
    private static final V EYE=new V(0,65.62,0), CONTACT=new V(0,65.62,5);
    private static final Body BOX=new Body(new V(-.3,64,4.7),new V(.3,66,5.3));
    private static final Rules RULES=new Rules(2500,20,10);

    private static Hit hit(int tick,int before,int after,int effective){
        return new Hit(new Object(),new Object(),ACTOR,FOE,FOE_ID,ROOM,tick,Source.DREAM_EATER,before,after,effective);
    }
    private static SleepAtImpact sleep(Hit h,boolean active,int sampled,int until){
        return new SleepAtImpact(new Object(),new Object(),h.action(),FOE,FOE_ID,ROOM,sampled,0,until,active);
    }
    private static Witness w(Hit h,SleepAtImpact s,int hp,int max){
        return state(h,s,hp,max,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,
            ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,true,EYE,CONTACT);
    }
    private static Witness state(Hit h,SleepAtImpact s,int hp,int max,PlayerClass role,Affinity affinity,Target target,
                                 UUID owner,String species,Object bond,Object session,boolean loaded,boolean visible,V eye,V at){
        var read=new Read(SERVER,WORLD,ACTOR,session,PARTY,BIRD,h.tick(),ACCOUNT,ACCOUNT,owner,OWL,species,true,true,true,true);
        return new Witness(read,role,affinity,bond,OWL,ROOM,FOE,FOE_ID,target,eye,at,BOX,loaded,visible,hp,max,h,s);
    }
    private static final class Receiver implements Host {
        Witness before,after;int reads,calls,total;boolean refuse,uncertain;
        Receiver(Witness w){this(w,w);}
        Receiver(Witness a,Witness b){this.before=a;this.after=b;}
        public Witness current(){return reads++==0?before:after;}
        public boolean healCaster(Witness exact,int amount){
            calls++;
            if(exact!=after||exact.root().player()!=ACTOR||amount>exact.maxHealth()-exact.health())
                throw new AssertionError("wrong recipient, witness or over-heal");
            if(refuse)return false;
            total+=amount;
            if(uncertain)throw new IllegalStateException("ambiguous sink");
            return true;
        }
    }
    private static void is(Outcome expected,Outcome got){if(expected!=got)throw new AssertionError(expected+" != "+got);}
    private static void need(boolean flag,String why){if(!flag)throw new AssertionError(why);}

    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var file=Path.of(args[1]);
        try{HoothootDreamEater.candidateOnly(true,roots,SERVER,ACCOUNT,RULES,Path.of(args[0]));
            throw new AssertionError("wrong design catalogue accepted");}catch(IOException expected){}
        var d=HoothootDreamEater.candidateOnly(true,roots,SERVER,ACCOUNT,RULES,file);
        is(Outcome.OFF,HoothootDreamEater.candidateOnly(false,null,null,null,null,null).settle(1,1,null));
        var h=hit(10,850,0,850);
        var s=sleep(h,true,10,11);
        var valid=w(h,s,19900,20000);
        var result=new AtomicReference<Outcome>();
        Thread.ofPlatform().start(()->result.set(d.settle(1,10,new Receiver(valid)))).join();
        is(Outcome.OFF,result.get());
        long id=1;
        var foreignAction=new Hit(h.action(),h.event(),ALLY,FOE,FOE_ID,ROOM,10,Source.DREAM_EATER,850,0,850);
        var dot=new Hit(h.action(),h.event(),ACTOR,FOE,FOE_ID,ROOM,10,Source.DOT,850,0,850);
        for(var bad:new Witness[]{
            w(foreignAction,s,10000,20000),w(dot,s,10000,20000),
            state(h,s,19900,20000,PlayerClass.MAGE,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.OTHER,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.PLAYER,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.UNCONTROLLED,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,FOE_ID,"cobblemon:hoothoot",BOND,SESSION,true,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:noctowl",BOND,SESSION,true,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,false,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,false,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,true,new V(0,65.62,-6),CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",BOND,SESSION,true,true,EYE,new V(0,65.62,7))
        }) {
            var no=new Receiver(bad);is(Outcome.INELIGIBLE,d.settle(id++,10,no));need(no.calls==0,"invalid hit reached sink");
        }
        for(var shifted:new Witness[]{
            w(h,s,19899,20000),w(h,sleep(h,true,10,11),19900,20000),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",new Object(),SESSION,true,true,EYE,CONTACT),
            state(h,s,19900,20000,PlayerClass.HUNTER,Affinity.NORMAL,Target.CONTROLLED_PVE,ACCOUNT,"cobblemon:hoothoot",BOND,new Object(),true,true,EYE,CONTACT)
        })is(Outcome.STALE,d.settle(id++,10,new Receiver(valid,shifted)));
        for(int k=0;k<6;k++) {
            var sleepHit=hit(10,1000,500,500);
            var wrong=switch(k){
                case 0->null;
                case 1->sleep(sleepHit,false,10,11);
                case 2->sleep(sleepHit,true,10,10);
                case 3->sleep(sleepHit,true,9,12);
                case 4->new SleepAtImpact(new Object(),sleepHit.event(),sleepHit.action(),FOE,FOE_ID,ROOM,10,0,11,true);
                default->sleep(h,true,10,11);
            };
            var empty=new Receiver(w(sleepHit,wrong,10000,20000));
            is(Outcome.NO_SLEEP,d.settle(id++,10,empty));need(empty.calls==0,"not sleeping at impact");
        }
        var absorb=hit(10,1000,1000,0);
        is(Outcome.NO_EFFECTIVE_DAMAGE,d.settle(id++,10,new Receiver(w(absorb,sleep(absorb,true,10,11),10000,20000))));
        var advertised=hit(10,850,0,10000);
        is(Outcome.NO_EFFECTIVE_DAMAGE,d.settle(id++,10,new Receiver(w(advertised,sleep(advertised,true,10,11),10000,20000))));
        var tiny=hit(10,4,1,3);
        is(Outcome.NO_CONVERSION,d.settle(id++,10,new Receiver(w(tiny,sleep(tiny,true,10,11),10000,20000))));
        var full=hit(10,1000,500,500);
        var been=sleep(full,true,10,11);
        is(Outcome.FULL_HEALTH,d.settle(id++,10,new Receiver(w(full,been,20000,20000))));
        is(Outcome.REPLAY,d.settle(id++,10,new Receiver(w(full,been,10000,20000))));
        var confirmed=new Receiver(valid);
        is(Outcome.HEALED,d.settle(id++,10,confirmed));need(confirmed.total==100&&confirmed.calls==1,"missing-health cap wrong");
        var next=new Hit(h.action(),new Object(),ACTOR,FOE,FOE_ID,ROOM,10,Source.DREAM_EATER,850,0,850);
        is(Outcome.REPLAY,d.settle(id++,10,new Receiver(w(next,s,10000,20000))));
        var early=hit(29,850,0,850);
        is(Outcome.COOLDOWN,d.settle(id++,29,new Receiver(w(early,sleep(early,true,29,30),10000,20000))));
        var due=hit(30,850,0,850);
        var useful=new Receiver(w(due,sleep(due,true,30,31),10000,20000));
        is(Outcome.HEALED,d.settle(id++,30,useful));need(useful.total==212,"actual overkill-limited floor wrong");
        var refusedHit=hit(50,1000,500,500);
        var refuses=new Receiver(w(refusedHit,sleep(refusedHit,true,50,51),10000,20000));refuses.refuse=true;
        is(Outcome.REFUSED,d.settle(id++,50,refuses));need(refuses.total==0,"refused sink mutated");
        var ambiguous=hit(50,1000,500,500);
        var unsafe=new Receiver(w(ambiguous,sleep(ambiguous,true,50,51),10000,20000));unsafe.uncertain=true;
        is(Outcome.OFF,d.settle(id++,50,unsafe));
        is(Outcome.OFF,d.settle(id,50,unsafe));need(unsafe.calls==1,"ambiguous sink replayed");
        System.out.println("F013 Dream Eater: exact sleep+damage, root/affinity/scope, caster-only capped heal and refusals PASS");
    }
}
