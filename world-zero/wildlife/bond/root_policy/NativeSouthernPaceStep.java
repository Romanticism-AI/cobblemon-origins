package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;
/** OFF F082 Dune Sidestep and F088 Slipstream Step: swept native legal movement + timed pace, no damage, no immunity. */
final class NativeSouthernPaceStep{
 enum Skill{DUNE(NativeSouthernDirect.Family.SANDILE,5,160,2.5,12,SouthernDirectCooldownLedger.Lane.DUNE_SIDESTEP,NativeStage33ClassPaceBank.Source.F082_DUNE),SLIPSTREAM(NativeSouthernDirect.Family.POLIWAG,4,160,3.5,10,SouthernDirectCooldownLedger.Lane.SLIPSTREAM_STEP,NativeStage33ClassPaceBank.Source.F088_SLIPSTREAM),RETREAT(NativeSouthernDirect.Family.TRAPINCH,5,240,3,15,SouthernDirectCooldownLedger.Lane.RETREAT_LINE,NativeStage33ClassPaceBank.Source.F085_RETREAT),WATCHFIRE(NativeSouthernDirect.Family.GROWLITHE,2,180,3,0,SouthernDirectCooldownLedger.Lane.WATCHFIRE_STEP,null);final NativeSouthernDirect.Family family;final int cast,cd,speed;final double max;final SouthernDirectCooldownLedger.Lane lane;final NativeStage33ClassPaceBank.Source source;Skill(NativeSouthernDirect.Family f,int c,int d,double m,int p,SouthernDirectCooldownLedger.Lane l,NativeStage33ClassPaceBank.Source s){family=f;cast=c;cd=d;max=m;speed=p;lane=l;source=s;}}
 enum Result{OFF,REFUSED,WINDUP,BLOCKED,MOVED,UNKNOWN}
 record Input(UUID id,Object cue,Skill skill,V destination,boolean exclusive){boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&destination!=null&&destination.valid()&&exclusive;} boolean same(Input other){return other!=null&&valid()&&other.valid()&&id.equals(other.id)&&cue==other.cue&&skill==other.skill&&destination.equals(other.destination);}}
 record PathProof(V arrival,double distance){}
 static final class RetreatMotion{
   private final NativeSouthernPaceStep issuer;private final NativeSouthernDirect.Scope scope;private final V from,to;private final int tick;private final NativeTeleportReceipt.State state;
   private RetreatMotion(NativeSouthernPaceStep issuer,NativeSouthernDirect.Scope s,V from,V to,int t,NativeTeleportReceipt.State state){this.issuer=issuer;scope=s;this.from=from;this.to=to;tick=t;this.state=state;}
   boolean current(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){return issuer.skill==Skill.RETREAT&&issuer.boundTo(s,w,p)&&issuer.busy&&issuer.retreatMotion==this&&t==tick&&scope.same(expected)&&scope.same(issuer.authority.current(s,w,p,t))&&Math.hypot(from.x()-to.x(),from.z()-to.z())>0&&Math.hypot(from.x()-to.x(),from.z()-to.z())<=3.000001&&from.y()==to.y()&&NativePiplupTideSlideWriter.arrived(to,v(p.method_19538()))&&NativeTeleportReceipt.sameIdle(state,issuer.transport.read(p.field_13987));}}
 static final class WatchfireMotion{
   private final NativeSouthernPaceStep issuer;private final NativeSouthernDirect.Scope scope;private final V from,to;private final int tick;private final NativeTeleportReceipt.State issued;
   private WatchfireMotion(NativeSouthernPaceStep issuer,NativeSouthernDirect.Scope s,V from,V to,int t,NativeTeleportReceipt.State issued){this.issuer=issuer;scope=s;this.from=from;this.to=to;tick=t;this.issued=issued;}
   boolean current(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){return issuer.skill==Skill.WATCHFIRE&&issuer.boundTo(s,w,p)&&issuer.busy&&issuer.watchfireMotion==this&&t==tick&&scope.same(expected)&&scope.same(issuer.authority.current(s,w,p,t))&&from.y()==to.y()&&Math.hypot(from.x()-to.x(),from.z()-to.z())>0&&Math.hypot(from.x()-to.x(),from.z()-to.z())<=3.000001&&NativePiplupTideSlideWriter.arrived(to,v(p.method_19538()))&&issued.equals(issuer.transport.read(p.field_13987));}}
 record Witness(NativeSouthernDirect.Scope scope,Input input,Frame frame,NativeTeleportReceipt.State transport,NativeTrapinchPit.RetreatView pit,NativeSouthernDirect scentOwner,NativeSouthernDirect.ScentSnapshot scent){}
 record Pending(Witness witness,int due){}
 interface Authority{
    NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 actor,int t);
    Input input(NativeSouthernDirect.Scope s,Object cue,int t,boolean finish);
    boolean accepted(NativeSouthernDirect.Scope s,Input input,int t,boolean finish);
    boolean exclusiveMovement(NativeSouthernDirect.Scope s,int t);
    boolean exactPace(NativeSouthernDirect.Scope s,NativeStage33ClassPaceBank p,int t);
    NativeStage33ClassPaceBank pace(NativeSouthernDirect.Scope s,int t);
    default NativeSouthernDirect scentOwner(NativeSouthernDirect.Scope s,int t){return null;}
    default boolean exactScentOwner(NativeSouthernDirect.Scope s,NativeSouthernDirect d,int t){return false;}
    default boolean watchfireObserved(NativeSouthernDirect.Scope s,Input a,WatchfireMotion m,int t){return false;}
    default NativeTrapinchPit pit(NativeSouthernDirect.Scope s,int t){return null;}
    default boolean exactPit(NativeSouthernDirect.Scope s,NativeTrapinchPit p,int t){return false;}
    default boolean retreatObserved(NativeSouthernDirect.Scope s,Input input,RetreatMotion motion,int t){return false;}
    boolean exactRoomMovement(NativeSouthernDirect.Scope s,Input input,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeTeleportReceipt transport;private final Skill skill;
 private boolean retired,busy;private Pending pending;private int last=-1;private NativeSouthernDirect.Scope bound;private Object connection;private NativeStage33ClassPaceBank pace;private RetreatMotion retreatMotion;private WatchfireMotion watchfireMotion;private final Set<UUID> ids=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeSouthernPaceStep(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeTeleportReceipt r,Skill k){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;transport=r;skill=k;}
 static NativeSouthernPaceStep candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission e,Authority a,SouthernDirectCooldownLedger l,UUID worldId,Path roots,Path catalog,Skill k)throws IOException{
    if(!on)return new NativeSouthernPaceStep(null,null,null,null,null,null,null,k);
    if(k==null||s==null||w==null||p==null||e==null||a==null||l==null||!l.boundWorld(worldId)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing southern pace-step custody");
    return new NativeSouthernPaceStep(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,e),a,l,NativeTeleportReceipt.exact(),k);}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-160&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.method_5854()==null&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private boolean grounded(){return actor.method_24828()&&!actor.method_5765()&&(skill==Skill.SLIPSTREAM||!actor.method_5799());}
 private Witness witness(Object cue,int t,boolean finish){
    if(!live(t)||!grounded())return null;var s=authority.current(server,world,actor,t);
    if(s==null||!s.valid()||s.family()!=skill.family||!authority.exclusiveMovement(s,t))return null;
    var in=authority.input(s,cue,t,finish);if(in==null||!in.valid()||in.cue!=cue||in.skill!=skill||!authority.exactRoomMovement(s,in,t)||!authority.accepted(s,in,t,finish))return null;
    var o=eligibility.observe(world,actor,t,s.root());if(o.role()!=skill.family.role||o.ownership()==null||o.ownership().session()!=s.session()||o.decision().reason()!=Reason.BASE_ELIGIBLE||!skill.family.id.equals(o.decision().family()))return null;
    if(!s.same(authority.current(server,world,actor,t))||!in.same(authority.input(s,cue,t,finish))||!authority.exclusiveMovement(s,t))return null;
    var r=transport.read(actor.field_13987);if(!NativeTeleportReceipt.idle(r))return null;
    var b=actor.method_5829();var room=s.room();var lo=room.min();var hi=room.max();
    var f=new Frame(o.ownership(),room.generation(),new Box(lo.x(),lo.y(),lo.z(),hi.x(),hi.y(),hi.z()),v(actor.method_19538()),actor.method_36454(),new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324));
    NativeTrapinchPit.RetreatView pit=null;if(skill==Skill.RETREAT){var controller=authority.pit(s,t);if(controller==null||!authority.exactPit(s,controller,t)||!controller.boundLedger(ledger)||(pit=controller.retreatView(server,world,actor,s,t))==null)return null;}NativeSouthernDirect owner=null;NativeSouthernDirect.ScentSnapshot scent=null;if(skill==Skill.WATCHFIRE){owner=authority.scentOwner(s,t);if(owner==null||!authority.exactScentOwner(s,owner,t)||!owner.boundLedger(server,world,actor,ledger)||(scent=owner.scentSnapshot(server,world,actor,s,t))==null)return null;}return f.valid(t)?new Witness(s,in,f,r,pit,owner,scent):null;}
 private static boolean same(Witness a,Witness b){return a!=null&&b!=null&&a.scope.same(b.scope)&&a.input.same(b.input)&&a.frame.sameCast(b.frame)&&NativeTeleportReceipt.sameIdle(a.transport,b.transport)&&samePit(a.pit,b.pit)&&a.scentOwner==b.scentOwner&&(a.scent==null?b.scent==null:a.scent.same(b.scent));}
 private static boolean samePit(NativeTrapinchPit.RetreatView a,NativeTrapinchPit.RetreatView b){return a==null?b==null:b!=null&&a.issuer()==b.issuer()&&a.scope().same(b.scope())&&a.exact()==b.exact()&&a.extended()==b.extended();}
 static boolean direction(Skill k,V a,V b,float yaw){if(k==null||a==null||b==null||!a.valid()||!b.valid()||!Float.isFinite(yaw)||Math.abs(a.y()-b.y())>1e-8)return false;double x=b.x()-a.x(),z=b.z()-a.z(),n=Math.hypot(x,z);if(n<=1e-8||n>k.max+1e-8)return false;
  if(k==Skill.DUNE){double rad=Math.toRadians(yaw),dot=(-Math.sin(rad)*x+Math.cos(rad)*z)/n;return Math.abs(n-2.5)<=1e-6&&Math.abs(dot)<=1e-6;}
  if(k==Skill.RETREAT){double r=Math.toRadians(yaw);return (-Math.sin(r)*x+Math.cos(r)*z)/n<=-1+1e-6;}
  if(k==Skill.WATCHFIRE){double r=Math.toRadians(yaw);return (-Math.sin(r)*x+Math.cos(r)*z)/n>=1-1e-6;}
  return true;}
 private Ground ground(Witness w){var dry=NativePiplupTideSlide.nativeGround(world,actor);int floor=(int)Math.rint(w.frame.position().y());return new Ground(){
  public boolean loaded(int x,int z){return dry.loaded(x,z);}
  public boolean drySupport(int x,int y,int z){return dry.drySupport(x,y,z);}
  public boolean dryAir(int x,int y,int z){if(dry.dryAir(x,y,z))return true;if(skill!=Skill.SLIPSTREAM||y!=floor)return false;
   var s=world.method_8320(new class_2338(x,y,z));return "minecraft:water".equals(class_7923.field_41175.method_10221(s.method_26204()).toString())&&!s.method_26227().method_15769();}
  public boolean collisionFree(Box b){if(!dry.collisionFree(b))return false;var box=new class_238(b.x0(),b.y0(),b.z0(),b.x1(),b.y1(),b.z1());return world.method_8333(actor,box,e->e instanceof class_1309&&e.method_5805()).isEmpty();}
 };}
 private NativeDiglettBurrow.PathProof route(Witness w){if(!direction(skill,w.frame.position(),w.input.destination,w.frame.yaw()))return null;var r=NativeDiglettBurrow.sweep(w.frame.position(),w.frame.body(),w.frame.leash(),w.input.destination,ground(w));if(r==null||skill==Skill.DUNE&&Math.abs(r.distance()-2.5)>1e-6)return null;return r;}
 boolean advance(int t){if(!live(t)||busy)return false;busy=true;try{var s=authority.current(server,world,actor,t);
  if(s==null||!s.valid()||s.family()!=skill.family||!s.same(authority.current(server,world,actor,t))||!authority.exclusiveMovement(s,t)){retire();return false;}
  if(bound!=null&&(!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1))){retire();return false;}
  bound=s;connection=actor.field_13987;last=t;if(skill==Skill.WATCHFIRE)return true;var p=authority.pace(s,t);if(p==null||pace!=null&&p!=pace||!authority.exactPace(s,p,t)||!p.advance(t)){retire();return false;}pace=p;return true;
 }catch(RuntimeException|LinkageError ex){retire();return false;}finally{busy=false;}}
 Result begin(Object cue,int t){if(!live(t)||busy||!advance(t))return Result.OFF;if(pending!=null&&t<=pending.due)return Result.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,false);if(w==null||ids.contains(w.input.id)||cues.contains(cue)||!ledger.ready(actor.method_5667(),skill.lane,world.method_8510())||route(w)==null)return Result.REFUSED;pending=new Pending(w,t+skill.cast);return Result.WINDUP;}catch(IOException|RuntimeException|LinkageError e){retire();return Result.UNKNOWN;}finally{busy=false;}}
 Result finish(Object cue,int t){if(!live(t)||busy||!advance(t))return Result.OFF;var p=pending;if(p==null||p.witness.input.cue!=cue||p.due!=t)return Result.REFUSED;pending=null;busy=true;
    try{var w=witness(cue,t,true);if(!same(p.witness,w)||ids.size()>=65536||cues.size()>=65536||ids.contains(w.input.id)||cues.contains(cue))return Result.REFUSED;
        var route=route(w);if(route==null)return Result.BLOCKED;NativeStage33ClassPaceBank.Seat seat=null;if(skill!=Skill.WATCHFIRE){var attr=actor.method_5996(class_5134.field_23719);if(attr==null||pace==null||!authority.exactPace(w.scope,pace,t))return Result.REFUSED;seat=new NativeStage33ClassPaceBank.Seat(world,actor,actor,w.scope.session(),w.scope.life(),w.scope.profile(),w.scope.session(),w.scope.life(),null,null,null,w.scope.room().generation(),attr);if(!pace.canOffer(skill.source,seat,skill.speed,t))return Result.REFUSED;}
        long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,skill.lane,now)||!same(w,witness(cue,t,true))||!route.equals(route(w)))return Result.REFUSED;
        ids.add(w.input.id);cues.add(cue);var cd=ledger.reserve(own,w.scope.root(),skill.lane,now);
        if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!same(w,witness(cue,t,true))||!route.equals(route(w))||skill!=Skill.WATCHFIRE&&!pace.canOffer(skill.source,seat,skill.speed,t)){retire();return Result.UNKNOWN;}
        var end=route.arrival();var start=w.frame.position();
        if(skill==Skill.RETREAT){
            actor.method_5784(class_1313.field_6308,new class_243(end.x()-start.x(),0,end.z()-start.z()));
            var state=transport.read(actor.field_13987);if(!NativePiplupTideSlideWriter.arrived(end,v(actor.method_19538()))||!NativeTeleportReceipt.sameIdle(w.transport,state)||!ledger.retains(cd,now)||!w.scope.same(authority.current(server,world,actor,t))){retire();return Result.UNKNOWN;}
            retreatMotion=new RetreatMotion(this,w.scope,start,end,t,state);
            if(!retreatMotion.current(server,world,actor,w.scope,t)||!authority.retreatObserved(w.scope,w.input,retreatMotion,t)||w.pit==null||authority.pit(w.scope,t)!=w.pit.issuer()||!authority.exactPit(w.scope,w.pit.issuer(),t)||w.pit.issuer().extendRetreat(w.pit,retreatMotion,t)==NativeTrapinchPit.RetreatResult.REFUSED){retire();return Result.UNKNOWN;}
        }else{
            actor.method_5859(end.x(),end.y(),end.z());var sent=transport.read(actor.field_13987);
            if(!NativePiplupTideSlideWriter.arrived(end,v(actor.method_19538()))||!NativeTeleportReceipt.issued(w.transport,sent,end)||!ledger.retains(cd,now)||!w.scope.same(authority.current(server,world,actor,t))){retire();return Result.UNKNOWN;}
            if(skill==Skill.WATCHFIRE){watchfireMotion=new WatchfireMotion(this,w.scope,start,end,t,sent);if(!watchfireMotion.current(server,world,actor,w.scope,t)||!authority.watchfireObserved(w.scope,w.input,watchfireMotion,t)||w.scentOwner==null||authority.scentOwner(w.scope,t)!=w.scentOwner||!authority.exactScentOwner(w.scope,w.scentOwner,t)||w.scentOwner.armWatchfire(w.scope,w.scent,watchfireMotion,t)==NativeSouthernDirect.WatchfireResult.REFUSED){retire();return Result.UNKNOWN;}return Result.MOVED;}}

        if(!authority.exactPace(w.scope,pace,t)){retire();return Result.UNKNOWN;}
        var speed=pace.apply(skill.source,seat,skill.speed,t);if(speed!=NativeStage33ClassPaceBank.Result.APPLIED&&speed!=NativeStage33ClassPaceBank.Result.KEPT||!ledger.retains(cd,now)||!w.scope.same(authority.current(server,world,actor,t))){retire();return Result.UNKNOWN;}return Result.MOVED;
    }catch(IOException|RuntimeException|LinkageError ex){retire();return Result.UNKNOWN;}finally{retreatMotion=null;watchfireMotion=null;busy=false;}}
 private void retire(){retired=true;pending=null;if(pace!=null&&bound!=null)pace.retireDonor(skill.source,actor,bound.session());pace=null;bound=null;connection=null;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
 Skill skill(){return skill;}
 void revoke(){if(server!=null&&server.method_18854())retire();}
}
