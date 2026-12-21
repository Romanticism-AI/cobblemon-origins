package origins.nativeproof;

import java.lang.StackWalker.StackFrame;
import java.util.List;

/** Exact released native event emission ingress. Event-shaped caller data
 * and nested/reposted event bus signals are not a native end callback. */
final class NativeBattleEndIngress {
    private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    record Frame(Class<?> owner,String method,String descriptor){}
    private final Frame subscription,emit,end;
    // The inspector resolves all three class objects from the same exact pinned
    // release before construction (boot-negative build stays dependency-light).
    NativeBattleEndIngress(Class<?> battle,Class<?> observableSubscription,Class<?> simpleObservable){
        subscription=new Frame(observableSubscription,"handle","(Ljava/lang/Object;)V");
        emit=new Frame(simpleObservable,"emit","([Ljava/lang/Object;)V");
        end=new Frame(battle,"end","()V");
    }

    boolean path(List<Frame> frames){
        for(int i=0;i<frames.size();i++){
            var start=frames.get(i);
            // The *nearest* event dispatch must be native. Never accept a nested
            // emit merely because an outer genuine native dispatch is beneath it.
            if(start.owner()==subscription.owner()||start.owner()==emit.owner()){
                return start.equals(subscription)&&i+2<frames.size()
                    &&frames.get(i+1).equals(emit)&&frames.get(i+2).equals(end);
            }
            if(start.owner()==end.owner()&&start.method().equals("end"))return false;
        }
        return false;
    }
    boolean nativeStack(){
        return WALK.walk(stream->path(stream.limit(32).map(NativeBattleEndIngress::frame).toList()));
    }
    private static Frame frame(StackFrame f){return new Frame(f.getDeclaringClass(),f.getMethodName(),f.getDescriptor());}

    static boolean exactResult(Object eventResult,Object nativeResult){
        // enum reference (not label or equivalent caller object) on same pinned native battle.
        return eventResult instanceof Enum<?> && eventResult==nativeResult;
    }
}
