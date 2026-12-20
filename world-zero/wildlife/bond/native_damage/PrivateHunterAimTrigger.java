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
import static origins.partybond.root.HunterAimPracticePermit.*;
import origins.partybond.root.PrivateHunterAimPracticeWriter.Intent;

/** OFF exact native reception of the staged private Vanilla /trigger command; no login provider or default hook installation. */
public final class PrivateHunterAimTrigger {
    private static final HunterRegistrationGate<PrivateHunterAimTrigger> SLOT=new HunterRegistrationGate<>();
    private static final String TRIGGER="owha_private";
    private static final String COOLDOWN_OBJECTIVE="owad_cool";
    private static volatile boolean transformedRegisterObserved;

    interface NativeAuthority extends PrivateHunterAimPracticeWriter.Independent {
        /** Out-of-band proof of the exact installed private mod/runtime, native authenticated admission and
         * this deployment's dormant legacy writers; never free approval from enabled scoreboard trigger. */
        boolean approvesInstalledTrigger(PrivateHunterAimPracticeWriter.Binding b,int t);
    }
    private final NativeAuthority authority;
    private final PrivateHunterAimPracticeWriter.Binding binding;
    private final class_269 board;
    private final class_266 trigger,cooldown;
    private final WarriorGuardInputWindow window;
    private PrivateHunterAimPracticeWriter writer;
    private Intent pending;private int pendingTick=-1;
    private volatile boolean closed;
    private boolean validating,working;

    private PrivateHunterAimTrigger(NativeAuthority a,PrivateHunterAimPracticeWriter.Binding b,class_269 board,class_266 o,class_266 c){
        authority=a;binding=b;this.board=board;trigger=o;cooldown=c;
        window=new WarriorGuardInputWindow(board,o,b.actor(),b.world(),b.session(),b.tick());
    }

    /** Only the isolated mixin calls this at normal return from TriggerCommand.register. Does not arm anything. */
    public static void observedVanillaRegistration(){transformedRegisterObserved=true;}

    static PrivateHunterAimTrigger arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 p,class_1308 anchor,NativeAuthority a){
        if(!requested||!transformedRegisterObserved||s==null||w==null||p==null||anchor==null||a==null
            ||!s.method_18854()||!SLOT.free())return null;
        // The status writer performs all private loopback/config/client/score proofs before this class writes a trigger objective.
        Provision staging=new Provision();
        var nativeWriter=PrivateHunterAimPracticeWriter.arm(true,s,w,p,anchor,a,staging);
        if(nativeWriter==null)return null;
        PrivateHunterAimTrigger candidate=null;
        class_266 created=null;
        var board=s.method_3845();
        try{
            int t=s.method_3780();var b=a.fresh(s,w,p,anchor,t);var c=board.method_1170(COOLDOWN_OBJECTIVE);
            if(b==null||b.s()!=s||b.world()!=w||b.actor()!=p||b.connection()!=p.field_13987||b.dummy()!=anchor
                ||b.tick()!=t||!b.lease().valid()||b.deployment()==null||b.deployment().equals(new UUID(0,0))||c==null
                ||c.method_1116()!=class_274.field_1468||board.method_1170(TRIGGER)!=null
                ||!a.approvesInstalledTrigger(b,t)||!PrivateHunterAimPracticeWriter.scopeForTrigger(b))return null;
            created=board.method_1168(TRIGGER,class_274.field_1462,class_2561.method_43470("Private Hunter Aim"),
                                    class_274.class_275.field_1472,false,null);
            candidate=new PrivateHunterAimTrigger(a,b,board,created,c);
            candidate.writer=nativeWriter;staging.owner=candidate;
            var exact=candidate;
            if(SLOT.arm(b.lease(),exact,exact::valid,PrivateHunterAimTrigger::register))return candidate;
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
        ServerTickEvents.END_SERVER_TICK.register(PrivateHunterAimTrigger::end);
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivateHunterAimTrigger::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivateHunterAimTrigger::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivateHunterAimTrigger::stop);
    }
    private boolean valid(){
        var b=binding;var s=b.s();
        if(closed||validating||!s.method_18854()||s.method_3845()!=board||board.method_1170(TRIGGER)!=trigger
           ||board.method_1170(COOLDOWN_OBJECTIVE)!=cooldown)return false;
        final int t=s.method_3780();
        validating=true;
        try{
            var now=authority.fresh(s,b.world(),b.actor(),b.dummy(),t);
            return b.same(now)&&now.tick()==t&&authority.approvesInstalledTrigger(now,t)
                &&b.actor().field_13987==b.connection()&&b.actor().method_5805()&&!b.actor().method_31481()
                &&s.method_3760().method_14602(b.actor().method_5667())==b.actor()
                &&PrivateHunterAimPracticeWriter.scopeForTrigger(b)
                &&s.method_3780()==t&&board.method_1170(TRIGGER)==trigger&&board.method_1170(COOLDOWN_OBJECTIVE)==cooldown;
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
        var b=binding;var s=b.s();var p=b.actor();
        if(working||validating||!s.method_18854()||context==null||context.method_9211()!=s||context.method_9225()!=b.world()
            ||context.method_9228()!=p||context.method_9259(2)||!Objects.equals(context.method_9214(),p.method_5820())
            ||!Objects.equals(context.method_9222(),p.method_19538())||!SLOT.owns(this))return;
        working=true;
        try{
            int t=s.method_3780();
            if(!valid()||!SLOT.owns(this)||s.method_3780()!=t||pending!=null)return;
            var ledger=PrivateHunterAimPracticeWriter.exactLedger(b);
            if(ledger==null)return;
            var nativeRead=board.method_55430(p,trigger);
            boolean requestExists=nativeRead!=null&&nativeRead.method_1131()&&nativeRead.method_55397()==1;
            // Lock/reset existing row only. The Mixin is the receipt; a forged score or unobserved /trigger add cannot cast.
            if(!requestExists)return;
            long ordinal=window.accept(new WarriorGuardInputWindow.Request(board,trigger,context.method_9228(),p,b.world(),b.session(),
                value,returned,nativeRead.method_1131(),true,true,t),cooldown(),true);
            if(ordinal<0)return;
            var input=board.method_1180(p,trigger);input.method_55418();input.method_55410(0);
            if(cooldown()!=0||!valid()||!SLOT.owns(this)||s.method_3780()!=t
               ||!ledger.equals(PrivateHunterAimPracticeWriter.exactLedger(b)))return;
            pendingTick=t;pending=new Intent(new Object(),b.session(),b.audit(),ordinal,t,ledger,true,true);
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }

    private static final class Provision implements PrivateHunterAimPracticeWriter.Practice{
        PrivateHunterAimTrigger owner;
        @Override public Intent exact(PrivateHunterAimPracticeWriter.Binding b,int t){
            var c=owner;
            if(c==null||!SLOT.owns(c)||!c.binding.same(b)||!c.valid())return null;
            var cast=c.pending;
            return SLOT.owns(c)&&cast!=null&&cast.tick()==t&&c.pendingTick==t&&c.cooldown()==0
                &&cast.matches(b.session(),b.audit(),t,PrivateHunterAimPracticeWriter.exactLedger(b))?cast:null;
        }
        @Override public void acknowledged(PrivateHunterAimPracticeWriter.Binding b,Intent former,Status result){
            var c=owner;
            if(c!=null&&c.binding.same(b)&&c.pending==former)c.pending=null;
        }
    }
    private static void end(MinecraftServer s){
        var c=SLOT.owner();if(c!=null&&c.binding.s()==s)c.tick();
    }
    private void tick(){
        var b=binding;var s=b.s();if(working||validating||!s.method_18854())return;
        working=true;
        try{
            if(!valid()||!SLOT.owns(this)){retire(SLOT.retire(this));return;}
            int t=s.method_3780();
            if(pending!=null&&pending.tick()<t)pending=null;
            int old=cooldown();
            if(old<0||old>COOLDOWN){retire(SLOT.retire(this));return;}
            var input=board.method_1180(b.actor(),trigger);input.method_55410(0);
            if(old==0&&pending==null)input.method_55417();else input.method_55418();
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }
    private static void unload(class_1297 e,class_3218 w){retire(SLOT.leaveWorld(w,e));}
    private static void disconnect(class_3244 h,MinecraftServer s){retire(SLOT.disconnect(s,h));}
    private static void stop(MinecraftServer s){retire(SLOT.stop(s));}
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivateHunterAimTrigger c){
        if(c!=null)c.cleanup();
    }
    private void cleanup(){
        closed=true;window.close();if(writer!=null)writer.disarm();
        if(binding.s().method_18854()&&board.method_1170(TRIGGER)==trigger){
            board.method_1155(binding.actor(),trigger);
            if(board.method_1184(trigger).isEmpty())board.method_1194(trigger);
        }
    }
}