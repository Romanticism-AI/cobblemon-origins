package origins.qa.lifecycle;
import java.io.IOException;
import java.util.*;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.partybond.root.CurrentLifecycleCombatAdmissionBridge;
/** OFF only exact signed 32 registered native plain trigger acceptance and read-only mailbox join. No writer, command mutation or dispatch. */
public final class NativeWorkshopPlainWitness{
    static final String MOD="origins_workshop_plain_executor_private_review";
    static final int MISSING=Integer.MIN_VALUE;
    private static volatile NativeWorkshopPlainWitness active;private static boolean mountedOnce;
    record ScoreFrame(Object objective,int trigger,boolean locked,int profile,int realm,int leave,int pending,int seen,int oldProfile,int oldRealm,int oldLeave,long worldTick){}
    /** Data only, scoped to current admitted owner and exact 32 stage. No native inventory/economy permission token. */
    public record Callback(UUID event,UUID owner,UUID world,UUID session,int profile,String realm,int code,long tick,int leaveCount,String kind,boolean authenticated,boolean grounded,boolean accepted){}
    public record Mailbox(UUID owner,String stage,String bridge,int profile,String realm,int code,long observedTick,int leaveCount){}
    public record Joined(Mailbox mailbox,Callback callback){}
    private record Frame(class_3218 world,class_3222 actor,class_3244 handler,class_7472 packet,Object session,UUID sessionId,UUID savedWorld,
                         WorkshopPlainOrders.Order order,ScoreFrame before,int elapsed,Callback accepted){}
    private record Accepted(Frame frame,Callback callback){}
    private final MinecraftServer server;private final LateNativeLifecycleRegistration.Registered registered;private final CombatLifecycleEvidence evidence;private final CurrentLifecycleCombatAdmissionBridge combat;
    private final IdentityHashMap<class_7472,Boolean> seen=new IdentityHashMap<>();private final Map<UUID,Accepted> pending=new HashMap<>();
    private Frame frame;private boolean retired,busy;
    private NativeWorkshopPlainWitness(MinecraftServer s,LateNativeLifecycleRegistration.Registered r,CurrentLifecycleCombatAdmissionBridge c){server=s;registered=r;evidence=r==null?null:r.evidence();combat=c;}
    static NativeWorkshopPlainWitness candidateOnly(boolean enabled,MinecraftServer s,LateNativeLifecycleRegistration.Registered r,CurrentLifecycleCombatAdmissionBridge c)throws IOException{
        if(!enabled)return new NativeWorkshopPlainWitness(null,null,null);
        if(s==null||r==null||c==null||!s.method_18854()||!r.current(s,r.evidence(),s.method_3780())||!c.lateWorkshopPlainBound(s,r.evidence()))
            throw new IOException("missing signed registered 32 native input custody");
        return new NativeWorkshopPlainWitness(s,r,c);}
    synchronized boolean arm(boolean request){
        if(!request||retired||server==null||!server.method_18854()||!registered.current(server,evidence,server.method_3780())||!combat.lateWorkshopPlainBound(server,evidence)||!FabricLoader.getInstance().isModLoaded(MOD))return false;
        synchronized(NativeWorkshopPlainWitness.class){if(mountedOnce||active!=null)return false;mountedOnce=true;active=this;return true;}}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&registered.current(server,evidence,t)&&combat.lateWorkshopPlainBound(server,evidence);}
    private Object session(class_3218 w,class_3222 p,class_3244 h,int t){
        return live(t)&&p!=null&&w!=null&&h!=null&&p.field_13987==h&&h.method_32311()==p&&p.method_37908()==w&&w.method_8503()==server
            &&registered.allows(server,evidence,p.method_5667(),t)?combat.lateWorkshopPlainSession(server,evidence,w,p,h,t):null;}
    private static boolean handlerCaller(String name){
        return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(frames->
            NativePlainExecutorWitness.exactFrames(frames.skip(2).limit(3).toList(),class_3244.class,name,
                "(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V","method_44356","(Lnet/minecraft/class_7472;)V"));}
    private static boolean triggerCaller(){
        return StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(frames->{
            var f=frames.skip(2).limit(2).toList();return f.size()==2&&f.get(0).getDeclaringClass()==class_3153.class
                &&f.get(0).getMethodName().contains("origins$workshopSet32")&&f.get(1).getDeclaringClass()==class_3153.class&&f.get(1).getMethodName().equals("method_13820")
                &&f.get(1).getDescriptor().equals("(Lnet/minecraft/class_2168;Lnet/minecraft/class_3222;Lnet/minecraft/class_266;I)I");});}
    /** Original stock executor before its one command call. Exact 24 paid commands only. */
    public static void before(class_3244 h,class_7472 p){
        var a=active;if(a==null||h==null||p==null||!a.server.method_18854())return;
        try{if(!handlerCaller("origins$plainExecutorWitness32")){a.close();return;}a.pre(h,p);}
        catch(RuntimeException|LinkageError denied){a.close();}}
    /** Original stock TriggerCommand SET normal return inside the same original native executor. */
    public static void accepted(class_2168 context,class_3222 player,class_266 objective,int requested,int returned){
        var a=active;if(a==null||!a.server.method_18854()||a.frame==null)return;
        try{if(!triggerCaller()){a.close();return;}a.accept(context,player,objective,requested,returned);}
        catch(RuntimeException|LinkageError denied){a.close();}}
    /** Original stock executor after its one command call, before spam bookkeeping. No cancellation/rewrite. */
    public static void after(class_3244 h,class_7472 p){
        var a=active;if(a==null||!a.server.method_18854()||a.frame==null)return;
        try{if(!handlerCaller("origins$workshopAfter32")){a.close();return;}a.post(h,p);}
        catch(RuntimeException|LinkageError denied){a.close();}}
    private static int score(class_269 b,class_9015 p,String n){var o=b.method_1170(n);if(o==null)return MISSING;var row=b.method_55430(p,o);return row==null?MISSING:row.method_55397();}
    private static boolean gates(class_269 b){
        var armed=class_9015.method_55422("#armed");var host=class_9015.method_55422("#native_host");
        if(score(b,armed,"owca_gate")!=1||score(b,armed,"owfn_gate")!=1||score(b,host,"owfn_host")!=1)return false;
        for(String realm:List.of("articuno","zapdos","moltres"))if(score(b,class_9015.method_55422("#"+realm),"owrp_gate")!=0)return false;
        return true;}
    private ScoreFrame read(class_3218 w,class_3222 p,WorkshopPlainOrders.Order order,boolean mailbox){
        if(w==null||p==null||order==null||!w.method_27983().equals(class_1937.field_25179)||server.method_30002()!=w||!p.method_5805()||p.method_31481()||!p.method_24828()
            ||p.field_13974.method_14257()!=class_1934.field_9216||!p.method_5752().contains("owxt.issued")||server.method_3760().method_14602(p.method_5667())!=p)return null;
        double x=p.method_23317(),y=p.method_23318(),z=p.method_23321();if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)||w.method_14178().method_21730(((int)Math.floor(x))>>4,((int)Math.floor(z))>>4)==null)return null;
        var b=server.method_3845();if(!gates(b))return null;var o=b.method_1170("owfn_input");if(o==null||o.method_1116()!=class_274.field_1462)return null;
        var trigger=b.method_55430(p,o);if(trigger==null)return null;
        int realm=score(b,p,"owz_realm"),safe=score(b,p,"owz_entry_safe"),id=score(b,p,realm==1?"owze_id":"owrh_id"),leave=score(b,p,"owfn_leave"),pending=score(b,p,"owfn_pending");
        int seen=score(b,p,"owfn_seen"),oldR=score(b,p,"owfn_oldrealm"),oldL=score(b,p,"owfn_oldleave"),oldP=score(b,p,"owfn_oldprofile");long time=w.method_8510();
        if(realm!=order.realm()||safe==MISSING||safe>0||id<=0||leave<0||time<0||time>2147483000)return null;
        if(!mailbox&&(seen<0||time<seen||time-seen>1||oldR!=realm||oldL!=leave||oldP!=id||pending!=MISSING&&pending!=0))return null;
        return new ScoreFrame(o,trigger.method_55397(),trigger.method_1131(),id,realm,leave,pending,seen,oldP,oldR,oldL,time);}
    static boolean acceptedTransition(ScoreFrame a,ScoreFrame b,int code){
        return a!=null&&b!=null&&a.objective!=null&&a.objective==b.objective&&a.trigger==0&&!a.locked&&b.trigger==code&&b.locked&&a.profile==b.profile&&a.realm==b.realm&&a.leave==b.leave&&a.pending==b.pending
            &&a.seen==b.seen&&a.oldProfile==b.oldProfile&&a.oldRealm==b.oldRealm&&a.oldLeave==b.oldLeave&&a.worldTick==b.worldTick;}
    private void pre(class_3244 h,class_7472 p){
        if(retired||busy)return;if(frame!=null){close();return;}
        var order=WorkshopPlainOrders.classify(p.comp_808());if(order==null)return;
        busy=true;try{
            int t=server.method_3780();var player=h.method_32311();if(player==null||!(player.method_37908() instanceof class_3218 w))return;
            var session=session(w,player,h,t);var sid=session==null?null:combat.lateWorkshopPlainSessionId(server,evidence,w,player,h,t);
            var world=registered.savedWorkshopWorld(server,evidence,t);if(session==null||sid==null||world==null||seen.size()>=65536||seen.containsKey(p))return;
            var score=read(w,player,order,false);if(score==null||score.trigger!=0||score.locked||!score.equals(read(w,player,order,false))||session(w,player,h,t)!=session)return;
            var old=pending.get(player.method_5667());if(old!=null&&score.worldTick<=old.callback.tick+1)return;
            pending.remove(player.method_5667());seen.put(p,Boolean.TRUE);frame=new Frame(w,player,h,p,session,sid,world,order,score,t,null);
        }finally{busy=false;}}
    private void accept(class_2168 context,class_3222 player,class_266 objective,int requested,int returned){
        var f=frame;if(retired||busy||f==null)return;
        if(context==null||player!=f.actor||objective!=f.before.objective||requested!=f.order.code()||returned!=requested||f.accepted!=null||server.method_3780()!=f.elapsed
            ||context.method_9211()!=server||context.method_9225()!=f.world||context.method_9228()!=player||context.method_9259(2)||!Objects.equals(context.method_9214(),player.method_5820())
            ||!Objects.equals(context.method_9222(),player.method_19538())){close();return;}
        busy=true;try{
            var post=read(f.world,player,f.order,false);if(!acceptedTransition(f.before,post,requested)||session(f.world,player,f.handler,f.elapsed)!=f.session){close();return;}
            var accepted=new Callback(UUID.randomUUID(),player.method_5667(),f.savedWorld,f.sessionId,post.profile,f.order.realmKey(),requested,post.worldTick,post.leave,"plain_owfn_input_trigger",true,true,true);
            frame=new Frame(f.world,f.actor,f.handler,f.packet,f.session,f.sessionId,f.savedWorld,f.order,f.before,f.elapsed,accepted);
        }finally{busy=false;}}
    private void post(class_3244 h,class_7472 p){
        var f=frame;if(retired||busy||f==null)return;frame=null;
        if(h!=f.handler||p!=f.packet||server.method_3780()!=f.elapsed){close();return;}
        if(f.accepted==null)return; // stock parser refusal / no native trigger SET return
        busy=true;try{
            var post=read(f.world,f.actor,f.order,false);
            if(!acceptedTransition(f.before,post,f.order.code())||session(f.world,f.actor,h,f.elapsed)!=f.session){close();return;}
            pending.put(f.accepted.owner,new Accepted(f,f.accepted));
        }finally{busy=false;}}
    /** Data-only exact pending mailbox join. Durable craft/field coordinator must independently reserve the single event nonce; no clearing or execution here. */
    public Joined mailbox(class_3218 w,class_3222 p,int elapsed){
        if(retired||busy||server==null||!server.method_18854()||p==null||w==null||frame!=null||!live(elapsed))return null;
        var a=pending.get(p.method_5667());if(a==null)return null;var f=a.frame;var c=a.callback;
        if(f.world!=w||f.actor!=p||p.field_13987!=f.handler||session(w,p,f.handler,elapsed)!=f.session
            ||!c.session.equals(combat.lateWorkshopPlainSessionId(server,evidence,w,p,f.handler,elapsed))){pending.remove(c.owner);return null;}
        long now=w.method_8510();if(now<c.tick||now-c.tick>1){pending.remove(c.owner);return null;}
        var read=read(w,p,f.order,true);if(read==null||read.pending!=c.code||read.profile!=c.profile||read.leave!=c.leaveCount||read.realm!=f.order.realm())return null;
        var b=server.method_3845();int stamp=score(b,p,"owfn_p_tick"),profile=score(b,p,"owfn_profile"),realm=score(b,p,"owfn_p_realm"),leave=score(b,p,"owfn_p_leave");
        if(stamp<0||now<stamp||now-stamp>1||stamp<c.tick||stamp-c.tick>1||profile!=c.profile||realm!=read.realm||leave!=c.leaveCount)return null;
        if(!read.equals(read(w,p,f.order,true))||session(w,p,f.handler,elapsed)!=f.session||stamp!=score(b,p,"owfn_p_tick")||profile!=score(b,p,"owfn_profile")||realm!=score(b,p,"owfn_p_realm")||leave!=score(b,p,"owfn_p_leave"))return null;
        return new Joined(new Mailbox(c.owner,LateWorkshopRehearsalAdmission.GEOMETRY,LateWorkshopRehearsalAdmission.INPUT,c.profile,c.realm,c.code,stamp,c.leaveCount),c);}
    synchronized void close(){if(server!=null&&server.method_18854()){retired=true;frame=null;pending.clear();seen.clear();if(active==this)active=null;}}
}
