package origins.nativeproof;

import static origins.nativeproof.GuardianLoadoutObservation.Result.*;
import java.util.ArrayList;
import java.util.Collections;

final class GuardianLoadoutObservationTest {
    static void equal(Object expected,Object actual) {
        if(!expected.equals(actual)) throw new AssertionError("wanted "+expected+", got "+actual);
    }
    public static void main(String[] args) {
        var dungeons=new String[]{"moraine","iceglass","whiteout","reedglass","fulgar","thunderhead",
                                 "cinderline","blackglass","ashencrown"};
        for(String dungeon:dungeons) {
            var s=GuardianLoadoutSpec.target(dungeon);
            var slots=new ArrayList<GuardianLoadoutObservation.MoveRead>();
            for(var m:s.moves()) slots.add(new GuardianLoadoutObservation.MoveRead(m.id(),m.pp(),m.pp()));
            while(slots.size()<4) slots.add(null);
            equal(MATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel(),1,slots));
            equal(ENTITY_STATE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),false,s.nativeLevel(),1,slots));
            equal(ENTITY_STATE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel()+1,1,slots));
            equal(ENTITY_STATE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel(),0,slots));
            equal(ENTITY_STATE_MISMATCH,GuardianLoadoutObservation.compare(s,"cobblemon:ditto",true,s.nativeLevel(),1,slots));
            var wrong=new ArrayList<>(slots);
            wrong.set(0,new GuardianLoadoutObservation.MoveRead("fissure",5,5));
            equal(MOVE_SHAPE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel(),1,wrong));
            var first=slots.get(0);
            wrong.set(0,new GuardianLoadoutObservation.MoveRead(first.id(),first.pp()-1,first.maxPp()));
            equal(MOVE_SHAPE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel(),1,wrong));
            wrong.set(0,new GuardianLoadoutObservation.MoveRead(first.id(),first.pp()+1,first.maxPp()+1));
            equal(MOVE_SHAPE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel(),1,wrong));
            wrong=new ArrayList<>(slots);
            wrong.set(3,first);
            equal(MOVE_SHAPE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel(),1,wrong));
            Collections.swap(slots,0,3);
            equal(MOVE_SHAPE_MISMATCH,GuardianLoadoutObservation.compare(s,s.species(),true,s.nativeLevel(),1,slots));
        }
        equal(NO_PROPOSAL,GuardianLoadoutObservation.inspect("unknown",null));
        equal(UNAVAILABLE,GuardianLoadoutObservation.inspect("moraine",null));
        System.out.println("PASS: nine read-only shapes, wrong identity/form/level/death, illegal/order/PP/extra slot refusal");
    }
}
