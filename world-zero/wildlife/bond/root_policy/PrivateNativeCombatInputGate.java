package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF native accepted server-input staging. No login bypass, network listener, synthetic accepted action, automatic scheduler callback or registration. */
final class PrivateNativeCombatInputGate {
    interface Authority{
        /** Exact independently authenticated connection session, earned role/profile, uninterrupted life/room and active bond. */
        Scope current(MinecraftServer server,class_3218 world,class_3222 actor,int tick);
        /** The exact admitted native server event, resolved independently; never synthesize from packet, item name or a client action id. */
        Request accepted(Scope scope,Object nativeEvent,int tick);
        /** Same immutable accepted event, phase and exact due tick from independent scheduler/encounter owner. */
        boolean stillAccepted(Scope scope,Request request,Phase phase,int tick);
        /** Separate provisional role proof; selectable class scoreboard is not a Guardian authorization. */
        boolean reservedGuardian(Scope scope,int tick);
        /** Existing trusted exclusive gate lease; only one gate identity may be current for a native connection/session. */
        boolean exclusiveGate(Scope scope,Object gateIdentity,int tick);
    }
    private interface Binding{boolean current(MinecraftServer s,class_3218 w,class_3222 a);}
    private interface Execute{Effect run(Cue cue,Phase phase,int tick);}
    private static final class BoundHandler implements Handler{
        private final Skill skill;private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
        private final Binding binding;private final Execute execute;private final Runnable retirement;
        BoundHandler(Skill sk,MinecraftServer s,class_3218 w,class_3222 a,Binding b,Execute e,Runnable r){
            skill=sk;server=s;world=w;actor=a;binding=b;execute=e;retirement=r;
        }
        boolean bound(MinecraftServer s,class_3218 w,class_3222 a){return server==s&&world==w&&actor==a&&binding.current(s,w,a);}
        public Skill skill(){return skill;}
        public Effect execute(Cue cue,Phase phase,int tick){
            if(!bound(server,world,actor))return Effect.UNKNOWN;
            return execute.run(cue,phase,tick);
        }
        public void cancel(){retirement.run();}
    }
    private static Handler bind(Skill sk,MinecraftServer s,class_3218 w,class_3222 a,Binding b,Execute e,Runnable r){
        if(s==null||w==null||a==null||!s.method_18854()||!b.current(s,w,a))throw new IllegalArgumentException("exact private input controller binding");
        return new BoundHandler(sk,s,w,a,b,e,r);
    }
    static Handler suckerPunch(MinecraftServer s,class_3218 w,class_3222 a,NativeRattataSuckerPunch c){
        if(c==null)throw new IllegalArgumentException("missing Sucker Punch");
        return bind(Skill.SUCKER_PUNCH,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            // The controller must still receive the native original admitted action, not a scheduler-created alias.
            var result=c.cast(cue.request().nativeAcceptedEvent(),t);
            return result==RattataSuckerPunch.Outcome.HIT?Effect.APPLIED:result==RattataSuckerPunch.Outcome.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler wicklight(MinecraftServer s,class_3218 w,class_3222 a,NativeLitwickWicklight c){
        if(c==null)throw new IllegalArgumentException("missing Wicklight");
        return bind(Skill.WICKLIGHT,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.cast(cue,t,p==Phase.START?LitwickWicklight.Step.AIM:LitwickWicklight.Step.FINISH).state();
            if(p==Phase.START&&result==LitwickWicklight.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==LitwickWicklight.State.PLACED)return Effect.APPLIED;
            return result==LitwickWicklight.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler astonish(MinecraftServer s,class_3218 w,class_3222 a,NativeMisdreavusAstonish c){
        if(c==null)throw new IllegalArgumentException("missing Astonish");
        return bind(Skill.ASTONISH,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            var result=c.strike(cue.request().nativeAcceptedEvent(),t).state();
            return result==MisdreavusAstonish.State.SETTLED?Effect.APPLIED:
                result==MisdreavusAstonish.State.UNKNOWN||result==MisdreavusAstonish.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler raltsWard(MinecraftServer s,class_3218 w,class_3222 a,NativeRaltsWard c){
        if(c==null)throw new IllegalArgumentException("missing Ralts ward");
        return bind(Skill.RALTS_WARD,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.update(cue,t,p==Phase.START?RaltsEmpathicWard.Step.WARD_AIM:RaltsEmpathicWard.Step.WARD_FINISH).state();
            if(p==Phase.START&&result==RaltsEmpathicWard.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==RaltsEmpathicWard.State.SHIELDED)return Effect.APPLIED;
            if(p==Phase.FINISH&&result==RaltsEmpathicWard.State.KEPT)return Effect.NO_CHANGE;
            return result==RaltsEmpathicWard.State.UNKNOWN||result==RaltsEmpathicWard.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shellGuard(MinecraftServer s,class_3218 w,class_3222 a,NativeOshawottShellDuel c){
        if(c==null)throw new IllegalArgumentException("missing Shell Guard");
        return bind(Skill.SHELL_GUARD,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            var result=c.arm(cue,t).state();
            return result==OshawottShellDuel.State.ARMED?Effect.APPLIED:result==OshawottShellDuel.State.UNKNOWN||result==OshawottShellDuel.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler tideSlide(MinecraftServer s,class_3218 w,class_3222 a,NativePiplupTideSlideWriter c){
        if(c==null)throw new IllegalArgumentException("missing Tide Slide");
        return bind(Skill.TIDE_SLIDE,s,w,a,c::boundTo,(cue,p,t)->{
            var input=switch(cue.request().direction()){case LEFT->TideSlidePolicy.Input.LEFT;case RIGHT->TideSlidePolicy.Input.RIGHT;
                case BACK->TideSlidePolicy.Input.BACK;case NONE->null;};
            if(input==null)return Effect.REFUSED;
            var result=p==Phase.START?c.begin(cue,t,input):c.finish(cue,t);
            if(p==Phase.START&&result==TideSlidePolicy.Result.CASTING)return Effect.STARTED;
            if(p==Phase.FINISH&&result==TideSlidePolicy.Result.MOVED)return Effect.APPLIED;
            return result==TideSlidePolicy.Result.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler braveStance(MinecraftServer s,class_3218 w,class_3222 a,NativeRuffletBraveStance c){
        if(c==null)throw new IllegalArgumentException("missing Brave Stance");
        return bind(Skill.BRAVE_STANCE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START)return Effect.REFUSED;
            var result=c.arm(cue,t);return result==RuffletBraveStance.Arm.ARMED?Effect.APPLIED:result==RuffletBraveStance.Arm.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler divingRescue(MinecraftServer s,class_3218 w,class_3222 a,NativeSeelDivingRescue c){
        if(c==null)throw new IllegalArgumentException("missing Diving Rescue");
        return bind(Skill.DIVING_RESCUE,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.cast(cue,t,p==Phase.START?SeelDivingRescue.Step.AIM:SeelDivingRescue.Step.FINISH).status();
            if(p==Phase.START&&result==SeelDivingRescue.Status.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==SeelDivingRescue.Status.RESCUED)return Effect.APPLIED;
            if(p==Phase.FINISH&&result==SeelDivingRescue.Status.EMPTY)return Effect.NO_CHANGE;
            return result==SeelDivingRescue.Status.OFF||result==SeelDivingRescue.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler cherubiFruit(MinecraftServer s,class_3218 w,class_3222 a,NativeCherubiFruitMend c){
        if(c==null)throw new IllegalArgumentException("missing F066 exact Fruit Mend");
        return bind(Skill.CHERUBI_FRUIT_MEND,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCherubiFruitMend.Step.AIM:NativeCherubiFruitMend.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeCherubiFruitMend.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCherubiFruitMend.State.HEALED)return Effect.APPLIED;
            return r.state()==NativeCherubiFruitMend.State.OFF||r.state()==NativeCherubiFruitMend.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler deinoBite(MinecraftServer s,class_3218 w,class_3222 a,NativeDeinoBite c,NativeDeinoBite.Skill ability,boolean fast){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F068 exact Bite");
        var skill=switch(ability){case PROBE->fast?Skill.DEINO_PROBE_READ:Skill.DEINO_PROBE_BASE;case CLAMP->fast?Skill.DEINO_CLAMP_READ:Skill.DEINO_CLAMP_BASE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeDeinoBite.Step.AIM:NativeDeinoBite.Step.FINISH,ability,fast);
            if(p==Phase.START&&r.state()==NativeDeinoBite.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeDeinoBite.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeDeinoBite.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeDeinoBite.State.OFF||r.state()==NativeDeinoBite.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler charmanderHeat(MinecraftServer s,class_3218 w,class_3222 a,NativeCharmanderHeat c,NativeCharmanderHeat.Skill ability,boolean hot){
        if(c==null||ability==null||hot&&(ability!=NativeCharmanderHeat.Skill.EMBER&&ability!=NativeCharmanderHeat.Skill.FIRELINE))throw new IllegalArgumentException("missing F065 actual Heat");
        var skill=switch(ability){case EMBER->hot?Skill.CHARMANDER_EMBER_HOT:Skill.CHARMANDER_EMBER_BASE;case FIRELINE->hot?Skill.CHARMANDER_FIRELINE_HOT:Skill.CHARMANDER_FIRELINE_BASE;case VENT->Skill.CHARMANDER_HEAT_VENT;case TAILFLARE->Skill.CHARMANDER_TAILFLARE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCharmanderHeat.Step.AIM:NativeCharmanderHeat.Step.FINISH,ability,hot);
            if(p==Phase.START&&r.state()==NativeCharmanderHeat.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCharmanderHeat.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCharmanderHeat.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCharmanderHeat.State.OFF||r.state()==NativeCharmanderHeat.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler cyndaquilQuills(MinecraftServer s,class_3218 w,class_3222 a,NativeCyndaquilQuills c){
        if(c==null)throw new IllegalArgumentException("missing F067 actual Ember Quills");
        return bind(Skill.CYNDAQUIL_EMBER_QUILLS,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCyndaquilQuills.Step.AIM:NativeCyndaquilQuills.Step.FINISH,NativeCyndaquilQuills.Skill.QUILL);
            if(p==Phase.START&&r.state()==NativeCyndaquilQuills.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCyndaquilQuills.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCyndaquilQuills.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCyndaquilQuills.State.OFF||r.state()==NativeCyndaquilQuills.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler dwebbleRubble(MinecraftServer s,class_3218 w,class_3222 a,NativeDwebbleRubbleFan c){
        if(c==null)throw new IllegalArgumentException("missing F069 reserved Guardian Rubble Fan");
        return bind(Skill.GUARDIAN_RUBBLE_FAN,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeDwebbleRubbleFan.Step.AIM:NativeDwebbleRubbleFan.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeDwebbleRubbleFan.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeDwebbleRubbleFan.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeDwebbleRubbleFan.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeDwebbleRubbleFan.State.OFF||r.state()==NativeDwebbleRubbleFan.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler bagonCliff(MinecraftServer s,class_3218 w,class_3222 a,NativeBagonCliffStrike c){
        if(c==null)throw new IllegalArgumentException("missing F064 actual Cliff Ram Strike");
        return bind(Skill.CLIFF_RAM_STRIKE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeBagonCliffStrike.Step.AIM:NativeBagonCliffStrike.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeBagonCliffStrike.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeBagonCliffStrike.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeBagonCliffStrike.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeBagonCliffStrike.State.OFF||r.state()==NativeBagonCliffStrike.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler axewNotch(MinecraftServer s,class_3218 w,class_3222 a,NativeAxewNotch c,NativeAxewNotch.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F063 actual Notch");
        var skill=switch(ability){case CLAW->Skill.DRAGON_CLAW;case FURROW->Skill.ROCK_FURROW;case CLEAVE->Skill.NOTCHED_CLEAVE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeAxewNotch.Step.AIM:NativeAxewNotch.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeAxewNotch.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeAxewNotch.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeAxewNotch.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeAxewNotch.State.OFF||r.state()==NativeAxewNotch.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler fuecocoChorus(MinecraftServer s,class_3218 w,class_3222 a,NativeFuecocoChorus c,NativeFuecocoChorus.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F071 actual Chorus");
        var skill=switch(ability){case SYLLABLE->Skill.FUECOCO_SPARK_SYLLABLE;case ARC->Skill.ANSWERING_ARC;case REST->Skill.SCALDING_REST;case CHORUS->Skill.FURNACE_CHORUS;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeFuecocoChorus.Step.AIM:NativeFuecocoChorus.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeFuecocoChorus.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeFuecocoChorus.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeFuecocoChorus.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeFuecocoChorus.State.OFF||r.state()==NativeFuecocoChorus.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler ekansDose(MinecraftServer s,class_3218 w,class_3222 a,NativeEkansDose c,NativeEkansDose.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F070 actual Dose");
        var skill=switch(ability){case NEEDLE->Skill.EKANS_NEEDLE_FANG;case CONSTRICT->Skill.EKANS_CONSTRICT;case TURN->Skill.EKANS_VENOM_TURN;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeEkansDose.Step.AIM:NativeEkansDose.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeEkansDose.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeEkansDose.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeEkansDose.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeEkansDose.State.OFF||r.state()==NativeEkansDose.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler weedleVenom(MinecraftServer s,class_3218 w,class_3222 a,NativeWeedleVenom c,NativeWeedleVenom.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F062 actual Venom");
        var skill=switch(ability){case STING->Skill.WEEDLE_POISON_STING;case SILK->Skill.VENOM_SILK_SLASH;case SPLIT->Skill.SPLIT_DOSE;case PINPOINT->Skill.PINPOINT_VENOM;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeWeedleVenom.Step.AIM:NativeWeedleVenom.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeWeedleVenom.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeWeedleVenom.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeWeedleVenom.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeWeedleVenom.State.OFF||r.state()==NativeWeedleVenom.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler turtwigRazor(MinecraftServer s,class_3218 w,class_3222 a,NativeTurtwigRazorLeaf c){
        if(c==null)throw new IllegalArgumentException("missing F061 reserved Guardian Razor Leaf");
        return bind(Skill.GUARDIAN_RAZOR_LEAF,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeTurtwigRazorLeaf.Step.AIM:NativeTurtwigRazorLeaf.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeTurtwigRazorLeaf.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeTurtwigRazorLeaf.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeTurtwigRazorLeaf.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeTurtwigRazorLeaf.State.OFF||r.state()==NativeTurtwigRazorLeaf.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler taillowTwin(MinecraftServer s,class_3218 w,class_3222 a,NativeTaillowTwinCut c){
        if(c==null)throw new IllegalArgumentException("missing F060 actual Twin Tail");
        return bind(Skill.TWIN_TAIL_CUT,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.PULSE)return Effect.REFUSED;
            var phase=p==Phase.START?NativeTaillowTwinCut.Step.AIM:p==Phase.FINISH?NativeTaillowTwinCut.Step.FIRST:NativeTaillowTwinCut.Step.SECOND;
            var r=c.cast(cue,t,phase);
            if(p==Phase.START&&r.state()==NativeTaillowTwinCut.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeTaillowTwinCut.State.FIRST&&c.due(cue)==t+5)return Effect.MORE_PULSES;
            if(p==Phase.PULSE&&r.state()==NativeTaillowTwinCut.State.HIT)return Effect.APPLIED;
            if(p==Phase.PULSE&&r.state()==NativeTaillowTwinCut.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeTaillowTwinCut.State.OFF||r.state()==NativeTaillowTwinCut.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler spearowRead(MinecraftServer s,class_3218 w,class_3222 a,NativeSpearowRead c,NativeSpearowRead.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F059 actual Read");
        var skill=switch(ability){case PECK->Skill.SCREE_PECK;case WAKE->Skill.FEATHER_WAKE;case TALON->Skill.TALON_HALT;case SWEEP->Skill.TERRITORY_SWEEP;case RECLAIM->Skill.RECLAIM_SHOT;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeSpearowRead.Step.AIM:NativeSpearowRead.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeSpearowRead.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeSpearowRead.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeSpearowRead.State.CONSUMED||r.state()==NativeSpearowRead.State.ARMED))return Effect.CONSUMED;
            return r.state()==NativeSpearowRead.State.OFF||r.state()==NativeSpearowRead.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler solosisPressure(MinecraftServer s,class_3218 w,class_3222 a,NativeSolosisPressure c,NativeSolosisPressure.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F058 actual Pressure");
        var skill=switch(ability){case PSYSHOCK->Skill.PSYSHOCK;case SPLIT->Skill.CELL_SPLIT;case VISCOUS->Skill.VISCOUS_LENS;case COLLAPSE->Skill.PRESSURE_COLLAPSE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeSolosisPressure.Step.AIM:NativeSolosisPressure.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeSolosisPressure.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeSolosisPressure.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeSolosisPressure.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeSolosisPressure.State.OFF||r.state()==NativeSolosisPressure.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shroomishBed(MinecraftServer s,class_3218 w,class_3222 a,NativeShroomishSporeBed c){
        if(c==null)throw new IllegalArgumentException("missing F057 actual Spore Bed");
        return bind(Skill.SPORE_BED,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeShroomishSporeBed.Step.AIM:NativeShroomishSporeBed.Step.FINISH);
            if(p==Phase.START&&r==NativeShroomishSporeBed.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeShroomishSporeBed.State.PLACED)return Effect.CONSUMED;
            return r==NativeShroomishSporeBed.State.OFF||r==NativeShroomishSporeBed.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shroomishStun(MinecraftServer s,class_3218 w,class_3222 a,NativeShroomishStunSpore c){
        if(c==null)throw new IllegalArgumentException("missing F057 actual Stun Spore");
        return bind(Skill.STUN_SPORE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeShroomishStunSpore.Step.AIM:NativeShroomishStunSpore.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeShroomishStunSpore.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeShroomishStunSpore.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeShroomishStunSpore.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeShroomishStunSpore.State.OFF||r.state()==NativeShroomishStunSpore.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shinxPursuit(MinecraftServer s,class_3218 w,class_3222 a,NativeShinxPursuit c,NativeShinxPursuit.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F056 actual pursuit");
        var skill=switch(ability){case SIGNAL->Skill.SIGNAL_FLASH;case RAKE->Skill.SPARK_RAKE;case PURSUIT->Skill.PURSUIT_CURRENT;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeShinxPursuit.Step.AIM:NativeShinxPursuit.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeShinxPursuit.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeShinxPursuit.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeShinxPursuit.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeShinxPursuit.State.OFF||r.state()==NativeShinxPursuit.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler scytherCut(MinecraftServer s,class_3218 w,class_3222 a,NativeScytherCut c,NativeScytherCut.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F054 actual cut");
        var skill=switch(ability){case CROSS->Skill.CROSS_CUT;case COUNTER->Skill.COUNTER_CUT;case CARVE->Skill.CARVE_ARC;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH||ability==NativeScytherCut.Skill.CROSS&&p!=Phase.START)return Effect.REFUSED;
            var phase=ability==NativeScytherCut.Skill.CROSS?NativeScytherCut.Step.INSTANT:p==Phase.START?NativeScytherCut.Step.AIM:NativeScytherCut.Step.FINISH;
            var r=c.cast(cue,t,phase,ability);
            if(phase==NativeScytherCut.Step.AIM&&r.state()==NativeScytherCut.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(phase!=NativeScytherCut.Step.AIM&&r.state()==NativeScytherCut.State.HIT)return Effect.APPLIED;
            if(phase!=NativeScytherCut.Step.AIM&&r.state()==NativeScytherCut.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeScytherCut.State.OFF||r.state()==NativeScytherCut.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler rowletQuill(MinecraftServer s,class_3218 w,class_3222 a,NativeRowletQuill c,NativeRowletQuill.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F053 actual quill");
        var skill=switch(ability){case STAKE->Skill.FEATHER_STAKE;case DART->Skill.ROWLET_LEAF_DART;case FAN->Skill.FAN_OF_LEAVES;case RETURN->Skill.RETURN_QUILL;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var phase=p==Phase.START?NativeRowletQuill.Step.AIM:NativeRowletQuill.Step.FINISH;
            var r=c.cast(cue,t,phase,ability);
            if(phase==NativeRowletQuill.Step.AIM&&r.state()==NativeRowletQuill.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(phase==NativeRowletQuill.Step.FINISH&&r.state()==NativeRowletQuill.State.HIT)return Effect.APPLIED;
            if(phase==NativeRowletQuill.Step.FINISH&&(r.state()==NativeRowletQuill.State.CONSUMED||r.state()==NativeRowletQuill.State.PLACED))return Effect.CONSUMED;
            return r.state()==NativeRowletQuill.State.OFF||r.state()==NativeRowletQuill.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler rookideeStrike(MinecraftServer s,class_3218 w,class_3222 a,NativeRookideeStrike c,NativeRookideeStrike.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F052 actual strike");
        var skill=switch(ability){case PECK->Skill.ROOKIDEE_PECK;case RUSH->Skill.FEATHER_RUSH;case TRIP->Skill.POWER_TRIP;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH||ability==NativeRookideeStrike.Skill.PECK&&p!=Phase.START)return Effect.REFUSED;
            var phase=ability==NativeRookideeStrike.Skill.PECK?NativeRookideeStrike.Step.INSTANT:p==Phase.START?NativeRookideeStrike.Step.AIM:NativeRookideeStrike.Step.FINISH;
            var r=c.cast(cue,t,phase,ability);
            if(phase==NativeRookideeStrike.Step.AIM&&r.state()==NativeRookideeStrike.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(phase!=NativeRookideeStrike.Step.AIM&&r.state()==NativeRookideeStrike.State.HIT)return Effect.APPLIED;
            if(phase!=NativeRookideeStrike.Step.AIM&&r.state()==NativeRookideeStrike.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeRookideeStrike.State.OFF||r.state()==NativeRookideeStrike.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler rioluStrike(MinecraftServer s,class_3218 w,class_3222 a,NativeRioluStrike c,NativeRioluStrike.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F051 actual strike");
        var skill=switch(ability){case PALM->Skill.RIOLU_FORCE_PALM;case WAVE->Skill.VACUUM_WAVE;case HAMMER->Skill.AURA_HAMMER;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeRioluStrike.Step.AIM:NativeRioluStrike.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeRioluStrike.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeRioluStrike.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeRioluStrike.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeRioluStrike.State.OFF||r.state()==NativeRioluStrike.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler pichuStatic(MinecraftServer s,class_3218 w,class_3222 a,NativePichuStatic c,NativePichuStatic.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F050 actual static skill");
        var skill=switch(ability){case SPARK->Skill.SPARK_SHOT;case NUZZLE->Skill.PICHU_NUZZLE;case SHORTOUT->Skill.SHORTOUT;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativePichuStatic.Step.AIM:NativePichuStatic.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativePichuStatic.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativePichuStatic.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativePichuStatic.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativePichuStatic.State.OFF||r.state()==NativePichuStatic.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler oddishPowder(MinecraftServer s,class_3218 w,class_3222 a,NativeOddishPowder c,NativeOddishPowder.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F049 actual powder skill");
        var skill=switch(ability){case POWDER->Skill.NIGHT_POWDER;case ABSORB->Skill.ODDISH_ABSORB;case ACID->Skill.ACID_VEIL;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeOddishPowder.Step.AIM:NativeOddishPowder.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeOddishPowder.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeOddishPowder.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeOddishPowder.State.ARMED||r.state()==NativeOddishPowder.State.CONSUMED))return Effect.CONSUMED;
            return r.state()==NativeOddishPowder.State.OFF||r.state()==NativeOddishPowder.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler mareepCotton(MinecraftServer s,class_3218 w,class_3222 a,NativeMareepCottonSpore c){
        if(c==null)throw new IllegalArgumentException("missing F048 Cotton Spore");
        return bind(Skill.COTTON_SPORE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMareepCottonSpore.Step.AIM:NativeMareepCottonSpore.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeMareepCottonSpore.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMareepCottonSpore.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeMareepCottonSpore.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeMareepCottonSpore.State.OFF||r.state()==NativeMareepCottonSpore.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler mareepWool(MinecraftServer s,class_3218 w,class_3222 a,NativeMareepWoolDressing c){
        if(c==null)throw new IllegalArgumentException("missing F048 Wool Dressing");
        return bind(Skill.WOOL_DRESSING,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMareepWoolDressing.Step.AIM:NativeMareepWoolDressing.Step.FINISH);
            if(p==Phase.START&&r.state()==NativeMareepWoolDressing.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMareepWoolDressing.State.HEALED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeMareepWoolDressing.State.EMPTY)return Effect.CONSUMED;
            return r.state()==NativeMareepWoolDressing.State.OFF||r.state()==NativeMareepWoolDressing.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler magnemitePolar(MinecraftServer s,class_3218 w,class_3222 a,NativeMagnemitePolarBridge c,NativeMagnemitePolarBridge.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F047 native pole/bridge");
        var skill=switch(ability){case PIN->Skill.POLAR_PIN;case SHOCK->Skill.MAGNEMITE_THUNDER_SHOCK;case BRIDGE->Skill.FLUX_BRIDGE;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMagnemitePolarBridge.Step.AIM:NativeMagnemitePolarBridge.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeMagnemitePolarBridge.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMagnemitePolarBridge.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeMagnemitePolarBridge.State.PLACED||r.state()==NativeMagnemitePolarBridge.State.CONSUMED||r.state()==NativeMagnemitePolarBridge.State.MISS))return Effect.CONSUMED;
            return r.state()==NativeMagnemitePolarBridge.State.OFF||r.state()==NativeMagnemitePolarBridge.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler machopCombat(MinecraftServer s,class_3218 w,class_3222 a,NativeMachopFocusKick c,NativeMachopFocusKick.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F046 direct Focus/Kick/Breaker");
        var skill=switch(ability){case FOCUS->Skill.MACHOP_FOCUS;case KICK->Skill.MACHOP_LOW_KICK;case BREAKER->Skill.GUARDBREAKER;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeMachopFocusKick.Step.AIM:NativeMachopFocusKick.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeMachopFocusKick.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeMachopFocusKick.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeMachopFocusKick.State.CLOSED_POLICY&&ability==NativeMachopFocusKick.Skill.BREAKER)return Effect.CLOSED_POLICY;
            if(p==Phase.FINISH&&(r.state()==NativeMachopFocusKick.State.FOCUSED||r.state()==NativeMachopFocusKick.State.MISS))return Effect.CONSUMED;
            return r.state()==NativeMachopFocusKick.State.OFF||r.state()==NativeMachopFocusKick.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler lotadLily(MinecraftServer s,class_3218 w,class_3222 a,NativeLotadLilyReturn c,NativeLotadLilyReturn.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F045 direct Lily/Rill/Return");
        var skill=switch(ability){case LILY->Skill.LILY_FLOAT;case RILL->Skill.LEAF_RILL;case RETURN->Skill.POND_RETURN;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeLotadLilyReturn.Step.AIM:NativeLotadLilyReturn.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeLotadLilyReturn.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeLotadLilyReturn.State.HEALED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeLotadLilyReturn.State.CLOSED_POLICY&&ability==NativeLotadLilyReturn.Skill.RILL)return Effect.CLOSED_POLICY;
            if(p==Phase.FINISH&&(r.state()==NativeLotadLilyReturn.State.ARMED||r.state()==NativeLotadLilyReturn.State.EMPTY))return Effect.CONSUMED;
            return r.state()==NativeLotadLilyReturn.State.OFF||r.state()==NativeLotadLilyReturn.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler joltikThread(MinecraftServer s,class_3218 w,class_3222 a,NativeJoltikClingThread c,NativeJoltikClingThread.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F044 actual thread");
        var skill=ability==NativeJoltikClingThread.Skill.THREAD?Skill.CLING_THREAD:Skill.VOLT_TAP;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeJoltikClingThread.Step.AIM:NativeJoltikClingThread.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeJoltikClingThread.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeJoltikClingThread.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeJoltikClingThread.State.ANCHORED||r.state()==NativeJoltikClingThread.State.MISS))return Effect.CONSUMED;
            return r.state()==NativeJoltikClingThread.State.OFF||r.state()==NativeJoltikClingThread.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler gastlyFog(MinecraftServer s,class_3218 w,class_3222 a,NativeGastlyFogLens c,NativeGastlyFogLens.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F043 actual Fog Lens path");
        var skill=switch(ability){case LENS->Skill.FOG_LENS;case SHADE->Skill.GASTLY_NIGHT_SHADE;case FOLD->Skill.FOGFOLD;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeGastlyFogLens.Step.AIM:NativeGastlyFogLens.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeGastlyFogLens.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeGastlyFogLens.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&(r.state()==NativeGastlyFogLens.State.MISS||r.state()==NativeGastlyFogLens.State.ARMED||r.state()==NativeGastlyFogLens.State.CONSUMED))return Effect.CONSUMED;
            return r.state()==NativeGastlyFogLens.State.OFF||r.state()==NativeGastlyFogLens.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler fletchlingDirect(MinecraftServer s,class_3218 w,class_3222 a,NativeFletchlingDirect c,NativeFletchlingDirect.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F042 actual direct technique");
        var skill=ability==NativeFletchlingDirect.Skill.PECK?Skill.GALE_PECK:Skill.CLOSING_PASS;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeFletchlingDirect.Step.AIM:NativeFletchlingDirect.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeFletchlingDirect.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeFletchlingDirect.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeFletchlingDirect.State.MISS)return Effect.CONSUMED;
            return r.state()==NativeFletchlingDirect.State.OFF||r.state()==NativeFletchlingDirect.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler fletchlingRally(MinecraftServer s,class_3218 w,class_3222 a,NativeFletchlingRallyChirp c){
        if(c==null)throw new IllegalArgumentException("missing F042 Rally Chirp");
        return bind(Skill.RALLY_CHIRP,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeFletchlingRallyChirp.Step.AIM:NativeFletchlingRallyChirp.Step.FINISH);
            if(p==Phase.START&&r==NativeFletchlingRallyChirp.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r==NativeFletchlingRallyChirp.State.APPLIED)return Effect.APPLIED;
            return r==NativeFletchlingRallyChirp.State.OFF||r==NativeFletchlingRallyChirp.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler dreepyLane(MinecraftServer s,class_3218 w,class_3222 a,NativeDreepyDriftline c,NativeDreepyDriftline.Technique ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F040 actual lane");
        var skill=ability==NativeDreepyDriftline.Technique.DRIFTLINE?Skill.DRIFTLINE:Skill.RETURN_LANE;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeDreepyDriftline.Step.AIM:NativeDreepyDriftline.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeDreepyDriftline.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&(r.state()==NativeDreepyDriftline.State.MARKED||r.state()==NativeDreepyDriftline.State.RETURNED||r.state()==NativeDreepyDriftline.State.FALLBACK))
                return r.hits()>0?Effect.APPLIED:Effect.CONSUMED;
            return r.state()==NativeDreepyDriftline.State.OFF||r.state()==NativeDreepyDriftline.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler croagunkDirect(MinecraftServer s,class_3218 w,class_3222 a,NativeCroagunkDirectTechniques c,NativeCroagunkDirectTechniques.Technique ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing F039 direct technique");
        var skill=ability==NativeCroagunkDirectTechniques.Technique.DRAIN?Skill.DRAIN_PUNCH:Skill.LOW_SWEEP;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?NativeCroagunkDirectTechniques.Step.AIM:NativeCroagunkDirectTechniques.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==NativeCroagunkDirectTechniques.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==NativeCroagunkDirectTechniques.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==NativeCroagunkDirectTechniques.State.CONSUMED)return Effect.CONSUMED;
            return r.state()==NativeCroagunkDirectTechniques.State.OFF||r.state()==NativeCroagunkDirectTechniques.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler pressureVent(MinecraftServer s,class_3218 w,class_3222 a,NativeCroagunkPressureVent c){
        if(c==null)throw new IllegalArgumentException("missing Pressure Vent controller");
        return bind(Skill.PRESSURE_VENT,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?CroagunkPressureVent.Step.AIM:CroagunkPressureVent.Step.VENT);
            if(p==Phase.START&&r.state()==CroagunkPressureVent.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==CroagunkPressureVent.State.CONSUMED)return r.targets()>0?Effect.APPLIED:Effect.CONSUMED;
            return r.state()==CroagunkPressureVent.State.OFF||r.state()==CroagunkPressureVent.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler sootheWind(MinecraftServer s,class_3218 w,class_3222 a,NativeChikoritaSootheWind c){
        if(c==null)throw new IllegalArgumentException("missing Soothe Wind controller");
        return bind(Skill.SOOTHE_WIND,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.PULSE)return Effect.REFUSED;
            if(p==Phase.START){
                var r=c.cast(cue,t,ChikoritaSootheWind.Step.START,-1);
                return r.state()==ChikoritaSootheWind.State.WINDUP&&c.due(cue)==cue.due()?Effect.STARTED:
                    r.state()==ChikoritaSootheWind.State.UNKNOWN||r.state()==ChikoritaSootheWind.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
            }
            int ordinal=p==Phase.FINISH?0:1;
            var r=c.cast(cue,t,ChikoritaSootheWind.Step.PULSE,ordinal);
            if((r.state()==ChikoritaSootheWind.State.PULSED||r.state()==ChikoritaSootheWind.State.EMPTY)&&r.ordinal()==ordinal){
                if(ordinal==0)return c.due(cue)==t+20?Effect.MORE_PULSES:Effect.UNKNOWN;
                return r.state()==ChikoritaSootheWind.State.PULSED?Effect.APPLIED:Effect.NO_CHANGE;
            }
            return r.state()==ChikoritaSootheWind.State.UNKNOWN||r.state()==ChikoritaSootheWind.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler caterpieThread(MinecraftServer s,class_3218 w,class_3222 a,NativeCaterpieThreadLine c,CaterpieThreadLine.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing Caterpie Thread controller");
        var skill=ability==CaterpieThreadLine.Skill.STRING?Skill.STRING_SHOT:Skill.THREAD_REEL;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?CaterpieThreadLine.Step.AIM:CaterpieThreadLine.Step.FINISH,ability);
            if(p==Phase.START&&r.status()==CaterpieThreadLine.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.status()==CaterpieThreadLine.State.HIT)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.status()==CaterpieThreadLine.State.MISS)return Effect.NO_CHANGE;
            return r.status()==CaterpieThreadLine.State.OFF||r.status()==CaterpieThreadLine.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler seedHarvest(MinecraftServer s,class_3218 w,class_3222 a,NativeBulbasaurSeedHarvest c,BulbasaurSeedHarvest.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing Bulbasaur seed controller");
        var skill=ability==BulbasaurSeedHarvest.Skill.SEED_SHOT?Skill.SEED_SHOT:Skill.HARVEST;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?BulbasaurSeedHarvest.Step.AIM:BulbasaurSeedHarvest.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==BulbasaurSeedHarvest.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==BulbasaurSeedHarvest.State.SETTLED)return r.targets()>0?Effect.APPLIED:Effect.NO_CHANGE;
            if(p==Phase.FINISH&&r.state()==BulbasaurSeedHarvest.State.EMPTY)return Effect.NO_CHANGE;
            if(p==Phase.FINISH&&r.state()==BulbasaurSeedHarvest.State.BLOCKED_OVERGROW)return Effect.CLOSED_POLICY;
            return r.state()==BulbasaurSeedHarvest.State.UNKNOWN||r.state()==BulbasaurSeedHarvest.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler dewbudMend(MinecraftServer s,class_3218 w,class_3222 a,NativeBudewDewbudMend c){
        if(c==null)throw new IllegalArgumentException("missing Dewbud Mend controller");
        return bind(Skill.DEWBUD_MEND,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?BudewDewbudMend.Step.AIM:BudewDewbudMend.Step.FINISH);
            if(p==Phase.START&&r.state()==BudewDewbudMend.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==BudewDewbudMend.State.HEALED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==BudewDewbudMend.State.EMPTY)return Effect.NO_CHANGE;
            return r.state()==BudewDewbudMend.State.OFF||r.state()==BudewDewbudMend.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler polarity(MinecraftServer s,class_3218 w,class_3222 a,NativeBeldumPolarity c,BeldumPolarity.Skill ability){
        if(c==null||ability==null)throw new IllegalArgumentException("missing Beldum polarity controller");
        var skill=switch(ability){case POSITIVE->Skill.POSITIVE_CHARGE;case NEGATIVE->Skill.NEGATIVE_CHARGE;case BREAK->Skill.FIELD_BREAK;};
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?BeldumPolarity.Step.AIM:BeldumPolarity.Step.FINISH,ability);
            if(p==Phase.START&&r.state()==BeldumPolarity.State.WINDUP&&c.due(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==BeldumPolarity.State.SETTLED)return r.targets()>0?Effect.APPLIED:Effect.NO_CHANGE;
            if(p==Phase.FINISH&&r.state()==BeldumPolarity.State.EMPTY)return Effect.NO_CHANGE;
            return r.state()==BeldumPolarity.State.UNKNOWN||r.state()==BeldumPolarity.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler supersonic(MinecraftServer s,class_3218 w,class_3222 a,NativeZubatSupersonic c){
        if(c==null)throw new IllegalArgumentException("missing Supersonic controller");
        return bind(Skill.SUPERSONIC,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.DELIVERY)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?ZubatSupersonic.Phase.SEND_AIM:p==Phase.FINISH?ZubatSupersonic.Phase.SEND:ZubatSupersonic.Phase.RETURN);
            if(p==Phase.START&&r.status()==ZubatSupersonic.Status.WINDUP&&c.pendingDue(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.status()==ZubatSupersonic.Status.SENT&&r.due()==cue.due()+13&&c.returnDue(cue)==r.due())return Effect.HIT_WITH_RETURN;
            if(p==Phase.DELIVERY&&r.status()==ZubatSupersonic.Status.ECHO)return Effect.MARKED;
            if(r.status()==ZubatSupersonic.Status.MISS||p==Phase.DELIVERY&&r.status()==ZubatSupersonic.Status.EMPTY)return Effect.NO_CHANGE;
            return r.status()==ZubatSupersonic.Status.OFF||r.status()==ZubatSupersonic.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler echoLock(MinecraftServer s,class_3218 w,class_3222 a,NativeZubatSupersonic c){
        if(c==null)throw new IllegalArgumentException("missing Echo Lock controller");
        return bind(Skill.ECHO_LOCK,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?ZubatSupersonic.Phase.LOCK_AIM:ZubatSupersonic.Phase.LOCK);
            if(p==Phase.START&&r.status()==ZubatSupersonic.Status.WINDUP&&c.pendingDue(cue)==cue.due())return Effect.STARTED;
            if(p==Phase.FINISH&&r.status()==ZubatSupersonic.Status.LOCKED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.status()==ZubatSupersonic.Status.MISS)return Effect.NO_CHANGE;
            return r.status()==ZubatSupersonic.Status.OFF||r.status()==ZubatSupersonic.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler iceBeam(MinecraftServer s,class_3218 w,class_3222 a,NativeVanilliteIceBeam c,VanilliteIceBeam.Variant variant){
        if(c==null||variant==null)throw new IllegalArgumentException("missing Ice Beam controller/variant");
        var skill=variant==VanilliteIceBeam.Variant.BASE?Skill.ICE_BEAM:Skill.ICE_BEAM_NOZZLE;
        return bind(skill,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            if(c.previewVariant(t)!=variant)return Effect.REFUSED;
            var r=c.action(cue,t,p==Phase.START?VanilliteIceBeam.Step.AIM:VanilliteIceBeam.Step.FIRE);
            if(p==Phase.START&&r.state()==VanilliteIceBeam.State.AIMING){
                if(r.variant()!=variant||c.due(cue)!=cue.due()){c.revoke();return Effect.UNKNOWN;}
                return Effect.STARTED;
            }
            if(p==Phase.FINISH&&r.state()==VanilliteIceBeam.State.FIRED)return Effect.APPLIED;
            if(p==Phase.FINISH&&r.state()==VanilliteIceBeam.State.MISS)return Effect.NO_CHANGE;
            return r.state()==VanilliteIceBeam.State.OFF||r.state()==VanilliteIceBeam.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler wish(MinecraftServer s,class_3218 w,class_3222 a,NativeTogepiWish c){
        if(c==null)throw new IllegalArgumentException("missing Wish");
        return bind(Skill.WISH,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH&&p!=Phase.DELIVERY)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?TogepiWish.Step.AIM:p==Phase.FINISH?TogepiWish.Step.FINISH:TogepiWish.Step.RESOLVE);
            if(p==Phase.START&&r.state()==TogepiWish.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&r.state()==TogepiWish.State.PENDING&&r.due()==c.pendingDeliveryTick(cue))return Effect.DELAYED;
            if(p==Phase.DELIVERY&&r.state()==TogepiWish.State.HEALED)return Effect.APPLIED;
            if(p==Phase.DELIVERY&&r.state()==TogepiWish.State.EMPTY)return Effect.NO_CHANGE;
            return r.state()==TogepiWish.State.OFF||r.state()==TogepiWish.State.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler snowHollow(MinecraftServer s,class_3218 w,class_3222 a,NativeSnoruntSnowHollow c){
        if(c==null)throw new IllegalArgumentException("missing Snow Hollow");
        return bind(Skill.SNOW_HOLLOW,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.cast(cue,t,p==Phase.START?SnoruntSnowHollow.Step.AIM:SnoruntSnowHollow.Step.FINISH).state();
            if(p==Phase.START&&r==SnoruntSnowHollow.Status.AIMING)return Effect.STARTED;
            if(p==Phase.FINISH&&r==SnoruntSnowHollow.Status.PLACED)return Effect.APPLIED;
            return r==SnoruntSnowHollow.Status.OFF||r==SnoruntSnowHollow.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler silkLine(MinecraftServer s,class_3218 w,class_3222 a,NativeSnomSilkLine c){
        if(c==null)throw new IllegalArgumentException("missing Silk Line");
        return bind(Skill.SILK_LINE,s,w,a,c::boundTo,(cue,p,t)->{
            if(p!=Phase.START&&p!=Phase.FINISH)return Effect.REFUSED;
            var r=c.invoke(cue,t,p==Phase.START?SnomSilkLine.Step.AIM:SnomSilkLine.Step.FINISH).status();
            if(p==Phase.START&&r==SnomSilkLine.Status.AIMING)return Effect.STARTED;
            if(p==Phase.FINISH&&r==SnomSilkLine.Status.LAID)return Effect.APPLIED;
            return r==SnomSilkLine.Status.OFF||r==SnomSilkLine.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler spikeVolley(MinecraftServer s,class_3218 w,class_3222 a,NativeShellderSpikeVolley c){
        if(c==null)throw new IllegalArgumentException("missing Spike Volley");
        return bind(Skill.SPIKE_VOLLEY,s,w,a,c::boundTo,(cue,p,t)->{
            if(p==Phase.START){
                var r=c.aim(cue,t);
                return r.status()==ShellderSpikeVolley.Status.AIMING?Effect.STARTED:
                    r.status()==ShellderSpikeVolley.Status.OFF||r.status()==ShellderSpikeVolley.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
            }
            int elapsed=t-cue.due();
            if(elapsed<0||elapsed%ShellderSpikeVolley.INTERVAL!=0)return Effect.REFUSED;
            int ordinal=elapsed/ShellderSpikeVolley.INTERVAL;
            if(ordinal>3||p==Phase.FINISH&&ordinal!=0||p==Phase.PULSE&&ordinal==0)return Effect.REFUSED;
            var r=c.impact(cue,t,ordinal);
            if(r.status()==ShellderSpikeVolley.Status.HIT&&r.ordinal()==ordinal)
                return ordinal<2||ordinal==2&&r.fourthArmed()?Effect.MORE_PULSES:Effect.APPLIED;
            return r.status()==ShellderSpikeVolley.Status.OFF||r.status()==ShellderSpikeVolley.Status.UNKNOWN?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler shadowOut(MinecraftServer s,class_3218 w,class_3222 a,NativeSneaselShadowOut c){
        if(c==null)throw new IllegalArgumentException("missing Shadow Out");
        return bind(Skill.SHADOW_OUT,s,w,a,c::boundTo,(cue,p,t)->{
            var direction=cue.request().direction()==Direction.LEFT?TideSlidePolicy.Input.LEFT:
                cue.request().direction()==Direction.RIGHT?TideSlidePolicy.Input.RIGHT:null;
            if(direction==null)return Effect.REFUSED;
            var result=p==Phase.START?c.begin(cue,t,direction):c.finish(cue,t);
            if(p==Phase.START&&result==SneaselShadowOut.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==SneaselShadowOut.State.MOVED)return Effect.APPLIED; // native issuance only, passive escape waits for acknowledgement
            return result==SneaselShadowOut.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::revoke);
    }
    static Handler ironBrace(MinecraftServer s,class_3218 w,class_3222 a,NativeAronIronBrace c){
        if(c==null)throw new IllegalArgumentException("missing Iron Brace");
        return bind(Skill.IRON_BRACE,s,w,a,c::boundTo,(cue,p,t)->{
            var result=c.cast(cue,t,p==Phase.START?AronIronBrace.Step.START:AronIronBrace.Step.FINISH).state();
            if(p==Phase.START&&result==AronIronBrace.State.WINDUP)return Effect.STARTED;
            if(p==Phase.FINISH&&result==AronIronBrace.State.ARMED)return Effect.APPLIED;
            return result==AronIronBrace.State.UNKNOWN||result==AronIronBrace.State.OFF?Effect.UNKNOWN:Effect.REFUSED;
        },c::abandon);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;
    private final NativeRootBondEligibility ownership;private final Authority authority;private final PrivateCombatInputScheduler scheduler;
    private final NativeEarnedTalentLedger profiles;
    private final Object gateIdentity=new Object();
    private boolean busy,retired;private Scope dispatchScope;
    private PrivateNativeCombatInputGate(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility o,Authority h,NativeEarnedTalentLedger profiles){
        server=s;world=w;actor=a;ownership=o;authority=h;this.profiles=profiles;scheduler=new PrivateCombatInputScheduler(s!=null);
    }
    static PrivateNativeCombatInputGate candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,
            NativeRootBondEligibility.PrivateAdmission admission,Authority authority,Path roots)throws IOException{
        if(!on)return new PrivateNativeCombatInputGate(null,null,null,null,null,NativeEarnedTalentLedger.candidateProfileOnly(false,null,null,null,null));
        if(s==null||w==null||a==null||admission==null||authority==null||roots==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)
            throw new IllegalArgumentException("exact private native gate scope");
        return new PrivateNativeCombatInputGate(s,w,a,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),authority,NativeEarnedTalentLedger.candidateProfileOnly(true,s,w,a,admission));
    }
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&server.method_3860()&&server.method_3828()&&server.method_43500()
        &&!server.method_3724()&&actor.method_37908()==world&&!actor.method_31481()&&actor.method_5805()
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private Scope scope(int t){
        if(!live(t))return null;var a=authority.current(server,world,actor,t);
        if(a==null||!a.valid()||a.server()!=server||a.world()!=world||a.actor()!=actor||a.connection()!=actor.field_13987
            ||!a.account().equals(actor.method_5667()))return null;
        var root=ownership.observe(world,actor,t,a.specimen());
        if(root.decision().reason()!=Reason.BASE_ELIGIBLE||!a.family().equals(root.decision().family())||root.ownership()==null
            ||root.ownership().session()!=a.session())return null;
        // Every selectable-role input now uses the actual stable earned native profile revision, not a caller-minted token.
        // Provisional Guardian has separate independently verified profile authority and no selectable legacy class alias.
        if(a.role()!=Role.GUARDIAN_RESERVED){
            var profile=profiles.current(t);
            if(profile==null||a.profile()!=profile||profile.session()!=a.session()||profile.profile().role()!=root.role())return null;
        }
        boolean role=switch(a.role()){
            case WARRIOR -> root.role()==PlayerClass.WARRIOR;
            case HUNTER -> root.role()==PlayerClass.HUNTER;
            case ROGUE -> root.role()==PlayerClass.ROGUE;
            case MAGE -> root.role()==PlayerClass.MAGE;
            case PRIEST -> root.role()==PlayerClass.PRIEST;
            case GUARDIAN_RESERVED -> "F033".equals(a.family())&&authority.reservedGuardian(a,t);
        };
        if(!role||!authority.exclusiveGate(a,gateIdentity,t)||!a.same(authority.current(server,world,actor,t))
            ||a.role()==Role.GUARDIAN_RESERVED&&!authority.reservedGuardian(a,t)||!live(t))return null;
        return a;
    }
    /** Opaque gate reference for the external exclusive admission owner; not an authority itself. */
    Object identity(){return gateIdentity;}
    /** The same authenticated native earned revision that selectable-role scope providers must return. */
    NativeEarnedTalentLedger.Revision profileRevision(int tick){return live(tick)?profiles.current(tick):null;}
    Stage stage(Object nativeEvent,Handler handler,int t){
        if(!live(t))return new Stage(State.OFF,null);
        if(busy)return new Stage(State.BUSY,null);
        if(nativeEvent==null||!(handler instanceof BoundHandler bound)||!bound.bound(server,world,actor))return new Stage(State.INVALID,null);
        busy=true;
        try{
            var s=scope(t);if(s==null){scheduler.advance(t,null);return new Stage(State.STALE,null);}
            var r=authority.accepted(s,nativeEvent,t);
            if(r==null||r.nativeAcceptedEvent()!=nativeEvent||!r.valid(s)||!s.same(scope(t))||!authority.stillAccepted(s,r,Phase.START,t))
                return new Stage(State.INVALID,null);
            return scheduler.stage(s,r,bound,t);
        }catch(RuntimeException|LinkageError uncertain){close();return new Stage(State.OFF,null);}
        finally{busy=false;}
    }
    State dispatch(Cue cue,Phase phase,int t){
        if(server==null||!server.method_18854())return State.OFF;
        if(busy)return State.BUSY;
        if(!live(t)){if(!retired)close();return State.OFF;}
        if(cue==null||phase==null)return State.INVALID;
        busy=true;
        try{
            var s=scope(t);
            if(s==null){scheduler.advance(t,null);return State.STALE;}
            // Early completion never reaches a native handler or independent accepted completion callback.
            int expected=scheduler.expectedTick(cue,phase);
            if(phase!=Phase.START&&expected>=0&&t<expected)return scheduler.dispatch(cue,s,cue.request(),phase,t);
            var r=authority.accepted(s,cue.request().nativeAcceptedEvent(),t);
            if(r==null||!r.valid(s)||!r.same(cue.request())||!s.same(scope(t))||!authority.stillAccepted(s,r,phase,t)){
                scheduler.invalidate(cue,t);scheduler.advance(t,s);return State.STALE;
            }
            dispatchScope=s;
            return scheduler.dispatch(cue,s,r,phase,t);
        }catch(RuntimeException|LinkageError uncertain){close();return State.UNKNOWN;}
        finally{dispatchScope=null;busy=false;}
    }
    /** Root-specific accepted-input authority may inspect this exact currently executing minted cue.
     * It is not evidence of a completed ability, nor an authentication grant. */
    boolean dispatchWitness(Object cue,Skill skill,Phase phase,int tick){
        return busy&&live(tick)&&dispatchScope!=null&&dispatchScope.connection()==actor.field_13987
            &&authority.exclusiveGate(dispatchScope,gateIdentity,tick)&&scheduler.dispatchWitness(cue,skill,phase,tick,dispatchScope);
    }
    /** For existing original direct-attack handlers: same native event, not an invented replacement cue. */
    boolean dispatchEventWitness(Object nativeEvent,Skill skill,Phase phase,int tick){
        return busy&&live(tick)&&dispatchScope!=null&&dispatchScope.connection()==actor.field_13987
            &&authority.exclusiveGate(dispatchScope,gateIdentity,tick)&&scheduler.dispatchEventWitness(nativeEvent,skill,phase,tick,dispatchScope);
    }
    void advance(int t){
        if(server==null||!server.method_18854()||busy)return;
        if(!live(t)){close();return;}
        busy=true;try{scheduler.advance(t,scope(t));}catch(RuntimeException|LinkageError uncertain){close();}finally{busy=false;}
    }
    void close(){if(server!=null&&server.method_18854()){retired=true;dispatchScope=null;scheduler.close();profiles.revoke();}}
}
