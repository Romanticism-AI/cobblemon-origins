package origins.partybond.root;

import java.util.function.BooleanSupplier;

/** Synchronous scope of one exact Vanilla primary damage invocation. No authority or game writes. */
final class HunterPrimaryDamage {
    private static final ThreadLocal<Window> LIVE=new ThreadLocal<>();
    private static final class Window {
        private final Object actor,victim,source;
        private boolean tainted;
        private Runnable after;
        Window(Object a,Object v,Object s){actor=a;victim=v;source=s;}
    }
    static Object current(Object actor,Object victim,Object source){
        var w=LIVE.get();
        return w!=null&&!w.tainted&&w.actor==actor&&w.victim==victim&&w.source==source?w:null;
    }
    static boolean defer(Object exact,Runnable action){
        var w=LIVE.get();
        if(w==null||w!=exact||w.tainted||action==null)return false;
        if(w.after!=null){w.tainted=true;w.after=null;return false;}
        w.after=action;
        return true;
    }
    static void noticeAfterStage(Object victim,Object source){
        var w=LIVE.get();
        if(w!=null&&w.after!=null&&(w.victim==victim||w.source==source)){
            w.tainted=true;
            w.after=null;
        }
    }
    static boolean call(Object actor,Object victim,Object source,BooleanSupplier vanilla){
        var old=LIVE.get();
        if(old!=null){
            // A recursive primary invocation makes the entire enclosing window unattributable.
            // Retain the fence until the enclosing Vanilla call unwinds.
            old.tainted=true;
            old.after=null;
            return vanilla.getAsBoolean();
        }
        if(actor==null||victim==null||source==null||actor==victim)return vanilla.getAsBoolean();
        var frame=new Window(actor,victim,source);
        LIVE.set(frame);
        try{
            boolean damaged=vanilla.getAsBoolean();
            if(damaged&&!frame.tainted&&frame.after!=null){
                var action=frame.after;
                // Retain the staged sentinel through delivery so a reentrant listener
                // can still invalidate the exact read. Drop the entire frame in finally.
                try{action.run();}
                catch(RuntimeException|LinkageError unavailable){/* Never change accepted Vanilla damage. */}
            }
            return damaged;
        }
        finally{LIVE.remove();}
    }
}
