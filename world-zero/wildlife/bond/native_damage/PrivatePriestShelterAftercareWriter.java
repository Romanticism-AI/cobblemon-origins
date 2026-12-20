package origins.partybond.root;

import java.util.List;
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
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_269;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_7923;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PriestAidPermit.*;

/** OFF private canonical Priest Lv4 A/B aid. One reviewed native heal, one optional Aftercare, no default registration. */
final class PrivatePriestShelterAftercareWriter {
    private static final HunterRegistrationGate<PrivatePriestShelterAftercareWriter> SLOT=new HunterRegistrationGate<>();
    static final String COURT_WITNESS_SHA="022474c6e932ce58ccf0085c9b4e53b5ffcb6d0157eb9ddaa5c6131f6189768b";
    private static final int[] XP={0,1,3,6,10,15,21,28,36,45}, NODES={2,4,7,10};
    private static final int MISSING=Integer.MIN_VALUE;
    record Bind(MinecraftServer server,class_3218 world,class_3222 caster,class_3222 target,class_3244 casterHandler,
                class_3244 targetHandler,Object casterSession,Object targetSession,Object authority,UUID deployment,long gen,int tick){
        boolean exact(Bind b){return b!=null&&server==b.server&&world==b.world&&caster==b.caster&&target==b.target
            &&casterHandler==b.casterHandler&&targetHandler==b.targetHandler&&casterSession==b.casterSession
            &&targetSession==b.targetSession&&authority==b.authority&&Objects.equals(deployment,b.deployment)&&gen==b.gen;}
        HunterRegistrationGate.Lease lease(){return new HunterRegistrationGate.Lease(server,world,caster,casterHandler,target,
                                                                                      casterSession,authority,gen);}
    }
    record Consent(class_3222 nativeTarget,class_3244 connection,Object session,Object token,int expires,int tick,
                   boolean positiveOptIn,boolean noQueuedWithdrawal){}
    record Accepted(Object op,Object authority,Object casterSession,long seq,int tick,int level,int choice,boolean actualPriestAidCast,
                    boolean originalHealingAndWardSuppressed){}
    interface Independent{
        /** Exact externally verified private authentication/opt-in of both participants, and review-only admitted deployment. */
        Bind exact(MinecraftServer s,class_3218 w,class_3222 caster,class_3222 target,int t);
        default void retired(Bind b){}
    }
    interface Practice {
        /** Same-tick server-originated accepted aid action; no score/request is sufficient evidence. */
        Accepted cast(Bind b,int t);
        /** Returns protocol-native current consent after pending withdrawal priority, no tags or inferred friendship. */
        Consent liveConsent(Bind b,class_3222 possibleTarget,int tick);
        /** Global fact: candidate roster available, all queued withdrawals processed before this callback. */
        boolean priorWithdrawalsSettled(Bind b,int tick);
        default void acknowledged(Bind b,Accepted used,Outcome nativeOutcome){}
    }
    private record Ledger(int level,int xp,int points,int choice){}
    record NativeChoice(int level,int choice){}
    static NativeChoice exactChoice(Bind b){
        if(b==null||!b.server.method_18854())return null;
        var l=ledger(b.server,b.caster);return l==null?null:new NativeChoice(l.level,l.choice);
    }
    private final Bind b;private final Independent authority;private final Practice practice;
    private final PriestAidPermit permit=new PriestAidPermit();
    private volatile boolean closed;
    private boolean reading,working;private int last=-1;
    private PrivatePriestShelterAftercareWriter(Bind b,Independent a,Practice p){this.b=b;authority=a;practice=p;last=b.tick;}
    static PrivatePriestShelterAftercareWriter arm(boolean on,MinecraftServer s,class_3218 w,class_3222 caster,class_3222 target,
                                                  Independent authority,Practice practice){
        if(!on||s==null||w==null||caster==null||target==null||caster==target||!s.method_18854()||authority==null||practice==null
            ||(Object)authority==practice||!SLOT.free())return null;
        try{
            int t=s.method_3780();
            if(!privateWorld(s,w)||!pinnedVersions()||!court(w)||!player(w,caster,caster.field_13987)||!player(w,target,target.field_13987)
                ||ledger(s,caster)==null||!eligibleRoleAndNotUndead(s,target))return null;
            var now=authority.exact(s,w,caster,target,t);
            if(now==null||now.server!=s||now.world!=w||now.caster!=caster||now.target!=target||now.casterHandler!=caster.field_13987
                ||now.targetHandler==null||now.targetHandler!=target.field_13987||now.targetSession==null||now.targetSession==now.casterSession
                ||now.targetHandler==now.casterHandler||!now.lease().valid()||now.tick!=t||now.deployment==null
                ||now.deployment.equals(new UUID(0,0)))return null;
            var candidate=new PrivatePriestShelterAftercareWriter(now,authority,practice);
            return SLOT.arm(now.lease(),candidate,candidate::valid,PrivatePriestShelterAftercareWriter::register)?candidate:null;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private static void register(){
        ServerTickEvents.END_SERVER_TICK.register(PrivatePriestShelterAftercareWriter::end);
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivatePriestShelterAftercareWriter::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivatePriestShelterAftercareWriter::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivatePriestShelterAftercareWriter::stop);
    }
    private static boolean pinnedVersions(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String v){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean privateWorld(MinecraftServer s,class_3218 w){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()
            ||!s.method_43500()||w.method_8503()!=s||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179))return false;
        var p=d.method_16705();
        return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819&&!p.field_16806&&!p.field_44985
            &&"127.0.0.1".equals(p.field_16829)&&"127.0.0.1".equals(s.method_3819())&&s.method_3760().method_14614();
    }
    private static boolean court(class_3218 w){
        for(int x=-1177;x<=-1175;x++)for(int z=-503;z<=-501;z++)if(!w.method_8398().method_12123(x>>4,z>>4))return false;
        for(int x=-1177;x<=-1175;x++)for(int z=-503;z<=-501;z++){
            for(int y=115;y<=118;y++){
                var material=w.method_8320(new class_2338(x,y,z)).method_26204();
                if(!(y==115?"minecraft:polished_andesite":"minecraft:air").equals(class_7923.field_41175.method_10221(material).toString()))
                    return false;
            }
        }
        return true;
    }
    static boolean atCourt(double x,double y,double z){
        double dx=x+1175.5,dy=y-116,dz=z+501.5;
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)&&dx*dx+dy*dy+dz*dz<=4;
    }
    private static boolean player(class_3218 w,class_3222 a,class_3244 h){
        var s=w.method_8503();var mgr=s.method_3760();var gp=a.method_7334();var pos=a.method_19538();
        if(gp==null||!a.method_5667().equals(gp.getId())||!mgr.method_14587(gp)||mgr.method_14569(gp)
            ||mgr.method_14602(a.method_5667())!=a||a.method_37908()!=w||a.method_31481()||!a.method_5805()||!a.method_24828()
            ||h==null||a.field_13987!=h||h.method_32311()!=a||a.field_13974.method_14257()!=class_1934.field_9216
            ||!atCourt(pos.field_1352,pos.field_1351,pos.field_1350))return false;
        var b=s.method_3845();
        return score(b,a,"owz_realm")==1&&score(b,a,"owpa_home")==1&&score(b,a,"owpa_slot1")==1
            &&score(b,a,"owca_death")==0&&score(b,a,"owz_entry_safe")==0;
    }
    private static int score(class_269 b,class_9015 p,String key){
        var o=b.method_1170(key);if(o==null)return MISSING;
        var s=b.method_55430(p,o);return s==null?MISSING:s.method_55397();
    }
    private static Ledger ledger(MinecraftServer s,class_3222 c){
        var b=s.method_3845();var op=class_9015.method_55422("#armed");
        if(score(b,op,"owca_gate")!=1||score(b,op,"owpa_gate")!=1||score(b,op,"owpy_gate")!=0
            ||score(b,op,"owpr4_gate")!=0||score(b,class_9015.method_55422("#talents"),"owtal_gate")!=1
            ||score(b,c,"owzp_class")!=5)return null;
        int lv=score(b,c,"owzp_lv"),xp=score(b,c,"owzp_xp"),pt=score(b,c,"owzp_pt");
        if(lv<4||lv>10||pt<0||pt>9||xp<XP[lv-1]||xp>(lv==10?45:XP[lv]-1))return null;
        int used=0,choice=0;
        for(int n:NODES){
            int mark=score(b,c,"owzp_t"+n);
            if(mark<0||mark>2||mark!=0&&lv<n)return null;
            if(n==4)choice=mark;
            if(mark!=0)used++;
        }
        return pt+used==lv-1&&recovery(choice)>0?new Ledger(lv,xp,pt,choice):null;
    }
    private static boolean eligibleRoleAndNotUndead(MinecraftServer s,class_3222 e){
        int role=score(s.method_3845(),e,"owzp_class"),lv=score(s.method_3845(),e,"owzp_lv");
        return role>=1&&role<=4&&lv>=1&&lv<=10&&!e.method_5999();
    }
    static boolean scopeForTrigger(Bind b,class_3222 actor,class_3244 handler,boolean caster){return b!=null&&actor!=null&&b.server.method_18854()&&privateWorld(b.server,b.world)&&court(b.world)&&player(b.world,actor,handler)&&(caster?actor==b.caster&&ledger(b.server,actor)!=null:actor!=b.caster&&eligibleRoleAndNotUndead(b.server,actor));}
    private boolean valid(){
        if(!b.server.method_18854()||closed||reading)return false;
        reading=true;
        try{
            var s=b.server;int t=s.method_3780();
            var a=authority.exact(s,b.world,b.caster,b.target,t);
            return b.exact(a)&&a.tick==t&&privateWorld(s,b.world)&&court(b.world)&&ledger(s,b.caster)!=null
                &&player(b.world,b.caster,b.casterHandler)&&player(b.world,b.target,b.targetHandler)
                &&eligibleRoleAndNotUndead(s,b.target)&&b.caster.method_19538().method_1025(b.target.method_19538())<=9
                &&s.method_3780()==t;
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{reading=false;}
    }
    private Consent unique(int t){
        if(!practice.priorWithdrawalsSettled(b,t))return null;
        List<class_3222> roster=List.copyOf(b.server.method_3760().method_14571());if(roster.size()>64)return null;
        Consent found=null;float health,max;
        for(var c:roster){
            if(c==b.caster||c.method_37908()!=b.world
                ||c.method_19538().method_1025(b.caster.method_19538())>9||!player(b.world,c,c.field_13987)
                ||!eligibleRoleAndNotUndead(b.server,c))continue;
            health=c.method_6032();max=c.method_6063();
            if(!Float.isFinite(health)||!Float.isFinite(max)||health<=0||health>=max)continue;
            var a=practice.liveConsent(b,c,t);
            if(a==null||a.nativeTarget!=c||a.connection!=c.field_13987||a.session==null||a.token==null||a.tick!=t
                ||a.expires<=t||a.expires-t>600||!a.positiveOptIn||!a.noQueuedWithdrawal)continue;
            if(found!=null)return null;
            found=a;
        }
        return found!=null&&found.nativeTarget==b.target&&found.connection==b.targetHandler&&found.session==b.targetSession?found:null;
    }
    private int cooldown(){
        int v=score(b.server.method_3845(),b.caster,"owpy_cool");
        return v==MISSING&&b.server.method_3845().method_1170("owpy_cool")!=null?0:v;
    }
    private boolean cooldownWrite(int expected,int next){
        var board=b.server.method_3845();var o=board.method_1170("owpy_cool");
        if(o==null||o.method_1116()!=net.minecraft.class_274.field_1468||cooldown()!=expected||!SLOT.owns(this))return false;
        board.method_1180(b.caster,o).method_55410(next);
        return cooldown()==next;
    }
    private static void end(MinecraftServer s){
        var a=SLOT.owner();if(a!=null&&a.b.server==s)a.flush();
    }
    private void flush(){
        if(working||reading||!b.server.method_18854()||!SLOT.owns(this))return;
        working=true;
        try{
            if(!valid()||!SLOT.owns(this)){retire(SLOT.retire(this));return;}
            int t=b.server.method_3780(), cd=cooldown();
            if(t<=last)return;last=t;
            if(cd<0||cd>RECOVERY_TICKS){retire(SLOT.retire(this));return;}
            if(cd>0){if(!cooldownWrite(cd,cd-1))retire(SLOT.retire(this));return;}
            var a=practice.cast(b,t);var consent=unique(t);var ledger=ledger(b.server,b.caster);
            if(!accepted(a,t,ledger)||consent==null)return;
            float hp=b.target.method_6032(),max=b.target.method_6063();
            var a2=practice.cast(b,t);var c2=unique(t);
            if(!accepted(a2,t,ledger)||!same(a,a2)||c2==null||consent.token!=c2.token||!valid()||!ledger.equals(ledger(b.server,b.caster))
                ||hp!=b.target.method_6032()||max!=b.target.method_6063()||cooldown()!=0||b.server.method_3780()!=t
                ||!practice.priorWithdrawalsSettled(b,t)||!SLOT.owns(this))return;
            var op=new Aid(b.world,b.caster,b.target,b.casterHandler,b.targetHandler,consent.token,b.casterSession,b.targetSession,
                           b.authority,a.op,a.seq,t,ledger.level,ledger.choice,hp,max,true,true,true);
            var result=permit.attempt(op,op,new Native(){
                @Override public float healInstantIAndMeasure(){
                    // Vanilla Instant Health strength 1.0, amplifier 0; NEVER enter the inverted-heal/damage branch.
                    if(b.target.method_5999()||b.target.method_6032()!=hp||b.target.method_6063()!=max
                        ||!ledger.equals(ledger(b.server,b.caster))||b.server.method_3780()!=t||cooldown()!=0
                        ||!SLOT.owns(PrivatePriestShelterAftercareWriter.this))return hp;
                    class_1294.field_5915.comp_349().method_5564(b.caster,b.caster,b.target,0,1.0);
                    return b.target.method_6032();
                }
                @Override public boolean installRecovery(int ticks){return ticks==recovery(ledger.choice)&&cooldownWrite(0,ticks);}
                @Override public boolean shouldAttemptAftercareNow(){
                    var newConsent=practice.liveConsent(b,b.target,t);
                    return valid()&&practice.priorWithdrawalsSettled(b,t)&&ledger.equals(ledger(b.server,b.caster))&&newConsent!=null&&newConsent.nativeTarget==b.target
                        &&newConsent.connection==b.targetHandler&&newConsent.session==b.targetSession&&newConsent.token==consent.token
                        &&newConsent.tick==t&&newConsent.expires>t&&newConsent.noQueuedWithdrawal&&newConsent.positiveOptIn
                        &&!b.target.method_6059(class_1294.field_5907)&&SLOT.owns(PrivatePriestShelterAftercareWriter.this);
                }
                @Override public boolean grantResistanceI40Ticks(){
                    return b.target.method_37222(new class_1293(class_1294.field_5907,AFTERCARE_TICKS,0,false,false),b.caster);
                }
            });
            if(result.state()==Status.AMBIGUOUS_RETIRED){retire(SLOT.retire(this));return;}
            if(result.state()==Status.HEALED||result.state()==Status.SHELTERED||result.state()==Status.NATIVE_REFUSED)
                practice.acknowledged(b,a,result);
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }
    private boolean accepted(Accepted a,int t,Ledger l){return l!=null&&a!=null&&a.level==l.level&&a.choice==l.choice&&a.op!=null&&a.authority==b.authority&&a.casterSession==b.casterSession
        &&a.seq>0&&a.tick==t&&a.actualPriestAidCast&&a.originalHealingAndWardSuppressed;}
    private static boolean same(Accepted a,Accepted d){return a.op==d.op&&a.seq==d.seq&&a.level==d.level&&a.choice==d.choice;}
    private static void unload(class_1297 e,class_3218 w){retire(SLOT.leaveWorld(w,e));}
    private static void disconnect(class_3244 h,MinecraftServer s){
        var a=SLOT.owner();
        if(a!=null&&a.b.server==s&&h==a.b.targetHandler)retire(SLOT.retire(a));
        else retire(SLOT.disconnect(s,h));
    }
    private static void stop(MinecraftServer s){retire(SLOT.stop(s));}
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivatePriestShelterAftercareWriter a){
        if(a==null)return;
        a.closed=true;a.permit.close();
        try{a.authority.retired(a.b);}catch(RuntimeException|LinkageError denied){}
    }
}
