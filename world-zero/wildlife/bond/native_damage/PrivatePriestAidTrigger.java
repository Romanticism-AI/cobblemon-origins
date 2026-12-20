package origins.partybond.root;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Objects;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.class_1297;
import net.minecraft.class_2168;
import net.minecraft.class_2561;
import net.minecraft.class_266;
import net.minecraft.class_269;
import net.minecraft.class_274;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivatePriestShelterAftercareWriter.*;

/** OFF isolated Priest trigger input; staged Mixin only records normal completion from Vanilla SET. */
public final class PrivatePriestAidTrigger{
    private static final HunterRegistrationGate<PrivatePriestAidTrigger> SLOT=new HunterRegistrationGate<>();
    private static final String TRIGGER="owpi_private";
    private static volatile boolean vanillaTransformWitness;
    record Seat(class_3222 actor,class_3244 handler,Object authenticationSession,boolean verifiedNativeEnrolled,int tick){
        PriestAidInputWindow.Seat toInput(boolean caster){return new PriestAidInputWindow.Seat(actor,handler,authenticationSession,caster);}
    }
    interface RosterAuthority extends Independent {
        /** Returns ONLY independently authenticated/opted-in non-Priests in this exact private deployment. */
        List<Seat> currentEnrolledVolunteers(Bind b,int tick);
        boolean approvesInstalledPrivateTrigger(Bind b,int tick);
    }
    private final Bind b;private final RosterAuthority authority;
    private final class_269 board;private final class_266 objective,cooldown;
    private final PriestAidInputWindow window;
    private final IdentityHashMap<class_3222,Boolean> touched=new IdentityHashMap<>();
    private final PriestAidInputWindow.Seat casterSeat;
    private PrivatePriestShelterAftercareWriter writer;
    private NativeChoice acceptedChoice;
    private Object acceptedOperation;
    private volatile boolean closed;private boolean checking,busy;
    private PrivatePriestAidTrigger(Bind b,RosterAuthority a,class_269 board,class_266 objective,class_266 cooldown){
        this.b=b;authority=a;this.board=board;this.objective=objective;this.cooldown=cooldown;
        casterSeat=new PriestAidInputWindow.Seat(b.caster(),b.casterHandler(),b.casterSession(),true);
        window=new PriestAidInputWindow(board,objective,casterSeat);
    }
    /** Called only from the staged Vanilla TriggerCommand registration observer. Does not publish any scope. */
    public static void observedVanillaRegistration(){vanillaTransformWitness=true;}
    static PrivatePriestAidTrigger arm(boolean request,MinecraftServer s,class_3218 world,class_3222 caster,class_3222 originalTarget,
                                      RosterAuthority authority){
        if(!request||!vanillaTransformWitness||s==null||world==null||caster==null||originalTarget==null||authority==null
            ||!s.method_18854()||!SLOT.free())return null;
        var p=new Provision();var nativeWriter=PrivatePriestShelterAftercareWriter.arm(true,s,world,caster,originalTarget,authority,p);
        if(nativeWriter==null)return null;
        var board=s.method_3845();class_266 created=null;PrivatePriestAidTrigger candidate=null;
        try{
            int t=s.method_3780();var b=authority.exact(s,world,caster,originalTarget,t);
            var cd=board.method_1170("owpy_cool");
            if(b==null||b.server()!=s||b.world()!=world||b.caster()!=caster||b.target()!=originalTarget||b.tick()!=t
                ||!b.lease().valid()||b.casterHandler()!=caster.field_13987||b.targetHandler()!=originalTarget.field_13987
                ||b.targetSession()==null||b.targetSession()==b.casterSession()||b.deployment()==null||b.deployment().equals(new UUID(0,0))
                ||cd==null||cd.method_1116()!=class_274.field_1468||board.method_1170(TRIGGER)!=null
                ||!authority.approvesInstalledPrivateTrigger(b,t)||!scopeForTrigger(b,caster,b.casterHandler(),true))return null;
            created=board.method_1168(TRIGGER,class_274.field_1462,class_2561.method_43470("Private Priest Aid"),
                                    class_274.class_275.field_1472,false,null);
            candidate=new PrivatePriestAidTrigger(b,authority,board,created,cd);candidate.writer=nativeWriter;p.owner=candidate;
            var ready=candidate;
            if(SLOT.arm(b.lease(),ready,()->ready.roster(s.method_3780())!=null,PrivatePriestAidTrigger::register))return candidate;
            return null;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{
            if(candidate==null||!SLOT.owns(candidate)){
                nativeWriter.disarm();
                if(candidate!=null)candidate.clean();
                else if(created!=null&&board.method_1170(TRIGGER)==created&&board.method_1184(created).isEmpty())board.method_1194(created);
            }
        }
    }
    private static void register(){
        ServerTickEvents.END_SERVER_TICK.register(PrivatePriestAidTrigger::end);
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivatePriestAidTrigger::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivatePriestAidTrigger::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivatePriestAidTrigger::stop);
    }
    private List<Seat> roster(int tick){
        var s=b.server();
        if(closed||checking||!s.method_18854()||s.method_3780()!=tick||s.method_3845()!=board
            ||board.method_1170(TRIGGER)!=objective||board.method_1170("owpy_cool")!=cooldown)return null;
        checking=true;
        try{
            var now=authority.exact(s,b.world(),b.caster(),b.target(),tick);
            if(!b.exact(now)||now.tick()!=tick||!authority.approvesInstalledPrivateTrigger(now,tick)
                ||!scopeForTrigger(b,b.caster(),b.casterHandler(),true))return null;
            List<Seat> r=authority.currentEnrolledVolunteers(now,tick);
            if(r==null||r.isEmpty()||r.size()>4)return null;
            var seen=new IdentityHashMap<class_3222,Boolean>();var sessions=new IdentityHashMap<Object,Boolean>();
            sessions.put(b.casterSession(),true);boolean selected=false;
            for(var x:r){
                if(x==null||x.actor==null||x.actor==b.caster()||x.handler==null||x.authenticationSession==null||x.tick!=tick
                    ||!x.verifiedNativeEnrolled||seen.put(x.actor,true)!=null||sessions.put(x.authenticationSession,true)!=null||!scopeForTrigger(b,x.actor,x.handler,false))return null;
                if(x.actor==b.target()){
                    if(x.handler!=b.targetHandler()||x.authenticationSession!=b.targetSession())return null;
                    selected=true;
                }
            }
            return selected&&s.method_3780()==tick?List.copyOf(r):null;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{checking=false;}
    }
    private static Seat find(List<Seat> roster,class_3222 p){
        if(roster!=null)for(var x:roster)if(x.actor==p)return x;
        return null;
    }
    private int cooldown(){
        var row=board.method_55430(b.caster(),cooldown);
        return row==null?0:row.method_55397();
    }
    public static void observedVanillaSet(class_2168 ctx,class_3222 actor,class_266 o,int requested,int actual){
        var ready=SLOT.owner();if(ready!=null&&o==ready.objective)ready.receive(ctx,actor,requested,actual);
    }
    private void receive(class_2168 ctx,class_3222 actor,int code,int actual){
        var s=b.server();
        if(busy||checking||ctx==null||actor==null||!s.method_18854()||ctx.method_9211()!=s||ctx.method_9225()!=b.world()
            ||ctx.method_9228()!=actor||ctx.method_9259(2)||!Objects.equals(ctx.method_9214(),actor.method_5820())
            ||!Objects.equals(ctx.method_9222(),actor.method_19538())||!SLOT.owns(this)||!touched.containsKey(actor))return;
        busy=true;
        try{
            int t=s.method_3780();var roster=roster(t);if(roster==null||!SLOT.owns(this)||s.method_3780()!=t)return;
            var choice=code==3?PrivatePriestShelterAftercareWriter.exactChoice(b):null;
            if(code==3&&choice==null)return;
            var x=find(roster,actor);
            var seat=actor==b.caster()?casterSeat:x==null?null:x.toInput(false);
            var row=board.method_55430(actor,objective);
            if(seat==null||row==null||!row.method_1131()||row.method_55397()!=code)return;
            if(window.accept(new PriestAidInputWindow.Input(board,objective,seat,ctx.method_9228(),code,actual,
                  true,true,true,t),true,cooldown())){
                if(code==3){var cast=window.pending(t);acceptedChoice=choice;acceptedOperation=cast==null?null:cast.operation();}
                var command=board.method_1180(actor,objective);
                command.method_55418();command.method_55410(0);
            }
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{busy=false;}
    }
    private static final class Provision implements Practice{
        PrivatePriestAidTrigger owner;
        @Override public Accepted cast(Bind b,int t){
            var c=owner;
            if(c==null||!SLOT.owns(c)||!c.b.exact(b)||c.roster(t)==null||c.cooldown()!=0)return null;
            var cast=c.window.pending(t);
            var choice=c.acceptedChoice;
            return !SLOT.owns(c)||cast==null||choice==null||cast.operation()!=c.acceptedOperation
                ||!choice.equals(PrivatePriestShelterAftercareWriter.exactChoice(b))?null:
                new Accepted(cast.operation(),b.authority(),b.casterSession(),cast.serial(),t,choice.level(),choice.choice(),true,true);
        }
        @Override public Consent liveConsent(Bind b,class_3222 target,int t){
            var c=owner;
            if(c==null||!SLOT.owns(c)||!c.b.exact(b))return null;
            var seat=find(c.roster(t),target);
            if(seat==null)return null;
            var a=c.window.opted(seat.toInput(false),t);
            return a==null?null:new Consent(target,seat.handler,seat.authenticationSession,a.token(),a.expires(),t,true,true);
        }
        @Override public boolean priorWithdrawalsSettled(Bind b,int t){
            var c=owner;
            // This adapter captures commands synchronously while they are processed, and the writer
            // calls this only in exact END_SERVER_TICK. There is no deferred/queued consent writer.
            return c!=null&&SLOT.owns(c)&&c.b.exact(b)&&c.roster(t)!=null;
        }
        @Override public void acknowledged(Bind b,Accepted a,PriestAidPermit.Outcome result){
            var c=owner;if(c!=null&&c.b.exact(b)&&c.acceptedOperation==a.op()){
                c.acceptedChoice=null;c.acceptedOperation=null;c.window.acknowledged(a.op());
            }
        }
    }
    private static void end(MinecraftServer s){
        var c=SLOT.owner();if(c!=null&&c.b.server()==s)c.tick();
    }
    private void tick(){
        if(busy||checking||!b.server().method_18854())return;
        busy=true;
        try{
            int t=b.server().method_3780();var r=roster(t);
            if(r==null||!SLOT.owns(this)||cooldown()<0||cooldown()>PriestAidPermit.RECOVERY_TICKS){retire(SLOT.retire(this));return;}
            if(window.pending(t)==null){acceptedChoice=null;acceptedOperation=null;}
            for(var actor:List.copyOf(touched.keySet()))if(actor!=b.caster()&&find(r,actor)==null){
                board.method_1155(actor,objective);touched.remove(actor);window.retireSeat(actor);
            }
            prime(b.caster(),cooldown()==0);
            for(var x:r)prime(x.actor,true);
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{busy=false;}
    }
    private void prime(class_3222 actor,boolean enabled){
        var row=board.method_1180(actor,objective);row.method_55410(0);
        if(enabled)row.method_55417();else row.method_55418();
        touched.put(actor,true);
    }
    private static void unload(class_1297 e,class_3218 w){
        var c=SLOT.owner();if(c!=null&&c.b.world()==w&&c.touched.containsKey(e))retire(SLOT.retire(c));
    }
    private static void disconnect(class_3244 h,MinecraftServer s){
        var c=SLOT.owner();
        if(c!=null&&c.b.server()==s&&(h==c.b.targetHandler()||h==c.b.casterHandler()
            ||c.touched.keySet().stream().anyMatch(p->p.field_13987==h)))retire(SLOT.retire(c));
    }
    private static void stop(MinecraftServer s){retire(SLOT.stop(s));}
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivatePriestAidTrigger c){if(c!=null)c.clean();}
    private void clean(){
        closed=true;window.close();if(writer!=null)writer.disarm();
        if(!b.server().method_18854()||board.method_1170(TRIGGER)!=objective)return;
        for(var actor:touched.keySet())board.method_1155(actor,objective);
        if(board.method_1184(objective).isEmpty())board.method_1194(objective);
        touched.clear();
    }
}
