package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F037: owner-scoped String Shot and Thread Reel; no collision, boss control, or native damage writer. */
final class CaterpieThreadLine {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String SPOOL="origins_signature:f037/spoolgrip_bracer";
    enum Skill { STRING(5,120), REEL(8,300);
        final int cast,cd;Skill(int c,int d){cast=c;cd=d;} }
    enum MarkKind { THREADED, BRACED }
    enum Kind { NORMAL, ELIGIBLE_ELITE, IMMUNE, BOSS, PLAYER, ALLY, OTHER }
    enum Step { AIM, FINISH }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, WINDUP, HIT, MISS, UNKNOWN }
    enum Commit { HIT, MISS, REFUSED }
    record Spool(String key,UUID instance,UUID generation,UUID owner,Object handle,boolean verified) {}
    record Hunter(Read root,PlayerClass role,boolean bug,UUID caterpie,Object bond,Object profile,Object life,Object room,
                  V eye,boolean slotKnown,Spool relic) {}
    record Target(UUID id,Object actor,Object room,V impact,Kind kind,boolean alive,boolean admittedPve) {}
    record Frame(Hunter hunter,Target target) {}
    record Ray(Object arbiter,Object actor,Object target,Object room,int tick,V start,V end,boolean loaded,boolean clear,boolean first) {}
    record Plan(UUID owner,long cast,Skill skill,Frame exact,MarkKind mark,int duration,int slowPercent,int slowTicks) {}
    record Result(State status,MarkKind mark,int expires,int slowPercent) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step,Skill skill);
        Ray firstNativeContact(Frame exact,int tick);
        /** One exact hit and mark-compatible planned control, no scripts or target displacement. */
        Commit settleOnce(Plan exact);
    }
    private record Pending(Frame aim,Skill skill,long id,int due) {}
    private record Mark(Target target,MarkKind kind,int expires) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashMap<UUID,Mark> marks=new HashMap<>();
    private Hunter current;
    private Pending pending;
    private int lastTick=-1,shootReady,reelReady;
    private long serial=-1;
    private boolean stopped,busy;
    private CaterpieThreadLine(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static CaterpieThreadLine candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path source)throws IOException{
        if(!on)return new CaterpieThreadLine(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||source==null)throw new IllegalArgumentException("missing F037 scope");
        if(!PIN.equals(RootBondPolicy.digest(source)))throw new IOException("unreviewed F037");
        return new CaterpieThreadLine(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static boolean spool(Spool s){return s!=null&&SPOOL.equals(s.key);}
    private boolean valid(Frame f,int tick,Skill skill){
        if(f==null||f.hunter==null||f.hunter.root==null||f.hunter.root.server()!=server||!owner.equals(f.hunter.root.account()))
            return false;
        var h=f.hunter;var t=f.target;var s=h.relic;
        if(h.role!=PlayerClass.HUNTER||!h.bug||!id(h.caterpie)||h.bond==null||h.profile==null||h.life==null||h.room==null
            ||h.eye==null||!h.eye.valid()||!h.slotKnown||!"cobblemon:caterpie".equals(h.root.species())
            ||t==null||!id(t.id)||t.actor==null||t.actor==h.root.player()||t.actor==h.root.pokemon()||owner.equals(t.id)
            ||h.caterpie.equals(t.id)||t.room!=h.room||t.impact==null||!t.impact.valid()||!t.alive||!t.admittedPve
            ||(t.kind!=Kind.NORMAL&&t.kind!=Kind.ELIGIBLE_ELITE&&t.kind!=Kind.IMMUNE&&t.kind!=Kind.BOSS))return false;
        if(skill==Skill.STRING&&spool(s)&&(!id(s.instance)||!id(s.generation)||!owner.equals(s.owner)||!s.verified||s.handle==null))
            return false;
        double range=skill==Skill.REEL?10:spool(s)?11:12;
        if(h.eye.distance2(t.impact)>range*range)return false;
        var d=roots.assess(h.role,tick,h.caterpie,h.root,h.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F037".equals(d.family());
    }
    private static boolean scope(Hunter a,Hunter b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.caterpie.equals(b.caterpie)&&a.bond==b.bond
            &&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean sameSpool(Spool a,Spool b){return a==null||b==null?a==b:a.equals(b)&&a.handle==b.handle;}
    private static boolean sameTarget(Target a,Target b){return a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean exact(Frame a,Frame b){
        return a.hunter.root.same(b.hunter.root)&&scope(a.hunter,b.hunter)&&a.hunter.eye.equals(b.hunter.eye)
            &&sameSpool(a.hunter.relic,b.hunter.relic)&&sameTarget(a.target,b.target)&&a.target.equals(b.target);
    }
    private static boolean ray(Ray r,Frame f,int tick){
        return r!=null&&r.arbiter!=null&&r.actor==f.hunter.root.player()&&r.target==f.target.actor&&r.room==f.hunter.room
            &&r.tick==tick&&f.hunter.eye.equals(r.start)&&f.target.impact.equals(r.end)&&r.loaded&&r.clear&&r.first;
    }
    private static boolean sameRay(Ray a,Ray b){
        return a.equals(b)&&a.arbiter==b.arbiter&&a.actor==b.actor&&a.target==b.target&&a.room==b.room;
    }
    private void clear(){marks.clear();pending=null;current=null;}
    private static Result no(State s){return new Result(s,null,-1,0);}
    Result shoot(long id,int tick,Step step,Skill skill){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-300||step==null||skill==null)return no(State.INVALID);
        if(id<0||id<=serial)return no(State.REPLAY);
        serial=id;lastTick=tick;marks.values().removeIf(m->tick>=m.expires);
        if(pending!=null&&tick>pending.due)pending=null;
        var start=pending;
        if(step==Step.AIM&&(pending!=null||tick<(skill==Skill.STRING?shootReady:reelReady)))return no(State.NOT_READY);
        if(step==Step.FINISH&&(start==null||start.skill!=skill||start.due!=tick))return no(State.NOT_READY);
        if(step==Step.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step,skill);
            if(!valid(a,tick,skill))return no(State.STALE);
            if(current!=null&&!scope(current,a.hunter))clear();
            current=a.hunter;
            if(start!=null&&(!scope(start.aim.hunter,a.hunter)||!sameTarget(start.aim.target,a.target)
                ||(skill==Skill.STRING&&!sameSpool(start.aim.hunter.relic,a.hunter.relic))))return no(State.STALE);
            var ra=host.firstNativeContact(a,tick);
            var b=host.current(owner,tick,step,skill);
            if(!valid(b,tick,skill)||!exact(a,b)){clear();return no(State.STALE);}
            var rb=host.firstNativeContact(b,tick);
            if(stopped)return no(State.OFF);
            if(!ray(ra,a,tick)||!ray(rb,b,tick)||!sameRay(ra,rb))return no(State.STALE);
            if(step==Step.AIM){pending=new Pending(b,skill,id,tick+skill.cast);return no(State.WINDUP);}
            var old=marks.get(b.target.id);
            if(old!=null&&!sameTarget(old.target,b.target)){marks.remove(b.target.id);old=null;}
            Kind kind=b.target.kind;
            MarkKind type=skill==Skill.STRING?(kind==Kind.BOSS||kind==Kind.IMMUNE?MarkKind.BRACED:MarkKind.THREADED):
                old==null?null:old.kind;
            boolean slow=type==MarkKind.THREADED&&(kind==Kind.NORMAL||skill==Skill.STRING&&kind==Kind.ELIGIBLE_ELITE);
            int percent=!slow?0:skill==Skill.REEL?35:kind==Kind.NORMAL?22:10;
            int duration=!slow?0:skill==Skill.REEL?30:kind==Kind.NORMAL?40:20;
            int ttl=skill==Skill.REEL?0:spool(b.hunter.relic)?120:100;
            try{
                var status=host.settleOnce(new Plan(owner,start.id,skill,b,type,ttl,percent,duration));
                if(status==Commit.REFUSED)return no(State.STALE);
                if(status==Commit.HIT||status==Commit.MISS){
                    if(skill==Skill.STRING)shootReady=tick+skill.cd;
                    else reelReady=tick+skill.cd;
                    if(status==Commit.MISS)return no(State.MISS);
                    if(skill==Skill.STRING)marks.put(b.target.id,new Mark(b.target,type,tick+ttl));
                    else if(old!=null)marks.remove(b.target.id);
                    return new Result(State.HIT,type,ttl==0?-1:tick+ttl,percent);
                }
            }catch(RuntimeException ambiguous){/* not a second attack on an uncertain mutation */}
            clear();stopped=true;return no(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return no(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
