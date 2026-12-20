package origins.partybond.root;

import java.util.Objects;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_1297;
import net.minecraft.class_1934;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_269;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_3959;
import net.minecraft.class_7923;
import net.minecraft.class_8111;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;

import net.minecraft.class_2168;
import net.minecraft.class_2561;
import net.minecraft.class_266;
import net.minecraft.class_274;
import static origins.partybond.root.RogueSidestepPractice.*;

/** Separate OFF native candidate for reviewed Stillwing Rogue A/B. No entrypoint or authentication issuer. */
public final class PrivateRogueSidestepTrigger{
    private static final HunterRegistrationGate<PrivateRogueSidestepTrigger> SLOT=new HunterRegistrationGate<>();
    private static final String TRIGGER="owrg_private", COOLDOWN="owst_cd";
    private static final int[] XP={0,1,3,6,10,15,21,28,36,45}, NODES={2,4,7,10};
    private static final int MISSING=Integer.MIN_VALUE;
    private static volatile boolean transformed;
    private static final java.util.concurrent.atomic.AtomicBoolean PREPARING=new java.util.concurrent.atomic.AtomicBoolean();
    private static volatile boolean movementFaulted;
    record Binding(MinecraftServer s,class_3218 world,class_3222 actor,class_3244 connection,Object court,
                   Object session,Object audit,UUID deployment,long gen,int tick){
        HunterRegistrationGate.Lease lease(){return new HunterRegistrationGate.Lease(s,world,actor,connection,court,session,audit,gen);}
        boolean same(Binding b){
            return b!=null&&s==b.s&&world==b.world&&actor==b.actor&&connection==b.connection&&court==b.court
                &&session==b.session&&audit==b.audit&&Objects.equals(deployment,b.deployment)&&gen==b.gen;
        }
    }
    interface Independent{
        /** Authenticated native account and private opt-in; exact deployment, baked court and exclusive old/new cooldown
         * writer proof required. Neither a trigger, Fabric mod presence, nor a scoreboard grants authority. */
        Binding fresh(MinecraftServer s,class_3218 w,class_3222 p,int tick);
        default void retired(Binding binding){}
    }
    private final Binding b;private final Independent authority;private final class_269 board;
    private final class_266 trigger,cooldown;private final Window window;
    private boolean checking,working;private volatile boolean closed;
    private PrivateRogueSidestepTrigger(Binding b,Independent a,class_269 board,class_266 trigger,class_266 cd){
        this.b=b;authority=a;this.board=board;this.trigger=trigger;cooldown=cd;window=new Window(b.tick);
    }
    private record Ledger(int level,int xp,int points,Variant branch){}
    private static boolean pinnedVersions(){
        return loaded("minecraft","1.21.1")&&loaded("fabricloader","0.20.1")
            &&loaded("fabric-api","0.116.19+1.21.1")&&loaded("cobblemon","1.8.4+1.21.1");
    }
    private static boolean loaded(String id,String v){
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);
    }
    private static boolean nativeScope(MinecraftServer s,class_3218 w,class_3222 p,class_3244 handler){
        if(!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()||!s.method_43500()
           ||w.method_8503()!=s||s.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179))return false;
        var cfg=d.method_16705();
        if(!cfg.field_16813||!cfg.field_39018||!cfg.field_16805||cfg.field_16818||cfg.field_16819||cfg.field_16806||cfg.field_44985
           ||!"127.0.0.1".equals(cfg.field_16829)||!"127.0.0.1".equals(s.method_3819()))return false;
        var mgr=s.method_3760();var id=p.method_7334();
        if(!mgr.method_14614()||id==null||!p.method_5667().equals(id.getId())||!mgr.method_14587(id)||mgr.method_14569(id)
            ||mgr.method_14602(p.method_5667())!=p||p.method_37908()!=w||!p.method_5805()||p.method_31481()
            ||handler==null||p.field_13987!=handler||handler.method_32311()!=p||p.field_13974.method_14257()!=class_1934.field_9216
)return false;
        return !p.method_5765()&&!p.method_5799()&&exactPad(w);
    }
    private static int score(class_269 board,class_9015 p,String k){
        var objective=board.method_1170(k);if(objective==null)return MISSING;
        var r=board.method_55430(p,objective);return r==null?MISSING:r.method_55397();
    }
    private static Ledger ledger(MinecraftServer s,class_3222 p){
        var board=s.method_3845();var armed=class_9015.method_55422("#armed");
        if(score(board,armed,"owca_gate")!=1||score(board,armed,"owpa_gate")!=1||score(board,armed,"owst_gate")!=0
            ||score(board,armed,"owrs4_gate")!=0||score(board,class_9015.method_55422("#talents"),"owtal_gate")!=1
            ||score(board,p,"owzp_class")!=2||score(board,p,"owpa_home")!=1||score(board,p,"owz_realm")!=1
            ||score(board,p,"owpa_slot1")!=1||score(board,p,"owca_death")!=0||score(board,p,"owz_entry_safe")!=0)return null;
        int lv=score(board,p,"owzp_lv"),xp=score(board,p,"owzp_xp"),points=score(board,p,"owzp_pt");
        if(lv<4||lv>10||xp<XP[lv-1]||xp>(lv==10?45:XP[lv]-1)||points<0||points>9)return null;
        Variant kind=null;int spent=0;
        for(int tier:NODES){
            int chosen=score(board,p,"owzp_t"+tier);
            if(chosen<0||chosen>2||chosen>0&&lv<tier)return null;
            if(tier==4)kind=Variant.pick(chosen);
            if(chosen!=0)spent++;
        }
        return kind!=null&&points+spent==lv-1?new Ledger(lv,xp,points,kind):null;
    }

    static boolean exactPad(class_3218 w) {
        for(int x=-1177;x<=-1175;x++)for(int z=-503;z<=-501;z++)if(!column(w,x,z))return false;
        return true;
    }
    private static boolean column(class_3218 w,int x,int z){
        if(x< -1177||x> -1175||z< -503||z> -501||w.method_14178().method_21730(x>>4,z>>4)==null)return false;
        var floor=w.method_8320(new class_2338(x,115,z));
        if(!"minecraft:polished_andesite".equals(class_7923.field_41175.method_10221(floor.method_26204()).toString())
          ||!floor.method_26227().method_15769())return false;
        for(int y=116;y<=118;y++){
            var v=w.method_8320(new class_2338(x,y,z));
            if(!"minecraft:air".equals(class_7923.field_41175.method_10221(v.method_26204()).toString())||!v.method_26227().method_15769())return false;
        }
        return true;
    }
    private static V feet(class_3222 p){
        var v=p.method_19538();return new V(v.field_1352,v.field_1351,v.field_1350);
    }
    private Step path(int dir,Variant v){
        var p=b.actor;var w=b.world;var q=feet(p);var bb=p.method_5829();
        if(!p.method_24828()||Math.abs(q.y()-Y)>1e-6||bb.field_1323<q.x()-SKIN||bb.field_1320>q.x()+SKIN||bb.field_1321<q.z()-SKIN||bb.field_1324>q.z()+SKIN
           ||bb.field_1322<q.y()||bb.field_1325>q.y()+1.8)return null;
        return RogueSidestepPractice.path(q,p.method_36454(),dir,v,new Ground(){
            public boolean column(int x,int z){return PrivateRogueSidestepTrigger.column(w,x,z);}
            public boolean open(Box k){
                var border=w.method_8621();
                return border.method_35317(k.x0(),k.z0())&&border.method_35317(k.x0(),k.z1())
                    &&border.method_35317(k.x1(),k.z0())&&border.method_35317(k.x1(),k.z1())
                    &&w.method_8587(p,new class_238(k.x0(),k.y0(),k.z0(),k.x1(),k.y1(),k.z1()));
            }
        });
    }
    static PrivateRogueSidestepTrigger arm(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,Independent a){
        if(!enabled||!transformed||s==null||!s.method_18854()||w==null||p==null||a==null||movementFaulted||!SLOT.free()||!PREPARING.compareAndSet(false,true))return null;
        class_266 created=null;
        var board=s.method_3845();
        PrivateRogueSidestepTrigger c=null;
        try{
            var t=s.method_3780();var h=p.field_13987;var cd=board.method_1170(COOLDOWN);
            if(!pinnedVersions()||!nativeScope(s,w,p,h)||!p.method_24828()||!start(feet(p))||ledger(s,p)==null
               ||cd==null||cd.method_1116()!=class_274.field_1468||board.method_1170(TRIGGER)!=null)return null;
            var b=a.fresh(s,w,p,t);
            if(b==null||b.s!=s||b.world!=w||b.actor!=p||b.connection!=h||b.tick!=t
                ||b.deployment==null||b.deployment.equals(new UUID(0,0))||!b.lease().valid()||board.method_1170(TRIGGER)!=null)return null;
            created=board.method_1168(TRIGGER,class_274.field_1462,class_2561.method_43470("Private Rogue Sidestep"),
                                      class_274.class_275.field_1472,false,null);
            c=new PrivateRogueSidestepTrigger(b,a,board,created,cd);
            return SLOT.arm(b.lease(),c,c::current,PrivateRogueSidestepTrigger::register)?c:null;
        }catch(RuntimeException|LinkageError denied){return null;}
        finally{
            try{if(c!=null&&!SLOT.owns(c))c.cleanup();
                else if(c==null&&created!=null&&board.method_1170(TRIGGER)==created&&board.method_1184(created).isEmpty())board.method_1194(created);
            }finally{PREPARING.set(false);}
        }
    }
    private static void register(){
        ServerTickEvents.END_SERVER_TICK.register(s->{var c=SLOT.owner();if(c!=null&&c.b.s==s)c.tick();});
        ServerEntityEvents.ENTITY_UNLOAD.register(PrivateRogueSidestepTrigger::unload);
        ServerPlayConnectionEvents.DISCONNECT.register(PrivateRogueSidestepTrigger::disconnect);
        ServerLifecycleEvents.SERVER_STOPPING.register(s->retire(SLOT.stop(s)));
    }
    private static void unload(class_1297 e,class_3218 w){retire(SLOT.leaveWorld(w,e));}
    private static void disconnect(class_3244 handler,MinecraftServer s){retire(SLOT.disconnect(s,handler));}
    static boolean mounted(){return transformed;}
    public static void observedVanillaRegistration(){transformed=true;}
    public static void observedVanillaSet(class_2168 source,class_3222 player,class_266 objective,int requested,int returned){
        var c=SLOT.owner();
        if(c!=null&&player==c.b.actor&&objective==c.trigger)c.receive(source,requested,returned);
    }
    private boolean current(){
        if(closed||checking||!b.s.method_18854())return false;
        checking=true;
        try{
            int t=b.s.method_3780();var now=authority.fresh(b.s,b.world,b.actor,t);
            return b.same(now)&&now.tick==t&&!closed&&existing()&&nativeScope(b.s,b.world,b.actor,b.connection)
                &&ledger(b.s,b.actor)!=null&&b.s.method_3780()==t;
        }catch(RuntimeException|LinkageError denied){return false;}
        finally{checking=false;}
    }
    private boolean existing(){
        return b.s.method_3845()==board&&board.method_1170(TRIGGER)==trigger&&board.method_1170(COOLDOWN)==cooldown;
    }
    private int cd(){
        var value=board.method_55430(b.actor,cooldown);return value==null?0:value.method_55397();
    }
    private boolean put(int prior,int next){
        if(!SLOT.owns(this)||closed||!existing()||cd()!=prior)return false;
        board.method_1180(b.actor,cooldown).method_55410(next);return cd()==next;
    }
    private void receive(class_2168 source,int want,int returned){
        var p=b.actor;var s=b.s;
        if(working||checking||closed||!s.method_18854()||source==null||source.method_9211()!=s||source.method_9225()!=b.world
            ||source.method_9228()!=p||source.method_9259(2)||!Objects.equals(source.method_9214(),p.method_5820())
            ||!Objects.equals(source.method_9222(),p.method_19538())||!SLOT.owns(this))return;
        working=true;
        try{
            int t=s.method_3780();
            if(!current()||!SLOT.owns(this)||s.method_3780()!=t)return;
            var l=ledger(s,p);var request=board.method_55430(p,trigger);
            if(l==null||request==null||request.method_55397()!=want||!window.take(t,want,returned,request.method_1131(),cd()))return;
            var own=board.method_1180(p,trigger);own.method_55418();own.method_55410(0);
            var first=path(want,l.branch);
            if(first==null||!current()||!SLOT.owns(this)||s.method_3780()!=t||cd()!=0||!l.equals(ledger(s,p)))return;
            var confirmed=path(want,l.branch);
            if(!first.equals(confirmed)||!SLOT.owns(this)||!existing()||!first.from().equals(feet(p)))return;
            var dest=first.to();
            // Any uncertain/mid-write failure fences rearm of this optional lane for the JVM.
            movementFaulted=true;
            p.method_5859(dest.x(),dest.y(),dest.z());
            if(p.method_37908()!=b.world||!dest.equals(feet(p))||p.method_36454()!=first.yaw()||s.method_3780()!=t){
                retire(SLOT.retire(this));return;
            }
            if(!put(0,l.branch.cooldown)){retire(SLOT.retire(this));return;}
            movementFaulted=false;
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }
    private void tick(){
        if(working||checking||closed||!b.s.method_18854()||!SLOT.owns(this))return;
        working=true;
        try{
            if(!current()||!SLOT.owns(this)){retire(SLOT.retire(this));return;}
            // The original countdown follows the admitted player, even after the cast leaves the center.
            int before=cd();if(before<0||before>100){retire(SLOT.retire(this));return;}
            int next=window.tick(b.s.method_3780(),before);
            if(next!=before&&!put(before,next)){retire(SLOT.retire(this));return;}
            var own=board.method_1180(b.actor,trigger);own.method_55410(0);
            if(next==0&&b.actor.method_24828()&&start(feet(b.actor)))own.method_55417();else own.method_55418();
        }catch(RuntimeException|LinkageError denied){retire(SLOT.retire(this));}
        finally{working=false;}
    }
    void disarm(){retire(SLOT.retire(this));}
    private static void retire(PrivateRogueSidestepTrigger c){
        if(c==null)return;
        try{c.cleanup();}finally{c.authority.retired(c.b);}
    }
    private void cleanup(){
        closed=true;window.close();
        if(b.s.method_18854()&&board.method_1170(TRIGGER)==trigger){
            board.method_1155(b.actor,trigger);
            if(board.method_1184(trigger).isEmpty())board.method_1194(trigger);
        }
    }
}
