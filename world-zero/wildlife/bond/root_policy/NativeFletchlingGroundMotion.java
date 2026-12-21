package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_1934;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.FletchlingVoluntaryGroundRoute.*;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF actual native ground, correction/vehicle/handler readback bridge. Requires independent whole-tick callback acceptance. */
final class NativeFletchlingGroundMotion{
    record Whole(Scope scope,Object classifier,Object before,Object after,Object input,int tick,V pre,V post,Kind kind,
                 boolean complete,boolean allGround,boolean noExternal,boolean collisionResolved){}
    interface Authority{
        boolean current(Scope s,class_3218 w,class_3222 p,int t);
        Whole exact(Scope s,class_3222 p,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final NativeRootBondEligibility eligibility;private final NativeTeleportReceipt correction;
    private final FletchlingVoluntaryGroundRoute route;private Scope active;private V last;private int clock;private NativeTeleportReceipt.State prior;private Tick original;private Whole proof;private boolean busy,closed;
    private NativeFletchlingGroundMotion(MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility e,NativeTeleportReceipt c){
        server=s;world=w;actor=p;authority=a;eligibility=e;correction=c;
        route=new FletchlingVoluntaryGroundRoute(s!=null,s==null?null:new FletchlingVoluntaryGroundRoute.Authority(){
            public boolean current(Scope scope,V actual,int t){return live(scope,t)&&actual.equals(position());}
            public boolean accepted(Tick tick){return busy&&tick==original&&proof!=null&&tick.before()==proof.before&&tick.after()==proof.after&&tick.input()==proof.input&&tick.classifier()==proof.classifier;}
        });}
    static NativeFletchlingGroundMotion candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,Authority a,NativeRootBondEligibility.PrivateAdmission admitted,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeFletchlingGroundMotion(null,null,null,null,null,null);
        if(s==null||w==null||p==null||a==null||admitted==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing F042 native ground route custody");
        return new NativeFletchlingGroundMotion(s,w,p,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),NativeTeleportReceipt.exact());}
    private V position(){var p=actor.method_19538();return new V(p.field_1352,p.field_1351,p.field_1350);}
    private boolean live(Scope s,int t){return !closed&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()
        &&!actor.method_31481()&&actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null&&actor.field_13974.method_14257()==class_1934.field_9216
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor&&s!=null&&s.valid()
        &&s.world()==world&&s.player()==actor&&s.connection()==actor.field_13987&&s.account().equals(actor.method_5667())&&authority.current(s,world,actor,t)&&owned(s,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.HUNTER&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F042".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
    private void reset(){active=null;last=null;prior=null;route.invalidate();}
    boolean begin(Scope s,int t){
        if(busy||active!=null||!live(s,t))return false;busy=true;
        try{var state=correction.read(actor.field_13987);var here=position();if(!NativeTeleportReceipt.idle(state)||!route.begin(s,here,t))return false;
            active=s;last=here;clock=t;prior=state;return true;
        }catch(RuntimeException|LinkageError denied){reset();return false;}finally{busy=false;}}
    boolean advance(int t){
        if(server==null||!server.method_18854()||busy)return false;
        if(active==null||!live(active,t)||t!=clock+1){reset();return false;}busy=true;
        try{var state=correction.read(actor.field_13987);if(!NativeTeleportReceipt.sameIdle(prior,state)){reset();return false;}
            proof=authority.exact(active,actor,t);var here=position();
            if(proof==null||!active.same(proof.scope)||proof.tick!=t||!last.equals(proof.pre)||!here.equals(proof.post)||!proof.complete||!proof.allGround||!proof.noExternal
                ||!proof.collisionResolved||!live(active,t)||!NativeTeleportReceipt.sameIdle(state,correction.read(actor.field_13987))){reset();return false;}
            original=new Tick(active,proof.classifier,proof.before,proof.after,proof.input,t,proof.pre,proof.post,proof.kind,true,true,true,true,true,true);
            if(!route.advance(original)){reset();return false;}last=here;clock=t;prior=state;return true;
        }catch(RuntimeException|LinkageError denied){reset();return false;}finally{busy=false;original=null;proof=null;}}
    FletchlingGaleWings.Route read(Scope s,int earliest,int t){
        if(busy||active==null||!active.same(s)||!live(s,t)||t!=clock)return null;busy=true;
        try{return NativeTeleportReceipt.sameIdle(prior,correction.read(actor.field_13987))?route.read(s,position(),earliest,t):null;}
        catch(RuntimeException|LinkageError denied){reset();return null;}finally{busy=false;}}
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !closed&&server!=null&&server==s&&world==w&&actor==p;}
    void close(){if(server!=null&&server.method_18854()){closed=true;reset();route.close();}}
}
