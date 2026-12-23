package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.CorrectedCombatEventWindow.Phase;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
/** Detached accepted-event and existing scheduler joint replay/phase regression. No native effects, fake clients or launch. */
public final class CorrectedCombatEventWindowTest {
 private static int checks;
 private static void ok(boolean result){checks++;if(!result)throw new AssertionError("check "+checks);}
 private static Scope scope(Skill k){return new Scope(new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),new Object(),UUID.randomUUID(),UUID.randomUUID(),k.family,k.role,new Object());}
 private static final class Fixture implements Handler {
  final Skill k;final CorrectedCombatEventWindow<Request,Scope> w;int calls,pulses;
  Fixture(Skill k,CorrectedCombatEventWindow<Request,Scope> w){this.k=k;this.w=w;}
  public Skill skill(){return k;}
  public Effect execute(Cue c,PrivateCombatInputScheduler.Phase p,int t){
   calls++;ok(w.allows(c.request().id(),c.request(),c.scope(),Phase.valueOf(p.name()),t,1000+t));
   ok(!w.allows(c.request().id(),c.request(),c.scope(),Phase.DELIVERY,t,1000+t)||p==PrivateCombatInputScheduler.Phase.DELIVERY);
   if(p==PrivateCombatInputScheduler.Phase.START)return k.windup==0?Effect.APPLIED:Effect.STARTED;
   if(k==Skill.WISH&&p==PrivateCombatInputScheduler.Phase.FINISH)return Effect.DELAYED;
   if(k==Skill.SPIKE_VOLLEY){if(p==PrivateCombatInputScheduler.Phase.FINISH||++pulses<3)return Effect.MORE_PULSES;}
   return Effect.APPLIED;
  }
  public void cancel(){}
 }
 private static void joint(Skill k,int expectedCalls){
  var w=new CorrectedCombatEventWindow<Request,Scope>(Scope::same);var s=scope(k);var req=new Request(UUID.randomUUID(),new Object(),k,Direction.NONE);var f=new Fixture(k,w);var gate=new PrivateCombatInputScheduler(true);
  ok(w.accept(req.id(),req.nativeAcceptedEvent(),req,s,1,1001));ok(w.read(req.nativeAcceptedEvent(),s,7,1007)==req);ok(w.preview(req.id(),req,s,7,1007));ok(!w.allows(req.id(),req,s,Phase.START,7,1007));
  var cue=gate.stage(s,req,f,7).cue();ok(cue!=null);var p=PrivateCombatInputScheduler.Phase.START;int tick=7;
  for(int n=0;n<10;n++){
   var phase=Phase.valueOf(p.name());ok(w.arm(req.id(),req,s,cue,phase,tick,1000+tick));
   ok(!w.arm(req.id(),req,s,cue,phase,tick,1000+tick));
   var state=gate.dispatch(cue,s,req,p,tick);PrivateCombatInputScheduler.Phase next=switch(state){
    case STARTED->PrivateCombatInputScheduler.Phase.FINISH;case PULSING->PrivateCombatInputScheduler.Phase.PULSE;case DELAYED,HIT_WITH_RETURN->PrivateCombatInputScheduler.Phase.DELIVERY;case APPLIED->null;default->throw new AssertionError(state);};
   int due=next==null?-1:gate.expectedTick(cue,next);
   ok(w.settled(req.id(),cue,phase,tick,1000+tick,next==null?null:Phase.valueOf(next.name()),due));
   ok(!w.allows(req.id(),req,s,phase,tick,1000+tick));
   if(next==null)break;
   ok(due>tick);ok(!w.arm(req.id(),req,s,cue,Phase.valueOf(next.name()),due-1,999+due));
   p=next;tick=due;
  }
  ok(f.calls==expectedCalls);ok(w.read(req.nativeAcceptedEvent(),s,tick,1000+tick)==null);
  ok(gate.stage(s,req,f,tick).state()==State.REPLAY);
 }
 public static void main(String[] args)throws Exception{
  joint(Skill.SUCKER_PUNCH,1);joint(Skill.DIVING_RESCUE,2);joint(Skill.SPIKE_VOLLEY,5);joint(Skill.WISH,3);joint(Skill.CORRECTED_TURTWIG_RAZOR_LEAF,2);joint(Skill.CORRECTED_DWEBBLE_RUBBLE_FAN,2);joint(Skill.CORRECTED_DUSKULL_GAZE,2);joint(Skill.CORRECTED_DUSKULL_GRAVE,2);joint(Skill.CORRECTED_THREAD_GUARD,2);joint(Skill.CORRECTED_ARON_IRON_BRACE,2);joint(Skill.CORRECTED_HOOTHOOT_DREAM_EATER,2);joint(Skill.CORRECTED_PIDGEY_QUICK_ATTACK,2);
  var w=new CorrectedCombatEventWindow<Object,Object>((a,b)->a==b);var s=new Object();var r=new Object();var o=new Object();var cue=new Object();var id=UUID.randomUUID();
  ok(w.accept(id,o,r,s,10,100));ok(!w.accept(id,new Object(),r,s,10,100));ok(!w.accept(UUID.randomUUID(),o,r,s,10,100));
  ok(w.read(o,new Object(),10,100)==null);ok(w.read(new Object(),s,10,100)==null);
  ok(!w.preview(id,new Object(),s,10,100));ok(!w.preview(id,r,s,10,99));ok(!w.arm(id,r,s,cue,Phase.FINISH,10,100));
  ok(w.arm(id,r,s,cue,Phase.START,10,100));ok(!w.preview(id,r,s,10,100));ok(!w.settled(id,new Object(),Phase.START,10,100,Phase.FINISH,15));
  ok(w.settled(id,cue,Phase.START,10,100,Phase.FINISH,15));ok(!w.arm(id,r,s,new Object(),Phase.FINISH,15,105));ok(!w.arm(id,r,s,cue,Phase.FINISH,14,104));
  w.reap(16,106);ok(w.read(o,s,16,106)==null);
  ok(w.accept(id,o,r,s,20,110));w.cancelOriginal(o);ok(w.read(o,s,20,110)==null);
  ok(w.accept(id,o,r,s,21,111));ok(w.arm(id,r,s,cue,Phase.START,21,111));w.reap(22,112);ok(w.read(o,s,22,112)==null); // stuck dispatch expires
  ok(w.accept(id,o,r,s,23,113));w.reap(63,153);ok(w.read(o,s,63,153)==r);w.reap(64,154);ok(w.read(o,s,64,154)==null);
  ok(w.accept(id,o,r,s,65,155));var cross=new boolean[1];Thread t=new Thread(()->cross[0]=w.arm(id,r,s,cue,Phase.START,65,155));t.start();t.join();ok(!cross[0]);
  ok(w.arm(id,r,s,cue,Phase.START,65,155));ok(!w.settled(id,cue,Phase.START,65,155,Phase.DELIVERY,70));ok(w.read(o,s,65,155)==null);
  ok(w.accept(id,o,r,s,66,156));w.retire();ok(!w.preview(id,r,s,66,156));ok(!w.accept(UUID.randomUUID(),new Object(),r,s,67,157));
  System.out.println("Corrected Combat exact event/phase scheduler detached checks="+checks+"; no native client/effects");
 }
}
