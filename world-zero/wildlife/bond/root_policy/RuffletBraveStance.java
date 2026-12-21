package origins.partybond.root;

import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.UUID;

/** F019 exact agent-reviewed draft: 15% frontal mitigation for 50 ticks, cooldown 260. No mount. */
final class RuffletBraveStance {
    static final int WINDOW=50,COOLDOWN=260,PERCENT=15,SCALE=65536;
    record Scope(Object session,Object life,Object profile,Object bond,UUID rufflet,Object room){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&rufflet!=null&&!rufflet.equals(new UUID(0,0))&&room!=null;}
        boolean same(Scope other){return other!=null&&valid()&&other.valid()&&session==other.session&&life==other.life
            &&profile==other.profile&&bond==other.bond&&rufflet.equals(other.rufflet)&&room==other.room;}
    }
    record Attack(UUID id,Object operation,Object attacker,Object source,Scope scope,int tick){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&operation!=null&&attacker!=null&&source!=null&&scope!=null&&scope.valid()&&tick>=0;}
        boolean same(Attack a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&operation==a.operation&&attacker==a.attacker
            &&source==a.source&&scope.same(a.scope)&&tick==a.tick;}
    }
    enum Arm { OFF, INVALID, REPLAY, COOLDOWN, ARMED }
    record Guard(Attack attack,float stock,float reduced,float health,float absorption){}
    private final Thread worker=Thread.currentThread();
    private final IdentityHashMap<Object,Boolean> cues=new IdentityHashMap<>();
    private final HashSet<UUID> hitIds=new HashSet<>();
    private final IdentityHashMap<Object,Boolean> actions=new IdentityHashMap<>();
    private Scope active;private Guard pending;private int expires,ready,clock=-1;private boolean closed;
    RuffletBraveStance(boolean on){closed=!on;}
    private boolean current(int t){return !closed&&Thread.currentThread()==worker&&t>=0&&t>=clock;}
    Arm arm(Scope scope,Object cue,int t){
        if(!current(t))return Arm.OFF;
        if(pending!=null){revoke();return Arm.OFF;}
        if(scope==null||!scope.valid()||cue==null||t>Integer.MAX_VALUE-COOLDOWN)return Arm.INVALID;
        clock=t;
        if(cues.containsKey(cue))return Arm.REPLAY;
        if(cues.size()>=4096){revoke();return Arm.OFF;}
        cues.put(cue,Boolean.TRUE);
        if(t<ready)return Arm.COOLDOWN;
        active=scope;expires=t+WINDOW;ready=t+COOLDOWN;return Arm.ARMED;
    }
    static boolean frontal(double forwardX,double forwardZ,double dx,double dz){
        double f=Math.hypot(forwardX,forwardZ),length=Math.hypot(dx,dz);
        return Double.isFinite(f)&&Math.abs(f-1)<1e-6&&Double.isFinite(length)&&length>1e-6&&dx*forwardX+dz*forwardZ>=.5*length;
    }
    static float reduced(float stock){
        if(!Float.isFinite(stock)||stock<=0||stock>2048)return stock;
        long units=(long)Math.floor((double)stock*SCALE),loss=units*PERCENT/100;
        if(loss<=0)return stock;
        float out=(float)((double)stock-(double)loss/SCALE);
        if((double)stock-out>(double)loss/SCALE)out=Math.nextUp(out);
        return out>0&&out<stock?out:stock;
    }
    static boolean sane(float hp,float abs,float after,float afterAbs,float operand){
        if(!Float.isFinite(hp)||!Float.isFinite(abs)||!Float.isFinite(after)||!Float.isFinite(afterAbs)||!Float.isFinite(operand)
            ||hp<=0||abs<0||after<0||after>hp||afterAbs<0||afterAbs>abs||operand<0)return false;
        return (double)hp-after+(double)abs-afterAbs<=(double)operand+Math.ulp(hp)+Math.ulp(abs);
    }
    Guard offer(Attack a,boolean front,float stock,float hp,float abs){
        if(pending!=null){revoke();return null;}
        if(a==null||!a.valid()||!current(a.tick)||active==null||!active.same(a.scope)||a.tick>=expires
            ||!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return null;
        clock=a.tick;
        if(hitIds.contains(a.id)||actions.containsKey(a.operation))return null;
        if(hitIds.size()>=65536){revoke();return null;}
        hitIds.add(a.id);actions.put(a.operation,Boolean.TRUE);
        if(!front)return null;
        float out=reduced(stock);
        if(out>=stock||!Float.isFinite(out))return null;
        pending=new Guard(a,stock,out,hp,abs);return pending;
    }
    boolean finish(Guard token,Attack a,float after,float abs){
        if(Thread.currentThread()!=worker)return false;
        var p=pending;pending=null;
        if(p==null||token!=p||a==null||!current(a.tick)||!p.attack.same(a)||!sane(p.health,p.absorption,after,abs,p.reduced)){
            revoke();return false;
        }
        clock=a.tick;return true;
    }
    void revoke(){if(Thread.currentThread()==worker){closed=true;active=null;pending=null;}}
}
