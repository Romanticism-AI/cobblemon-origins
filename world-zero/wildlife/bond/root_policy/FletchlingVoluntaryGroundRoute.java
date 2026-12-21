package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF rolling accepted whole-tick ground route evidence. Position delta alone is never a voluntary input proof. */
final class FletchlingVoluntaryGroundRoute{
    enum Kind{VOLUNTARY,STATIONARY,FORCED,TELEPORT,MOUNT,AIR,UNKNOWN}
    record Scope(Object world,Object player,Object connection,Object session,UUID account,Object life,Object room,Object profile,Object bond,UUID root){
        boolean valid(){return world!=null&&player!=null&&connection!=null&&session!=null&&account!=null&&!account.equals(new UUID(0,0))&&life!=null&&room!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0));}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&world==s.world&&player==s.player&&connection==s.connection&&session==s.session&&account.equals(s.account)
            &&life==s.life&&room==s.room&&profile==s.profile&&bond==s.bond&&root.equals(s.root);}}
    record Tick(Scope scope,Object classifier,Object before,Object after,Object input,int tick,V pre,V post,Kind kind,boolean wholeTick,
                boolean allGround,boolean noCorrection,boolean noExternal,boolean noVehicle,boolean collisionResolved){}
    interface Authority{boolean current(Scope s,V actual,int tick);boolean accepted(Tick t);}
    private record Segment(int from,int to,double distance){}
    private final Thread worker=Thread.currentThread();private final Authority authority;private final Object evaluator=new Object();
    private final ArrayDeque<Segment> window=new ArrayDeque<>();private final IdentityHashMap<Object,Boolean> callbacks=new IdentityHashMap<>(),inputs=new IdentityHashMap<>();
    private Scope active;private V lastPosition;private int last=-1;private boolean closed,busy;
    FletchlingVoluntaryGroundRoute(boolean on,Authority a){authority=a;closed=!on||a==null;}
    private boolean thread(){return !closed&&!busy&&Thread.currentThread()==worker;}
    private void reset(){active=null;lastPosition=null;last=-1;window.clear();}
    boolean begin(Scope s,V p,int tick){
        if(!thread()||active!=null||s==null||!s.valid()||p==null||!p.valid()||tick<0)return false;
        busy=true;try{if(!authority.current(s,p,tick))return false;active=s;lastPosition=p;last=tick;return true;}
        catch(RuntimeException|LinkageError ex){reset();return false;}finally{busy=false;}}
    boolean advance(Tick t){
        if(!thread()||active==null||t==null)return false;busy=true;
        try{
            if(!active.same(t.scope)||t.tick!=last+1||t.pre==null||t.post==null||!t.pre.valid()||!t.post.valid()||!lastPosition.equals(t.pre)
                ||t.classifier==null||t.before==null||t.after==null||t.before==t.after||t.classifier==t.before||t.classifier==t.after
                ||callbacks.containsKey(t.before)||callbacks.containsKey(t.after)||callbacks.size()>=131072||!t.wholeTick||!t.allGround||!t.noCorrection||!t.noExternal||!t.noVehicle
                ||!t.collisionResolved||!authority.accepted(t)||!authority.current(active,t.post,t.tick)){reset();return false;}
            double dx=0;
            if(t.kind==Kind.VOLUNTARY){
                if(t.input==null||t.input==t.classifier||t.input==t.before||t.input==t.after||inputs.size()>=65536||inputs.containsKey(t.input)){reset();return false;}
                dx=Math.hypot(t.post.x()-t.pre.x(),t.post.z()-t.pre.z());if(!Double.isFinite(dx)){reset();return false;}inputs.put(t.input,Boolean.TRUE);
            }else if(t.kind!=Kind.STATIONARY||t.input!=null||!t.pre.equals(t.post)){reset();return false;}
            callbacks.put(t.before,Boolean.TRUE);callbacks.put(t.after,Boolean.TRUE);
            window.addLast(new Segment(last,t.tick,dx));last=t.tick;lastPosition=t.post;
            while(!window.isEmpty()&&window.getFirst().from<last-80)window.removeFirst();return true;
        }catch(RuntimeException|LinkageError ex){reset();return false;}finally{busy=false;}}
    FletchlingGaleWings.Route read(Scope s,V actual,int earliest,int tick){
        if(!thread()||active==null||!active.same(s)||actual==null||!actual.equals(lastPosition)||tick!=last||earliest<0||earliest>=tick)return null;
        busy=true;try{
            if(!authority.current(active,actual,tick))return null;int began=-1,end=-1;double distance=0;
            for(var x:window){
                if(x.from<earliest)continue;if(began<0)began=x.from;
                if(end>=0&&end!=x.from)return null;end=x.to;distance+=x.distance;
                if(!Double.isFinite(distance))return null;
            }
            if(began<0||end!=tick)return null;
            return new FletchlingGaleWings.Route(evaluator,active.player,active.life,active.room,began,end,tick,distance,true,true,false);
        }catch(RuntimeException|LinkageError ex){reset();return null;}finally{busy=false;}}
    void invalidate(){if(Thread.currentThread()==worker&&!busy)reset();}
    void close(){if(Thread.currentThread()==worker){closed=true;reset();}}
}
