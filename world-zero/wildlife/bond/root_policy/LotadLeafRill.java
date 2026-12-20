package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F045: one virtual lily and one atomic, nonrecursive Leaf Rill allocation. */
final class LotadLeafRill {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { LILY,RILL }
    enum State { OFF,REFUSED,WINDUP,ARMED,HEAL }
    record Scope(Read root,PlayerClass role,boolean waterGrass,Object bond,Object life,Object room,V eye,int h) {}
    record Recipient(UUID id,Object body,Object room,V position,boolean loaded,boolean visible,boolean living,
                     boolean nativeAllyAndConsent,int missing) {}
    record Share(Recipient target,int effective) {}
    record Transfer(Scope caster,long sequence,int tick,List<Share> exactShares,boolean permitEcho) {}
    record Result(State state,int amount) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        boolean validPoint(Scope owner,V p,int tick);
        Recipient aimed(Scope owner,UUID requested,int tick);
        List<Recipient> lilyAllies(Scope owner,V p,int tick);
        boolean settleExactOnce(Transfer plan);
    }
    private record Pending(Skill skill,long seq,int due,V center,Recipient target,long lily) {}
    private record Lily(V center,int expires,long id) {}
    private record Piece(Recipient target,int quotient,long remainder) {}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private int last=-1,lilyReady,rillReady;
    private long serial=-1;
    private boolean busy;
    private Scope bound;
    private Pending pending;
    private Lily lily;
    private LotadLeafRill(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static LotadLeafRill candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new LotadLeafRill(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F045 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F045 catalog");
        return new LotadLeafRill(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-200;}
    private static Result r(State s){return new Result(s,0);}
    private Result refused(){return r(host==null?State.OFF:State.REFUSED);}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Recipient a,Recipient b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.PRIEST
            ||!s.waterGrass||s.h<=0||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()
            ||!"cobblemon:lotad".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F045".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;pending=null;lily=null;return null;}
        if(bound!=null&&!same(bound,s)){pending=null;lily=null;}
        bound=s;if(lily!=null&&t>=lily.expires)lily=null;
        return s;
    }
    private boolean point(Scope s,V p,int tick){return p!=null&&p.valid()&&s.eye.distance2(p)<=100&&host.validPoint(s,p,tick);}
    private boolean target(Scope s,Recipient e){
        if(e==null||!id(e.id)||e.body==null||e.room!=s.room||e.body==s.root.pokemon()||s.root.pokemonId().equals(e.id)
            ||e.position==null||!e.position.valid()||e.missing<0||!e.loaded||!e.visible||!e.living)return false;
        boolean self=owner.equals(e.id);
        return self?e.body==s.root.player():e.body!=s.root.player()&&e.nativeAllyAndConsent;
    }
    Result begin(int t,long seq,Skill kind,V p,UUID recipient){
        if(!open(t))return refused();
        busy=true;
        try{
            var s=read(t);
            if(pending!=null&&t>pending.due)pending=null;
            if(s==null||kind==null||seq<0||seq<=serial||pending!=null||t<(kind==Skill.LILY?lilyReady:rillReady))return r(State.REFUSED);
            Recipient e=null;
            if(kind==Skill.LILY){if(recipient!=null||!point(s,p,t))return r(State.REFUSED);}
            else{
                if(p!=null||!id(recipient))return r(State.REFUSED);
                e=host.aimed(s,recipient,t);
                if(!target(s,e)||!recipient.equals(e.id)||s.eye.distance2(e.position)>100)return r(State.REFUSED);
            }
            serial=seq;pending=new Pending(kind,seq,t+(kind==Skill.LILY?7:6),p,e,lily==null?-1:lily.id);
            return new Result(State.WINDUP,pending.due);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refused();
        busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||p.seq!=seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due)return r(State.REFUSED);
            if(p.skill==Skill.LILY){
                if(!point(s,p.center,t))return r(State.REFUSED);
                lily=new Lily(p.center,t+200,seq);lilyReady=t+180;
                return new Result(State.ARMED,lily.expires);
            }
            var primary=host.aimed(s,p.target.id,t);
            if(!target(s,primary)||!same(primary,p.target)||s.eye.distance2(primary.position)>100)return r(State.REFUSED);
            var eligible=new ArrayList<Recipient>();
            if(lily!=null&&lily.id==p.lily&&lily.center.distance2(primary.position)<=9){
                var raw=host.lilyAllies(s,lily.center,t);
                if(raw==null||raw.size()>256)return r(State.REFUSED);
                var exact=new HashSet<UUID>();
                for(var e:raw){
                    if(!target(s,e)||lily.center.distance2(e.position)>9||e.missing==0)continue;
                    if(e.id.equals(primary.id)){if(!same(e,primary))return r(State.REFUSED);continue;}
                    if(!exact.add(e.id))return r(State.REFUSED);eligible.add(e);
                }
            }
            var shares=allocate(s.h,primary,eligible);
            if(!host.settleExactOnce(new Transfer(s,seq,t,shares,false)))return r(State.REFUSED);
            rillReady=t+120;
            return new Result(State.HEAL,shares.stream().mapToInt(Share::effective).sum());
        }finally{busy=false;}
    }
    private static int pct(int h,int p){return (int)((long)h*p/100);}
    private static List<Share> allocate(int h,Recipient primary,List<Recipient> participants){
        var out=new ArrayList<Share>();
        int direct=Math.min(primary.missing,pct(h,participants.isEmpty()?85:65));
        if(direct>0)out.add(new Share(primary,direct));
        if(participants.isEmpty())return List.copyOf(out);
        long missing=participants.stream().mapToLong(Recipient::missing).sum();
        int pool=(int)Math.min(pct(h,20),missing);
        var pieces=new ArrayList<Piece>();int remaining=pool;
        for(var e:participants){
            long numerator=(long)pool*e.missing;int whole=(int)(numerator/missing);remaining-=whole;
            pieces.add(new Piece(e,whole,numerator%missing));
        }
        pieces.sort(java.util.Comparator.comparingLong(Piece::remainder).reversed().thenComparing(p->p.target.id));
        for(var p:pieces){
            int heal=p.quotient+(remaining>0?1:0);if(remaining>0)remaining--;
            if(heal>0)out.add(new Share(p.target,heal));
        }
        return List.copyOf(out);
    }
}
