package origins.partybond.root;

import java.util.*;
import origins.huntxp.Stage33ClassProfileView;

/** Scoped immutable evaluator witness issued only after the gate verifies an actual dispatched
 * native cue and current signed profile. Candidate curve is gear-neutral, not a field-hit receipt.
 */
final class CorrectedNativeCombatValueAuthority {
 static final class Witness{
  private final Object cue;private final Stage33ClassProfileView profile;private final UUID specimen;private final String family;private final CorrectedCombatBaseCurve.Value value;private final int firstTick;private final String curvePin;
  private Witness(Object cue,Stage33ClassProfileView p,UUID specimen,String family,CorrectedCombatBaseCurve.Value value,String curvePin,int tick){this.cue=cue;profile=p;this.specimen=specimen;this.family=family;this.value=value;this.curvePin=curvePin;firstTick=tick;}
  int milliB(){return value.milliB();}int milliH(){return value.milliH();}int level(){return value.level();}int role(){return profile.role();}
  String policySha(){return curvePin;}Object evaluator(){return this;}
  private boolean same(Object c,Stage33ClassProfileView p,UUID root,String family,CorrectedCombatBaseCurve.Value v,int tick){return c==cue&&p!=null&&profile.sameLoadout(p)&&profile.nativeProfileSha().equals(p.nativeProfileSha())&&profile.profileRevision()==p.profileRevision()&&profile.talentRevision()==p.talentRevision()&&Objects.equals(specimen,root)&&Objects.equals(this.family,family)&&value.equals(v)&&tick>=firstTick&&(long)tick-firstTick<=600;}
 }
 private final PrivateNativeCombatInputGate gate;private final CorrectedCombatBaseCurve curve;private final IdentityHashMap<Object,Witness> witnesses=new IdentityHashMap<>();
 CorrectedNativeCombatValueAuthority(PrivateNativeCombatInputGate gate,CorrectedCombatBaseCurve curve){this.gate=Objects.requireNonNull(gate);this.curve=Objects.requireNonNull(curve);}
 Witness current(Object cue,Stage33ClassProfileView profile,UUID specimen,String family,int tick){
  if(!gate.retainedBase(this)||cue==null||profile==null||!profile.correctedSelected()||profile.retainedOnly()||profile.role()<1||profile.role()>6||tick<0||((specimen==null)!=(family==null)))return null;
  var v=curve.at(profile.level());if(v==null)return null;prune(tick);var old=witnesses.get(cue);
  if(old!=null)return old.same(cue,profile,specimen,family,v,tick)?old:null;
  if(witnesses.size()>=8)return null;var next=new Witness(cue,profile,specimen,family,v,curve.policySha(),tick);witnesses.put(cue,next);return next;
 }
 boolean fieldV2(){return CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN.equals(curve.policySha());}
 void retire(Object cue){if(cue!=null)witnesses.remove(cue);}
 void prune(int tick){witnesses.values().removeIf(w->tick<w.firstTick||(long)tick-w.firstTick>600);}
 void close(){witnesses.clear();}
}
