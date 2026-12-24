package origins.partybond.root;
import java.util.*;
import java.security.MessageDigest;
import origins.huntxp.Stage33ClassProfileView;
/** Typed exact canonical nine-node class effects, never automatically applied to a Bond/root ability. */
final class Stage33ClassTalentPlanner{
 static final String TREE="af55bb839159ea4cc66d0de061491fdcad000e2c8e16257f2cba161dd5cd2cd4";
 enum Skill{NONE,FRONT_GUARD,INCISION,SIDESTEP,AIM,BURST,AID,CLEANSE}
 enum Kind{HISTORICAL,MITIGATION,GUARD_OWNER,GUARD_ALLY,DIRECT_B,HEAL_H,THREAT,SLOW_TARGET,RINSE,RECOVERY,WINDUP,SPEED_OWNER,SPEED_ALLY}
 enum Fact{ACTUAL_DIRECT,ALLY,ALTERNATED_CAST,BLOCKED_REAL_HIT,CONSENT,DIRECT,EFFECTIVE_ALLY_HEAL,ELITE_ELIGIBLE,ENDED_CLEAR,EXACT_EFFECTIVE,EXACT_FIRST,FACING_CHANGED,FACING_SAME,FIRST_VISIBLE,FLANK,FRONT,FRONT_THREAT,GROUNDED,LONG_RAY,MARKED_ATTACKER,MARKED_FOE,NEW_ENEMY,NEXT_ONCE,NORMAL_ENEMY,NO_PROC,ONE_TARGET,ORDINARY,ORDINARY_SLOW,ORDINARY_TERRAIN_SLOW,REMOVED_ORDINARY_SLOW,SAME_ATTACKER,SAME_ENEMY,SAME_FOE_AFTER_STEP,SHORT_RAY,SIGHT,STATIONARY,STATIONARY_COMPLETE,SWEPT_CLEAR,TWO_TARGETS,VOLUNTARY,WOUNDED,WOUNDED_UNDER_40}
 record Node(int role,int level,int branch,String name,Skill skill,Kind kind,int amount,int duration,Set<Fact> needs){
    Node{needs=Set.copyOf(needs);}
 }
 private static Node n(int role,int level,int branch,String name,Skill skill,Kind kind,int amount,int life,Fact... facts){return new Node(role,level,branch,name,skill,kind,amount,life,Set.of(facts));}
 private static final List<Node> NODES=List.of(
        n(1,2,1,"Braced Guard",Skill.NONE,Kind.HISTORICAL,0,0),
        n(1,2,2,"Ready Guard",Skill.NONE,Kind.HISTORICAL,0,0),
        n(1,3,1,"Solid Approach",Skill.FRONT_GUARD,Kind.GUARD_OWNER,8,40,Fact.GROUNDED,Fact.FRONT_THREAT),
        n(1,3,2,"Level Step",Skill.FRONT_GUARD,Kind.SPEED_OWNER,8,30,Fact.GROUNDED,Fact.VOLUNTARY),
        n(1,4,1,"Firm Footing",Skill.FRONT_GUARD,Kind.MITIGATION,12,0,Fact.ORDINARY,Fact.DIRECT,Fact.FRONT,Fact.GROUNDED),
        n(1,4,2,"Quick Brace",Skill.FRONT_GUARD,Kind.RECOVERY,12,0,Fact.ORDINARY,Fact.DIRECT,Fact.FRONT,Fact.BLOCKED_REAL_HIT),
        n(1,5,1,"Guard Flow",Skill.FRONT_GUARD,Kind.RECOVERY,8,0,Fact.BLOCKED_REAL_HIT,Fact.FACING_SAME),
        n(1,5,2,"Stand Firm",Skill.FRONT_GUARD,Kind.GUARD_OWNER,10,40,Fact.BLOCKED_REAL_HIT,Fact.GROUNDED),
        n(1,6,1,"Short Reply",Skill.FRONT_GUARD,Kind.DIRECT_B,10,0,Fact.FIRST_VISIBLE,Fact.ACTUAL_DIRECT,Fact.FRONT_THREAT),
        n(1,6,2,"Hold Attention",Skill.FRONT_GUARD,Kind.THREAT,18,0,Fact.FIRST_VISIBLE,Fact.ACTUAL_DIRECT,Fact.NORMAL_ENEMY),
        n(1,7,1,"Edge Recovery",Skill.FRONT_GUARD,Kind.RECOVERY,16,0,Fact.ORDINARY,Fact.DIRECT,Fact.FRONT,Fact.BLOCKED_REAL_HIT,Fact.FACING_SAME),
        n(1,7,2,"Steady Return",Skill.FRONT_GUARD,Kind.RINSE,12,0,Fact.ORDINARY,Fact.DIRECT,Fact.FRONT,Fact.BLOCKED_REAL_HIT,Fact.ORDINARY_SLOW),
        n(1,8,1,"Hold Corner",Skill.FRONT_GUARD,Kind.GUARD_OWNER,12,40,Fact.BLOCKED_REAL_HIT,Fact.FACING_CHANGED),
        n(1,8,2,"Guard Advance",Skill.FRONT_GUARD,Kind.SPEED_OWNER,12,30,Fact.BLOCKED_REAL_HIT,Fact.VOLUNTARY),
        n(1,9,1,"Steel Return",Skill.FRONT_GUARD,Kind.DIRECT_B,16,0,Fact.ACTUAL_DIRECT,Fact.SAME_ATTACKER,Fact.NEXT_ONCE),
        n(1,9,2,"Slow the Advance",Skill.FRONT_GUARD,Kind.SLOW_TARGET,12,20,Fact.ACTUAL_DIRECT,Fact.SAME_ATTACKER,Fact.NEXT_ONCE,Fact.NORMAL_ENEMY),
        n(1,10,1,"Turn the Blow",Skill.FRONT_GUARD,Kind.DIRECT_B,18,0,Fact.ORDINARY,Fact.DIRECT,Fact.FRONT,Fact.MARKED_ATTACKER,Fact.NEXT_ONCE),
        n(1,10,2,"Hold the Gap",Skill.FRONT_GUARD,Kind.SLOW_TARGET,12,20,Fact.ORDINARY,Fact.DIRECT,Fact.FRONT,Fact.MARKED_ATTACKER,Fact.NEXT_ONCE,Fact.ELITE_ELIGIBLE),
        n(2,2,1,"Clean Incision",Skill.INCISION,Kind.DIRECT_B,14,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.FLANK),
        n(2,2,2,"Clean Exit",Skill.INCISION,Kind.SPEED_OWNER,10,30,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.FLANK),
        n(2,3,1,"Side Grip",Skill.SIDESTEP,Kind.RECOVERY,8,0,Fact.SWEPT_CLEAR,Fact.GROUNDED),
        n(2,3,2,"Quick Exit",Skill.SIDESTEP,Kind.SPEED_OWNER,8,30,Fact.SWEPT_CLEAR,Fact.VOLUNTARY),
        n(2,4,1,"Shortstep",Skill.NONE,Kind.HISTORICAL,0,0),
        n(2,4,2,"Longstep",Skill.NONE,Kind.HISTORICAL,0,0),
        n(2,5,1,"Precise Nick",Skill.INCISION,Kind.DIRECT_B,10,0,Fact.ACTUAL_DIRECT,Fact.FIRST_VISIBLE,Fact.SAME_ENEMY),
        n(2,5,2,"Recoil Window",Skill.INCISION,Kind.RECOVERY,10,0,Fact.ACTUAL_DIRECT,Fact.FIRST_VISIBLE,Fact.SAME_ENEMY),
        n(2,6,1,"Low Step",Skill.SIDESTEP,Kind.GUARD_OWNER,8,40,Fact.SWEPT_CLEAR,Fact.GROUNDED,Fact.FACING_CHANGED),
        n(2,6,2,"Run the Edge",Skill.SIDESTEP,Kind.SPEED_OWNER,12,30,Fact.SWEPT_CLEAR,Fact.GROUNDED,Fact.VOLUNTARY),
        n(2,7,1,"Checked Landing",Skill.SIDESTEP,Kind.RECOVERY,12,0,Fact.SWEPT_CLEAR,Fact.VOLUNTARY,Fact.GROUNDED,Fact.ENDED_CLEAR),
        n(2,7,2,"Hook Turn",Skill.SIDESTEP,Kind.SPEED_OWNER,14,30,Fact.SWEPT_CLEAR,Fact.VOLUNTARY,Fact.GROUNDED,Fact.ENDED_CLEAR),
        n(2,8,1,"Delayed Cut",Skill.INCISION,Kind.DIRECT_B,14,0,Fact.SWEPT_CLEAR,Fact.FLANK,Fact.ACTUAL_DIRECT),
        n(2,8,2,"Clear Recovery",Skill.INCISION,Kind.RECOVERY,14,0,Fact.SWEPT_CLEAR,Fact.FLANK,Fact.ACTUAL_DIRECT),
        n(2,9,1,"Return Blade",Skill.INCISION,Kind.DIRECT_B,16,0,Fact.SAME_ENEMY,Fact.FLANK,Fact.ACTUAL_DIRECT,Fact.NEXT_ONCE),
        n(2,9,2,"Turn Away",Skill.INCISION,Kind.GUARD_OWNER,12,40,Fact.SAME_ENEMY,Fact.FLANK,Fact.ACTUAL_DIRECT,Fact.NEXT_ONCE),
        n(2,10,1,"Backline Read",Skill.INCISION,Kind.DIRECT_B,18,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.FLANK,Fact.SAME_FOE_AFTER_STEP,Fact.NEXT_ONCE),
        n(2,10,2,"Side Ward",Skill.INCISION,Kind.GUARD_OWNER,10,40,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.FLANK,Fact.SAME_FOE_AFTER_STEP,Fact.NEXT_ONCE),
        n(3,2,1,"Piercing Aim",Skill.NONE,Kind.HISTORICAL,0,0),
        n(3,2,2,"Measured Recovery",Skill.NONE,Kind.HISTORICAL,0,0),
        n(3,3,1,"Firm String",Skill.AIM,Kind.WINDUP,1,0,Fact.SIGHT,Fact.GROUNDED,Fact.STATIONARY),
        n(3,3,2,"Easy Draw",Skill.AIM,Kind.RECOVERY,8,0,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.SHORT_RAY),
        n(3,4,1,"True Flight",Skill.AIM,Kind.DIRECT_B,12,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.LONG_RAY,Fact.NO_PROC),
        n(3,4,2,"Recenter",Skill.AIM,Kind.RECOVERY,14,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.SHORT_RAY,Fact.NO_PROC),
        n(3,5,1,"Long Line",Skill.AIM,Kind.DIRECT_B,10,0,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.LONG_RAY),
        n(3,5,2,"Close Read",Skill.AIM,Kind.RECOVERY,12,0,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.SHORT_RAY),
        n(3,6,1,"True Mark",Skill.AIM,Kind.DIRECT_B,12,0,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.SAME_ENEMY),
        n(3,6,2,"New Line",Skill.AIM,Kind.SPEED_OWNER,10,30,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.NEW_ENEMY),
        n(3,7,1,"Switch Quarry",Skill.AIM,Kind.WINDUP,2,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.NEW_ENEMY,Fact.NO_PROC),
        n(3,7,2,"Keep Quarry",Skill.AIM,Kind.DIRECT_B,12,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.SAME_ENEMY,Fact.NO_PROC),
        n(3,8,1,"Edge Aim",Skill.AIM,Kind.WINDUP,2,0,Fact.SIGHT,Fact.SWEPT_CLEAR,Fact.GROUNDED),
        n(3,8,2,"Still Aim",Skill.AIM,Kind.DIRECT_B,14,0,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.STATIONARY),
        n(3,9,1,"Far Sight",Skill.AIM,Kind.DIRECT_B,16,0,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.LONG_RAY,Fact.NEXT_ONCE),
        n(3,9,2,"Clear Retreat",Skill.AIM,Kind.SPEED_OWNER,14,30,Fact.SIGHT,Fact.ACTUAL_DIRECT,Fact.SHORT_RAY,Fact.NEXT_ONCE),
        n(3,10,1,"Last Light",Skill.AIM,Kind.DIRECT_B,18,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.LONG_RAY,Fact.MARKED_FOE,Fact.NEXT_ONCE),
        n(3,10,2,"Fletched Retreat",Skill.AIM,Kind.SPEED_OWNER,16,30,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.MARKED_FOE,Fact.NEXT_ONCE,Fact.GROUNDED),
        n(4,2,1,"Long Focus",Skill.NONE,Kind.HISTORICAL,0,0),
        n(4,2,2,"Condensed Pulse",Skill.NONE,Kind.HISTORICAL,0,0),
        n(4,3,1,"Still Hands",Skill.BURST,Kind.WINDUP,1,0,Fact.STATIONARY,Fact.SIGHT),
        n(4,3,2,"Clear Breath",Skill.BURST,Kind.RECOVERY,8,0,Fact.STATIONARY,Fact.ACTUAL_DIRECT),
        n(4,4,1,"Focused Spill",Skill.BURST,Kind.DIRECT_B,10,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.NO_PROC,Fact.TWO_TARGETS),
        n(4,4,2,"Singular Focus",Skill.BURST,Kind.DIRECT_B,16,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.NO_PROC,Fact.ONE_TARGET),
        n(4,5,1,"Narrow Burst",Skill.BURST,Kind.DIRECT_B,12,0,Fact.ONE_TARGET,Fact.ACTUAL_DIRECT,Fact.SIGHT),
        n(4,5,2,"Wide Breath",Skill.BURST,Kind.RECOVERY,10,0,Fact.TWO_TARGETS,Fact.ACTUAL_DIRECT,Fact.SIGHT),
        n(4,6,1,"Clear Coil",Skill.BURST,Kind.RECOVERY,12,0,Fact.STATIONARY,Fact.ACTUAL_DIRECT),
        n(4,6,2,"Grounded Coil",Skill.BURST,Kind.GUARD_OWNER,8,40,Fact.GROUNDED,Fact.STATIONARY,Fact.ACTUAL_DIRECT),
        n(4,7,1,"Anchored Focus",Skill.BURST,Kind.RECOVERY,16,0,Fact.ACTUAL_DIRECT,Fact.SIGHT,Fact.NO_PROC,Fact.STATIONARY_COMPLETE),
        n(4,7,2,"Lateral Focus",Skill.BURST,Kind.SPEED_OWNER,12,30,Fact.ACTUAL_DIRECT,Fact.SIGHT,Fact.NO_PROC,Fact.SWEPT_CLEAR,Fact.VOLUNTARY),
        n(4,8,1,"Offset Lens",Skill.BURST,Kind.DIRECT_B,14,0,Fact.SWEPT_CLEAR,Fact.ACTUAL_DIRECT,Fact.SIGHT),
        n(4,8,2,"Quick Orbit",Skill.BURST,Kind.SPEED_OWNER,12,30,Fact.SWEPT_CLEAR,Fact.ACTUAL_DIRECT,Fact.VOLUNTARY),
        n(4,9,1,"Steady Circuit",Skill.BURST,Kind.DIRECT_B,16,0,Fact.ACTUAL_DIRECT,Fact.ONE_TARGET,Fact.NEXT_ONCE),
        n(4,9,2,"Measured Circuit",Skill.BURST,Kind.GUARD_OWNER,12,40,Fact.ACTUAL_DIRECT,Fact.TWO_TARGETS,Fact.NEXT_ONCE),
        n(4,10,1,"Measured Conduction",Skill.BURST,Kind.DIRECT_B,18,0,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.NO_PROC,Fact.ALTERNATED_CAST,Fact.NEXT_ONCE),
        n(4,10,2,"Quiet Lattice",Skill.BURST,Kind.GUARD_OWNER,10,40,Fact.ACTUAL_DIRECT,Fact.EXACT_FIRST,Fact.SIGHT,Fact.NO_PROC,Fact.ALTERNATED_CAST,Fact.NEXT_ONCE),
        n(5,2,1,"Thoughtful Aid",Skill.AID,Kind.HEAL_H,12,0,Fact.ALLY,Fact.CONSENT,Fact.EXACT_EFFECTIVE,Fact.SIGHT,Fact.WOUNDED_UNDER_40),
        n(5,2,2,"Steady Passage",Skill.AID,Kind.RINSE,12,0,Fact.ALLY,Fact.CONSENT,Fact.EXACT_EFFECTIVE,Fact.SIGHT,Fact.ORDINARY_TERRAIN_SLOW),
        n(5,3,1,"Kindled Aid",Skill.AID,Kind.HEAL_H,8,0,Fact.CONSENT,Fact.SIGHT,Fact.EFFECTIVE_ALLY_HEAL),
        n(5,3,2,"Light Feet",Skill.AID,Kind.SPEED_ALLY,8,30,Fact.CONSENT,Fact.SIGHT,Fact.EFFECTIVE_ALLY_HEAL),
        n(5,4,1,"Shelter Aftercare",Skill.NONE,Kind.HISTORICAL,0,0),
        n(5,4,2,"Steady Hands",Skill.NONE,Kind.HISTORICAL,0,0),
        n(5,5,1,"Bound Remedy",Skill.CLEANSE,Kind.RINSE,8,0,Fact.CONSENT,Fact.SIGHT,Fact.ORDINARY_SLOW),
        n(5,5,2,"Clear Hands",Skill.CLEANSE,Kind.RECOVERY,10,0,Fact.CONSENT,Fact.SIGHT,Fact.REMOVED_ORDINARY_SLOW),
        n(5,6,1,"Open Hand",Skill.AID,Kind.HEAL_H,12,0,Fact.CONSENT,Fact.SIGHT,Fact.EFFECTIVE_ALLY_HEAL,Fact.WOUNDED_UNDER_40),
        n(5,6,2,"Walking Aid",Skill.AID,Kind.SPEED_ALLY,10,30,Fact.CONSENT,Fact.SIGHT,Fact.EFFECTIVE_ALLY_HEAL,Fact.VOLUNTARY),
        n(5,7,1,"Gentle Rinse",Skill.CLEANSE,Kind.HEAL_H,10,0,Fact.ALLY,Fact.CONSENT,Fact.SIGHT,Fact.REMOVED_ORDINARY_SLOW,Fact.WOUNDED),
        n(5,7,2,"Clearing Word",Skill.CLEANSE,Kind.RECOVERY,14,0,Fact.ALLY,Fact.CONSENT,Fact.SIGHT,Fact.REMOVED_ORDINARY_SLOW),
        n(5,8,1,"Clear Path",Skill.CLEANSE,Kind.RINSE,12,0,Fact.CONSENT,Fact.SIGHT,Fact.ORDINARY_SLOW),
        n(5,8,2,"Warm Path",Skill.CLEANSE,Kind.HEAL_H,10,0,Fact.CONSENT,Fact.SIGHT,Fact.REMOVED_ORDINARY_SLOW,Fact.WOUNDED_UNDER_40),
        n(5,9,1,"Deep Aid",Skill.AID,Kind.HEAL_H,16,0,Fact.CONSENT,Fact.SIGHT,Fact.EFFECTIVE_ALLY_HEAL,Fact.NEXT_ONCE),
        n(5,9,2,"Kindled Retreat",Skill.AID,Kind.SPEED_ALLY,14,30,Fact.CONSENT,Fact.SIGHT,Fact.EFFECTIVE_ALLY_HEAL,Fact.NEXT_ONCE),
        n(5,10,1,"Steady Light",Skill.AID,Kind.GUARD_ALLY,10,40,Fact.ALLY,Fact.CONSENT,Fact.SIGHT,Fact.EXACT_EFFECTIVE,Fact.WOUNDED_UNDER_40,Fact.NEXT_ONCE),
        n(5,10,2,"Kindled Steps",Skill.AID,Kind.SPEED_ALLY,12,30,Fact.ALLY,Fact.CONSENT,Fact.SIGHT,Fact.EXACT_EFFECTIVE,Fact.ORDINARY_TERRAIN_SLOW,Fact.NEXT_ONCE)
 );
 private Stage33ClassTalentPlanner(){}
 static Stage33ClassTalentPlanner exact(byte[] tree){
    try{if(tree==null||!TREE.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(tree))))throw new IllegalArgumentException("exact canonical tree required");}
    catch(java.security.NoSuchAlgorithmException e){throw new IllegalStateException(e);}
    return new Stage33ClassTalentPlanner();}
 List<Node> catalog(){return NODES;}
 /** Detached exact condition evaluation. No Native/persistent authority or choice mutation. */
 static List<Node> evaluate(int role,List<Integer> choices,Skill skill,Set<Fact> facts){
    if(role<1||role>5||choices==null||choices.size()!=9||skill==null||skill==Skill.NONE||facts==null||choices.stream().anyMatch(v->v==null||v<0||v>2))return List.of();
    var strongest=new EnumMap<Kind,Node>(Kind.class);
    for(var n:NODES){if(n.role!=role||n.skill!=skill||n.kind==Kind.HISTORICAL||choices.get(n.level-2)!=n.branch||!facts.containsAll(n.needs))continue;
        var old=strongest.get(n.kind);if(old==null||n.amount>old.amount||n.amount==old.amount&&n.level>old.level)strongest.put(n.kind,n);}
    return List.copyOf(strongest.values());}
 /** Independently enforce the earned-point/level/predecessor shape again
  * at the native value projection, never accept retained stock/gear custody. */
 static boolean validChoices(int level,List<Integer> choices){
    if(level<1||level>10||choices==null||choices.size()!=9)return false;
    for(int i=0;i<9;i++){Integer b=choices.get(i);if(b==null||b<0||b>2)return false;if(b==0)continue;
       int lv=i+2;if(lv>level||((lv==3||lv==5||lv==6||lv==8||lv==9)&&choices.get(i-1)==0))return false;}
    return true;
 }
 List<Node> selected(Stage33ClassProfileView view,Skill skill,Set<Fact> facts){return view==null||view.retainedOnly()||!validChoices(view.level(),view.choices())?List.of():evaluate(view.role(),view.choices(),skill,facts);}
 static int magnitude(List<Node> plan,Kind kind){return plan.stream().filter(n->n.kind==kind).mapToInt(Node::amount).findFirst().orElse(0);}
 /** Conservative exact caps, no extra heal call or second native damage invocation. */
 static int healMilli(int basePct,int bonusPct,int milliH,int missing){return healMilli(basePct,bonusPct,milliH,missing,0);}
 static int healMilli(int basePct,int bonusPct,int milliH,int missing,int healingBps){
    if(basePct<1||basePct>200||bonusPct<0||bonusPct>18||milliH<=0||milliH>1_000_000||missing<=0||healingBps<0||healingBps>1200)return 0;
    long raw=(long)milliH*(basePct+bonusPct)/100;return (int)Math.min(missing,raw*(10000L+healingBps)/10000L);}
 static int recovery(int base,int delta){return base>=4&&delta>=0&&delta<=16?Math.max(4,base-delta):-1;}
 static int windup(int base,int delta){return base>=3&&delta>=0&&delta<=2?Math.max(3,base-delta):-1;}
}
