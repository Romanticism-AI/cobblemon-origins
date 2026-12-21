package origins.qa.lifecycle;

/** One ephemeral original native callback witness. No authority beyond that callback's exact identity. */
final class CurrentCombatCallbackFence {
    record Event(boolean join,Object server,Object handler,Object channel,Object actor,Object witness,int tick){}
    private Event active;private boolean invalid;
    Event enter(boolean join,Object server,Object handler,Object channel,Object actor,int tick){
        if(invalid)return null;
        if(active!=null){invalid=true;active=null;return null;}
        if(server==null||handler==null||channel==null||join&&actor==null||tick<0)return null;
        active=new Event(join,server,handler,channel,actor,new Object(),tick);return active;
    }
    Event current(){return invalid?null:active;}
    boolean matches(boolean join,Object server,Object handler,Object channel,Object witness,int tick){
        var a=current();return a!=null&&a.join==join&&a.server==server&&a.handler==handler&&a.channel==channel&&a.witness==witness&&a.tick==tick;
    }
    boolean finish(Event event){
        if(invalid||event==null||active!=event){invalid=true;active=null;return false;}
        active=null;return true;
    }
}
