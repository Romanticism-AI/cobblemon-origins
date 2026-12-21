package origins.partybond.root;

import java.util.UUID;
import net.minecraft.class_1282;
import net.minecraft.class_1308;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RaltsWardBank.*;

/** OFF guarded F018 post-armor amount/normal-return bridge. Nothing is mounted by this source. */
final class NativeRaltsWardDebit {
    record Evidence(UUID event,Object exactNativeOperation,Target liveVictim,class_1308 enrolledAttacker,
                    class_1282 source,boolean controlledHostile,boolean unavoidable,int tick){}
    interface Authority{
        Evidence live(MinecraftServer server,class_3218 world,class_3222 victim,class_1282 exactSource,int tick);
    }
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 victim;
    private final RaltsWardBank bank;
    private final Authority authority;
    private Debit pending;
    private Evidence captured;
    private float healthBefore,absorptionBefore;
    private boolean busy,closed;
    private NativeRaltsWardDebit(MinecraftServer s,class_3218 w,class_3222 p,RaltsWardBank b,Authority a){
        server=s;world=w;victim=p;bank=b;authority=a;
    }
    static NativeRaltsWardDebit candidateOnly(boolean request,MinecraftServer s,class_3218 w,class_3222 p,RaltsWardBank b,Authority a){
        if(!request||s==null||!s.method_18854()||w==null||p==null||b==null||a==null||w.method_8503()!=s||p.method_37908()!=w)
            return new NativeRaltsWardDebit(null,null,null,null,null);
        return new NativeRaltsWardDebit(s,w,p,b,a);
    }
    private boolean exact(int t){
        return !closed&&server!=null&&server.method_18854()&&server.method_3780()==t&&victim.method_37908()==world
            &&victim.field_13987!=null&&victim.field_13987.method_32311()==victim
            &&server.method_3760().method_14602(victim.method_5667())==victim;
    }
    private Attack checked(class_1282 source,Evidence g,int t){
        if(source==null||g==null||g.tick!=t||g.event==null||g.exactNativeOperation==null||g.source!=source||!g.controlledHostile||g.unavoidable
            ||g.liveVictim==null||g.liveVictim.world()!=world||g.liveVictim.actor()!=victim||!victim.method_5667().equals(g.liveVictim.account())
            ||!source.method_49708(class_8111.field_42360)||source.method_48789(class_8103.field_42241)
            ||source.method_48789(class_8103.field_43116)||source.method_48789(class_8103.field_42242)
            ||source.method_48789(class_8103.field_42243)||source.method_48789(class_8103.field_42244)
            ||source.method_48789(class_8103.field_42245))return null;
        var mob=g.enrolledAttacker;
        if(mob==null||source.method_5526()!=mob||source.method_5529()!=mob||mob.method_37908()!=world
            ||mob.method_31481()||world.method_14190(mob.method_5667())!=mob)return null;
        return new Attack(g.event,g.exactNativeOperation,g.liveVictim,t,true,false);
    }
    /** Call only from the independently verified exact post-armor/pre-absorption operand site. */
    float beforeNativeAbsorption(class_1282 source,float stock,int tick){
        if(busy){if(pending!=null&&server.method_18854())abandon();return stock;}
        if(pending!=null){if(server.method_18854())abandon();return stock;} // any nested or missing normal return retires the unresolved ward
        if(!exact(tick)||units(stock)<=0)return stock;
        busy=true;
        try{
            var g=authority.live(server,world,victim,source,tick);
            var a=checked(source,g,tick);
            if(a==null||!exact(tick)||!victim.method_5805()||victim.method_31481())return stock;
            float hp=victim.method_6032(),abs=victim.method_6067();
            if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return stock;
            var grant=bank.debit(a,stock);
            if(grant==null)return stock;
            if(!exact(tick)){bank.uncertain(grant);return stock;}
            pending=grant;captured=g;healthBefore=hp;absorptionBefore=abs;return grant.resulting();
        }catch(RuntimeException|LinkageError denied){abandon();return stock;}
        finally{busy=false;}
    }
    /** Actual normal return only; abnormal exits conservatively retire the unresolved layer. */
    boolean afterNativeDamage(class_1282 source,int tick){
        if(busy||pending==null)return false;
        if(!exact(tick)||captured.source!=source){abandon();return false;}
        busy=true;
        try{
            var h=authority.live(server,world,victim,source,tick);
            var a=checked(source,h,tick);
            if(a==null||!exact(tick)||captured.enrolledAttacker!=h.enrolledAttacker
               ||!boundedReadback(healthBefore,absorptionBefore,victim.method_6032(),victim.method_6067(),pending.resulting())){
                bank.uncertain(pending);return false;
            }
            return bank.finish(pending,a);
        }catch(RuntimeException|LinkageError denied){abandon();return false;}
        finally{pending=null;captured=null;busy=false;}
    }
    static boolean boundedReadback(float hp,float abs,float nextHp,float nextAbs,float remainder){
        if(!Float.isFinite(hp)||!Float.isFinite(abs)||!Float.isFinite(nextHp)||!Float.isFinite(nextAbs)||!Float.isFinite(remainder)
            ||hp<=0||abs<0||nextHp<0||nextHp>hp||nextAbs<0||nextAbs>abs||remainder<0)return false;
        // Absorption is applied after this seam; both actual losses together must fit the reduced stock operand.
        return (double)hp-nextHp+(double)abs-nextAbs<=(double)remainder+Math.ulp(hp)+Math.ulp(abs);
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!closed&&server==s&&world==w&&victim==p;}
    void abandon(){
        if(server==null||!server.method_18854())return;
        closed=true;
        if(pending!=null){bank.uncertain(pending);pending=null;captured=null;}
    }
}
