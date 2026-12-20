package origins.partybond.root;

import net.minecraft.class_1282;
import net.minecraft.class_1657;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import net.fabricmc.loader.api.FabricLoader;

/** Isolated optional exact PlayerEntity hook. No initializer or permission provider. */
public final class PrivateAronDamageHook {
    private static volatile PrivateAronDamageHook active;
    interface Mount {
        /** Trusted exact transform/package, guardian, room, already admitted session and exclusive legacy/native writer approval. */
        boolean current(MinecraftServer s,class_3218 w,class_3222 p,int tick);
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 guardian;
    private final NativeAronIronBrace controller;
    private final Mount authority;
    private Frame pending;
    private boolean checking,closed;
    private static final class Frame {
        final class_1282 source;final int tick;
        boolean offered;
        Frame(class_1282 source,int tick){this.source=source;this.tick=tick;}
    }
    private PrivateAronDamageHook(MinecraftServer s,class_3218 w,class_3222 p,NativeAronIronBrace c,Mount a){
        server=s;world=w;guardian=p;controller=c;authority=a;
    }
    static synchronized PrivateAronDamageHook arm(boolean request,MinecraftServer s,class_3218 w,class_3222 p,
                                                  NativeAronIronBrace c,Mount a){
        if(!request||mountedOnce||active!=null||s==null||w==null||p==null||c==null||a==null||!s.method_18854()||w.method_8503()!=s
            ||p.method_37908()!=w||!c.boundTo(s,w,p)||!FabricLoader.getInstance().isModLoaded("origins_aron_iron_brace_review"))return null;
        var pending=new PrivateAronDamageHook(s,w,p,c,a);
        return pending.publish();
    }
    private static boolean arming,mountedOnce;
    private PrivateAronDamageHook publish(){
        if(arming)return null;arming=true;
        try{
            if(!approved())return null;
            mountedOnce=true;active=this;return this;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{arming=false;}
    }
    private boolean approved(){
        if(checking||closed||!server.method_18854()||guardian.method_37908()!=world)return false;
        int tick=server.method_3780();
        checking=true;
        try{return authority.current(server,world,guardian,tick)&&!closed&&server.method_3780()==tick;}
        finally{checking=false;}
    }
    /** Called from the required stock method HEAD. A nested qualified write retires only this optional lane. */
    public static void head(class_1657 p,class_1282 damage){
        var c=active;if(c==null||c.guardian!=p||!c.server.method_18854())return;
        try{
            if(c.pending!=null||!c.approved()){c.close();return;}
            c.pending=new Frame(damage,c.server.method_3780());
        }catch(RuntimeException|LinkageError denied){c.close();}
    }
    /** Scopes the original float, preserving ordinary Vanilla amount if inactive/refused. */
    public static float postArmor(class_1657 p,class_1282 damage,float stock){
        var c=active;if(c==null||c.guardian!=p||!c.server.method_18854())return stock;
        var f=c.pending;
        if(f==null||f.source!=damage||f.tick!=c.server.method_3780()||f.offered){c.close();return stock;}
        try{
            if(!c.approved()||active!=c||c.pending!=f){c.close();return stock;}
            f.offered=true;
            float replacement=c.controller.beforeNativeAbsorption(damage,stock,f.tick);
            return active==c&&c.pending==f?replacement:stock;
        }catch(RuntimeException|LinkageError denied){c.close();return stock;}
    }
    /** Required normal Vanilla original return (early invulnerability/absorbed returns included). */
    public static void finish(class_1657 p,class_1282 damage){
        var c=active;if(c==null||c.guardian!=p||!c.server.method_18854())return;
        var f=c.pending;
        if(f==null||f.source!=damage||f.tick!=c.server.method_3780()){c.close();return;}
        try{if(f.offered&&c.approved()&&active==c&&c.pending==f)c.controller.afterNativeDamage(damage,f.tick);
            else if(f.offered)c.close();
        }catch(RuntimeException|LinkageError denied){c.close();}
        finally{c.pending=null;}
    }
    /** Trusted supervisor calls at retirement; any unmatched/exceptional old frame cannot be reissued. */
    synchronized void close(){
        if(closed||!server.method_18854())return;
        closed=true;if(active==this)active=null;pending=null;controller.abandon();
    }
}
