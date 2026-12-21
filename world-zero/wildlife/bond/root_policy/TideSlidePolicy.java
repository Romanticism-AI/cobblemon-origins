package origins.partybond.root;

import java.util.Objects;
import static origins.partybond.root.RootBondPolicy.*;

/** One private account lease, no registration, scoreboard, damage or reward authority. */
final class TideSlidePolicy {
    static final int CAST=7, COOLDOWN=260, RECOVERY=9;
    static final double DISTANCE=4, EPS=1e-6;
    enum Input { LEFT, RIGHT, BACK, SHORE_BRAKE }
    enum Result { OFF, INVALID, WAIT, EXPIRED, BUSY, REPLAY, COOLDOWN_ACTIVE, UNSAFE, CASTING, MOVED }
    record V(double x,double y,double z) {
        boolean valid(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)
            && Math.abs(x)<=30_000_000 && Math.abs(z)<=30_000_000 && y>=-64 && y<319;}
    }
    record Box(double x0,double y0,double z0,double x1,double y1,double z1) {
        boolean valid(){return new V(x0,y0,z0).valid()&&new V(x1,y1,z1).valid()&&x1>x0&&y1>y0&&z1>z0;}
        boolean inside(Box b){return b!=null&&b.valid()&&x0>=b.x0&&y0>=b.y0&&z0>=b.z0&&x1<=b.x1&&y1<=b.y1&&z1<=b.z1;}
        Box offset(double x,double z){return new Box(x0+x,y0,z0+z,x1+x,y1,z1+z);}
        Box union(Box b){return new Box(Math.min(x0,b.x0),y0,Math.min(z0,b.z0),Math.max(x1,b.x1),y1,Math.max(z1,b.z1));}
    }
    record Frame(Read read,Object room,Box leash,V position,float yaw,Box body) {
        boolean valid(int tick){return read!=null&&read.tick()==tick&&room!=null&&position!=null&&position.valid()
            && Float.isFinite(yaw)&&body!=null&&body.valid()&&body.inside(leash)
            && body.x1-body.x0<=.75&&body.z1-body.z0<=.75&&body.y1-body.y0>=1.7&&body.y1-body.y0<=2.1
            && Math.abs(position.x-(body.x0+body.x1)/2)<EPS && Math.abs(position.z-(body.z0+body.z1)/2)<EPS
            && Math.abs(position.y-body.y0)<EPS && Math.abs(body.y0-Math.rint(body.y0))<EPS;
        }
        boolean sameCast(Frame b){return b!=null&&read.server()==b.read.server()&&read.world()==b.read.world()
            &&read.player()==b.read.player()&&read.session()==b.read.session()&&read.party()==b.read.party()
            &&read.pokemon()==b.read.pokemon()&&Objects.equals(read.account(),b.read.account())
            &&Objects.equals(read.pokemonId(),b.read.pokemonId())&&room==b.room&&leash.equals(b.leash)
            &&position.equals(b.position)&&yaw==b.yaw&&body.equals(b.body);}
    }
    record Path(V arrival,Box sweep) {}
    interface Ground {
        boolean loaded(int x,int z);
        boolean drySupport(int x,int y,int z);
        boolean dryAir(int x,int y,int z);
        boolean collisionFree(Box sweep);
    }
    static Path sweep(Frame f,Input input,Ground ground){return sweepDistance(f,input,ground,DISTANCE);}
    /** Only the exact reviewed F017/F022 base distances. Equipment variants cannot be caller-selected. */
    static Path sweepDistance(Frame f,Input input,Ground ground,double distance){
        if(distance!=4&&distance!=3.5)return null;
        if(f==null||ground==null||input==null||input==Input.SHORE_BRAKE||f.read()==null||!f.valid(f.read().tick()))return null;
        double radians=Math.toRadians(f.yaw());
        double dx=switch(input){case LEFT->Math.cos(radians);case RIGHT->-Math.cos(radians);case BACK->Math.sin(radians);default->0;};
        double dz=switch(input){case LEFT->Math.sin(radians);case RIGHT->-Math.sin(radians);case BACK->-Math.cos(radians);default->0;};
        dx*=distance;dz*=distance;
        var box=f.body().union(f.body().offset(dx,dz));
        var end=new V(f.position().x+dx,f.position().y,f.position().z+dz);
        if(!end.valid()||!box.inside(f.leash()))return null;
        int minX=(int)Math.floor(box.x0),maxX=(int)Math.floor(Math.nextDown(box.x1));
        int minZ=(int)Math.floor(box.z0),maxZ=(int)Math.floor(Math.nextDown(box.z1));
        int floor=(int)Math.rint(box.y0);
        int maxY=(int)Math.floor(Math.nextDown(box.y1));
        if(maxX-minX>5||maxZ-minZ>5||maxY-floor>2||floor<=-64)return null;
        for(int x=minX-1;x<=maxX+1;x++)for(int z=minZ-1;z<=maxZ+1;z++)
            if(!ground.loaded(x,z))return null; // check footprint + collision-neighbor margin before any block read
        for(int x=minX;x<=maxX;x++)for(int z=minZ;z<=maxZ;z++){
            if(!ground.drySupport(x,floor-1,z))return null;
            for(int y=floor;y<=maxY;y++)if(!ground.dryAir(x,y,z))return null;
        }
        return ground.collisionFree(box)?new Path(end,box):null;
    }
    interface Attempt {
        Frame current();
        Ground ground();
        /** Either commit exactly this vector from this frame on the server thread or do not write. */
        boolean commit(Frame expected,Path path);
    }
    private record Pending(long sequence,int due,Frame origin,Input direction) {}
    private final Thread thread=Thread.currentThread();
    private boolean enabled, committing;
    private long sequence=-1;
    private int lastTick=-1, nextTick=0;
    private Pending pending;
    TideSlidePolicy(boolean enabled){this.enabled=enabled;}
    Result begin(long id,int tick,Input direction,Frame origin){
        if(!enabled||Thread.currentThread()!=thread)return Result.OFF;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN-CAST)return Result.INVALID;
        lastTick=tick;
        if(id<=sequence||id<0)return Result.REPLAY;
        if(committing)return Result.BUSY;
        // A lost host callback must not wedge the lease. At the exact due tick
        // the old attempt still owns the slot; never land it on a later tick.
        if(pending!=null&&tick>pending.due)pending=null;
        if(pending!=null)return Result.BUSY;
        if(tick<nextTick)return Result.COOLDOWN_ACTIVE;
        if(direction==null||direction==Input.SHORE_BRAKE||origin==null||!origin.valid(tick))return Result.INVALID;
        pending=new Pending(id,tick+CAST,origin,direction);
        sequence=id;
        return Result.CASTING;
    }
    Result finish(long id,int tick,Attempt attempt){
        if(!enabled||Thread.currentThread()!=thread)return Result.OFF;
        if(pending==null||pending.sequence!=id)return Result.REPLAY;
        if(tick<lastTick)return Result.INVALID;
        lastTick=tick;
        if(tick<pending.due)return Result.WAIT;
        var p=pending;
        pending=null; // consumed before any external read or sink; no replay or second landing.
        if(tick!=p.due)return Result.EXPIRED;
        if(attempt==null)return Result.INVALID;
        committing=true;
        try {
            var a=attempt.current();
            if(a==null||!a.valid(tick)||!p.origin.sameCast(a))return Result.INVALID;
            var path=sweep(a,p.direction,attempt.ground());
            var b=attempt.current();
            if(b==null||!b.valid(tick)||!a.sameCast(b))return Result.INVALID;
            if(path==null||!path.equals(sweep(b,p.direction,attempt.ground())))return Result.UNSAFE;
            var c=attempt.current();
            if(c==null||!c.valid(tick)||!b.sameCast(c))return Result.INVALID;
            if(!enabled||!attempt.commit(c,path))return Result.UNSAFE;
            nextTick=tick+COOLDOWN;
            return Result.MOVED;
        } catch(RuntimeException | LinkageError unavailable) {
            enabled=false; // ambiguous sink state; never retry it in this lease
            return Result.OFF;
        } finally {committing=false;}
    }
    boolean recovering(int tick){return enabled&&Thread.currentThread()==thread&&nextTick>0
        && tick>=nextTick-COOLDOWN && tick<nextTick-COOLDOWN+RECOVERY;}
    void revoke(){if(Thread.currentThread()==thread){enabled=false;pending=null;}}
}
