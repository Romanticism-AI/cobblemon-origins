package origins.partybond.root;

import java.util.Objects;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.class_1297;
import net.minecraft.class_1308;
import net.minecraft.class_2168;
import net.minecraft.class_2561;
import net.minecraft.class_266;
import net.minecraft.class_269;
import net.minecraft.class_274;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.WarriorBracedGuardPermit.*;

/** OFF exact native reception of the staged private Vanilla /trigger command; no login provider or default hook installation. */
public final class PrivateWarriorGuardTrigger {
    private static final HunterRegistrationGate<PrivateWarriorGuardTrigger> SLOT=new HunterRegistrationGate<>();
    private static final String TRIGGER="owbg_private";
    private static final String COOLDOWN="owad_cool";
    private static volatile boolean transformedRegisterObserved;

    interface NativeAuthority extends PrivateWarriorBracedGuardWriter.IndependentAdmission {
        /** Out-of-band proof of the exact installed private mod/runtime, native authenticated admission and
         * this deployment's dormant legacy writers; never free approval from enabled scoreboard trigger. */
        boolean approvesInstalledTrigger(PrivateWarriorBracedGuardWriter.Binding b,int t);
    }
    private final NativeAuthority authority;
    private final PrivateWarriorBracedGuardWriter.Binding binding;
    private final class_269 board;
    private final class_266 trigger,cooldown;
    private final WarriorGuardInputWindow window;
    private PrivateWarriorBracedGuardWriter writer;
    private Cast pending;
    private volatile boolean closed;
    private boolean validating,working;

    private PrivateWarriorGuardTrigger(NativeAuthority a,PrivateWarriorBracedGuardWriter.Binding b,class_269 board,class_266 o,class_266 c){
        authority=a;binding=b;this.board=board;trigger=o;cooldown=c;
        window=new WarriorGuardInputWindow(board,o,b.actor(),b.world(),b.session(),b.tick());
    }

    /** Only the isolated mixin calls this at normal return from TriggerCommand.register. Does not arm anything. */
    public static void observedVanillaCommandRegistration(){transformedRegisterObserved=true;}

    static PrivateWarriorGuardTrigger arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 p,class_1308 anchor,NativeAuthority a){
        if(!requested||!transformedRegisterObserved||s==null||w==null||p==null||anchor==null||a==null
            ||!s.method_18854()||!SLOT.free())return null;
        // The status writer performs all private loopback/config/client/score proofs before this class writes a trigger objective.
        Provision staging=new Provision();
        var nativeWriter=PrivateWarriorBracedGuardWriter.arm(true,s,w,p,anchor,a,staging);
        if(nativeWriter==null)return null;
        PrivateWarriorGuardTrigger candidate=null;
        class_266 created=null;
        var board=s.method_3845();
        try{
            int t=s.method_3780();var b=a.current(s,w,p,anchor,t);var c=board.method_1170(COOLDOWN);
            if(b==null||b.server()!=s||b.world()!=w||b.actor()!=p||b.handler()!=p.field_13987||b.exactPracticeAnchor()!=anchor
                ||b.tick()!=t||!b.lease().valid()||b.deployment()==null||b.deployment().equals(new UUID(0,0))||c==null
                ||c.method_1116()!=class_274.field_1468||board.method_1170(TRIGGER)!=null
                ||!FrostpineGuardCourt.nativeCourt(w,p,anchor)||!a.approvesInstalledTrigger(b,t)
                ||PrivateWarriorBracedGuardWriter.exactBranch(s,p)==null)return null;
            created=board.method_1168(TRIGGER,class_274.field_1462,class_2561.method_43470("Private Front Guard"),
                                    class_274.class_275.field_1472,false,null);
            candidate=new PrivateWarriorGuardTrigger(a,b,board,created,c);
            candidate.writer=nativeWriter;staging.owner=candidate;
            var exact=candidate;
            if(SLOT.arm(b.lease(),exact,exact::valid,PrivateWarriorGuardTrigger::register))return candidate;
            return null;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{
            if(candidate==null||!SLOT.owns(candidate)){
                nativeWriter.disarm();
                if(candidate!=null)candidate.cleanup();
                else if(created!=null&&board.method_1170(TRIGGER)==created&&board.method_1184(created).isEmpty())board.method_1194(created);
            }
        }
    }
    private static void register(){
        ServerTickEvents.END_SERVER_TICK.register(PrivateWarriorGuardTrigger::end);
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivateWarriorGuardTrigger::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivateWarriorGuardTrigger::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivateWarriorGuardTrigger::stop);
    }
    private boolean valid(){
        var b=binding;var s=b.server();
        if(closed||validating||!s.method_18854()||s.method_3845()!=board||board.method_1170(TRIGGER)!=trigger
           ||board.method_1170(COOLDOWN)!=cooldown)return false;
        final int t=s.method_3780();
        validating=true;
        try{
            var now=authority.current(s,b.world(),b.actor(),b.exactPracticeAnchor(),t);
            return b.same(now)&&now.tick()==t&&authority.approvesInstalledTrigger(now,t)
                &&b.actor().field_13987==b.handler()&&b.actor().method_5805()&&!b.actor().method_31481()
                &&s.method_3760().method_14602(b.actor().method_5667())==b.actor()
                &&FrostpineGuardCourt.nativeCourt(b.world(),b.actor(),b.exactPracticeAnchor())
                &&PrivateWarriorBracedGuardWriter.exactBranch(s,b.actor())!=null
                &&s.method_3780()==t&&board.method_1170(TRIGGER)==trigger&&board.method_1170(COOLDOWN)==cooldown;
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{validating=false;}
    }
    private int cooldown(){
        var score=board.method_55430(binding.actor(),cooldown);
        return score==null?0:score.method_55397();
    }

    /** Only receives normal RETURN of the exact pinned TriggerCommand SET overload. */
    public static void observedVanillaSet(class_2168 context,class_3222 exact,class_266 objective,int requested,int returned){
        var c=SLOT.owner();
        if(c!=null&&objective==c.trigger&&exact==c.binding.actor())c.receive(context,requested,returned);
    }
    private void receive(class_2168 context,int value,int returned){
        var b=binding;var s=b.server();var p=b.actor();
        if(working||validating||!s.method_18854()||context==null||context.method_9211()!=s||context.method_9225()!=b.world()
            ||context.method_9228()!=p||context.method_9259(2)||!Objects.equals(context.method_9214(),p.method_5820())
            ||!Objects.equals(context.method_9222(),p.method_19538())||!SLOT.owns(this))return;
        working=true;
        try{
            int t=s.method_3780();
            if(!valid()||!SLOT.owns(this)||pending!=null||s.method_3780()!=t)return;
            var branch=PrivateWarriorBracedGuardWriter.exactBranch(s,p);
            var nativeRead=board.method_55430(p,trigger);
            boolean requestExists=nativeRead!=null&&nativeRead.method_1131()&&nativeRead.method_55397()==1;
            // Lock/reset existing row only. The Mixin is the receipt; a forged score or unobserved /trigger add cannot cast.
            if(!requestExists||branch==null)return;
            long ordinal=window.accept(new WarriorGuardInputWindow.Request(board,trigger,context.method_9228(),p,b.world(),b.session(),
                value,returned,nativeRead.method_1131(),true,true,t),cooldown(),true);
            if(ordinal<0)return;
            var input=board.method_1180(p,trigger);input.method_55418();input.method_55410(0);
            // Retain the original canonical 180t countdown; old drill/talent writers are proved dormant.
            if(!SLOT.owns(this)||board.method_1170(COOLDOWN)!=cooldown||cooldown()!=0)return;
            var cd=board.method_1180(p,cooldown);cd.method_55410(ORIGINAL_RECOVERY_TICKS);
            if(cooldown()!=ORIGINAL_RECOVERY_TICKS||!valid()||!SLOT.owns(this)||!branch.equals(PrivateWarriorBracedGuardWriter.exactBranch(s,p)))return;
            pending=new Cast(b.world(),p,b.handler(),b.session(),b.authorization(),new Object(),ordinal,t,
                             1,branch.level(),branch.choice(),ORIGINAL_RECOVERY_TICKS,true,true);
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }

    private static final class Provision implements PrivateWarriorBracedGuardWriter.AcceptedCastSource{
        PrivateWarriorGuardTrigger owner;
        @Override public Cast exact(PrivateWarriorBracedGuardWriter.Binding b,int t){
            var c=owner;
            if(c==null||!SLOT.owns(c)||!c.binding.same(b)||!c.valid())return null;
            var cast=c.pending;
            return SLOT.owns(c)&&cast!=null&&cast.tick()==t&&c.cooldown()==ORIGINAL_RECOVERY_TICKS?cast:null;
        }
        @Override public void acknowledged(PrivateWarriorBracedGuardWriter.Binding b,Cast former,Result result){
            var c=owner;
            if(c!=null&&c.binding.same(b))c.settleRecovery(former,result);
        }
    }
    private void settleRecovery(Cast former,Result result){
        var b=binding;var s=b.server();
        if(working||validating||closed||former==null||pending!=former||!s.method_18854()||!SLOT.owns(this))return;
        working=true;
        try{
            // Clear before a second authority consultation, so an observer or stale result cannot shorten twice.
            pending=null;
            int next=after(former,result);
            if(next==ORIGINAL_RECOVERY_TICKS)return;
            if(former.tick()!=s.method_3780()||!valid()||!SLOT.owns(this)||cooldown()!=ORIGINAL_RECOVERY_TICKS
               ||s.method_3780()!=former.tick())return;
            var branch=PrivateWarriorBracedGuardWriter.exactBranch(s,b.actor());
            if(branch==null||branch.level()!=former.level()||branch.choice()!=former.choice())return;
            board.method_1180(b.actor(),cooldown).method_55410(next);
            if(cooldown()!=next)retire(SLOT.retire(this));
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }
    private static void end(MinecraftServer s){
        var c=SLOT.owner();if(c!=null&&c.binding.server()==s)c.tick();
    }
    private void tick(){
        var b=binding;var s=b.server();if(working||validating||!s.method_18854())return;
        working=true;
        try{
            if(!valid()||!SLOT.owns(this)){retire(SLOT.retire(this));return;}
            int t=s.method_3780();
            if(pending!=null&&pending.tick()<t)pending=null;
            int old=cooldown();
            if(old<0||old>ORIGINAL_RECOVERY_TICKS){retire(SLOT.retire(this));return;}
            int left=window.decrement(t,old);
            if(left!=old)board.method_1180(b.actor(),cooldown).method_55410(left);
            var input=board.method_1180(b.actor(),trigger);input.method_55410(0);
            if(left==0&&pending==null)input.method_55417();else input.method_55418();
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }
    private static void unload(class_1297 e,class_3218 w){retire(SLOT.leaveWorld(w,e));}
    private static void disconnect(class_3244 h,MinecraftServer s){retire(SLOT.disconnect(s,h));}
    private static void stop(MinecraftServer s){retire(SLOT.stop(s));}
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivateWarriorGuardTrigger c){
        if(c!=null)c.cleanup();
    }
    private void cleanup(){
        closed=true;window.close();if(writer!=null)writer.disarm();
        if(binding.server().method_18854()&&board.method_1170(TRIGGER)==trigger){
            board.method_1155(binding.actor(),trigger);
            if(board.method_1184(trigger).isEmpty())board.method_1194(trigger);
        }
    }
}
