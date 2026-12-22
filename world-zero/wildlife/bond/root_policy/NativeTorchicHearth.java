package origins.partybond.root;
import java.nio.file.Path;
import java.io.IOException;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
/** OFF F084 50t ordinary physical direct mitigation and exact -25% temporary native movement. */
final class NativeTorchicHearth{
 enum State{OFF,REFUSED,WINDUP,HELD,UNKNOWN}
 record Input(UUID id,Object cue,boolean exclusive){boolean same(Input a){return a!=null&&id!=null&&!id.equals(new UUID(0,0))&&id.equals(a.id)&&cue!=null&&cue==a.cue&&exclusive&&a.exclusive;}}
 record Pending(NativeSouthernDirect.Scope scope,Input input,int due,Object connection){}
 interface Authority{
  NativeSouthernDirect.Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
  Input input(NativeSouthernDirect.Scope s,Object cue,int t,boolean finish);
  boolean accepted(NativeSouthernDirect.Scope s,Input a,int t,boolean finish);
  boolean exclusive(NativeSouthernDirect.Scope s,NativeTorchicHeat heat,int t);
  boolean exactPace(NativeSouthernDirect.Scope s,class_1324 attribute,int t);
 }
 static final class Stance{
  private final NativeTorchicHearth issuer;private final NativeSouthernDirect.Scope scope;private final int until;private final Object cue;private final class_1324 attr;private final class_1322 modifier;
  private Stance(NativeTorchicHearth b,NativeSouthernDirect.Scope s,int until,Object cue,class_1324 attr,class_1322 mod){issuer=b;scope=s;this.until=until;this.cue=cue;this.attr=attr;modifier=mod;}
  int until(){return until;}
  boolean sameLife(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){return issuer.boundTo(s,w,p)&&issuer.live(t)&&scope.same(expected)&&issuer.scope(expected,t);}
  boolean current(MinecraftServer s,class_3218 w,class_3222 p,NativeSouthernDirect.Scope expected,int t){return sameLife(s,w,p,expected,t)&&issuer.active==this&&t<until&&attr==p.method_5996(class_5134.field_23719)&&attr.method_6199(id())==modifier&&modifier.comp_2449()==-.25&&modifier.comp_2450()==class_1322.class_1323.field_6331;}
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;private final SouthernDirectCooldownLedger ledger;private final NativeTorchicHeat heat;
 private boolean busy,retired;private Pending pending;private Stance active;private NativeSouthernDirect.Scope bound;private Object connection;private int last=-1;private final Set<UUID> ids=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeTorchicHearth(MinecraftServer s,class_3218 w,class_3222 a,NativeRootBondEligibility e,Authority h,SouthernDirectCooldownLedger l,NativeTorchicHeat heat){server=s;world=w;actor=a;eligibility=e;authority=h;ledger=l;this.heat=heat;}
 static NativeTorchicHearth candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeTorchicHeat heat,Path roots,Path catalog)throws IOException{
    if(!on)return new NativeTorchicHearth(null,null,null,null,null,null,null);
    if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||heat==null||!heat.boundLedger(l)||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact Hearth Stance custody");
    return new NativeTorchicHearth(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,heat);}
 static class_2960 id(){return class_2960.method_60654("origins_private:torchic_hearth_pace");}
 static boolean exactRatio(double before,double after){return Double.isFinite(before)&&Double.isFinite(after)&&before>0&&Math.abs(after-before*.75)<=Math.max(1e-12,Math.ulp(before)*16);}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-240&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private boolean scope(NativeSouthernDirect.Scope s,int t){if(!live(t)||s==null||!s.valid()||s.family()!=NativeSouthernDirect.Family.TORCHIC||!s.same(authority.current(server,world,actor,t))||!authority.exclusive(s,heat,t))return false;
    var e=eligibility.observe(world,actor,t,s.root());return e.role()==PlayerClass.WARRIOR&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F084".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session();}
 private boolean remove(){var h=active;active=null;if(h==null)return true;var attr=h.attr;if(attr.method_6199(id())!=h.modifier)return false;var nbt=attr.method_26839();double before=attr.method_6194();attr.method_6202(h.modifier);return attr.method_6199(id())==null&&nbt.equals(attr.method_26839())&&exactRatio(attr.method_6194(),before);}
 private void clear(){pending=null;bound=null;connection=null;if(!remove())retired=true;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}
    if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}last=t;
    if(active!=null){if(t>=active.until){if(!remove()){retired=true;return false;}}else if(!active.current(server,world,actor,s,t)||!authority.exactPace(s,active.attr,t)){clear();return false;}}
    return true;
 }catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;}}
 Stance stance(int t){if(!advance(t)||active==null||!active.current(server,world,actor,bound,t))return null;return active;}
 State cast(Object cue,int t,boolean finish){if(cue==null||!live(t)||busy||!advance(t))return State.OFF;busy=true;try{var s=authority.current(server,world,actor,t);var a=authority.input(s,cue,t,finish);
   if(!scope(s,t)||a==null||!a.same(a)||a.cue!=cue||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish)||active!=null)return State.REFUSED;
   long now=world.method_8510();var own=actor.method_5667();if(!ledger.ready(own,SouthernDirectCooldownLedger.Lane.HEARTH_STANCE,now))return State.REFUSED;
   if(!finish){if(pending!=null&&t<=pending.due||ids.contains(a.id)||cues.contains(cue))return State.REFUSED;pending=new Pending(s,a,t+6,connection);return State.WINDUP;}
   var old=pending;pending=null;if(old==null||old.due!=t||!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||ids.size()>=65536||!ids.add(a.id)||cues.size()>=65536||!cues.add(cue))return State.REFUSED;
   var attr=actor.method_5996(class_5134.field_23719);if(attr==null||attr.method_6199(id())!=null||!authority.exactPace(s,attr,t))return State.REFUSED;var nbt=attr.method_26839();double before=attr.method_6194();
   var cd=ledger.reserve(own,s.root(),SouthernDirectCooldownLedger.Lane.HEARTH_STANCE,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!a.same(authority.input(s,cue,t,finish))||!authority.accepted(s,a,t,finish)||!authority.exactPace(s,attr,t)||attr.method_6199(id())!=null||before!=attr.method_6194()){revoke();return State.UNKNOWN;}
   var mod=new class_1322(id(),-.25,class_1322.class_1323.field_6331);attr.method_26835(mod);active=new Stance(this,s,t+50,cue,attr,mod);
   if(!active.current(server,world,actor,s,t)||!nbt.equals(attr.method_26839())||!exactRatio(before,attr.method_6194())||!heat.armHearth(s,active,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}return State.HELD;
 }catch(IOException|RuntimeException|LinkageError ex){revoke();return State.UNKNOWN;}finally{busy=false;}}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
 void revoke(){if(server!=null&&server.method_18854()){clear();retired=true;}}
}
