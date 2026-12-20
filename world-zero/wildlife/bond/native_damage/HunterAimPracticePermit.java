package origins.partybond.root;

/** Pure reviewed private Hunter ray and one-cast result fence. */
final class HunterAimPracticePermit{
    enum Variant {
        PIERCING_AIM(1,5,180),MEASURED_RECOVERY(2,4,150);
        final int branch,nominal,afterHit;
        Variant(int branch,int nominal,int afterHit){this.branch=branch;this.nominal=nominal;this.afterHit=afterHit;}
        static Variant current(int branch){return branch==1?PIERCING_AIM:branch==2?MEASURED_RECOVERY:null;}
    }
    static final int COOLDOWN=180, MAX_SAMPLES=24, MIN_SAMPLES=14;
    record V(double x,double y,double z){
        boolean valid(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&Math.abs(x)<=30_000_000
            &&Math.abs(z)<=30_000_000&&y>=-64&&y<=320;}
        V add(V d,double n){return new V(x+d.x*n,y+d.y*n,z+d.z*n);}
        double norm(){return Math.hypot(Math.hypot(x,y),z);}
        double dist2(V p){double a=x-p.x,b=y-p.y,c=z-p.z;return a*a+b*b+c*c;}
    }
    enum Read { OPEN,OBSTRUCTED,UNKNOWN }
    @FunctionalInterface interface Segment {
        /** Must reflect native loaded chunks, sampled passability and continuous collider ray; never force-load. */
        Read actual(V before,V at);
    }
    record Ray(int sample,V endpoint){}
    static Ray aim(V eye,V direction,V exactDummyFeet,Variant choice,Segment proof){
        if(eye==null||direction==null||exactDummyFeet==null||choice==null||proof==null||!eye.valid()||!direction.valid()
            ||!exactDummyFeet.valid()||Math.abs(direction.norm()-1)>1e-6)return null;
        V prior=eye;
        for(int step=1;step<=MAX_SAMPLES;step++){
            var at=eye.add(direction,step*.5);
            if(!at.valid()||proof.actual(prior,at)!=Read.OPEN)return null;
            if(at.dist2(exactDummyFeet)<=.62*.62)return step>=MIN_SAMPLES?new Ray(step,at):null;
            prior=at;
        }
        return null;
    }
    record Use(Object world,Object caster,Object target,Object connection,Object session,Object auth,Object operation,
               long ordinal,int tick,Variant branch,boolean nativeAdmitted,boolean originalWriterOff){
        boolean valid(){
            return world!=null&&caster!=null&&target!=null&&caster!=target&&connection!=null&&session!=null&&auth!=null
                &&operation!=null&&ordinal>0&&tick>=0&&branch!=null&&nativeAdmitted&&originalWriterOff;
        }
        boolean same(Use u){
            return u!=null&&world==u.world&&caster==u.caster&&target==u.target&&connection==u.connection&&session==u.session
                &&auth==u.auth&&operation==u.operation&&ordinal==u.ordinal&&tick==u.tick&&branch==u.branch
                &&nativeAdmitted==u.nativeAdmitted&&originalWriterOff==u.originalWriterOff;
        }
    }
    enum Status { OFF,INVALID,REPLAY,COOLDOWN_REFUSED,MISS,HIT,NATIVE_REFUSED,UNKNOWN_RETIRED }
    interface Host{
        boolean claimExactPracticeCooldown();
        boolean damageOneExactPracticeDummy(Variant branch,Ray path);
        boolean shortenCooldownOnConfirmedHit(int from,int to);
    }
    private final Thread worker=Thread.currentThread();
    private long serial;
    private int tick=-1;
    private boolean doing,closed;
    Status cast(Use a,Use after,Ray r,Ray reread,Host host){
        if(Thread.currentThread()!=worker||doing||closed)return Status.OFF;
        if(a==null||!a.valid()||!a.same(after)||host==null||!java.util.Objects.equals(r,reread)
            ||r!=null&&(r.sample<MIN_SAMPLES||r.sample>MAX_SAMPLES||r.endpoint==null||!r.endpoint.valid()))return Status.INVALID;
        if(a.ordinal<=serial||a.tick<=tick)return Status.REPLAY;
        serial=a.ordinal;tick=a.tick;doing=true;
        try{
            if(!host.claimExactPracticeCooldown())return Status.COOLDOWN_REFUSED;
            if(r==null)return Status.MISS;
            if(!host.damageOneExactPracticeDummy(a.branch,r))return Status.NATIVE_REFUSED;
            if(a.branch.afterHit!=COOLDOWN&&!host.shortenCooldownOnConfirmedHit(COOLDOWN,a.branch.afterHit)){
                closed=true;return Status.UNKNOWN_RETIRED;
            }
            return Status.HIT;
        }catch(RuntimeException|LinkageError unknown){closed=true;return Status.UNKNOWN_RETIRED;}
        finally{doing=false;}
    }
    void close(){if(Thread.currentThread()==worker)closed=true;}
}