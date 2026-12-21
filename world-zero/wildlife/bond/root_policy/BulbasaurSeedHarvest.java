package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F036 exact private Seed and Harvest consumption; no displacement, persistent area or damage writer. */
final class BulbasaurSeedHarvest {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int MARK_LIFE=160,OVERGROW_CD=300;
    enum Affinity { GRASS, POISON, OTHER }
    enum Skill { SEED_SHOT(5,100), HARVEST(11,300);
        final int cast,cd;Skill(int cast,int cd){this.cast=cast;this.cd=cd;}
    }
    enum Step { AIM, FINISH }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, EMPTY, SETTLED, BLOCKED_OVERGROW, UNKNOWN }
    record Mage(Read root,PlayerClass role,Affinity affinity,UUID bulbasaur,Object bond,Object life,Object profile,Object room,V eye) {}
    record Rival(UUID id,Object actor,Object room,V contact,boolean alive,boolean eligibleControlledPve,boolean visible,boolean loaded) {}
    record Wave(Mage mage,V point,Rival first,Object rayAuthority,boolean pointClear,boolean complete,List<Rival> area) {}
    record Choice(Rival rival,boolean ownSeed) {}
    record Plan(UUID owner,long cast,Skill skill,V center,List<Choice> eligible,boolean overgrowAvailable) {}
    record Result(State state,int marks,int targets,int depleted,boolean overgrow) {}
    /** On rejection, commit=false and no mutation. On commit, exact subset of valid effective native hits. */
    record Settlement(boolean committed,Set<UUID> actualHits,boolean appliedOvergrow) {}
    interface Host {
        Wave current(UUID owner,int tick,Step step,Skill skill);
        /** Determine the actual hit subset and apply Overgrow only when at least two own Seeds
         * actually land and are consumed in this same atomic settlement; never per attempted area target. */
        Settlement settleOnce(Wave exact,Plan options);
    }

    private record Mark(Rival who,int expires) {}
    private record Pending(Wave start,Skill skill,long cast,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final Map<UUID,Mark> marks=new HashMap<>();
    private final int[] ready=new int[Skill.values().length];
    private Pending pending;
    private Mage live;
    private int lastTick=-1,overgrowReady;
    private long serial=-1;
    private boolean stopped,busy;
    private BulbasaurSeedHarvest(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static BulbasaurSeedHarvest candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new BulbasaurSeedHarvest(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F036 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F036");
        return new BulbasaurSeedHarvest(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Mage m,int tick){
        if(m==null||m.root==null||m.root.server()!=server||!owner.equals(m.root.account())||m.role!=PlayerClass.MAGE
            ||(m.affinity!=Affinity.GRASS&&m.affinity!=Affinity.POISON)||!id(m.bulbasaur)||m.bond==null
            ||m.life==null||m.profile==null||m.room==null||m.eye==null||!m.eye.valid()
            ||!"cobblemon:bulbasaur".equals(m.root.species()))return false;
        var d=roots.assess(m.role,tick,m.bulbasaur,m.root,m.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F036".equals(d.family());
    }
    private static boolean scope(Mage a,Mage b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bulbasaur.equals(b.bulbasaur)
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean same(Mage a,Mage b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye);}
    private boolean rival(Rival r,Mage m,V center,double range2){
        return r!=null&&id(r.id)&&r.actor!=null&&r.actor!=m.root.player()&&r.actor!=m.root.pokemon()
            &&!owner.equals(r.id)&&!m.bulbasaur.equals(r.id)&&r.room==m.room&&r.contact!=null&&r.contact.valid()
            &&center.distance2(r.contact)<=range2&&r.alive&&r.eligibleControlledPve&&r.visible&&r.loaded;
    }
    private static boolean sameTarget(Rival a,Rival b){return a!=null&&b!=null&&a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean exactTarget(Rival a,Rival b){return sameTarget(a,b)&&a.equals(b);}
    private boolean geometry(Wave w,Skill s){
        if(w.rayAuthority==null||!w.pointClear)return false;
        if(s!=Skill.HARVEST)return rival(w.first,w.mage,w.mage.eye,144);
        return w.point!=null&&w.point.valid()&&w.mage.eye.distance2(w.point)<=100;
    }
    private Map<UUID,Rival> survey(Wave w){
        if(!w.complete||w.area==null)return null;
        var picked=new TreeMap<UUID,Rival>();var objects=new IdentityHashMap<Object,UUID>();
        for(var r:new ArrayList<>(w.area)){
            if(!rival(r,w.mage,w.point,12.25))continue;
            var earlier=picked.putIfAbsent(r.id,r);var object=objects.putIfAbsent(r.actor,r.id);
            if((earlier!=null&&!exactTarget(earlier,r))||(object!=null&&!r.id.equals(object)))return null;
        }
        return picked;
    }
    private static boolean sameSurvey(Map<UUID,Rival> a,Map<UUID,Rival> b){
        if(a==null||b==null||!a.keySet().equals(b.keySet()))return false;
        for(var entry:a.entrySet())if(!exactTarget(entry.getValue(),b.get(entry.getKey())))return false;
        return true;
    }
    private boolean mark(Rival r){
        var m=marks.get(r.id);
        if(m==null)return false;
        if(!sameTarget(m.who,r)){marks.remove(r.id);return false;}
        return true;
    }
    private void clear(){marks.clear();pending=null;live=null;}
    private Result out(State s){return new Result(s,marks.size(),0,0,false);}
    Result action(long id,int tick,Step step,Skill skill){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,0,0,0,false);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-300||step==null||skill==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;
        marks.values().removeIf(m->tick>=m.expires);
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<ready[skill.ordinal()]))return out(State.NOT_READY);
        var start=pending;
        if(step==Step.FINISH&&(start==null||start.due!=tick||start.skill!=skill))return out(State.NOT_READY);
        if(step==Step.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step,skill);
            if(a==null||!valid(a.mage,tick)){clear();return out(State.STALE);}
            if(live!=null&&!scope(live,a.mage))clear();
            live=a.mage;
            if(!geometry(a,skill))return out(State.STALE);
            boolean area=skill==Skill.HARVEST;
            if(start!=null&&(!scope(start.start.mage,a.mage)||(area?!a.point.equals(start.start.point):!sameTarget(start.start.first,a.first))))
                return out(State.STALE);
            var r=step==Step.FINISH&&area?survey(a):null;
            var b=host.current(owner,tick,step,skill);
            if(b==null||!valid(b.mage,tick)||!same(a.mage,b.mage)){clear();return out(State.STALE);}
            if(!geometry(b,skill)||a.rayAuthority!=b.rayAuthority||(area?!a.point.equals(b.point):!exactTarget(a.first,b.first)))
                return out(State.STALE);
            if(stopped)return out(State.OFF);
            if(step==Step.AIM){pending=new Pending(b,skill,id,tick+skill.cast);return out(State.WINDUP);}
            final List<Choice> options;
            if(area){
                var s=survey(b);
                if(!sameSurvey(r,s))return out(State.STALE);
                if(s.isEmpty())return out(State.EMPTY);
                var list=new ArrayList<Choice>();
                for(var rival:s.values())list.add(new Choice(rival,mark(rival)));
                options=List.copyOf(list);
            }else options=List.of(new Choice(b.first,false));
            boolean available=area&&tick>=overgrowReady;
            try{
                var result=host.settleOnce(b,new Plan(owner,start.cast,skill,area?b.point:null,options,available));
                if(result!=null&&result.actualHits!=null){
                    var hitIds=Set.copyOf(result.actualHits);
                    if(!result.committed&&hitIds.isEmpty()&&!result.appliedOvergrow)return out(State.STALE);
                    var expected=options.stream().map(o->o.rival.id).collect(java.util.stream.Collectors.toSet());
                    long markedHits=options.stream().filter(o->o.ownSeed&&hitIds.contains(o.rival.id)).count();
                    if(result.committed&&expected.containsAll(hitIds)&&result.appliedOvergrow==(available&&markedHits>=2)){
                        int consumed=0;
                        for(var x:options){
                            var t=x.rival;
                            if(!hitIds.contains(t.id))continue;
                            if(area){if(x.ownSeed&&marks.remove(t.id)!=null)consumed++;}
                            else marks.put(t.id,new Mark(t,tick+MARK_LIFE));
                        }
                        ready[skill.ordinal()]=tick+skill.cd;
                        if(result.appliedOvergrow)overgrowReady=tick+OVERGROW_CD;
                        return new Result(State.SETTLED,marks.size(),hitIds.size(),consumed,result.appliedOvergrow);
                    }
                }
            }catch(RuntimeException ambiguous){/* quarantine a possibly modified set of damage outcomes */}
            stopped=true;clear();return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
