package origins.partybond.root;

import java.io.IOException;
import java.lang.reflect.Field;
import net.minecraft.class_243;
import net.minecraft.class_3244;
import static origins.partybond.root.TideSlidePolicy.V;

/** Exact pinned native play handler teleport request/confirmation fields, read-only. No synthetic packet or acknowledgement. */
final class NativeTeleportReceipt {
    record State(Object handler,int id,V pending){
        boolean valid(){return handler!=null&&id>=0&&id<Integer.MAX_VALUE&&(pending==null||pending.valid());}
    }
    private final Field position,identifier;
    private NativeTeleportReceipt(Field p,Field i){position=p;identifier=i;}
    static NativeTeleportReceipt exact()throws IOException{
        try{
            var p=class_3244.class.getDeclaredField("field_14119");var i=class_3244.class.getDeclaredField("field_14123");
            if(p.getType()!=class_243.class||i.getType()!=int.class||!p.trySetAccessible()||!i.trySetAccessible())throw new IOException("unverified native teleport witness");
            return new NativeTeleportReceipt(p,i);
        }catch(ReflectiveOperationException|RuntimeException denied){throw new IOException("unverified native teleport witness");}
    }
    State read(class_3244 handler){
        if(handler==null)return null;
        try{
            var v=(class_243)position.get(handler);var state=new State(handler,identifier.getInt(handler),v==null?null:new V(v.field_1352,v.field_1351,v.field_1350));
            return state.valid()?state:null;
        }catch(ReflectiveOperationException|RuntimeException denied){return null;}
    }
    static boolean idle(State s){return s!=null&&s.valid()&&s.pending==null;}
    static boolean sameIdle(State a,State b){return idle(a)&&idle(b)&&a.handler==b.handler&&a.id==b.id;}
    private static boolean samePos(V a,V b){return a!=null&&b!=null&&NativePiplupTideSlideWriter.arrived(a,b);}
    static boolean issued(State before,State after,V destination){
        if(!idle(before)||after==null||!after.valid()||after.handler!=before.handler||after.pending==null||destination==null)return false;
        int next=before.id==Integer.MAX_VALUE-1?0:before.id+1;
        return after.id==next&&samePos(destination,after.pending);
    }
    static boolean acknowledged(State sent,State current){
        return sent!=null&&sent.valid()&&sent.pending!=null&&idle(current)&&sent.handler==current.handler&&sent.id==current.id;
    }
    static boolean stillPending(State sent,State current){
        return sent!=null&&current!=null&&sent.valid()&&current.valid()&&sent.handler==current.handler&&sent.id==current.id&&samePos(sent.pending,current.pending);
    }
}
