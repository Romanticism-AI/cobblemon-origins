package origins.partybond.root;
import java.util.UUID;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** OFF single F077/F079 post-armor/pre-absorption hook. A separately verified exclusive barrier host is mandatory. */
final class NativeSouthernSupportWardDebit {
    record Evidence(UUID event,Object operation,SouthernSupportWardBank.Seat seat,class_1308 attacker,class_1282 source,int tick,boolean controlled,boolean unavoidable){}
    interface Authority{
        Evidence exact(MinecraftServer s,class_3218 w,class_3222 p,class_1282 source,int t);
        boolean exclusive(SouthernSupportWardBank bank,SouthernSupportWardBank.Seat seat,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 owner;private final SouthernSupportWardBank bank;private final Authority authority;
    private SouthernSupportWardBank.Debit pending;private Evidence witness;private float hp,abs;private boolean busy,stopped;
    NativeSouthernSupportWardDebit(MinecraftServer s,class_3218 w,class_3222 p,SouthernSupportWardBank b,Authority a){server=s;world=w;owner=p;bank=b;authority=a;}
    private boolean exact(int t){return !stopped&&server!=null&&world!=null&&bank!=null&&authority!=null&&owner!=null&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&owner.method_37908()==world
        &&owner.field_13987!=null&&owner.field_13987.method_32311()==owner&&server.method_3760().method_14602(owner.method_5667())==owner;}
    private SouthernSupportWardBank.Attack attack(Evidence e,class_1282 src,int t){
        if(e==null||src==null||e.source!=src||e.tick!=t||e.event==null||e.operation==null||e.seat==null||!e.seat.valid()||e.seat.world()!=world||e.seat.recipientActor()!=owner||!e.controlled||e.unavoidable||!authority.exclusive(bank,e.seat,t)
          ||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return null;
        var a=e.attacker;
        if(a==null||src.method_5526()!=a||src.method_5529()!=a||a.method_37908()!=world||a.method_31481()||world.method_14190(a.method_5667())!=a)return null;
        return new SouthernSupportWardBank.Attack(e.event,e.operation,e.seat,t);}
    float beforeNativeAbsorption(class_1282 src,float stock,int t){
        if(busy||pending!=null){abandon();return stock;}
        if(!exact(t)||!owner.method_5805()||owner.method_31481()||SouthernSupportWardBank.units(stock)<=0)return stock;
        busy=true;
        try{var e=authority.exact(server,world,owner,src,t);var a=attack(e,src,t);if(a==null||!exact(t))return stock;
            hp=owner.method_6032();abs=owner.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return stock;
            pending=bank.debit(a,stock);if(pending==null)return stock;if(!exact(t)){abandon();return stock;}
            witness=e;return pending.remainder();
        }catch(RuntimeException|LinkageError ex){abandon();return stock;}finally{busy=false;}}
    boolean afterNativeDamage(class_1282 src,int t){
        if(busy||pending==null)return false;
        if(!exact(t)||witness.source!=src){abandon();return false;}busy=true;
        try{var e=authority.exact(server,world,owner,src,t);var a=attack(e,src,t);
            if(a==null||!exact(t)||e.attacker!=witness.attacker||!NativeRaltsWardDebit.boundedReadback(hp,abs,owner.method_6032(),owner.method_6067(),pending.remainder())){abandon();return false;}
            if(!bank.finish(pending,a)){abandon();return false;}return true;
        }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{pending=null;witness=null;busy=false;}}
    void abandon(){if(server!=null&&server.method_18854()){stopped=true;if(pending!=null)bank.uncertain(pending);pending=null;witness=null;}}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !stopped&&server!=null&&server==s&&world==w&&owner==p&&bank!=null&&authority!=null;}
}
