package origins.partybond.root;

import java.util.Objects;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1297;
import net.minecraft.class_1299;
import net.minecraft.class_1308;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_269;
import net.minecraft.class_266;
import net.minecraft.class_274;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_3959;
import net.minecraft.class_7923;
import net.minecraft.class_8111;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.HunterAimPracticePermit.*;

/** OFF typed Frostpine-only Hunter writer. No wild/player targets, default registration, status, XP, or general PvE balance. */
final class PrivateHunterAimPracticeWriter{
    private static final HunterRegistrationGate<PrivateHunterAimPracticeWriter> SLOT=new HunterRegistrationGate<>();
    private static final int[] XP={0,1,3,6,10,15,21,28,36,45}, NODES={2,4,7,10};
    private static final int MISSING=Integer.MIN_VALUE;
    record Binding(MinecraftServer s,class_3218 world,class_3222 actor,class_3244 connection,class_1308 dummy,
                   Object session,Object audit,UUID deployment,long gen,int tick){
        HunterRegistrationGate.Lease lease(){return new HunterRegistrationGate.Lease(s,world,actor,connection,dummy,session,audit,gen);}
        boolean same(Binding b){return b!=null&&s==b.s&&world==b.world&&actor==b.actor&&connection==b.connection&&dummy==b.dummy
            &&session==b.session&&audit==b.audit&&Objects.equals(deployment,b.deployment)&&gen==b.gen;}
    }
    record Intent(Object exactOperation,Object session,Object authorization,long ordinal,int tick,Ledger admitted,
                  boolean currentHunterAim,boolean originalWriterSuppressed){
        boolean matches(Object nativeSession,Object authority,int now,Ledger current){
            return session==nativeSession&&authorization==authority&&tick==now&&admitted!=null&&admitted.equals(current);
        }
    }
    interface Independent{
        Binding fresh(MinecraftServer s,class_3218 w,class_3222 actor,class_1308 dummy,int t);
        default void retired(Binding b){}
    }
    interface Practice{
        /** Current independently accepted cast from native producer; not any raw damage source, tag, score or button. */
        Intent exact(Binding b,int t);
        default void acknowledged(Binding b,Intent used,Status status){}
    }
    record Ledger(int level,int xp,int points,Variant branch,int tierBits){}
    private final Binding b;private final Independent independent;private final Practice input;
    private final class_269 board;private final class_266 cooldownObjective;
    private final HunterAimPracticePermit permit=new HunterAimPracticePermit();
    private volatile boolean closed;private boolean busy,reading;private int last;
    private PrivateHunterAimPracticeWriter(Binding b,Independent a,Practice p,class_269 board,class_266 objective){
        this.b=b;independent=a;input=p;this.board=board;cooldownObjective=objective;last=b.tick;
    }

    static PrivateHunterAimPracticeWriter arm(boolean on,MinecraftServer s,class_3218 w,class_3222 m,class_1308 dummy,
                                             Independent independent,Practice p){
        if(!on||s==null||w==null||m==null||dummy==null||!s.method_18854()||independent==null||p==null
            ||(Object)independent==p||!SLOT.free())return null;
        try{
            int t=s.method_3780();var h=m.field_13987;
            var board=s.method_3845();var objective=board.method_1170("owad_cool");
            if(objective==null||objective.method_1116()!=class_274.field_1468)return null;
            if(!pinnedVersions()||!nativeScope(s,w,m,h,dummy)||ledger(s,m)==null)return null;
            var b=independent.fresh(s,w,m,dummy,t);
            if(b==null||b.s!=s||b.world!=w||b.actor!=m||b.connection!=h||b.dummy!=dummy||b.tick!=t||b.deployment==null
                ||b.deployment.equals(new UUID(0,0))||!b.lease().valid())return null;
            var c=new PrivateHunterAimPracticeWriter(b,independent,p,board,objective);
            return SLOT.arm(b.lease(),c,c::current,PrivateHunterAimPracticeWriter::register)?c:null;
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    private static void register(){
        ServerTickEvents.END_SERVER_TICK.register(PrivateHunterAimPracticeWriter::end);
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivateHunterAimPracticeWriter::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivateHunterAimPracticeWriter::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(PrivateHunterAimPracticeWriter::stop);
    }
    private static boolean pinnedVersions(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String v){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    static boolean scopedCastStance(V p){
        if(p==null||!p.valid()||Math.abs(p.y()-105)>.025||Math.abs(p.x()+1293.5)>.22)return false;
        return Math.abs(p.z()+454.5)<=.22;
    }
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static class_243 nativeV(V p){return new class_243(p.x(),p.y(),p.z());}
    private static boolean nativeScope(MinecraftServer s,class_3218 w,class_3222 p,class_3244 handler,class_1308 dummy){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()||!s.method_43500()
           ||w.method_8503()!=s||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        if(!cfg.field_16813||!cfg.field_39018||!cfg.field_16805||cfg.field_16818||cfg.field_16819||cfg.field_16806||cfg.field_44985
           ||!"127.0.0.1".equals(cfg.field_16829)||!"127.0.0.1".equals(s.method_3819()))return false;
        var mgr=s.method_3760();var id=p.method_7334();
        if(!mgr.method_14614()||id==null||!p.method_5667().equals(id.getId())||!mgr.method_14587(id)||mgr.method_14569(id)
            ||mgr.method_14602(p.method_5667())!=p||p.method_37908()!=w||!p.method_5805()||p.method_31481()||!p.method_24828()
            ||handler==null||p.field_13987!=handler||handler.method_32311()!=p||p.field_13974.method_14257()!=class_1934.field_9216
            ||!scopedCastStance(v(p.method_19538()))||w.method_14190(dummy.method_5667())!=dummy||!exactDummy(w,dummy)
            ||!FrostpineGuardCourt.exactBakedWitnesses(w))return false;
        var playerArea=p.method_24515();
        if(!w.method_8398().method_12123(playerArea.method_10263()>>4,playerArea.method_10260()>>4))return false;
        if(!clear(w,playerArea)||!clear(w,playerArea.method_10084())
           ||w.method_8320(playerArea.method_10074()).method_26215())return false;
        var candidates=w.method_8390(class_1308.class,new class_238(-1296,104,-448,-1293,107,-445),e->exactDummy(w,e));
        return candidates.size()==1&&candidates.getFirst()==dummy;
    }
    private static boolean exactDummy(class_3218 w,class_1308 a){
        if(a.method_37908()!=w||a.method_31481()||!a.method_5805()||a.method_5864()!=class_1299.field_6074
            ||!a.method_5987()||!a.method_5752().contains("owad.frostpine_dummy")
            ||!"minecraft:empty".equals(a.method_5989().method_29177().toString()))return false;
        var p=a.method_19538();return FrostpineGuardCourt.anchorPosition(p.field_1352,p.field_1351,p.field_1350);
    }
    private static boolean clear(class_3218 w,class_2338 p){
        var block=w.method_8320(p).method_26204();
        String id=class_7923.field_41175.method_10221(block).toString();
        return "minecraft:air".equals(id)||"minecraft:cave_air".equals(id);
    }
    private static int score(class_269 board,class_9015 p,String k){
        var objective=board.method_1170(k);if(objective==null)return MISSING;
        var r=board.method_55430(p,objective);return r==null?MISSING:r.method_55397();
    }
    private static Ledger ledger(MinecraftServer s,class_3222 p){
        var board=s.method_3845();var armed=class_9015.method_55422("#armed");
        if(score(board,armed,"owca_gate")!=1||score(board,armed,"owpa_gate")!=1||score(board,armed,"owad_gate")!=0
            ||score(board,armed,"owhat_gate")!=0||score(board,class_9015.method_55422("#talents"),"owtal_gate")!=1
            ||score(board,p,"owzp_class")!=3||score(board,p,"owpa_home")!=1||score(board,p,"owz_realm")!=1
            ||score(board,p,"owpa_slot1")!=1||score(board,p,"owca_death")!=0||score(board,p,"owz_entry_safe")!=0)return null;
        int lv=score(board,p,"owzp_lv"),xp=score(board,p,"owzp_xp"),points=score(board,p,"owzp_pt");
        if(lv<2||lv>10||xp<XP[lv-1]||xp>(lv==10?45:XP[lv]-1)||points<0||points>9)return null;
        Variant kind=null;int spent=0,tierBits=0;
        for(int tier:NODES){
            int chosen=score(board,p,"owzp_t"+tier);
            if(chosen<0||chosen>2||chosen>0&&lv<tier)return null;
            if(tier==2)kind=Variant.current(chosen);
            tierBits=(tierBits<<2)|chosen;
            if(chosen!=0)spent++;
        }
        return kind!=null&&points+spent==lv-1?new Ledger(lv,xp,points,kind,tierBits):null;
    }
    static boolean scopeForTrigger(Binding b){
        return b!=null&&b.s.method_18854()&&nativeScope(b.s,b.world,b.actor,b.connection,b.dummy)&&ledger(b.s,b.actor)!=null;
    }
    static Ledger exactLedger(Binding b){return b!=null&&b.s.method_18854()?ledger(b.s,b.actor):null;}
    private boolean ownsBoard(){return b.s.method_3845()==board&&board.method_1170("owad_cool")==cooldownObjective;}
    private boolean current(){
        if(closed||reading||!b.s.method_18854())return false;
        reading=true;
        try{
            int t=b.s.method_3780();
            var now=independent.fresh(b.s,b.world,b.actor,b.dummy,t);
            return b.same(now)&&now.tick==t&&ownsBoard()&&nativeScope(b.s,b.world,b.actor,b.connection,b.dummy)
                &&ledger(b.s,b.actor)!=null&&b.s.method_3780()==t;
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{reading=false;}
    }
    private Read segment(V from,V at){
        int ax=(int)Math.floor(Math.min(from.x(),at.x()))>>4,bx=(int)Math.floor(Math.max(from.x(),at.x()))>>4;
        int az=(int)Math.floor(Math.min(from.z(),at.z()))>>4,bz=(int)Math.floor(Math.max(from.z(),at.z()))>>4;
        for(int x=ax;x<=bx;x++)for(int z=az;z<=bz;z++)if(!b.world.method_8398().method_12123(x,z))return Read.UNKNOWN;
        if(!clear(b.world,class_2338.method_49637(at.x(),at.y(),at.z())))return Read.OBSTRUCTED;
        var hit=b.world.method_17742(new class_3959(nativeV(from),nativeV(at),class_3959.class_3960.field_17558,
                                                   class_3959.class_242.field_1348,b.actor));
        return hit.method_17783()==class_239.class_240.field_1333?Read.OPEN:Read.OBSTRUCTED;
    }
    private Ray ray(Variant kind){return aim(v(b.actor.method_33571()),v(b.actor.method_5828(1)),v(b.dummy.method_19538()),kind,this::segment);}
    private int cooldown(){
        if(!ownsBoard())return MISSING;
        var r=board.method_55430(b.actor,cooldownObjective);return r==null?0:r.method_55397();
    }
    private boolean writeCooldown(int before,int after){
        if(!ownsBoard()||!SLOT.owns(this)||cooldown()!=before)return false;
        board.method_1180(b.actor,cooldownObjective).method_55410(after);return cooldown()==after;
    }
    private Use operation(Intent p,Ledger l,int tick){
        if(p==null||!p.matches(b.session,b.audit,tick,l))return null;
        return new Use(b.world,b.actor,b.dummy,b.connection,b.session,b.audit,p.exactOperation,p.ordinal,tick,l.branch,p.currentHunterAim,
                       p.originalWriterSuppressed);
    }
    private void flush(){
        if(busy||reading||!b.s.method_18854()||!SLOT.owns(this))return;
        busy=true;
        try{
            if(!current()){retire(SLOT.retire(this));return;}
            int t=b.s.method_3780();if(t<=last)return;last=t;
            int cd=cooldown();if(cd<0||cd>COOLDOWN){retire(SLOT.retire(this));return;}
            if(cd>0){if(!writeCooldown(cd,cd-1))retire(SLOT.retire(this));return;}
            var l=ledger(b.s,b.actor);if(l==null)return;
            var i=input.exact(b,t);var a=operation(i,l,t);if(a==null||!a.valid())return;
            var first=ray(l.branch);
            var i2=input.exact(b,t);
            if(!current()||!l.equals(ledger(b.s,b.actor))||b.s.method_3780()!=t||!SLOT.owns(this))return;
            var confirmed=ray(l.branch);
            Status out=permit.cast(a,operation(i2,l,t),first,confirmed,new Host(){
                @Override public boolean claimExactPracticeCooldown(){return writeCooldown(0,COOLDOWN);}
                @Override public boolean shortenCooldownOnConfirmedHit(int from,int to){
                    return current()&&l.equals(ledger(b.s,b.actor))&&t==b.s.method_3780()&&writeCooldown(from,to);
                }
                @Override public boolean damageOneExactPracticeDummy(Variant choice,Ray path){
                    if(!current()||!Objects.equals(path,ray(choice))||!l.equals(ledger(b.s,b.actor))||b.s.method_3780()!=t
                        ||!SLOT.owns(PrivateHunterAimPracticeWriter.this)||b.dummy.method_6032()<=choice.nominal)return false;
                    var src=b.actor.method_48923().method_48802(b.actor);
                    if(!src.method_49708(class_8111.field_42320)||src.method_5526()!=b.actor||src.method_5529()!=b.actor)return false;
                    float prior=b.dummy.method_6032();
                    boolean accepted=b.dummy.method_5643(src,choice.nominal);
                    float after=b.dummy.method_6032();
                    double actual=(double)prior-after,slack=(double)Math.ulp(prior)+Math.ulp(after);
                    if(!Float.isFinite(after)||after<=0||actual<0||actual>choice.nominal+slack)
                        throw new IllegalStateException("unknown fixed practice damage outcome");
                    return accepted&&actual>0;
                }
            });
            if(out==Status.UNKNOWN_RETIRED)retire(SLOT.retire(this));
            else if(out==Status.MISS||out==Status.HIT||out==Status.NATIVE_REFUSED)input.acknowledged(b,i,out);
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{busy=false;}
    }
    private static void end(MinecraftServer s){
        var c=SLOT.owner();if(c!=null&&c.b.s==s)c.flush();
    }
    private static void unload(class_1297 e,class_3218 w){retire(SLOT.leaveWorld(w,e));}
    private static void disconnect(class_3244 h,MinecraftServer s){retire(SLOT.disconnect(s,h));}
    private static void stop(MinecraftServer s){retire(SLOT.stop(s));}
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivateHunterAimPracticeWriter c){
        if(c==null)return;c.closed=true;c.permit.close();
        try{c.independent.retired(c.b);}catch(RuntimeException|LinkageError denied){}
    }
}