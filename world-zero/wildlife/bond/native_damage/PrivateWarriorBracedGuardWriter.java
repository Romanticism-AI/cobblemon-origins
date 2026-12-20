package origins.partybond.root;

import java.util.Objects;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_1297;
import net.minecraft.class_1308;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_269;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.WarriorBracedGuardPermit.*;

/** OFF typed end-of-tick writer for review-only Warrior Lv2-A Braced Guard and Lv2-B Ready Guard. No damage mods, registration entrypoint or XP writes. */
final class PrivateWarriorBracedGuardWriter {
    private static final HunterRegistrationGate<PrivateWarriorBracedGuardWriter> SLOT=new HunterRegistrationGate<>();
    private static final int[] XP={0,1,3,6,10,15,21,28,36,45};
    private static final int[] TIERS={2,4,7,10};
    private static final int MISSING=Integer.MIN_VALUE;
    record Binding(MinecraftServer server,class_3218 world,class_3222 actor,class_3244 handler,class_1308 exactPracticeAnchor,
                   Object session,Object authorization,UUID deployment,long generation,int tick){
        HunterRegistrationGate.Lease lease(){return new HunterRegistrationGate.Lease(server,world,actor,handler,exactPracticeAnchor,
                                                                                      session,authorization,generation);}
        boolean same(Binding b){return b!=null&&server==b.server&&world==b.world&&actor==b.actor&&handler==b.handler
            &&exactPracticeAnchor==b.exactPracticeAnchor&&session==b.session&&authorization==b.authorization
            &&Objects.equals(deployment,b.deployment)&&generation==b.generation;}
    }
    interface IndependentAdmission {
        /** Externally verified native authentication/opt-in, review-only exact Frostpine deployment, protected practice geometry,
         * and native canonical profile. Whitelist, score, or a client's packet cannot establish this. Read-only game view. */
        Binding current(MinecraftServer s,class_3218 w,class_3222 p,class_1308 anchor,int tick);
        default void retired(Binding former){}
    }
    interface AcceptedCastSource {
        /** An independently attributed already accepted Warrior practice cast on this same tick, with the command effect removed.
         * Not a button, scoreboard alone, hit, damage, or our own acknowledgement. No gameplay writes during evaluation. */
        Cast exact(Binding binding,int tick);
        default void acknowledged(Binding current,Cast former,Result result){}
    }
    private record Ledger(int level,int branch,int xp,int points){}
    private final Binding binding;
    private final IndependentAdmission independent;
    private final AcceptedCastSource castSource;
    private final WarriorBracedGuardPermit permit=new WarriorBracedGuardPermit();
    private volatile boolean closed;
    private boolean checking,writing;
    private PrivateWarriorBracedGuardWriter(Binding b,IndependentAdmission i,AcceptedCastSource c){binding=b;independent=i;castSource=c;}
    static PrivateWarriorBracedGuardWriter arm(boolean requested,MinecraftServer s,class_3218 w,class_3222 actor,class_1308 anchor,
                                              IndependentAdmission independent,AcceptedCastSource source){
        if(!requested||s==null||w==null||actor==null||anchor==null||!s.method_18854()||independent==null||source==null
            ||(Object)independent==source||!SLOT.free())return null;
        try{
            var handler=actor.field_13987;
            int t=s.method_3780();
            if(!nativeExact(s,w,actor,handler,anchor)||!pinnedVersions()||ledger(s,actor)==null)return null;
            var b=independent.current(s,w,actor,anchor,t);
            if(b==null||b.server!=s||b.world!=w||b.actor!=actor||b.handler!=handler||b.exactPracticeAnchor!=anchor
                ||b.tick!=t||b.deployment==null||b.deployment.equals(new UUID(0,0))||!b.lease().valid())return null;
            var e=new PrivateWarriorBracedGuardWriter(b,independent,source);
            return SLOT.arm(b.lease(),e,e::liveFacts,PrivateWarriorBracedGuardWriter::register)?e:null;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private static void register(){
        ServerTickEvents.END_SERVER_TICK.register(PrivateWarriorBracedGuardWriter::end);
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivateWarriorBracedGuardWriter::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivateWarriorBracedGuardWriter::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivateWarriorBracedGuardWriter::stop);
    }
    private static boolean nativeExact(MinecraftServer s,class_3218 w,class_3222 p,class_3244 h,class_1308 anchor){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||w.method_8503()!=s||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179))
            return false;
        var cfg=d.method_16705();
        if(!cfg.field_16813||!cfg.field_39018||!cfg.field_16805||cfg.field_16818||cfg.field_16819||cfg.field_16806
            ||cfg.field_44985||!"127.0.0.1".equals(cfg.field_16829)||!"127.0.0.1".equals(s.method_3819()))return false;
        var mgr=s.method_3760();var profile=p.method_7334();
        return mgr.method_14614()&&profile!=null&&p.method_5667().equals(profile.getId())&&mgr.method_14587(profile)
            &&!mgr.method_14569(profile)&&mgr.method_14602(p.method_5667())==p&&p.method_37908()==w&&p.method_5805()
            &&!p.method_31481()&&p.method_24828()&&h!=null&&p.field_13987==h&&h.method_32311()==p
            &&p.field_13974.method_14257()==class_1934.field_9216
            &&anchor.method_37908()==w&&anchor.method_5805()&&!anchor.method_31481()&&w.method_14190(anchor.method_5667())==anchor;
    }
    private static boolean pinnedVersions(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String v){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static int score(class_269 board,class_9015 holder,String key){
        var o=board.method_1170(key);
        if(o==null)return MISSING;
        var read=board.method_55430(holder,o);
        return read==null?MISSING:read.method_55397();
    }
    private static Ledger ledger(MinecraftServer s,class_3222 actor){
        var b=s.method_3845();var armed=class_9015.method_55422("#armed");
        // Mutually exclusive. Missing scores cannot prove that the original writers are OFF.
        if(score(b,armed,"owad_gate")!=0||score(b,armed,"owgt_gate")!=0
            ||score(b,class_9015.method_55422("#talents"),"owtal_gate")!=1||score(b,armed,"owca_gate")!=1
            ||score(b,armed,"owpa_gate")!=1||score(b,actor,"owzp_class")!=1)return null;
        int lv=score(b,actor,"owzp_lv"),xp=score(b,actor,"owzp_xp"),pt=score(b,actor,"owzp_pt");
        if(lv<2||lv>10||xp<XP[lv-1]||xp>(lv==10?45:XP[lv]-1)||pt<0||pt>9)return null;
        int used=0,branch=0;
        for(int tier:TIERS){
            int select=score(b,actor,"owzp_t"+tier);
            if(select<0||select>2||select>0&&lv<tier)return null;
            if(tier==2)branch=select;
            if(select>0)used++;
        }
        return pt+used==lv-1&&duration(branch)>0?new Ledger(lv,branch,xp,pt):null;
    }
    record NativeBranch(int level,int choice){}
    static NativeBranch exactBranch(MinecraftServer server,class_3222 player){var admitted=ledger(server,player);
        return admitted==null?null:new NativeBranch(admitted.level,admitted.branch);}
    private boolean liveFacts(){
        if(closed||checking||!binding.server.method_18854())return false;
        checking=true;
        try{
            var b=binding;var s=b.server;int t=s.method_3780();
            var store=ledger(s,b.actor);
            if(store==null||!nativeExact(s,b.world,b.actor,b.handler,b.exactPracticeAnchor))return false;
            var a=independent.current(s,b.world,b.actor,b.exactPracticeAnchor,t);
            return b.same(a)&&a.tick==t&&s.method_3780()==t&&store.equals(ledger(s,b.actor))
                &&nativeExact(s,b.world,b.actor,b.handler,b.exactPracticeAnchor);
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{checking=false;}
    }
    private boolean scoped(Cast p,Ledger score,int tick){
        var b=binding;
        return p!=null&&p.world()==b.world&&p.actor()==b.actor&&p.connection()==b.handler&&p.session()==b.session
            &&p.authority()==b.authorization&&p.tick()==tick&&p.level()==score.level&&p.choice()==score.branch;
    }
    private static void end(MinecraftServer s){
        var c=SLOT.owner();if(c!=null&&c.binding.server==s)c.flush();
    }
    private void flush(){
        var b=binding;var s=b.server;
        if(writing||checking||!s.method_18854()||!SLOT.owns(this))return;
        writing=true;
        try{
            if(!liveFacts()){retire(SLOT.retire(this));return;}
            final int t=s.method_3780();
            final Ledger before=ledger(s,b.actor);
            if(before==null)return;
            var proposed=castSource.exact(b,t);
            if(!scoped(proposed,before,t))return;
            var checked=castSource.exact(b,t);
            if(!scoped(checked,before,t)||!liveFacts()||!before.equals(ledger(s,b.actor))
                ||s.method_3780()!=t||!SLOT.owns(this))return;
            Result result=permit.settle(proposed,checked,b.actor.method_6059(class_1294.field_5907),
                 ()->{
                    int ticks=duration(checked.choice());
                    if(!SLOT.owns(this)||b.actor.method_6059(class_1294.field_5907))return false;
                    boolean accepted=b.actor.method_37222(new class_1293(class_1294.field_5907,ticks,AMPLIFIER,false,false),b.actor);
                    var live=b.actor.method_6112(class_1294.field_5907);
                    return accepted&&live!=null&&live.method_5578()==ticks&&live.method_5584()==AMPLIFIER;
                 });
            if(result==Result.AMBIGUOUS_RETIRED)retire(SLOT.retire(this));
            if(result==Result.APPLIED||result==Result.NATIVE_REFUSED||result==Result.RESISTANCE_PRESENT||result==Result.AMBIGUOUS_RETIRED)
                castSource.acknowledged(b,proposed,result);
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{writing=false;}
    }
    private static void unload(class_1297 e,class_3218 w){retire(SLOT.leaveWorld(w,e));}
    private static void disconnect(class_3244 h,MinecraftServer s){retire(SLOT.disconnect(s,h));}
    private static void stop(MinecraftServer s){retire(SLOT.stop(s));}
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivateWarriorBracedGuardWriter c){
        if(c==null)return;
        c.closed=true;c.permit.close();
        try{c.independent.retired(c.binding);}catch(RuntimeException|LinkageError denied){}
    }
}
