package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.class_1282;
import net.minecraft.class_1308;
import net.minecraft.class_1934;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3959;
import net.minecraft.class_8103;
import net.minecraft.class_8111;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.RuffletBraveStance.*;

/** OFF F019 native direct post-armor/pre-absorption mitigation adapter. No registration, effect, threat or buff writer. */
final class NativeRuffletBraveStance {
    private static final String CATALOG="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Affinity { NORMAL, FLYING, OTHER }
    record Seat(Scope scope,Affinity affinity,boolean independentlyAdmitted,boolean exclusiveDamageWriter){
        boolean valid(){return scope!=null&&scope.valid()&&(affinity==Affinity.NORMAL||affinity==Affinity.FLYING)&&independentlyAdmitted&&exclusiveDamageWriter;}
        boolean same(Seat s){return s!=null&&valid()&&s.valid()&&scope.same(s.scope)&&affinity==s.affinity;}
    }
    record NativeAttack(UUID id,Object action,Object room,class_1308 hostile,class_1282 source,int tick,
                        boolean controlledDirect,boolean area,boolean scripted,boolean periodic){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&action!=null&&room!=null&&hostile!=null&&source!=null
            &&tick>=0&&controlledDirect&&!area&&!scripted&&!periodic;}
    }
    interface Authority{
        /** Independently authenticated current standard owned Rufflet, Warrior, exact scope, and one authorized shared seam writer. */
        Seat current(MinecraftServer server,class_3218 world,class_3222 actor,int tick);
        boolean acceptedBraveStance(Seat seat,Object exactCue,int tick);
        /** Independently witnessed original direct MobAttack; never a caller label or packet. */
        NativeAttack incoming(Seat seat,class_1282 source,int tick);
    }
    private record Edge(Seat seat,NativeAttack event,Guard guard){}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility roots;private final Authority authority;private final RuffletBraveStance policy;
    private Edge pending;private Seat armedSeat;private boolean busy,retired;
    private NativeRuffletBraveStance(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility r,Authority h){
        server=s;world=w;actor=a;roots=r;authority=h;policy=new RuffletBraveStance(s!=null);
    }
    static NativeRuffletBraveStance candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,
            NativeRootBondEligibility.PrivateAdmission admitted,Authority h,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeRuffletBraveStance(null,null,null,null,null);
        if(s==null||w==null||a==null||admitted==null||h==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)
            throw new IllegalArgumentException("exact private F019 scope");
        if(!CATALOG.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F019 Stage II");
        return new NativeRuffletBraveStance(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),h);
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world
        &&actor.method_5805()&&!actor.method_31481()&&actor.field_13974.method_14257()==class_1934.field_9216
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private Seat seat(int t){
        if(!live(t))return null;var s=authority.current(server,world,actor,t);
        if(s==null||!s.valid())return null;
        var r=roots.observe(world,actor,t,s.scope.rufflet());
        if(r.role()!=PlayerClass.WARRIOR||r.decision().reason()!=Reason.BASE_ELIGIBLE||!"F019".equals(r.decision().family())
            ||r.ownership()==null||r.ownership().session()!=s.scope.session()||!s.same(authority.current(server,world,actor,t))||!live(t))return null;
        return s;
    }
    Arm arm(Object cue,int t){
        if(!live(t)||cue==null)return Arm.OFF;
        if(busy||pending!=null){revoke();return Arm.OFF;}
        busy=true;
        try{
            var s=seat(t);
            if(s==null||!authority.acceptedBraveStance(s,cue,t)||!s.same(seat(t))||!authority.acceptedBraveStance(s,cue,t))return Arm.INVALID;
            var result=policy.arm(s.scope,cue,t);if(result==Arm.ARMED)armedSeat=s;return result;
        }catch(RuntimeException|LinkageError uncertain){revoke();return Arm.OFF;}
        finally{busy=false;}
    }
    private static V v(class_243 x){return new V(x.field_1352,x.field_1351,x.field_1350);}
    private boolean nativeEvent(Seat s,NativeAttack a,class_1282 source,int t){
        if(a==null||!a.valid()||a.room!=s.scope.room()||a.source!=source||a.tick!=t
            ||source.method_5526()!=a.hostile||source.method_5529()!=a.hostile||!source.method_49708(class_8111.field_42360)
            ||source.method_48789(class_8103.field_42241)||source.method_48789(class_8103.field_43116)||source.method_48789(class_8103.field_42242)
            ||source.method_48789(class_8103.field_42243)||source.method_48789(class_8103.field_42244)||source.method_48789(class_8103.field_42245))return false;
        var e=a.hostile;return e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&world.method_14190(e.method_5667())==e;
    }
    private static boolean same(NativeAttack a,NativeAttack b){return a!=null&&b!=null&&a.valid()&&b.valid()&&a.id.equals(b.id)
        &&a.action==b.action&&a.room==b.room&&a.source==b.source&&a.hostile==b.hostile&&a.tick==b.tick;}
    private boolean front(NativeAttack a,int t){
        var e=a.hostile;var eye=actor.method_33571();var self=actor.method_19538();var feet=e.method_19538();var b=e.method_5829();float yaw=actor.method_36454();
        var direction=NativeOshawottShellDuel.direction(yaw);if(direction==null||!frontal(direction[0],direction[1],feet.field_1352-self.field_1352,feet.field_1350-self.field_1350))return false;
        var p=v(eye);var body=new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));
        var center=NativeSwinubMarkSight.aim(body);if(center==null||p.distance2(center)>144)return false;
        var border=world.method_8621();if(!border.method_35317(p.x(),p.z())||!border.method_35317(center.x(),center.z()))return false;
        for(int x=(int)Math.floor(Math.min(p.x(),center.x()))>>4;x<=((int)Math.floor(Math.max(p.x(),center.x()))>>4);x++)
            for(int z=(int)Math.floor(Math.min(p.z(),center.z()))>>4;z<=((int)Math.floor(Math.max(p.z(),center.z()))>>4);z++)
                if(world.method_14178().method_21730(x,z)==null)return false;
        var hit=world.method_17742(new class_3959(eye,new class_243(center.x(),center.y(),center.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor));
        return hit.method_17783()==class_239.class_240.field_1333&&live(t)&&eye.equals(actor.method_33571())&&self.equals(actor.method_19538())
            &&feet.equals(e.method_19538())&&b.equals(e.method_5829())&&yaw==actor.method_36454();
    }
    private static Attack attack(Seat s,NativeAttack a){return new Attack(a.id,a.action,a.hostile,a.source,s.scope,a.tick);}
    /** Only from independently verified original post-armor/pre-absorption stock operand. */
    float beforeNativeAbsorption(class_1282 source,float stock,int t){
        if(server==null||!server.method_18854())return stock;
        if(busy||pending!=null){revoke();return stock;}
        if(!live(t)||source==null||reduced(stock)>=stock)return stock;
        busy=true;
        try{
            var s=seat(t);if(s==null||armedSeat==null||!armedSeat.same(s))return stock;
            var e=authority.incoming(s,source,t);
            if(!nativeEvent(s,e,source,t))return stock;
            boolean firstFront=front(e,t);
            float hp=actor.method_6032(),abs=actor.method_6067();
            if(!s.same(seat(t))||!same(e,authority.incoming(s,source,t))||!nativeEvent(s,e,source,t)||firstFront!=front(e,t)
                ||hp!=actor.method_6032()||abs!=actor.method_6067()||!live(t))return stock;
            var g=policy.offer(attack(s,e),firstFront,stock,hp,abs);if(g==null)return stock;
            pending=new Edge(s,e,g);return g.reduced();
        }catch(RuntimeException|LinkageError uncertain){revoke();return stock;}
        finally{busy=false;}
    }
    /** Normal original synchronous return; native HP + absorption losses may only fit reduced operand. */
    boolean afterNativeDamage(class_1282 source,int t){
        if(server==null||!server.method_18854())return false;
        if(busy){revoke();return false;}
        var e=pending;if(e==null)return false;pending=null;busy=true;
        try{
            var s=seat(t);
            if(s==null||!e.seat.same(s)||source!=e.event.source||!same(e.event,authority.incoming(s,source,t))||!nativeEvent(s,e.event,source,t)){
                revoke();return false;
            }
            if(!policy.finish(e.guard,attack(s,e.event),actor.method_6032(),actor.method_6067())){revoke();return false;}
            return true;
        }catch(RuntimeException|LinkageError uncertain){revoke();return false;}
        finally{busy=false;}
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return server!=null&&!retired&&server==s&&world==w&&actor==p;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;armedSeat=null;policy.revoke();}}
}
