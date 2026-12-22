package origins.partybond.root;
import java.util.UUID;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF exact F088 incoming ordinary direct Water post-armor operand; no health setter or recursive proc. */
final class NativePoliwagWaterAbsorb{
    record Evidence(UUID id,Object operation,NativeSouthernDirect.Scope scope,class_1308 attacker,class_1282 source,int tick,boolean exactWater,boolean controlled,boolean unavoidable){}
    interface Authority{
        Evidence current(MinecraftServer server,class_3218 world,class_3222 victim,class_1282 source,int tick);
        boolean exclusive(NativeSouthernDirect.Scope s,NativePoliwagEddy bank,int tick);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 victim;private final NativePoliwagEddy bank;private final Authority authority;private NativePoliwagEddy.WaterPermit pending;private Evidence observed;private float hp,abs,remainder;private boolean busy,retired;
    NativePoliwagWaterAbsorb(MinecraftServer s,class_3218 w,class_3222 p,NativePoliwagEddy b,Authority a){server=s;world=w;victim=p;bank=b;authority=a;}
    private boolean live(int t){return !retired&&server!=null&&world!=null&&victim!=null&&bank!=null&&authority!=null&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&victim.method_37908()==world&&victim.field_13987!=null&&victim.field_13987.method_32311()==victim&&server.method_3760().method_14602(victim.method_5667())==victim;}
    private boolean exact(Evidence e,class_1282 source,int t){
        if(e==null||source==null||e.source!=source||e.tick!=t||e.id==null||e.operation==null||e.scope==null||!e.scope.valid()||e.scope.family()!=NativeSouthernDirect.Family.POLIWAG||!e.exactWater||!e.controlled||e.unavoidable||!authority.exclusive(e.scope,bank,t)||!source.method_49708(class_8111.field_42360)
            ||source.method_48789(class_8103.field_42969)||source.method_48789(class_8103.field_42241)||source.method_48789(class_8103.field_43116)||source.method_48789(class_8103.field_42242)||source.method_48789(class_8103.field_42243)||source.method_48789(class_8103.field_42244)||source.method_48789(class_8103.field_42245))return false;
        var a=e.attacker;return a!=null&&source.method_5526()==a&&source.method_5529()==a&&a.method_37908()==world&&!a.method_31481()&&world.method_14190(a.method_5667())==a;}
    static float reduce(float stock){if(!Float.isFinite(stock)||stock<=0)return stock;double exact=(double)stock*.8;float result=(float)exact;if(result<exact)result=Math.nextUp(result);return result;}
    float beforeNativeAbsorption(class_1282 source,float stock,int t){
        if(busy||pending!=null){abandon();return stock;}
        if(!live(t)||!victim.method_5805()||victim.method_31481()||!Float.isFinite(stock)||stock<=0)return stock;
        busy=true;
        try{var e=authority.current(server,world,victim,source,t);if(!exact(e,source,t)||!live(t))return stock;
            hp=victim.method_6032();abs=victim.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return stock;
            float out=reduce(stock);if(out>=stock)return stock;
            pending=bank.beginWater(e.scope,e.id,e.operation,t);if(pending==null)return stock;
            if(!live(t)||!exact(e,source,t)){abandon();return stock;}observed=e;remainder=out;return out;
        }catch(RuntimeException|LinkageError ex){abandon();return stock;}finally{busy=false;}}
    boolean afterNativeDamage(class_1282 source,int t){
        if(busy||pending==null)return false;if(!live(t)||observed.source!=source){abandon();return false;}busy=true;
        try{var e=authority.current(server,world,victim,source,t);
            if(!exact(e,source,t)||e.attacker!=observed.attacker||e.operation!=observed.operation||!e.id.equals(observed.id)||!e.scope.same(observed.scope)||!NativeRaltsWardDebit.boundedReadback(hp,abs,victim.method_6032(),victim.method_6067(),remainder)||!bank.finishWater(pending,e.scope,t)){abandon();return false;}
            return true;
        }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{pending=null;observed=null;busy=false;}}
    void abandon(){if(server!=null&&server.method_18854()){retired=true;if(pending!=null)bank.uncertain(pending);pending=null;observed=null;}}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&victim==p&&bank!=null&&authority!=null;}
}
