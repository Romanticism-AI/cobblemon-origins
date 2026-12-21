package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.class_1282;
import net.minecraft.class_1308;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8111;
import net.minecraft.class_8103;
import net.minecraft.server.MinecraftServer;
import origins.equipment.NativeReservedGuardianChest;
import static origins.partybond.root.AronIronBrace.*;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF typed F033 post-armor seam. Holds one local native operation only; no listener, Mixin or synthetic receipt issuer. */
final class NativeAronIronBrace {
    static final int SCALE=65536;
    record Scope(Object exactArena,Object guardianRoleGrant,Object profileRevision,Object nativeSession,Object activeAron,
                 UUID pokemon,Affinity affinity,boolean currentFamilyEligibility){}
    record Attack(UUID id,Object action,Object arena,class_1308 registeredAttacker,class_1282 exactDamageSource,
                  boolean exactControlledHostile,boolean unavoidable,int tick){}
    interface Authority {
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        boolean verifiedReservedGuardian(Scope scope);
        /** This proves the existing independently accepted cast action and exact lane, not a score or unverified button. */
        boolean verifiedCast(Scope scope,Object acceptedInput,Step step,int t);
        Attack controlledAttack(Scope scope,class_1282 damageSource,int t);
    }
    private record Edge(class_1282 source,Attack attack,float observedAmount,float priorHealth,float priorAbsorption,int claimedUnits,
                        int tick,boolean received) {}
    private final MinecraftServer server;
    private final class_3218 world;
    private final class_3222 guardian;
    private final NativeReservedGuardianChest equipment;
    private final NativeRootBondEligibility ownership;
    private final Authority authority;
    private final AronIronBrace policy;
    private Edge edge;
    private Scope current;
    private Object castInput,windup;
    private int windupDue=-1;
    private long serial;
    private float proposed;
    private boolean running,retired;

    private NativeAronIronBrace(MinecraftServer s,class_3218 w,class_3222 p,NativeReservedGuardianChest gear,
                               NativeRootBondEligibility o,Authority a,RootBondPolicy roots,Path catalog)throws IOException {
        server=s;world=w;guardian=p;equipment=gear;ownership=o;authority=a;
        policy=AronIronBrace.candidateOnly(s!=null,roots,s,p==null?null:p.method_5667(),s==null?null:new Host(),catalog);
    }
    static NativeAronIronBrace candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeReservedGuardianChest gear,
          NativeRootBondEligibility.PrivateAdmission admission,Authority a,Path roots,Path catalog)throws IOException {
        if(!on)return new NativeAronIronBrace(null,null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||gear==null||admission==null||a==null||roots==null||catalog==null||!s.method_18854()
            ||w.method_8503()!=s||p.method_37908()!=w)throw new IllegalArgumentException("exact private Aron native scope");
        return new NativeAronIronBrace(s,w,p,gear,NativeRootBondEligibility.candidateOnly(true,s,roots,admission),a,
                                      RootBondPolicy.readExact(roots),catalog);
    }
    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return s==server&&w==world&&p==guardian&&!retired;}
    private boolean at(int tick){
        return server!=null&&!retired&&server.method_18854()&&server.method_3780()==tick&&guardian.method_37908()==world
            &&guardian.field_13987!=null&&guardian.field_13987.method_32311()==guardian
            &&server.method_3760().method_14602(guardian.method_5667())==guardian;
    }
    private static Result off(){return new Result(State.OFF,0,0,0,null);}
    /** Synchronous accepted cast cue; lifecycle owner still supplies exact authoritative start/due callbacks. */
    Result cast(Object admitted,int tick,Step step){
        if(running||edge!=null||!at(tick)||admitted==null||step!=Step.START&&step!=Step.FINISH||serial==Long.MAX_VALUE)return off();
        if(step==Step.FINISH&&(admitted!=windup||tick!=windupDue))return off();
        running=true;
        try{
            castInput=admitted;
            if(step==Step.FINISH){windup=null;windupDue=-1;}
            var out=policy.observe(++serial,tick,step);
            if(step==Step.START&&out.state()==State.WINDUP){windup=admitted;windupDue=tick+3;}
            return out;
        }finally{castInput=null;current=null;running=false;}
    }
    static int units(float damage){
        return Float.isFinite(damage)&&damage>=0&&damage<=2048?(int)Math.floor((double)damage*SCALE):-1;
    }
    static float conservative(float incoming,int reduction){
        if(units(incoming)<=0||reduction<=0||reduction>units(incoming))return incoming;
        float post=(float)((double)incoming-(double)reduction/SCALE);
        // Rounding never strengthens the reviewed integer-unit reduction.
        if((double)incoming-post>(double)reduction/SCALE)post=Math.nextUp(post);
        return post>0&&post<incoming?post:incoming;
    }
    private boolean nativeAttack(class_1282 source,Attack e,int t){
        if(source==null||e==null||e.id==null||e.id.equals(new UUID(0,0))||e.action==null||e.arena==null||e.tick!=t
            ||e.exactDamageSource!=source||!e.exactControlledHostile||e.unavoidable||!source.method_49708(class_8111.field_42360)
            ||source.method_48789(class_8103.field_42241)||source.method_48789(class_8103.field_43116)
            ||source.method_48789(class_8103.field_42242)||source.method_48789(class_8103.field_42243)
            ||source.method_48789(class_8103.field_42244)||source.method_48789(class_8103.field_42245))return false;
        var mob=e.registeredAttacker;
        return mob!=null&&source.method_5526()==mob&&source.method_5529()==mob&&mob.method_37908()==world&&mob.method_5805()
            &&!mob.method_31481()&&world.method_14190(mob.method_5667())==mob;
    }
    private static boolean sameScope(Scope a,Scope b){
        return a!=null&&b!=null&&a.exactArena!=null&&a.exactArena==b.exactArena&&a.guardianRoleGrant!=null&&a.guardianRoleGrant==b.guardianRoleGrant
            &&a.profileRevision!=null&&a.profileRevision==b.profileRevision&&a.nativeSession!=null&&a.nativeSession==b.nativeSession
            &&a.activeAron!=null&&a.activeAron==b.activeAron&&a.pokemon!=null&&a.pokemon.equals(b.pokemon)
            &&a.affinity==b.affinity&&a.currentFamilyEligibility&&b.currentFamilyEligibility;
    }
    private static boolean sameAttack(Attack a,Attack b){
        return a!=null&&b!=null&&a.id.equals(b.id)&&a.action==b.action&&a.arena==b.arena
            &&a.registeredAttacker==b.registeredAttacker&&a.exactDamageSource==b.exactDamageSource&&a.tick==b.tick
            &&a.exactControlledHostile==b.exactControlledHostile&&a.unavoidable==b.unavoidable;
    }
    /** Invoke only from the exact own PlayerEntity post-armor+effects/pre-absorption amount seam.
     * Stock Float persists on refusal. Must pair with afterNativeDamage on the same synchronous invocation. */
    float beforeNativeAbsorption(class_1282 source,float afterArmorAndVanillaEffects,int tick){
        if(server==null||!server.method_18854())return afterArmorAndVanillaEffects;
        if(running||edge!=null){retire();return afterArmorAndVanillaEffects;}
        if(!at(tick)||units(afterArmorAndVanillaEffects)<=0||serial==Long.MAX_VALUE)return afterArmorAndVanillaEffects;
        running=true;
        try{
            var s=authority.current(server,world,guardian,tick);
            if(!sameScope(s,s)||!authority.verifiedReservedGuardian(s))return afterArmorAndVanillaEffects;
            var attack=authority.controlledAttack(s,source,tick);
            float hp=guardian.method_6032(),abs=guardian.method_6067();
            if(!nativeAttack(source,attack,tick)||attack.arena!=s.exactArena||!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!at(tick))
                return afterArmorAndVanillaEffects;
            edge=new Edge(source,attack,afterArmorAndVanillaEffects,hp,abs,units(afterArmorAndVanillaEffects),tick,false);
            current=s;proposed=afterArmorAndVanillaEffects;
            var result=policy.observe(++serial,tick,Step.DAMAGE_PLAN);
            if(result.state()==State.UNKNOWN){retire();return afterArmorAndVanillaEffects;}
            return result.state()==State.APPLIED&&!retired&&edge!=null?proposed:afterArmorAndVanillaEffects;
        }catch(RuntimeException|LinkageError refused){retire();return afterArmorAndVanillaEffects;}
        finally{running=false;}
    }
    /** Read native HP from the same owner after the actual normal damage path, never from an input receipt. */
    Result afterNativeDamage(class_1282 source,int tick){
        if(server==null||!server.method_18854())return off();
        if(running||edge!=null&&!at(tick)){retire();return off();}
        if(edge==null||serial==Long.MAX_VALUE)return off();
        if(edge.source!=source||edge.tick!=tick||edge.received){retire();return off();}
        running=true;
        try{
            var first=edge;
            edge=new Edge(first.source,first.attack,first.observedAmount,first.priorHealth,first.priorAbsorption,first.claimedUnits,tick,true);
            var result=policy.observe(++serial,tick,Step.RECEIVED);
            if(result.state()!=State.OBSERVED)retire();
            return result;
        }catch(RuntimeException|LinkageError refused){retire();return off();}
        finally{edge=null;current=null;running=false;}
    }
    /** Host must call on exceptional/unpaired exit; ambiguous events are never reused. */
    void abandon(){if(server!=null&&server.method_18854())retire();}
    private void retire(){retired=true;edge=null;current=null;windup=null;windupDue=-1;policy.revoke();}
    private final class Host implements PrivateHost{
        @Override public Frame current(UUID owner,int tick,Step phase){
            if(!running||!at(tick)||!guardian.method_5667().equals(owner))return null;
            var a=authority.current(server,world,guardian,tick);
            if(!sameScope(a,a)||!authority.verifiedReservedGuardian(a))return null;
            if((phase==Step.START||phase==Step.FINISH)&&!authority.verifiedCast(a,castInput,phase,tick))return null;
            if(edge!=null&&!sameScope(a,current))return null;
            var observed=ownership.observe(world,guardian,tick,a.pokemon);
            if(observed.role()!=null||observed.decision().reason()!=Reason.BASE_ELIGIBLE
                ||!"F033".equals(observed.decision().family())||observed.ownership()==null||observed.ownership().session()!=a.nativeSession)return null;
            var gear=equipment.exact(world,guardian,tick);
            if(gear==null||gear.nativeSession()!=a.nativeSession||gear.profileRevision()!=a.profileRevision
                ||gear.guardianGrant()!=a.guardianRoleGrant||!sameScope(a,authority.current(server,world,guardian,tick))||!at(tick))return null;
            Hit event=null;
            if(edge!=null){
                var exact=authority.controlledAttack(a,edge.source,tick);
                if(!sameAttack(edge.attack,exact)||!nativeAttack(edge.source,exact,tick)||!at(tick))return null;
                int delta=0;
                if(edge.received){
                    float after=guardian.method_6032();
                    if(!NativeDamageReadback.bounded(edge.priorHealth,edge.priorAbsorption,after,guardian.method_6067(),proposed))return null;
                    delta=units(edge.priorHealth-after);
                    if(delta<0||delta>edge.claimedUnits)return null;
                }
                event=new Hit(exact.id,exact.action,guardian,exact.arena,tick,edge.claimedUnits,true,true,false,edge.received,delta);
            }
            var t=gear.title();
            return new Frame(observed.ownership(),new Guardian(a.nativeSession,a.profileRevision,a.guardianRoleGrant,owner),a.affinity,
                a.currentFamilyEligibility,a.pokemon,a.activeAron,a.exactArena,true,
                new Chest(OREGUARD,t.instance(),t.generation(),t.owner(),2,gear.exactStack()),true,event);
        }
        @Override public boolean reservedGuardian(Guardian g){
            if(g==null||!running)return false;
            var n=authority.current(server,world,guardian,server.method_3780());
            return sameScope(n,n)&&g.owner().equals(guardian.method_5667())&&g.session()==n.nativeSession&&g.profileRevision()==n.profileRevision
                &&g.roleGrant()==n.guardianRoleGrant&&authority.verifiedReservedGuardian(n);
        }
        @Override public Commit applyOnce(Frame frame,Plan plan){
            if(!running||edge==null||edge.received||!at(edge.tick)||plan==null||plan.hit()!=frame.hit()||plan.hit().nativeAction()!=edge.attack.action
                ||plan.hit().units()!=edge.claimedUnits||proposed!=edge.observedAmount||guardian.method_6032()!=edge.priorHealth||guardian.method_6067()!=edge.priorAbsorption)return Commit.REFUSED;
            var snapshot=edge;
            var fresh=current(guardian.method_5667(),snapshot.tick,Step.DAMAGE_PLAN);
            if(edge!=snapshot||fresh==null||!at(snapshot.tick)||!fresh.root().same(frame.root())||!fresh.hit().equals(frame.hit())
                ||!fresh.chest().equals(frame.chest())||fresh.chest().nativeStack()!=frame.chest().nativeStack()
                ||fresh.guardian().roleGrant()!=frame.guardian().roleGrant()||fresh.guardian().profileRevision()!=frame.guardian().profileRevision()
                ||guardian.method_6032()!=snapshot.priorHealth||guardian.method_6067()!=snapshot.priorAbsorption)return Commit.REFUSED;
            float reduced=conservative(snapshot.observedAmount,plan.reduction());
            if(reduced==snapshot.observedAmount)return Commit.REFUSED;
            proposed=reduced;
            return Commit.APPLIED;
        }
    }
}
