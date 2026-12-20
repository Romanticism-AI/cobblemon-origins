package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.MareepGroundedRelay.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class MareepGroundedRelayTest {
    static final UUID OWNER=new UUID(48,1),SECOND=new UUID(48,2),PET_ID=new UUID(48,3),FOREIGN=new UUID(48,4);
    static final Object SERVER=new Object(),WORLD=new Object(),SESSION=new Object(),PARTY=new Object(),PET=new Object(),ROOM=new Object(),
        LIFE=new Object(),REV=new Object(),BOND=new Object(),GROUP=new Object(),HEALTH=new Object();
    static final V FEET=new V(0,65,0);
    static Ally a(int n,double x,double z,int hp,boolean willing,boolean land){
        return new Ally(new UUID(480,n),new Object(),new Object(),new Object(),GROUP,ROOM,new Object(),
            new V(x,65,z),true,true,willing,true,true,land,hp,100);
    }
    static class Global {
        HashMap<UUID,Integer> icd=new HashMap<>();
        int payments;
    }
    static class Fixture implements Host {
        final UUID owner;
        final Object actor=new Object();
        final Global global;
        Frame a,b;int reads;boolean uncertain,malformed;
        Plan last;
        Fixture(UUID id,Global f){owner=id;global=f;}
        Priest p(int tick,PlayerClass role){
            var read=new Read(SERVER,WORLD,actor,SESSION,PARTY,PET,tick,owner,owner,owner,PET_ID,
                "cobblemon:mareep",true,true,true,true);
            return new Priest(read,role,true,PET_ID,BOND,REV,LIFE,GROUP,ROOM,FEET,0,1,true,true);
        }
        void set(int tick,List<Ally> first,List<Ally> second){
            var p=p(tick,PlayerClass.PRIEST);var hp=new Power(HEALTH,actor,LIFE,tick,100);reads=0;
            a=new Frame(p,hp,true,first);b=new Frame(p,hp,true,second);
        }
        public Frame current(UUID account,int tick,Step s){eq(owner,account);return reads++==0?a:b;}
        public Settlement settleGlobalRecipientBatch(Plan p){
            if(p.exact()!=b||!owner.equals(p.caster()))throw new AssertionError();
            last=p;
            if(uncertain)throw new IllegalStateException("ambiguous");
            if(malformed)return new Settlement(true,java.util.Set.of(FOREIGN));
            var accepted=new HashSet<UUID>();int tick=p.exact().healing().tick();
            for(var r:p.recipients()){
                if(r.only()!=Slow.ORDINARY_TERRAIN||r.effectUntil()!=tick+40||r.globalReady()!=tick+240
                    ||r.heal()>r.exact().max()-r.exact().hp())throw new AssertionError();
                var who=r.exact().account();
                if(tick>=global.icd.getOrDefault(who,0)){
                    accepted.add(who);global.icd.put(who,r.globalReady());global.payments++;
                }
            }
            return new Settlement(true,accepted);
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var store=new Global();
        var a=new Fixture(OWNER,store);var b=new Fixture(SECOND,store);
        state(State.OFF,MareepGroundedRelay.candidateOnly(false,null,null,null,null,null).cast(0,0,Step.AIM));
        try{MareepGroundedRelay.candidateOnly(true,roots,SERVER,OWNER,a,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=MareepGroundedRelay.candidateOnly(true,roots,SERVER,OWNER,a,cat);
        var y=MareepGroundedRelay.candidateOnly(true,roots,SERVER,SECOND,b,cat);
        var group=new ArrayList<Ally>();for(int i=1;i<=32;i++)group.add(a(i,0,5,10,true,true));
        var near=a(33,1,8,99,true,true);var full=a(34,-1,8,100,true,true);
        var longOutside=a(35,0,8.001,10,true,true);var widthOutside=a(36,1.001,8,10,true,true);
        var behind=a(37,0,-.001,10,true,true);var refusal=a(38,0,5,10,false,true);var air=a(39,0,5,10,true,false);
        group.addAll(List.of(near,full,longOutside,widthOutside,behind,refusal,air,near));
        var reverse=new ArrayList<>(group);Collections.reverse(reverse);
        a.set(0,group,reverse);a.a=new Frame(a.p(0,PlayerClass.MAGE),a.a.healing(),true,group);
        state(State.STALE,x.cast(0,0,Step.AIM));
        a.set(1,group,reverse);state(State.WINDUP,x.cast(1,1,Step.AIM));
        a.set(7,group,reverse);state(State.NOT_READY,x.cast(2,7,Step.PULSE));
        a.set(8,group,reverse);eq(new Result(State.RELAYED,34,34),x.cast(3,8,Step.PULSE));eq(34,store.payments);
        eq(1,a.last.recipients().stream().filter(p->p.exact()==near).findFirst().orElseThrow().heal());
        eq(0,a.last.recipients().stream().filter(p->p.exact()==full).findFirst().orElseThrow().heal());
        state(State.REPLAY,x.cast(3,8,Step.PULSE));
        b.set(9,group,reverse);state(State.WINDUP,y.cast(0,9,Step.AIM));
        b.set(16,group,reverse);eq(new Result(State.RELAYED,34,0),y.cast(1,16,Step.PULSE));eq(34,store.payments);
        a.set(327,group,reverse);state(State.NOT_READY,x.cast(4,327,Step.AIM));
        a.set(328,group,reverse);state(State.WINDUP,x.cast(5,328,Step.AIM));
        a.set(335,group,reverse);a.b=new Frame(a.p(335,PlayerClass.PRIEST),a.b.healing(),false,reverse);
        state(State.STALE,x.cast(6,335,Step.PULSE));eq(34,store.payments);
        a.set(336,group,reverse);state(State.WINDUP,x.cast(7,336,Step.AIM));
        a.set(343,group,reverse);eq(new Result(State.RELAYED,34,34),x.cast(8,343,Step.PULSE));eq(68,store.payments);
        b.set(344,group,reverse);state(State.WINDUP,y.cast(2,344,Step.AIM));
        b.set(351,group,reverse);b.malformed=true;state(State.UNKNOWN,y.cast(3,351,Step.PULSE));
        state(State.OFF,y.cast(4,352,Step.PULSE));eq(68,store.payments);
        System.out.println("PASS Zapdos F048 shared recipient cooldown, authentic strip and terrain-only fence");
    }
}
